"""Azure の画像生成モデルで画像を作る (使い方は同じフォルダの SKILL.md)

入力画像 (-i) を渡すと、それを元に画像を作る (編集 API)。マスク (--mask) で描き直す範囲を絞れる。
認証ヘッダーはプロキシが付けるので、ここでは付けない (キーを置かない)。
URL とデプロイ名は環境変数 (cloud environment の設定) から読む。
"""
import argparse, base64, json, mimetypes, os, sys, time, urllib.error, urllib.request, uuid
from pathlib import Path

# ===== パラメータ (既定値。URL 以外はコマンドの引数で上書きできる) =====
URL = os.environ["AZURE_IMAGE_URL"]           # 生成 API の URL (環境変数)
EDIT_URL = URL.replace("/images/generations", "/images/edits")  # 画像を入力するときの API の URL
DEPLOYMENT = os.environ["AZURE_IMAGE_MODEL"]  # デプロイ名 (環境変数)
IMAGE_FIELD = "image[]"             # 入力画像を送る項目名 (複数枚まとめて送れる)
MASK_FIELD = "mask"                 # マスクを送る項目名
FORMATS = {".png": "png", ".jpg": "jpeg", ".jpeg": "jpeg"}  # 保存先の拡張子 → API の出力形式
SIZE = "1024x1536"                  # 画像サイズ
QUALITY = "medium"                  # 品質 (low / medium / high)
COUNT = 1                           # 生成する枚数
OUTPUT = "image.png"                # 保存先 (2枚以上は _1, _2 … を付ける)
TIMEOUT_SEC = 300                   # 応答待ちの上限 (秒)
RETRY_MAX = 3                       # 回数制限 (429) で待ってやり直す回数
RETRY_WAIT_SEC = 60                 # やり直すまで待つ秒数 (API が指定しないとき)


def parse_args():
    """
    機能: コマンドの引数を読み、組み合わせを確かめる
    入力: なし (sys.argv)
    出力: argparse.Namespace (指示文・入力画像・マスク・各パラメータ)
    """
    p = argparse.ArgumentParser(description="Azure の画像生成")
    # 指示文は引数かファイルのどちらか一方
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("prompt", nargs="?", help="指示文")
    src.add_argument("--prompt-file", type=Path, help="指示文のファイル")
    # 入力画像は -i を繰り返して複数枚渡せる
    p.add_argument("-i", "--image", type=Path, action="append", default=[],
                   help="入力画像 (繰り返し指定で複数枚)")
    p.add_argument("--mask", type=Path, help="マスク (透明な部分だけ描き直す。-i が要る)")
    p.add_argument("-o", "--output", type=Path, default=Path(OUTPUT),
                   help=f"保存先 (拡張子 {' '.join(FORMATS)} で形式が決まる)")
    p.add_argument("-s", "--size", default=SIZE)
    p.add_argument("-q", "--quality", default=QUALITY)
    p.add_argument("-n", "--count", type=int, default=COUNT)
    p.add_argument("-m", "--model", default=DEPLOYMENT)
    p.add_argument("--extra", type=json.loads, default={}, help="追加の項目 (JSON)")
    p.add_argument("--timeout", type=int, default=TIMEOUT_SEC)
    args = p.parse_args()
    # 保存先の拡張子は API が出せる形式に限る
    if args.output.suffix.lower() not in FORMATS:
        p.error(f"保存先の拡張子は {' '.join(FORMATS)} のどれかにする")
    # マスクは入力画像の描き直す範囲なので、入力画像が要る
    if args.mask and not args.image:
        p.error("--mask には -i (入力画像) が要る")
    return args


def json_request(url, body):
    """
    機能: 本文を JSON で送るリクエストを作る (生成 API 用)
    入力: url  API の URL
          body リクエスト本文 (dict)
    出力: urllib.request.Request
    """
    return urllib.request.Request(url, data=json.dumps(body).encode(),
                                  headers={"Content-Type": "application/json"})


def multipart_request(url, body, files):
    """
    機能: 本文を multipart/form-data で送るリクエストを作る (編集 API 用)
    入力: url   API の URL
          body  文字の項目 (dict。文字列以外は JSON の書き方にする)
          files ファイルの項目 ((項目名, Path) のリスト)
    出力: urllib.request.Request
    """
    boundary = uuid.uuid4().hex  # 各項目の区切り
    parts = []
    # 文字の項目 (数値・真偽値は 5, true のような JSON の書き方で送る)
    for name, value in body.items():
        text = value if isinstance(value, str) else json.dumps(value)
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"'
                     f'\r\n\r\n{text}\r\n'.encode())
    # ファイルの項目 (種類は拡張子から決める)
    for name, path in files:
        mime = mimetypes.guess_type(path.name)[0]
        head = (f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"; '
                f'filename="{path.name}"\r\nContent-Type: {mime}\r\n\r\n')
        parts.append(head.encode() + path.read_bytes() + b"\r\n")
    parts.append(f"--{boundary}--\r\n".encode())
    return urllib.request.Request(
        url, data=b"".join(parts),
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})


def call_api(req, timeout):
    """
    機能: API を呼び出す。回数制限 (429) なら待ってやり直す
    入力: req     送るリクエスト (urllib.request.Request)
          timeout 応答待ちの上限 (秒)
    出力: 応答 (dict。data に画像、size に実際のサイズ、usage にトークン数)。
          断られたら理由を出して終わる
    """
    for attempt in range(RETRY_MAX + 1):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as res:
                return json.load(res)
        except urllib.error.HTTPError as e:
            # 回数制限なら、API が指定した秒数だけ待ってやり直す
            if e.code == 429 and attempt < RETRY_MAX:
                wait = int(e.headers.get("Retry-After", RETRY_WAIT_SEC))
                print(f"回数制限のため {wait} 秒待ってやり直します", file=sys.stderr)
                time.sleep(wait)
                continue
            # それ以外は、urllib が出さない理由 (応答の本文) を出して終わる
            raise SystemExit(f"API がエラーを返しました ({e.code}): {e.read().decode()}")


def output_paths(output, count):
    """
    機能: 保存先のファイル名を枚数分作る
    入力: output 保存先 (Path), count 枚数
    出力: Path のリスト (1枚ならそのまま、2枚以上は名前_番号)
    """
    if count == 1:
        return [output]
    return [output.with_name(f"{output.stem}_{i}{output.suffix}")
            for i in range(1, count + 1)]


args = parse_args()
# 指示文を決める (ファイル指定ならその中身)
prompt = args.prompt_file.read_text() if args.prompt_file else args.prompt
# リクエスト本文 (出力形式は保存先の拡張子から。--extra の項目は後から足して上書きできる)
body = {"model": args.model, "prompt": prompt, "size": args.size,
        "quality": args.quality, "n": args.count,
        "output_format": FORMATS[args.output.suffix.lower()], **args.extra}
# 入力画像があれば編集 API (multipart)、無ければ生成 API (JSON) に送る
files = [(IMAGE_FIELD, p) for p in args.image]
if args.mask:
    files.append((MASK_FIELD, args.mask))
req = multipart_request(EDIT_URL, body, files) if files else json_request(URL, body)
res = call_api(req, args.timeout)
# 生成した画像 (Base64) をバイト列に戻して保存する
args.output.parent.mkdir(parents=True, exist_ok=True)
for path, d in zip(output_paths(args.output, len(res["data"])), res["data"]):
    path.write_bytes(base64.b64decode(d["b64_json"]))
    print(f"保存しました: {path}")
print(f"サイズ {res['size']}、使ったトークン {res['usage']['total_tokens']}")

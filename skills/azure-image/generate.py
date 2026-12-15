"""Azure の画像生成モデルで PNG を作る (使い方は同じフォルダの SKILL.md)

認証ヘッダーはプロキシが付けるので、ここでは付けない (キーを置かない)。
URL とデプロイ名は環境変数 (cloud environment の設定) から読む。
"""
import argparse, base64, json, os, subprocess, urllib.request
from pathlib import Path

# ===== パラメータ (既定値。どれもコマンドの引数で上書きできる) =====
URL = os.environ["AZURE_IMAGE_URL"]           # API の URL (環境変数)
DEPLOYMENT = os.environ["AZURE_IMAGE_MODEL"]  # デプロイ名 (環境変数)
SIZE = "1024x1536"                  # 画像サイズ
QUALITY = "medium"                  # 品質 (low / medium / high)
COUNT = 1                           # 生成する枚数
OUTPUT = "image.png"                # 保存先 (2枚以上は _1, _2 … を付ける)
TIMEOUT_SEC = 300                   # 応答待ちの上限 (秒)
EDIT_PATH = ("/generations", "/edits")  # 元画像あり: URL の末尾をこちらに置き換える
IMAGE_FIELD = "image[]"             # 元画像を送るフォームの項目名 (複数枚可)


def parse_args():
    """
    機能: コマンドの引数を読む
    入力: なし (sys.argv)
    出力: argparse.Namespace (指示文・各パラメータ)
    """
    p = argparse.ArgumentParser(description="Azure の画像生成")
    # 指示文は引数かファイルのどちらか一方
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("prompt", nargs="?", help="指示文")
    src.add_argument("--prompt-file", type=Path, help="指示文のファイル")
    p.add_argument("-o", "--output", type=Path, default=Path(OUTPUT))
    p.add_argument("-s", "--size", default=SIZE)
    p.add_argument("-q", "--quality", default=QUALITY)
    p.add_argument("-n", "--count", type=int, default=COUNT)
    p.add_argument("-m", "--model", default=DEPLOYMENT)
    p.add_argument("-i", "--image", type=Path, nargs="+", default=[],
                   help="元画像 (指定すると編集 API で画像から画像を作る)")
    p.add_argument("--extra", type=json.loads, default={}, help="追加の項目 (JSON)")
    p.add_argument("--timeout", type=int, default=TIMEOUT_SEC)
    return p.parse_args()


def generate_images(url, body, timeout):
    """
    機能: 画像生成 API を呼び出して画像を受け取る
    入力: url     API の URL
          body    リクエスト本文 (dict)
          timeout 応答待ちの上限 (秒)
    出力: 画像のバイト列 (PNG) のリスト
    """
    # 本文を JSON にして送る
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as res:
        data = json.load(res)["data"]
    # Base64 の画像をバイト列に戻す
    return [base64.b64decode(d["b64_json"]) for d in data]


def edit_images(url, fields, images, timeout):
    """
    機能: 元画像と指示文を編集 API に送り、編集した画像を受け取る
    入力: url     編集 API の URL
          fields  フォームの項目 (dict、値は文字列にする)
          images  元画像のパスのリスト
          timeout 応答待ちの上限 (秒)
    出力: 画像のバイト列 (PNG) のリスト
    """
    # 値は --form-string で送り、画像だけ -F でファイルを指定する
    cmd = ["curl", "-sS", "--fail-with-body", "--max-time", str(timeout), url]
    for k, v in fields.items():
        cmd += ["--form-string", f"{k}={v}"]
    for path in images:
        cmd += ["-F", f"{IMAGE_FIELD}=@{path};type=image/png"]
    data = json.loads(subprocess.run(cmd, capture_output=True, text=True,
                                     check=True).stdout)["data"]
    return [base64.b64decode(d["b64_json"]) for d in data]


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
# リクエスト本文 (--extra の項目は後から足して上書きできる)
body = {"model": args.model, "prompt": prompt, "size": args.size,
        "quality": args.quality, "n": args.count, **args.extra}
if args.image:
    # 元画像あり: 編集 API (multipart) で画像から画像を作る
    images = edit_images(URL.replace(*EDIT_PATH), body, args.image, args.timeout)
else:
    images = generate_images(URL, body, args.timeout)
# 生成した画像を保存する
args.output.parent.mkdir(parents=True, exist_ok=True)
for path, img in zip(output_paths(args.output, len(images)), images):
    path.write_bytes(img)
    print(f"保存しました: {path}")

---
name: azure-image
description: Generate or edit images (PNG/JPEG) with the Azure image model, optionally from input images and a mask. Use whenever the user asks to create, draw, generate or edit an image, picture, illustration, icon or asset.
---

# Azure の画像生成

`python3 ~/.claude/skills/azure-image/generate.py "指示文" -o 保存先.png`

## 引数
- `-s` サイズ (既定 1024x1536)。縦横とも 16 の倍数、長い辺 3840 以下、縦横比 3:1 まで
  (例 1024x1024, 1536x1024, 3840x2160)。`auto` はモデルまかせ (入力画像があればその縦横比)
- `-q` 品質 low / medium / high (既定 medium)、`-n` 枚数、`-m` デプロイ名、`--timeout` 秒
- `-o` 保存先。拡張子で形式が決まる: `.png` または `.jpg` (WebP は使えない)
- 長い指示文はファイルに書いて `--prompt-file 指示文.txt`
- そのほかの API の項目は `--extra` に JSON で渡す
  - `{"background":"transparent"}` 背景を透明に (`.png` で保存する)。`opaque` で不透明
  - `{"output_compression":60}` JPEG の圧縮 (0〜100)
  - `{"moderation":"low"}` 内容の判定をゆるめる (既定 auto)
  - `input_fidelity` は今のデプロイでは使えない

## 画像を元に作る・直す
- `-i 入力.png` (PNG・JPEG。`-i` を繰り返して複数枚)。
  指示文で各画像の扱いを書く (例 "Use the character from the first image in the scene of the second")
- 一部だけ描き直すときは `--mask マスク.png` も付ける。マスクは1枚目の入力と同じ大きさの透明度付き PNG で、
  透明な部分だけが描き直される。PIL で作れる (例: 全体を不透明にし、直す範囲を透明に塗る)

## 進め方
- 指示文は英語で具体的に書く。ユーザーが指定したサイズ・品質・枚数を引数で渡す
- 既存のキャラクター・他社の素材に似せず、オリジナルのものを描かせる
- 保存先は作業フォルダ内 (成果物) かスクラッチパッド (試し) にし、SendUserFile で見せる
- 生成には数十秒〜数分かかる。続けて呼ぶと回数制限に当たり、スクリプトが自動で待ってやり直す。
  Bash の timeout は 600000 ms にする
- 保存後に実際のサイズと使ったトークン数を表示する

## うまくいかないとき
- 必要な環境変数: `AZURE_IMAGE_URL` (API の URL)、`AZURE_IMAGE_MODEL` (デプロイ名)。
  無ければ、cloud environment に設定するようユーザーに伝える
- キーはプロキシが付ける (環境の network secret)。401・404 なら環境が違う可能性を伝える
- 400 などは表示された理由 (サイズの指定・内容の制限など) を読み、直せるものは直して再実行する

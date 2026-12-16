---
name: azure-image
description: Generate or edit images (PNG) with the Azure image model, optionally from input images. Use whenever the user asks to create, draw, generate or edit an image, picture, illustration, icon or asset.
---

# Azure の画像生成

`python3 ~/.claude/skills/azure-image/generate.py "指示文" -o 保存先.png`

- 引数: `-s` サイズ (既定 1024x1536。1024x1024, 1536x1024 など)、`-q` 品質 (low/medium/high、既定 medium)、
  `-n` 枚数、`-m` デプロイ名、`--extra '{"background":"transparent"}'` そのほかの API の項目、`--timeout` 秒
- 長い指示文はファイルに書いて `--prompt-file 指示文.txt`
- 画像を元に作る・直すときは `-i 入力.png` (PNG・JPEG。`-i` を繰り返して複数枚)。
  指示文で各画像の扱いを書く (例 "Use the character from the first image in the scene of the second")。
  入力の縦横比を保つなら `-s auto`
- 指示文は英語で具体的に書く。ユーザーが指定したサイズ・品質・枚数を引数で渡す
- 既存のキャラクター・他社の素材に似せず、オリジナルのものを描かせる
- 保存先は作業フォルダ内 (成果物) かスクラッチパッド (試し) にし、SendUserFile で見せる
- 生成には数十秒〜数分かかる。Bash の timeout は 320000 ms 以上にする
- 必要な環境変数: `AZURE_IMAGE_URL` (API の URL)、`AZURE_IMAGE_MODEL` (デプロイ名)。
  無ければ、cloud environment に設定するようユーザーに伝える
- キーはプロキシが付ける (環境の network secret)。401・404 なら環境が違う可能性を伝える
- 400 などは表示された理由 (サイズの指定・内容の制限など) を読み、直せるものは直して再実行する

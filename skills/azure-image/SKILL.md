---
name: azure-image
description: Generate images (PNG) with the Azure image model. Use whenever the user asks to create, draw or generate an image, picture, illustration, icon or asset.
---

# Azure の画像生成

`python3 ~/.claude/skills/azure-image/generate.py "指示文" -o 保存先.png`

- 引数: `-s` サイズ (既定 1024x1536。1024x1024, 1536x1024 など)、`-q` 品質 (low/medium/high、既定 medium)、
  `-n` 枚数、`-m` デプロイ名、`--extra '{"background":"transparent"}'` そのほかの API の項目、`--timeout` 秒
- `-i` 元画像のパス (複数可)。指定すると編集 API (`/edits`) で、元画像をもとに画像を作る。
  構図を残して雰囲気を変える、複数画像の要素を組み合わせる、などに使う (例: `... "夕焼けにする" -i 元.png -o 新.png`)
- 長い指示文はファイルに書いて `--prompt-file 指示文.txt`
- 指示文は英語で具体的に書く。ユーザーが指定したサイズ・品質・枚数を引数で渡す
- 既存のキャラクター・他社の素材に似せず、オリジナルのものを描かせる
- 保存先は作業フォルダ内 (成果物) かスクラッチパッド (試し) にし、SendUserFile で見せる
- 生成には数十秒〜数分かかる。Bash の timeout は 320000 ms 以上にする
- 必要な環境変数: `AZURE_IMAGE_URL` (API の URL)、`AZURE_IMAGE_MODEL` (デプロイ名)。
  無ければ、cloud environment に設定するようユーザーに伝える
- キーはプロキシが付ける (環境の network secret)。401・404 なら環境が違う可能性を伝える

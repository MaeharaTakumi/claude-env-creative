# dotclaude

Claude Code の個人設定とスキル。`install.sh` で `~/.claude` に配置する。

| ファイル | 内容 |
| --- | --- |
| `CLAUDE.md` | 個人用の指示 (日本語で応答・コーディング規則)。`~/.claude/CLAUDE.md` に置く |
| `skills/azure-image/` | Azure の画像生成モデルで画像を作るスキル (入力画像を元にした生成・編集にも対応) |
| `install.sh` | 上の2つを `~/.claude` に配置する (同じ名前のものは上書き) |

## cloud environment での使い方

環境の設定に次を入れる。

- 環境変数
  - `AZURE_IMAGE_URL`: 画像生成 API の URL (例 `https://<リソース名>.openai.azure.com/openai/v1/images/generations`)
  - `AZURE_IMAGE_MODEL`: デプロイ名
- network secret: Azure のホストに `api-key` ヘッダーでキー (スクリプトはキーを持たない)
- 許可ホスト: `codeload.github.com`
- セットアップスクリプト (取得に失敗してもセッションは起動する):

```bash
curl -fsSL https://codeload.github.com/MaeharaTakumi/dotclaude/tar.gz/main | tar xz -C /tmp \
  && bash /tmp/dotclaude-main/install.sh || echo "dotclaude を取得できませんでした"
```

このリポジトリが公開のときだけ、トークンなしで取得できる。

## 手元の PC での使い方

```bash
git clone https://github.com/MaeharaTakumi/dotclaude && bash dotclaude/install.sh
```

`~/.claude/CLAUDE.md` がすでにあると上書きされるので、先に中身を移しておく。

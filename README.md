# claude-env-creative

Claude Code の個人設定とスキル。`install.sh` で `~/.claude` に配置する。

| ファイル | 内容 |
| --- | --- |
| `CLAUDE.md` | 個人用の指示 (日本語で応答・コーディング規則)。`~/.claude/CLAUDE.md` に置く |
| `skills/azure-image/` | Azure の画像生成モデルで画像を作るスキル (入力画像・マスクを使った編集、透明背景、JPEG 出力にも対応) |
| `install.sh` | 上の2つを `~/.claude` に配置する (同じ名前のものは上書き) |

## cloud environment での使い方

環境の設定に次を入れる。

- 環境変数
  - `AZURE_IMAGE_URL`: 画像生成 API の URL (例 `https://<リソース名>.openai.azure.com/openai/v1/images/generations`)。
    入力画像があるときは、末尾の `/images/generations` を `/images/edits` に替えて使う
  - `AZURE_IMAGE_MODEL`: デプロイ名
- network secret: Azure のホストに `api-key` ヘッダーでキー (スクリプトはキーを持たない)
- 許可ホスト: `codeload.github.com`
- セットアップスクリプト (取得に失敗してもセッションは起動する):

```bash
# --- パラメータ ---
REPO="MaeharaTakumi/claude-env-creative"   # 取得するリポジトリ
BRANCH="main"                              # 取得するブランチ
WORK_DIR="/tmp"                            # 展開先

# リポジトリを取得して展開し、install.sh を実行する
curl -fsSL "https://codeload.github.com/${REPO}/tar.gz/${BRANCH}" | tar xz -C "${WORK_DIR}" \
  && bash "${WORK_DIR}/${REPO#*/}-${BRANCH}/install.sh" || echo "${REPO} を取得できませんでした"
```

このリポジトリが公開のときだけ、トークンなしで取得できる。

## 手元の PC での使い方

```bash
git clone https://github.com/MaeharaTakumi/claude-env-creative && bash claude-env-creative/install.sh
```

`~/.claude/CLAUDE.md` がすでにあると上書きされるので、先に中身を移しておく。

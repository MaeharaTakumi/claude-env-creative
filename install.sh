#!/usr/bin/env bash
# このリポジトリの個人設定とスキルを ~/.claude に配置する (何度実行してもよい)
set -euo pipefail

# ===== パラメータ =====
SRC="$(cd "$(dirname "$0")" && pwd)"  # このリポジトリの場所
DEST="${CLAUDE_HOME:-$HOME/.claude}"  # 配置先

# 個人用の CLAUDE.md とスキルを配置する (同じ名前のものは上書き)
mkdir -p "$DEST/skills"
cp "$SRC/CLAUDE.md" "$DEST/CLAUDE.md"
cp -r "$SRC/skills/." "$DEST/skills/"
echo "個人設定とスキルを配置しました: $DEST"

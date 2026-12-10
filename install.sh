#!/bin/bash
#
# ccskill-nanobanana - Installer (issue 011)
#
# clone → cd → ./install.sh だけで、どのプロジェクトからでも
# 人間にも AI (Claude Code) にも使える状態にする。
#
#   1. python3 (>= 3.11) チェック (google-genai 3.8.0 以上の要件)
#   2. venv 構築 + 依存インストール(冪等)
#   3. ~/.local/bin/ccskill-nanobanana symlink 配備(PATH コマンド化)
#   4. ~/.claude/skills/ccskill-nanobanana symlink 登録(ユーザレベルスキル)
#      + 旧バージョン (nano-banana-pro) からのマイグレーション
#   5. GEMINI_API_KEY 設定有無の診断表示(秘密の中身は読まない)
#
# Usage: ./install.sh
#
# 環境変数:
#   CCSKILL_NANOBANANA_INSTALL_SKIP_DEPS=1  pip install をスキップ(テスト用)
#

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# 自身の位置から repo ディレクトリを解決(symlink 経由でも辿る)
SCRIPT_PATH="$0"
while [ -L "$SCRIPT_PATH" ]; do
    LINK_TARGET=$(readlink "$SCRIPT_PATH")
    case "$LINK_TARGET" in
        /*) SCRIPT_PATH="$LINK_TARGET" ;;
        *)  SCRIPT_PATH="$(dirname "$SCRIPT_PATH")/$LINK_TARGET" ;;
    esac
done
REPO_DIR="$(cd "$(dirname "$SCRIPT_PATH")" && pwd)"

echo "================================================"
echo "  ccskill-nanobanana - Installer"
echo "================================================"
echo ""
echo "Master: $REPO_DIR"
echo ""

# ========================================
# 1. python3 チェック (>= 3.11)
# ========================================

echo "Step 1: Checking prerequisites..."

# 3.11+ の Python を探索(google-genai 3.8.0 以上が Python 3.11 以上を要求する。
# macOS のシステム python3 は 3.9 のため、バージョン付きコマンドを優先して探す)
_py_ok() {
    "$1" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' 2>/dev/null
}

VENV_DIR="$REPO_DIR/venv"
VENV_PYTHON="$VENV_DIR/bin/python"
RECREATE_VENV=false

PYTHON_BIN=""
if [ -x "$VENV_PYTHON" ] && _py_ok "$VENV_PYTHON"; then
    # 既存 venv が有効ならそれを使う(システム Python は不問)
    PYTHON_BIN="$VENV_PYTHON"
else
    if [ -e "$VENV_DIR" ]; then
        # 3.11 未満(または壊れた)venv は作り直す。venv は生成物なので消してよい
        RECREATE_VENV=true
    fi
    for cand in python3.13 python3.12 python3.11 python3; do
        if command -v "$cand" &> /dev/null && _py_ok "$cand"; then
            PYTHON_BIN="$cand"
            break
        fi
    done
fi

if [ -z "$PYTHON_BIN" ]; then
    echo -e "${RED}Error: Python 3.11+ is required but was not found${NC}"
    echo "Install it first (e.g. brew install python@3.13): https://www.python.org/"
    exit 1
fi

echo -e "${GREEN}✓ Python found: $PYTHON_BIN ($("$PYTHON_BIN" -c 'import sys; print(".".join(map(str, sys.version_info[:3])))'))${NC}"
echo ""

# ========================================
# 2. venv 構築 + 依存インストール(冪等)
# ========================================

echo "Step 2: Setting up Python environment..."

if [ "$RECREATE_VENV" = true ]; then
    echo -e "${YELLOW}Existing venv does not use Python 3.11+; recreating it${NC}"
    /bin/rm -rf "$VENV_DIR"
fi

if [ ! -x "$VENV_PYTHON" ]; then
    "$PYTHON_BIN" -m venv "$REPO_DIR/venv"
    echo -e "${GREEN}✓ venv created${NC}"
else
    echo -e "${GREEN}✓ venv already exists${NC}"
fi

if [ "${CCSKILL_NANOBANANA_INSTALL_SKIP_DEPS:-}" = "1" ]; then
    echo -e "${YELLOW}(dependencies skipped: CCSKILL_NANOBANANA_INSTALL_SKIP_DEPS=1)${NC}"
else
    "$VENV_PYTHON" -m pip install --quiet --disable-pip-version-check -r "$REPO_DIR/requirements.txt"
    echo -e "${GREEN}✓ Dependencies installed${NC}"
fi
echo ""

# ========================================
# 3. ~/.local/bin への symlink 配備
# ========================================

echo "Step 3: Installing 'ccskill-nanobanana' command..."

BIN_DIR="$HOME/.local/bin"
BIN_LINK="$BIN_DIR/ccskill-nanobanana"
DISPATCHER="$REPO_DIR/ccskill-nanobanana"

mkdir -p "$BIN_DIR"

if [ -L "$BIN_LINK" ] || [ ! -e "$BIN_LINK" ]; then
    ln -sf "$DISPATCHER" "$BIN_LINK"
    echo -e "${GREEN}✓ Command installed: $BIN_LINK${NC}"
else
    echo -e "${RED}Error: $BIN_LINK exists and is not a symlink${NC}"
    echo "Remove it manually and re-run ./install.sh"
    exit 1
fi

# PATH チェック
if echo "$PATH" | tr ':' '\n' | grep -qx "$BIN_DIR"; then
    echo -e "${GREEN}✓ $BIN_DIR is in PATH${NC}"
else
    echo ""
    echo -e "${YELLOW}$BIN_DIR is not in your PATH.${NC}"
    SHELL_NAME=$(basename "${SHELL:-sh}")
    case "$SHELL_NAME" in
        zsh)  RC_FILE="~/.zshrc" ;;
        bash) RC_FILE="~/.bashrc" ;;
        *)    RC_FILE="your shell config" ;;
    esac
    echo "Add this to $RC_FILE and reload your shell:"
    echo ""
    echo -e "  ${BLUE}export PATH=\"\$HOME/.local/bin:\$PATH\"${NC}"
fi
echo ""

# ========================================
# 4. ユーザレベルスキル登録 (~/.claude/skills)
#    + 旧バージョン (nano-banana-pro) マイグレーション
# ========================================

echo "Step 4: Registering user-level skill for Claude Code..."

SKILL_SRC="$REPO_DIR/.claude/skills/ccskill-nanobanana"
SKILL_PARENT="$HOME/.claude/skills"
SKILL_LINK="$SKILL_PARENT/ccskill-nanobanana"
OLD_SKILL_LINK="$SKILL_PARENT/nano-banana-pro"

if [ ! -f "$SKILL_SRC/SKILL.md" ]; then
    echo -e "${RED}Error: skill source not found: $SKILL_SRC${NC}"
    exit 1
fi

mkdir -p "$SKILL_PARENT"

# 旧バージョンのスキル登録が残っていれば置き換え(マイグレーション)
if [ -L "$OLD_SKILL_LINK" ]; then
    /bin/rm -f "$OLD_SKILL_LINK"
    echo -e "${GREEN}✓ Migrated: removed old skill symlink (nano-banana-pro)${NC}"
elif [ -d "$OLD_SKILL_LINK" ] && [ -f "$OLD_SKILL_LINK/SKILL.md" ]; then
    /bin/rm -rf "$OLD_SKILL_LINK"
    echo -e "${GREEN}✓ Migrated: removed old skill copy (nano-banana-pro)${NC}"
elif [ -e "$OLD_SKILL_LINK" ]; then
    echo -e "${YELLOW}- Found $OLD_SKILL_LINK but it does not look like the old skill (no SKILL.md); leaving it as is${NC}"
fi

if [ -L "$SKILL_LINK" ]; then
    /bin/rm -f "$SKILL_LINK"
elif [ -d "$SKILL_LINK" ]; then
    if [ -f "$SKILL_LINK/SKILL.md" ]; then
        # 過去の手動コピーとみなして symlink に置換
        /bin/rm -rf "$SKILL_LINK"
    else
        echo -e "${RED}Error: $SKILL_LINK exists but does not look like ccskill-nanobanana (no SKILL.md).${NC}"
        echo "Remove it manually and re-run ./install.sh"
        exit 1
    fi
elif [ -e "$SKILL_LINK" ]; then
    echo -e "${RED}Error: $SKILL_LINK exists and is not a directory/symlink.${NC}"
    echo "Remove it manually and re-run ./install.sh"
    exit 1
fi

ln -s "$SKILL_SRC" "$SKILL_LINK"

if [ ! -f "$SKILL_LINK/SKILL.md" ]; then
    /bin/rm -f "$SKILL_LINK"
    echo -e "${RED}Error: symlink could not be resolved on this filesystem.${NC}"
    exit 1
fi

echo -e "${GREEN}✓ User skill registered: $SKILL_LINK${NC}"
echo "  -> $SKILL_SRC"
echo "  (available in every Claude Code project; auto-updates via git pull)"
echo ""

# ========================================
# 5. APIキー設定の診断(presence ベース。秘密ファイルの中身は読まない)
# ========================================

echo "Step 5: Checking Gemini API key (presence-based; secrets not read)..."

API_OK=false
if [ -n "${GEMINI_API_KEY:-}" ]; then
    API_OK=true
    echo -e "${GREEN}✓ GEMINI_API_KEY is set in environment${NC}"
elif [ -f "$REPO_DIR/.env" ]; then
    API_OK=true
    echo -e "${GREEN}✓ .env present (contents not inspected)${NC}"
fi

if [ "$API_OK" != true ]; then
    echo -e "${YELLOW}- Gemini API key not configured yet${NC}"
    echo ""
    echo "  Get an API key at https://aistudio.google.com/apikey then:"
    echo ""
    echo -e "  ${BLUE}cp $REPO_DIR/.env.example $REPO_DIR/.env${NC}"
    echo -e "  ${BLUE}echo 'GEMINI_API_KEY=your-api-key' > $REPO_DIR/.env${NC}"
fi
echo ""

# ========================================
# 完了
# ========================================

echo "================================================"
echo -e "${GREEN}  Installation Complete!${NC}"
echo "================================================"
echo ""
echo "Try it from any directory:"
echo ""
echo -e "  ${BLUE}ccskill-nanobanana generate \"a minimalist fox logo, flat vector\"${NC}"
echo ""
echo "Browse everything you have generated:"
echo ""
echo -e "  ${BLUE}ccskill-nanobanana browse${NC}"
echo ""
echo "Or in any Claude Code project, just ask:"
echo ""
echo "  \"Generate an image of ... with Nano Banana\""
echo ""
echo "To update later:  cd $REPO_DIR && git pull"
echo "To uninstall:     ccskill-nanobanana uninstall"
echo ""

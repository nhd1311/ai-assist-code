#!/usr/bin/env bash
# =============================================================================
# install.sh — Cài đặt AI Code Review Gate
# Chạy một lần sau khi clone: bash install.sh
# =============================================================================

set -euo pipefail

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
RESET='\033[0m'

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo ""
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${RESET}"
echo -e "${CYAN}     AI Code Review Gate — Setup                     ${RESET}"
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${RESET}"
echo ""

# ── Bước 1: Tìm Python ────────────────────────────────────────
echo -e "  [1/4] Kiểm tra Python..."
PYTHON_BIN=""
if [ -f "${REPO_ROOT}/.venv/bin/python" ]; then
    PYTHON_BIN="${REPO_ROOT}/.venv/bin/python"
elif [ -f "${REPO_ROOT}/venv/bin/python" ]; then
    PYTHON_BIN="${REPO_ROOT}/venv/bin/python"
elif command -v python3 &>/dev/null; then
    PYTHON_BIN="python3"
elif command -v python &>/dev/null; then
    PYTHON_BIN="python"
else
    echo -e "  ${RED}[ERROR] Không tìm thấy Python. Hãy cài Python 3.10+${RESET}"
    exit 1
fi
echo -e "  ${GREEN}✓ Python: ${PYTHON_BIN}${RESET}"

# ── Bước 2: Tạo virtualenv nếu chưa có ──────────────────────
echo -e "  [2/4] Kiểm tra virtual environment..."
if [ ! -d "${REPO_ROOT}/.venv" ]; then
    echo -e "  ${YELLOW}→ Tạo .venv...${RESET}"
    "${PYTHON_BIN}" -m venv "${REPO_ROOT}/.venv"
    PYTHON_BIN="${REPO_ROOT}/.venv/bin/python"
    echo -e "  ${GREEN}✓ Đã tạo .venv${RESET}"
else
    echo -e "  ${GREEN}✓ .venv đã tồn tại${RESET}"
fi

# Cài dependencies
echo -e "  ${YELLOW}→ Cài dependencies...${RESET}"
"${REPO_ROOT}/.venv/bin/pip" install -q -r "${REPO_ROOT}/requirements.txt"
echo -e "  ${GREEN}✓ Dependencies đã cài${RESET}"

# ── Bước 3: Tạo .env nếu chưa có ────────────────────────────
echo -e "  [3/4] Kiểm tra file .env..."
if [ ! -f "${REPO_ROOT}/.env" ]; then
    cp "${REPO_ROOT}/.env.example" "${REPO_ROOT}/.env"
    echo -e "  ${YELLOW}→ Đã tạo .env từ .env.example${RESET}"
    echo -e "  ${YELLOW}  Hãy mở .env và điền API key của bạn:${RESET}"
    echo -e "  ${YELLOW}    LLM_MODEL=anthropic/claude-sonnet-4-6${RESET}"
    echo -e "  ${YELLOW}    ANTHROPIC_API_KEY=sk-ant-...${RESET}"
else
    echo -e "  ${GREEN}✓ .env đã tồn tại${RESET}"
fi

# ── Bước 4: Cài git hook ─────────────────────────────────────
echo -e "  [4/4] Cài đặt git pre-push hook..."
if [ ! -d "${REPO_ROOT}/.git" ]; then
    echo -e "  ${RED}[ERROR] Không tìm thấy .git — hãy chạy script này trong git repository${RESET}"
    exit 1
fi

git -C "${REPO_ROOT}" config core.hooksPath hooks
chmod +x "${REPO_ROOT}/hooks/pre-push"
echo -e "  ${GREEN}✓ Git hook đã được cài (dùng core.hooksPath)${RESET}"

# ── Xong ─────────────────────────────────────────────────────
echo ""
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${RESET}"
echo -e "${GREEN}  Cài đặt hoàn tất!                                  ${RESET}"
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${RESET}"
echo ""
echo -e "  Từ giờ mỗi lần ${CYAN}git push${RESET} sẽ tự động kích hoạt AI review."
echo -e "  Chạy thủ công:  ${CYAN}python main.py --file <path/to/file>${RESET}"
echo ""

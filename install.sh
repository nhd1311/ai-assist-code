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

# ── Bước 2: Tạo virtualenv và cài dependencies ───────────────
echo -e "  [2/4] Kiểm tra virtual environment..."
if [ ! -d "${REPO_ROOT}/.venv" ]; then
    echo -e "  ${YELLOW}→ Tạo .venv...${RESET}"
    "${PYTHON_BIN}" -m venv "${REPO_ROOT}/.venv"
    echo -e "  ${GREEN}✓ Đã tạo .venv${RESET}"
fi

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

# ── Bước 4: Cài hook vào dự án cần kiểm duyệt ───────────────
echo -e "  [4/4] Cài git hook vào dự án cần kiểm duyệt..."
echo ""
echo -e "  Nhập đường dẫn đến dự án bạn muốn kiểm duyệt."
echo -e "  ${YELLOW}(Để trống nếu muốn cài sau)${RESET}"
echo -n "  Đường dẫn: "
read -r TARGET_PROJECT

if [ -z "${TARGET_PROJECT}" ]; then
    echo -e "  ${YELLOW}→ Bỏ qua. Bạn có thể cài hook sau bằng lệnh:${RESET}"
    echo -e "  ${CYAN}  bash install.sh${RESET}"
else
    # Resolve absolute path
    TARGET_PROJECT="$(cd "${TARGET_PROJECT}" 2>/dev/null && pwd || echo "")"

    if [ -z "${TARGET_PROJECT}" ]; then
        echo -e "  ${RED}[ERROR] Đường dẫn không tồn tại.${RESET}"
        exit 1
    fi

    if [ ! -d "${TARGET_PROJECT}/.git" ]; then
        echo -e "  ${RED}[ERROR] Không tìm thấy .git trong ${TARGET_PROJECT}${RESET}"
        echo -e "  ${YELLOW}  Hãy chắc chắn đây là một git repository.${RESET}"
        exit 1
    fi

    # Copy hook và thay __TOOL_DIR__ bằng đường dẫn thật
    HOOK_DEST="${TARGET_PROJECT}/.git/hooks/pre-push"
    sed "s|__TOOL_DIR__|${REPO_ROOT}|g" "${REPO_ROOT}/hooks/pre-push" > "${HOOK_DEST}"
    chmod +x "${HOOK_DEST}"

    echo -e "  ${GREEN}✓ Hook đã được cài vào: ${TARGET_PROJECT}/.git/hooks/pre-push${RESET}"

    # Nhắc tạo specification.md và pipeline.md nếu chưa có
    if [ ! -f "${TARGET_PROJECT}/specification.md" ]; then
        echo -e "  ${YELLOW}→ Chưa có specification.md — copy mẫu từ config/specification.md${RESET}"
        cp "${REPO_ROOT}/config/specification.md" "${TARGET_PROJECT}/specification.md"
        echo -e "  ${GREEN}✓ Đã tạo ${TARGET_PROJECT}/specification.md (hãy chỉnh theo dự án của bạn)${RESET}"
    fi
    echo -e "  ${YELLOW}→ Bạn cũng có thể tạo pipeline.md để mô tả workflow/conventions của team (tùy chọn)${RESET}"
fi

# ── Xong ─────────────────────────────────────────────────────
echo ""
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${RESET}"
echo -e "${GREEN}  Cài đặt hoàn tất!                                  ${RESET}"
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${RESET}"
echo ""
if [ -n "${TARGET_PROJECT:-}" ]; then
    echo -e "  Từ giờ mỗi lần ${CYAN}git push${RESET} trong ${CYAN}${TARGET_PROJECT}${RESET}"
    echo -e "  sẽ tự động kích hoạt AI Code Review."
fi
echo ""

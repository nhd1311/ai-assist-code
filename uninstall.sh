#!/usr/bin/env bash
# =============================================================================
# uninstall.sh — Gỡ cài đặt AI Code Review Gate khỏi dự án
# Chạy: bash uninstall.sh
# =============================================================================

set -euo pipefail

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
RESET='\033[0m'

echo ""
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${RESET}"
echo -e "${CYAN}     AI Code Review Gate — Uninstall                 ${RESET}"
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${RESET}"
echo ""
echo -e "  Nhập đường dẫn đến dự án bạn muốn gỡ hook."
echo -e "  ${YELLOW}(Để trống để hủy)${RESET}"
echo -n "  Đường dẫn: "
read -r TARGET_PROJECT

if [ -z "${TARGET_PROJECT}" ]; then
    echo -e "  ${YELLOW}→ Hủy bỏ.${RESET}"
    exit 0
fi

TARGET_PROJECT="$(cd "${TARGET_PROJECT}" 2>/dev/null && pwd || echo "")"
if [ -z "${TARGET_PROJECT}" ]; then
    echo -e "  ${RED}[ERROR] Đường dẫn không tồn tại.${RESET}"
    exit 1
fi

if [ ! -d "${TARGET_PROJECT}/.git" ]; then
    echo -e "  ${RED}[ERROR] Không tìm thấy .git trong ${TARGET_PROJECT}${RESET}"
    exit 1
fi

# ── Gỡ pre-push hook ──
HOOK_PATH="${TARGET_PROJECT}/.git/hooks/pre-push"
if [ -f "${HOOK_PATH}" ]; then
    if grep -q "AI Code Review Gate" "${HOOK_PATH}" 2>/dev/null; then
        rm "${HOOK_PATH}"
        echo -e "  ${GREEN}✓ Đã xóa hook: ${HOOK_PATH}${RESET}"
    else
        echo -e "  ${YELLOW}→ Hook tại ${HOOK_PATH} không phải do tool này cài — bỏ qua để tránh xóa nhầm.${RESET}"
    fi
else
    echo -e "  ${YELLOW}→ Không tìm thấy pre-push hook — có thể chưa được cài.${RESET}"
fi

# ── Hỏi về specification.md ──
echo ""
echo -n "  Bạn có muốn xóa specification.md khỏi dự án không? (y/N): "
read -r ANS
if [ "${ANS}" = "y" ] || [ "${ANS}" = "Y" ]; then
    if [ -f "${TARGET_PROJECT}/specification.md" ]; then
        rm "${TARGET_PROJECT}/specification.md"
        echo -e "  ${GREEN}✓ Đã xóa specification.md${RESET}"
    else
        echo -e "  ${YELLOW}→ specification.md không tồn tại.${RESET}"
    fi
fi

echo -n "  Bạn có muốn xóa pipeline.md khỏi dự án không? (y/N): "
read -r ANS
if [ "${ANS}" = "y" ] || [ "${ANS}" = "Y" ]; then
    if [ -f "${TARGET_PROJECT}/pipeline.md" ]; then
        rm "${TARGET_PROJECT}/pipeline.md"
        echo -e "  ${GREEN}✓ Đã xóa pipeline.md${RESET}"
    else
        echo -e "  ${YELLOW}→ pipeline.md không tồn tại.${RESET}"
    fi
fi

echo ""
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${RESET}"
echo -e "${GREEN}  Gỡ cài đặt hoàn tất!                               ${RESET}"
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${RESET}"
echo ""
echo -e "  AI Code Review Gate đã được gỡ khỏi ${CYAN}${TARGET_PROJECT}${RESET}"
echo -e "  Các lần git push tiếp theo sẽ không còn bị kiểm duyệt."
echo ""

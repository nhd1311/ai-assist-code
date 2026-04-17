"""
uninstall.py — Gỡ cài đặt AI Code Review Gate khỏi dự án
Chạy: python uninstall.py
Hỗ trợ: Windows, Linux, macOS
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent

def _print(msg: str, color: str = "reset") -> None:
    codes = {"green": "\033[92m", "yellow": "\033[93m", "red": "\033[91m", "cyan": "\033[96m", "reset": "\033[0m"}
    print(f"  {codes.get(color, '')}{msg}{codes['reset']}")

def _ok(msg: str) -> None:   _print(f"✓ {msg}", "green")
def _warn(msg: str) -> None: _print(f"→ {msg}", "yellow")
def _err(msg: str) -> None:  _print(f"[ERROR] {msg}", "red"); sys.exit(1)


def main() -> None:
    print()
    print("  \033[96m━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\033[0m")
    print("  \033[96m     AI Code Review Gate — Uninstall                 \033[0m")
    print("  \033[96m━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\033[0m")
    print()
    print("  Nhập đường dẫn đến dự án bạn muốn gỡ hook.")
    _print("(Để trống để hủy)", "yellow")
    target = input("  Đường dẫn: ").strip().strip('"').strip("'")

    if not target:
        _warn("Hủy bỏ.")
        return

    target_path = Path(target).expanduser().resolve()
    if not target_path.exists():
        _err(f"Đường dẫn không tồn tại: {target_path}")
    if not (target_path / ".git").exists():
        _err(f"Không tìm thấy .git trong {target_path}")

    # ── Gỡ pre-push hook ──
    hook_path = target_path / ".git" / "hooks" / "pre-push"
    if hook_path.exists():
        # Kiểm tra hook có phải do tool này cài không
        content = hook_path.read_text(encoding="utf-8", errors="replace")
        if "AI Code Review Gate" in content:
            hook_path.unlink()
            _ok(f"Đã xóa hook: {hook_path}")
        else:
            _warn(f"Hook tại {hook_path} không phải do tool này cài — bỏ qua để tránh xóa nhầm.")
    else:
        _warn("Không tìm thấy pre-push hook — có thể chưa được cài.")

    # ── Hỏi về specification.md và pipeline.md ──
    print()
    _print("Bạn có muốn xóa specification.md khỏi dự án không? (y/N): ", "yellow")
    ans = input("  ").strip().lower()
    if ans == "y":
        spec = target_path / "specification.md"
        if spec.exists():
            spec.unlink()
            _ok(f"Đã xóa {spec}")
        else:
            _warn("specification.md không tồn tại.")

    _print("Bạn có muốn xóa pipeline.md khỏi dự án không? (y/N): ", "yellow")
    ans = input("  ").strip().lower()
    if ans == "y":
        pipeline = target_path / "pipeline.md"
        if pipeline.exists():
            pipeline.unlink()
            _ok(f"Đã xóa {pipeline}")
        else:
            _warn("pipeline.md không tồn tại.")

    print()
    print("  \033[92m━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\033[0m")
    print("  \033[92m  Gỡ cài đặt hoàn tất!                               \033[0m")
    print("  \033[92m━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\033[0m")
    print()
    _print(f"AI Code Review Gate đã được gỡ khỏi {target_path}", "cyan")
    _print("Các lần git push tiếp theo sẽ không còn bị kiểm duyệt.", "cyan")
    print()


if __name__ == "__main__":
    main()

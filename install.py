"""
install.py — Cài đặt AI Code Review Gate
Chạy: python install.py
Hỗ trợ: Windows, Linux, macOS
"""
from __future__ import annotations

import os
import sys
import shutil
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent

def _print(msg: str, color: str = "reset") -> None:
    codes = {"green": "\033[92m", "yellow": "\033[93m", "red": "\033[91m", "cyan": "\033[96m", "reset": "\033[0m"}
    print(f"  {codes.get(color, '')}{msg}{codes['reset']}")

def _step(n: int, total: int, msg: str) -> None:
    print(f"\n  [{n}/{total}] {msg}")

def _ok(msg: str) -> None:   _print(f"✓ {msg}", "green")
def _warn(msg: str) -> None: _print(f"→ {msg}", "yellow")
def _err(msg: str) -> None:  _print(f"[ERROR] {msg}", "red"); sys.exit(1)


def step1_check_python() -> Path:
    _step(1, 4, "Kiểm tra Python...")
    venv_python = REPO_ROOT / (".venv/Scripts/python.exe" if os.name == "nt" else ".venv/bin/python")
    if venv_python.exists():
        _ok(f"Python: {venv_python}")
        return venv_python
    py = shutil.which("python3") or shutil.which("python")
    if not py:
        _err("Không tìm thấy Python. Hãy cài Python 3.10+")
    _ok(f"Python: {py}")
    return Path(py)


def step2_setup_venv(python_bin: Path) -> Path:
    _step(2, 4, "Kiểm tra virtual environment...")
    venv_dir = REPO_ROOT / ".venv"
    venv_python = venv_dir / ("Scripts/python.exe" if os.name == "nt" else "bin/python")

    if not venv_dir.exists():
        _warn("Tạo .venv...")
        subprocess.run([str(python_bin), "-m", "venv", str(venv_dir)], check=True)
        _ok("Đã tạo .venv")
    else:
        _ok(".venv đã tồn tại")

    _warn("Cài dependencies...")
    pip = venv_dir / ("Scripts/pip.exe" if os.name == "nt" else "bin/pip")
    subprocess.run([str(pip), "install", "-q", "-r", str(REPO_ROOT / "requirements.txt")], check=True)
    _ok("Dependencies đã cài")
    return venv_python


def step3_setup_env() -> None:
    _step(3, 4, "Kiểm tra file .env...")
    env_file = REPO_ROOT / ".env"
    if not env_file.exists():
        shutil.copy(REPO_ROOT / ".env.example", env_file)
        _warn("Đã tạo .env từ .env.example")
        _warn("Hãy mở .env và điền API key:")
        _warn("  LLM_MODEL=anthropic/claude-sonnet-4-6")
        _warn("  ANTHROPIC_API_KEY=sk-ant-...")
    else:
        _ok(".env đã tồn tại")


def step4_install_hook(venv_python: Path) -> "Path | None":
    _step(4, 4, "Cài git hook vào dự án cần kiểm duyệt...")
    print()
    print("  Nhập đường dẫn đến dự án bạn muốn kiểm duyệt.")
    _print("(Để trống nếu muốn cài sau)", "yellow")
    target = input("  Đường dẫn: ").strip().strip('"').strip("'")

    if not target:
        _warn("Bỏ qua. Chạy lại install.py để cài hook sau.")
        return

    target_path = Path(target).expanduser().resolve()
    if not target_path.exists():
        _err(f"Đường dẫn không tồn tại: {target_path}")
    if not (target_path / ".git").exists():
        _err(f"Không tìm thấy .git trong {target_path} — hãy chắc chắn đây là git repository")

    # Copy và patch hook — thay __TOOL_DIR__ bằng đường dẫn thật
    hook_src = REPO_ROOT / "hooks" / "pre-push"
    hook_dest = target_path / ".git" / "hooks" / "pre-push"
    hook_content = hook_src.read_text(encoding="utf-8")
    hook_content = hook_content.replace("__TOOL_DIR__", str(REPO_ROOT).replace("\\", "/"))
    hook_dest.write_text(hook_content, encoding="utf-8")
    hook_dest.chmod(0o755)
    _ok(f"Hook đã được cài vào: {hook_dest}")

    # Copy mẫu specification.md nếu chưa có
    spec_dest = target_path / "specification.md"
    if not spec_dest.exists():
        shutil.copy(REPO_ROOT / "config" / "specification.md", spec_dest)
        _ok(f"Đã tạo {spec_dest} (hãy chỉnh theo dự án của bạn)")
    _warn("Bạn cũng có thể tạo pipeline.md để mô tả workflow/conventions của team (tùy chọn)")

    return target_path


def main() -> None:
    print()
    print("  \033[96m━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\033[0m")
    print("  \033[96m     AI Code Review Gate — Setup                     \033[0m")
    print("  \033[96m━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\033[0m")

    python_bin = step1_check_python()
    venv_python = step2_setup_venv(python_bin)
    step3_setup_env()
    target = step4_install_hook(venv_python)

    print()
    print("  \033[92m━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\033[0m")
    print("  \033[92m  Cài đặt hoàn tất!                                  \033[0m")
    print("  \033[92m━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\033[0m")
    print()
    if target:
        _print(f"Từ giờ mỗi lần git push trong {target}", "cyan")
        _print("sẽ tự động kích hoạt AI Code Review.", "cyan")
    print()


if __name__ == "__main__":
    main()

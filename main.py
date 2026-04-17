"""
Entry point cho hệ thống AI Code Review.

Hai chế độ chạy:
  1. Từ git pre-push hook (stdin chứa push refs):
     echo "refs/heads/main <sha> refs/heads/main <sha>" | python main.py

  2. Chạy thủ công (test / debug):
     python main.py --file src/auth.py
     python main.py --diff changes.patch
     python main.py --pr 42
"""
from __future__ import annotations

import sys
import os
import argparse
import traceback
from pathlib import Path
from dotenv import load_dotenv

# Load .env
load_dotenv()

# Đảm bảo project root nằm trong sys.path
sys.path.insert(0, str(Path(__file__).parent))

from src.utils.git_utils import (
    find_git_root,
    get_repo_root,
    get_changed_files,
    get_diff_content,
    parse_push_refs,
)
from src.utils.file_helpers import load_specification
from src.utils.reporter import print_banner, print_report, print_error
from src.crew import run_review


def main() -> int:
    parser = argparse.ArgumentParser(description="AI Code Review Gate")
    parser.add_argument("--file", "-f", help="Review một file cụ thể")
    parser.add_argument("--diff", "-d", help="Review từ file .patch / .diff")
    parser.add_argument("--pr", help="Review một GitHub Pull Request (số PR)")
    parser.add_argument("--spec", help="Đường dẫn file đặc tả (thay vì dùng mặc định)")
    parser.add_argument("--project-dir", help="Folder gốc dự án cần review (để tìm specification.md và pipeline.md)")
    parser.add_argument("--verbose", "-v", action="store_true", help="Hiện output từng agent real-time")
    parser.add_argument("--debug", action="store_true", help="Hiện traceback chi tiết")
    parser.add_argument("--hook", action="store_true", help="Chế độ git hook (đọc stdin)")

    args = parser.parse_args()

    # ── Kiểm tra API key ──
    if not os.getenv("ANTHROPIC_API_KEY"):
        print_error("ANTHROPIC_API_KEY chưa được cấu hình. Hãy thêm vào file .env")
        return 1

    # ── Xác định nguồn input ──
    changed_files: list[str] = []
    diff_content: str = ""
    project_dir = None

    # Explicit --project-dir override
    if args.project_dir:
        project_dir = Path(args.project_dir).resolve()

    if args.hook or (not args.file and not args.diff and not args.pr and not sys.stdin.isatty()):
        # ── Chế độ 1: Git pre-push hook ──
        return _run_hook_mode(args)

    elif args.pr:
        # ── Chế độ 2: Review từ GitHub PR ──
        return _run_pr_mode(args)

    elif args.diff:
        # ── Chế độ 3: Review từ diff file ──
        diff_path = Path(args.diff)
        if not diff_path.exists():
            print_error(f"File diff không tồn tại: {args.diff}")
            return 1
        diff_content = diff_path.read_text(encoding="utf-8")
        changed_files = ["(from diff file)"]

    elif args.file:
        # ── Chế độ 4: Review một file cụ thể ──
        file_path = Path(args.file)
        if not file_path.exists():
            print_error(f"File không tồn tại: {args.file}")
            return 1
        # Auto-detect project root từ git repo của file đang review
        if project_dir is None:
            project_dir = find_git_root(file_path)
        content = file_path.read_text(encoding="utf-8")
        diff_content = f"# FILE: {args.file}\n\n{content}"
        changed_files = [args.file]

    else:
        parser.print_help()
        return 1

    # ── Load spec ──
    spec_text = load_specification(args.spec, project_dir)

    # ── Chạy review ──
    return _execute_review(changed_files, diff_content, spec_text, args, project_dir)


def _run_hook_mode(args: argparse.Namespace) -> int:
    """Chạy từ git pre-push hook: đọc refs từ stdin."""
    stdin_data = sys.stdin.read().strip()
    if not stdin_data:
        print("[INFO] Không có refs để review. Cho phép push.", file=sys.stderr)
        return 0

    base_ref, head_ref = parse_push_refs(stdin_data.splitlines()[0])

    repo_root = get_repo_root()
    changed_files = get_changed_files(base_ref, head_ref, repo_root)
    diff_content = get_diff_content(base_ref, head_ref, repo_root)

    # project_dir = git root của repo đang được push (dự án người dùng)
    project_dir = Path(args.project_dir).resolve() if getattr(args, "project_dir", None) else repo_root
    spec_text = load_specification(getattr(args, "spec", None), project_dir)

    return _execute_review(changed_files, diff_content, spec_text, args, project_dir)


def _run_pr_mode(args: argparse.Namespace) -> int:
    """Review từ GitHub PR: dùng GitHub API lấy diff."""
    try:
        from src.tools.github_tools import GetPRDiffTool

        tool = GetPRDiffTool()
        diff_content = tool._run(args.pr)

        if diff_content.startswith("[ERROR]"):
            print_error(diff_content)
            return 1

        changed_files = [f"PR #{args.pr}"]
        project_dir = Path(args.project_dir).resolve() if getattr(args, "project_dir", None) else None
        spec_text = load_specification(getattr(args, "spec", None), project_dir)
        return _execute_review(changed_files, diff_content, spec_text, args, project_dir)

    except ImportError:
        print_error("Cần cài PyGithub: pip install PyGithub")
        return 1


def _execute_review(
    changed_files: list[str],
    diff_content: str,
    spec_text: str,
    args: argparse.Namespace,
    project_dir: Path | None = None,
) -> int:
    """Thực hiện review và in kết quả."""
    from src.utils.file_helpers import load_pipeline_config

    pipeline_cfg = load_pipeline_config(project_dir)
    project_name = pipeline_cfg.get("project", {}).get("name", "Project")

    print_banner(project_name, changed_files)

    try:
        passed, report = run_review(changed_files, diff_content, spec_text, verbose=args.verbose)
    except KeyboardInterrupt:
        print_error("Review bị ngắt bởi người dùng.")
        return 1
    except Exception as e:
        print_error(f"Lỗi hệ thống review: {e}")
        if args.debug:
            traceback.print_exc(file=sys.stderr)
        return 1

    print_report(report, passed)
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())

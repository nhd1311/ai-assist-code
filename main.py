"""
Entry point cho hệ thống AI Code Review Gate.
Kích hoạt tự động qua git pre-push hook.
"""
from __future__ import annotations

import sys
import os
import argparse
import traceback
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

sys.path.insert(0, str(Path(__file__).parent))

from src.utils.git_utils import get_repo_root, get_changed_files, get_diff_content, parse_push_refs
from src.utils.file_helpers import load_project_context, load_pipeline_config
from src.utils.reporter import print_banner, print_report, print_error
from src.crew import run_review


def main() -> int:
    parser = argparse.ArgumentParser(description="AI Code Review Gate")
    parser.add_argument("--verbose", "-v", action="store_true", help="Hiện output từng agent real-time")
    parser.add_argument("--debug", action="store_true", help="Hiện traceback chi tiết")
    args = parser.parse_args()

    llm_model = os.getenv("LLM_MODEL", "")
    is_local = llm_model.startswith("ollama/")
    has_api_key = any(os.getenv(k) for k in ["ANTHROPIC_API_KEY", "GEMINI_API_KEY", "HUGGINGFACE_API_KEY"])
    if not is_local and not has_api_key:
        print_error("Chưa cấu hình API key. Thêm ANTHROPIC_API_KEY / GEMINI_API_KEY / HUGGINGFACE_API_KEY, hoặc dùng LLM_MODEL=ollama/<model>")
        return 1

    stdin_data = sys.stdin.read().strip()
    if not stdin_data:
        print("[INFO] Không có refs để review. Cho phép push.", file=sys.stderr)
        return 0

    base_ref, head_ref = parse_push_refs(stdin_data.splitlines()[0])

    # Ưu tiên REVIEW_PROJECT_DIR (truyền từ hook) để tránh nhầm với tool dir
    env_project = os.getenv("REVIEW_PROJECT_DIR")
    repo_root = Path(env_project) if env_project else get_repo_root()

    changed_files = get_changed_files(base_ref, head_ref, repo_root)
    diff_content = get_diff_content(base_ref, head_ref, repo_root)

    project_dir = repo_root
    try:
        spec_text = load_project_context(project_dir)
    except FileNotFoundError as e:
        print_error(str(e))
        return 1
    pipeline_cfg = load_pipeline_config()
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

"""
Trích xuất thông tin từ Git:
- Danh sách files thay đổi
- Nội dung diff
- Parse push refs từ stdin (cho pre-push hook)
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def find_git_root(start_path: Path) -> Path | None:
    """
    Đi ngược từ start_path lên để tìm git root (thư mục chứa .git/).
    Dùng khi cần tìm project root từ đường dẫn file đang review.
    Trả về None nếu không tìm thấy .git.
    """
    current = start_path.resolve()
    if current.is_file():
        current = current.parent
    for parent in [current, *current.parents]:
        if (parent / ".git").exists():
            return parent
    return None


def get_repo_root() -> Path:
    """Trả về đường dẫn tuyệt đối của git repository root."""
    result = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if result.returncode != 0:
        print("[ERROR] Không nằm trong git repository.", file=sys.stderr)
        sys.exit(1)
    return Path(result.stdout.strip())


def get_changed_files(base_ref: str, head_ref: str, repo_root: Path) -> list[str]:
    """Lấy danh sách files thay đổi giữa base_ref và head_ref."""
    result = subprocess.run(
        ["git", "diff", "--name-only", base_ref, head_ref],
        capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=repo_root,
    )
    if result.returncode != 0:
        # Fallback: so sánh với HEAD
        result = subprocess.run(
            ["git", "diff", "--name-only", "HEAD"],
            capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=repo_root,
        )
    return [f.strip() for f in result.stdout.splitlines() if f.strip()]


def get_diff_content(
    base_ref: str,
    head_ref: str,
    repo_root: Path,
    max_chars: int = 60_000,
) -> str:
    """Lấy unified diff giữa base_ref và head_ref. Truncate nếu quá dài."""
    # Chỉ lấy diff của source code files
    source_globs = ["*.py", "*.js", "*.ts", "*.tsx", "*.jsx", "*.java", "*.go", "*.rs", "*.rb", "*.php"]
    cmd = ["git", "diff", "--unified=5", base_ref, head_ref, "--"] + source_globs

    result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=repo_root)

    if result.returncode != 0 or not result.stdout.strip():
        # Fallback
        result = subprocess.run(
            ["git", "diff", "HEAD"],
            capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=repo_root,
        )

    diff = result.stdout or ""
    if len(diff) > max_chars:
        diff = diff[:max_chars] + "\n\n... [DIFF TRUNCATED — showing first 60k chars]"
    return diff if diff.strip() else "[Không phát hiện thay đổi source code]"


def parse_push_refs(stdin_line: str) -> tuple[str, str]:
    """
    Parse một dòng từ git pre-push stdin.
    Format: <local-ref> <local-sha1> <remote-ref> <remote-sha1>
    Trả về (base_ref, head_ref).
    """
    parts = stdin_line.strip().split()
    if len(parts) < 4:
        return "HEAD~1", "HEAD"

    local_sha = parts[1]
    remote_sha = parts[3]

    # Nếu remote sha toàn zero → branch mới, so sánh với main/master
    if remote_sha == "0" * 40:
        for base in ["origin/main", "origin/master", "main", "master"]:
            result = subprocess.run(
                ["git", "merge-base", base, local_sha],
                capture_output=True, text=True, encoding="utf-8", errors="replace",
            )
            if result.returncode == 0:
                return result.stdout.strip(), local_sha
        return "HEAD~1", local_sha

    return remote_sha, local_sha

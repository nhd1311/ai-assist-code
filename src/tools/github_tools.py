"""
Custom CrewAI tools để giao tiếp với GitHub:
- Lấy diff từ Pull Request
- Comment kết quả review lên PR
"""
from __future__ import annotations

import os
from crewai.tools import BaseTool
from pydantic import Field


class GetPRDiffTool(BaseTool):
    """Lấy diff (mã nguồn thay đổi) từ một GitHub Pull Request."""

    name: str = "get_pr_diff"
    description: str = (
        "Lấy nội dung diff từ một Pull Request trên GitHub. "
        "Input: số PR (ví dụ: 42). Output: unified diff string."
    )

    def _run(self, pr_number: str) -> str:
        try:
            from github import Github

            token = os.getenv("GITHUB_TOKEN", "")
            repo_name = os.getenv("GITHUB_REPO", "")
            if not token or not repo_name:
                return "[ERROR] GITHUB_TOKEN hoặc GITHUB_REPO chưa được cấu hình trong .env"

            g = Github(token)
            repo = g.get_repo(repo_name)
            pr = repo.get_pull(int(pr_number))

            # Lấy danh sách files thay đổi
            files = pr.get_files()
            diff_parts = []
            for f in files:
                header = f"--- a/{f.filename}\n+++ b/{f.filename}"
                patch = f.patch or "(binary file)"
                diff_parts.append(f"{header}\n{patch}")

            diff_text = "\n\n".join(diff_parts)

            # Truncate nếu quá dài
            if len(diff_text) > 60_000:
                diff_text = diff_text[:60_000] + "\n\n... [TRUNCATED]"

            return diff_text

        except Exception as e:
            return f"[ERROR] Không thể lấy PR diff: {e}"


class CommentOnPRTool(BaseTool):
    """Comment kết quả review lên GitHub Pull Request."""

    name: str = "comment_on_pr"
    description: str = (
        "Đăng một comment lên GitHub Pull Request. "
        "Input: 'pr_number|comment_body'. Ví dụ: '42|## Review Report\\n...'."
    )

    def _run(self, input_str: str) -> str:
        try:
            from github import Github

            token = os.getenv("GITHUB_TOKEN", "")
            repo_name = os.getenv("GITHUB_REPO", "")
            if not token or not repo_name:
                return "[ERROR] GITHUB_TOKEN hoặc GITHUB_REPO chưa được cấu hình trong .env"

            parts = input_str.split("|", 1)
            if len(parts) != 2:
                return "[ERROR] Input phải có format: 'pr_number|comment_body'"

            pr_number = int(parts[0].strip())
            body = parts[1].strip()

            g = Github(token)
            repo = g.get_repo(repo_name)
            pr = repo.get_pull(pr_number)
            comment = pr.create_issue_comment(body)

            return f"[OK] Comment đã được đăng lên PR #{pr_number}: {comment.html_url}"

        except Exception as e:
            return f"[ERROR] Không thể comment lên PR: {e}"

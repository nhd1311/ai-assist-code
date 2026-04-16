"""
Custom CrewAI tool để đọc file từ codebase.
Agent dùng tool này để đọc spec, config, hoặc source code khi cần thêm context.
"""
from __future__ import annotations

import os
from pathlib import Path
from crewai.tools import BaseTool


# Giới hạn kích thước file đọc được (tránh đọc file binary hoặc quá lớn)
MAX_FILE_SIZE = 100_000   # 100KB
ALLOWED_EXTENSIONS = {
    ".py", ".js", ".ts", ".tsx", ".jsx", ".java", ".go", ".rs", ".rb", ".php",
    ".md", ".yaml", ".yml", ".json", ".toml", ".cfg", ".ini", ".env.example",
    ".html", ".css", ".sql", ".sh", ".bat",
}


class FileReaderTool(BaseTool):
    """Đọc nội dung file từ codebase để lấy thêm context."""

    name: str = "file_reader"
    description: str = (
        "Đọc nội dung một file từ codebase. "
        "Input: đường dẫn file relative (ví dụ: 'src/auth.py'). "
        "Output: nội dung file với line numbers. "
        "Chỉ đọc được text files (code, config, docs). Không đọc binary."
    )

    def _run(self, file_path: str) -> str:
        file_path = file_path.strip().strip("'\"")

        # Chặn path traversal
        if ".." in file_path:
            return "[BLOCKED] Không được dùng '..' trong đường dẫn file."

        path = Path(file_path)

        # Kiểm tra extension
        if path.suffix.lower() not in ALLOWED_EXTENSIONS:
            return (
                f"[BLOCKED] Không hỗ trợ đọc file '{path.suffix}'. "
                f"Chỉ đọc: {', '.join(sorted(ALLOWED_EXTENSIONS))}"
            )

        # Tìm file
        if not path.exists():
            # Thử tìm relative từ cwd
            cwd_path = Path(os.getcwd()) / file_path
            if cwd_path.exists():
                path = cwd_path
            else:
                return f"[ERROR] File không tồn tại: {file_path}"

        # Kiểm tra kích thước
        size = path.stat().st_size
        if size > MAX_FILE_SIZE:
            return f"[ERROR] File quá lớn ({size:,} bytes > {MAX_FILE_SIZE:,} bytes limit)"

        if size == 0:
            return "[INFO] File rỗng (0 bytes)"

        # Đọc file
        try:
            content = path.read_text(encoding="utf-8", errors="replace")
        except Exception as e:
            return f"[ERROR] Không đọc được file: {e}"

        # Thêm line numbers
        lines = content.splitlines()
        numbered = []
        for i, line in enumerate(lines, 1):
            numbered.append(f"{i:4d} | {line}")

        result = f"=== FILE: {file_path} ({len(lines)} lines) ===\n"
        result += "\n".join(numbered)

        # Truncate nếu quá dài
        if len(result) > 60_000:
            result = result[:60_000] + "\n\n... [FILE TRUNCATED]"

        return result

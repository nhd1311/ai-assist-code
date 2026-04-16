"""
Tools cho Requirement Specialist Agent:
- FetchTicketTool: Đọc nội dung đặc tả từ file spec, Jira ticket, hoặc URL
"""
from __future__ import annotations

import os
from pathlib import Path
from crewai.tools import BaseTool


class FetchTicketTool(BaseTool):
    """Đọc nội dung đặc tả/ticket để trích xuất requirements."""

    name: str = "fetch_ticket"
    description: str = (
        "Đọc nội dung đặc tả hệ thống hoặc ticket. "
        "Input: đường dẫn file spec (VD: 'config/specification.md') "
        "hoặc ticket ID (VD: 'PROJ-123'). "
        "Output: nội dung text của đặc tả."
    )

    def _run(self, input_str: str) -> str:
        input_str = input_str.strip().strip("'\"")

        # Thử đọc như file path trước
        for base in [Path(os.getcwd()), Path(__file__).resolve().parent.parent.parent]:
            path = base / input_str
            if path.exists() and path.is_file():
                try:
                    content = path.read_text(encoding="utf-8", errors="replace")
                    if len(content) > 80_000:
                        content = content[:80_000] + "\n\n... [TRUNCATED]"
                    return f"=== SPEC: {input_str} ===\n{content}"
                except Exception as e:
                    return f"[ERROR] Không đọc được file: {e}"

        # Nếu không phải file, kiểm tra xem có phải ticket ID không
        # Trong tương lai: tích hợp Jira API, Confluence API
        if input_str.startswith("http"):
            return (
                f"[INFO] URL fetching chưa được tích hợp: {input_str}\n"
                "Hãy cung cấp nội dung spec trực tiếp hoặc dùng file path."
            )

        return (
            f"[INFO] Không tìm thấy spec tại '{input_str}'.\n"
            "Thử: 'config/specification.md' hoặc đường dẫn file spec cụ thể."
        )

"""
Tools cho QA Reviewer Agent:
- RequestEvidenceTool: Yêu cầu raw log/evidence từ kết quả Agent khác
"""
from __future__ import annotations

import os
from pathlib import Path
from crewai.tools import BaseTool


class RequestEvidenceTool(BaseTool):
    """QA Reviewer dùng tool này để kiểm tra bằng chứng từ Agent khác."""

    name: str = "request_evidence"
    description: str = (
        "Yêu cầu bằng chứng (raw log, stdout, JSON report) từ một Agent cụ thể. "
        "Input: tên agent cần kiểm tra (VD: 'code_review_agent'). "
        "Output: raw log/evidence nếu tìm thấy, hoặc '[NO EVIDENCE]' nếu không có."
    )

    def _run(self, agent_name: str) -> str:
        agent_name = agent_name.strip().strip("'\"").lower()

        # Tìm trong thư mục logs/
        log_dir = Path(os.getenv("LOG_DIR", "logs"))
        if not log_dir.exists():
            return f"[NO EVIDENCE] Không tìm thấy thư mục logs. Agent '{agent_name}' chưa ghi log."

        # Tìm file log mới nhất chứa tên agent
        matching_logs = []
        for log_file in sorted(log_dir.glob("*.log"), reverse=True):
            try:
                content = log_file.read_text(encoding="utf-8", errors="replace")
                if agent_name in content.lower():
                    matching_logs.append((log_file, content))
            except Exception:
                continue

        if not matching_logs:
            return (
                f"[NO EVIDENCE] Không tìm thấy log nào của agent '{agent_name}'.\n"
                "Agent này có thể chưa chạy hoặc chưa ghi evidence."
            )

        # Trả về log mới nhất
        log_file, content = matching_logs[0]

        # Trích xuất phần liên quan đến agent
        lines = content.splitlines()
        relevant = []
        capturing = False
        for line in lines:
            if agent_name in line.lower():
                capturing = True
            if capturing:
                relevant.append(line)
                if len(relevant) > 200:
                    relevant.append("... [LOG TRUNCATED]")
                    break
            # Dừng capture khi gặp agent khác
            if capturing and "agent '" in line.lower() and agent_name not in line.lower():
                break

        if relevant:
            return f"=== EVIDENCE FROM {agent_name.upper()} ===\nSource: {log_file.name}\n\n" + "\n".join(relevant)

        return f"=== LOG FILE: {log_file.name} ===\n{content[:10_000]}"

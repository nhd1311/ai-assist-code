"""
Custom CrewAI tool để chạy lệnh shell (sandboxed).
Cho phép agent thực thi pytest, eslint, npm test, v.v.
"""
from __future__ import annotations

import subprocess
import shlex
from crewai.tools import BaseTool


# Whitelist commands an toàn — chỉ cho phép chạy các lệnh này
ALLOWED_COMMANDS = {
    # Test runners
    "pytest", "python -m pytest",
    "npm test", "npm run test", "npm run lint",
    "npx eslint", "npx tsc --noEmit",
    "flake8", "mypy", "pylint", "ruff check",
    "go test", "go vet",
    "cargo test", "cargo clippy",
    # SAST / Security scanners
    "semgrep", "npx audit",
    # Visual regression / Playwright
    "npx playwright test",
    # Coverage
    "coverage report", "coverage json", "npx nyc",
}

# Timeout mặc định: 120 giây
DEFAULT_TIMEOUT = 120


class BashRunnerTool(BaseTool):
    """Chạy lệnh shell (sandboxed) để thực thi test/lint trên codebase."""

    name: str = "bash_runner"
    description: str = (
        "Chạy một lệnh shell an toàn trên codebase. "
        "Chỉ cho phép các lệnh test/lint/SAST: pytest, npm test, eslint, flake8, semgrep, playwright test, coverage. "
        "Input: lệnh cần chạy (ví dụ: 'pytest tests/ -v'). Output: stdout + stderr."
    )

    def _run(self, command: str) -> str:
        command = command.strip()

        # Kiểm tra whitelist
        if not self._is_allowed(command):
            allowed = "\n".join(f"  - {cmd}" for cmd in sorted(ALLOWED_COMMANDS))
            return (
                f"[BLOCKED] Lệnh '{command}' không được phép.\n"
                f"Chỉ cho phép các lệnh sau:\n{allowed}"
            )

        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=DEFAULT_TIMEOUT,
                cwd=None,  # Chạy từ thư mục hiện tại
            )

            output = ""
            if result.stdout:
                output += f"=== STDOUT ===\n{result.stdout}\n"
            if result.stderr:
                output += f"=== STDERR ===\n{result.stderr}\n"
            output += f"=== EXIT CODE: {result.returncode} ==="

            # Truncate output dài
            if len(output) > 20_000:
                output = output[:20_000] + "\n\n... [OUTPUT TRUNCATED]"

            return output

        except subprocess.TimeoutExpired:
            return f"[TIMEOUT] Lệnh '{command}' vượt quá {DEFAULT_TIMEOUT}s"
        except Exception as e:
            return f"[ERROR] Không thể chạy lệnh: {e}"

    def _is_allowed(self, command: str) -> bool:
        """Kiểm tra lệnh có nằm trong whitelist không."""
        cmd_lower = command.lower().strip()
        for allowed in ALLOWED_COMMANDS:
            # Cho phép nếu command bắt đầu bằng allowed command
            # Ví dụ: "pytest tests/ -v" bắt đầu bằng "pytest"
            if cmd_lower.startswith(allowed):
                return True
        return False

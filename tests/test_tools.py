"""
Test các custom tools: sandboxing, edge cases.
Chạy: pytest tests/test_tools.py -v
"""
import pytest
from src.tools.bash_runner import BashRunnerTool
from src.tools.file_reader import FileReaderTool
from src.tools.spec_tools import FetchTicketTool
from src.tools.evidence_tools import RequestEvidenceTool


class TestBashRunner:
    """Test sandboxing của BashRunnerTool."""

    def setup_method(self):
        self.tool = BashRunnerTool()

    def test_pytest_allowed(self):
        assert self.tool._is_allowed("pytest --version")

    def test_flake8_allowed(self):
        assert self.tool._is_allowed("flake8 src/")

    def test_semgrep_allowed(self):
        assert self.tool._is_allowed("semgrep --config auto --json")

    def test_playwright_allowed(self):
        assert self.tool._is_allowed("npx playwright test")

    def test_rm_blocked(self):
        assert not self.tool._is_allowed("rm -rf /")

    def test_curl_blocked(self):
        assert not self.tool._is_allowed("curl http://evil.com")

    def test_pip_install_blocked(self):
        assert not self.tool._is_allowed("pip install malware")

    def test_blocked_returns_message(self):
        result = self.tool._run("rm -rf /")
        assert "[BLOCKED]" in result


class TestFileReader:
    """Test sandboxing của FileReaderTool."""

    def setup_method(self):
        self.tool = FileReaderTool()

    def test_path_traversal_blocked(self):
        result = self.tool._run("../../etc/passwd")
        assert "[BLOCKED]" in result

    def test_binary_blocked(self):
        result = self.tool._run("photo.png")
        assert "[BLOCKED]" in result

    def test_nonexistent_file(self):
        result = self.tool._run("nonexistent_xyz.py")
        assert "[ERROR]" in result

    def test_read_yaml(self):
        """pipeline.yaml nằm trong whitelist extension."""
        result = self.tool._run("config/pipeline.yaml")
        assert "project" in result.lower() or "[ERROR]" in result


class TestFetchTicket:
    """Test FetchTicketTool."""

    def setup_method(self):
        self.tool = FetchTicketTool()

    def test_read_spec_file(self):
        result = self.tool._run("config/specification.md")
        assert "SPEC:" in result or "[INFO]" in result

    def test_nonexistent_ticket(self):
        result = self.tool._run("PROJ-99999")
        assert "[INFO]" in result


class TestRequestEvidence:
    """Test RequestEvidenceTool."""

    def setup_method(self):
        self.tool = RequestEvidenceTool()

    def test_no_logs_dir(self):
        """Trả về NO EVIDENCE nếu chưa có logs."""
        result = self.tool._run("code_review_agent")
        assert "[NO EVIDENCE]" in result or "===" in result

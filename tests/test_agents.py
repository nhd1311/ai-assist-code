"""
Test hệ thống agent: prompt loading, pipeline config, task ordering.
Chạy: pytest tests/test_agents.py -v
"""
import pytest
from src.utils.file_helpers import (
    build_system_prompt,
    load_pipeline_config,
    load_task_definitions,
    load_skill_prompt,
)


# ── Danh sách 7 agent skill files ──
EXPECTED_SKILLS = [
    "orchestrator_skill.md",
    "requirement_specialist_skill.md",
    "code_review_skill.md",
    "security_scout_skill.md",
    "performance_architect_skill.md",
    "functional_uat_skill.md",
    "compatibility_ui_skill.md",
    "qa_reviewer_skill.md",
]

EXPECTED_AGENT_KEYS = [
    "requirement_specialist",
    "code_review_agent",
    "security_scout_agent",
    "performance_architect_agent",
    "functional_uat_agent",
    "compatibility_ui_agent",
    "qa_reviewer_agent",
    "orchestrator_agent",
]


class TestSkillLoading:
    """Test đọc và ghép prompt files."""

    def test_claude_md_exists(self):
        """claude.md (global prompt) phải tồn tại và có nội dung."""
        prompt = load_skill_prompt("claude.md")
        assert len(prompt) > 100
        assert "CRITICAL" in prompt

    @pytest.mark.parametrize("skill_file", EXPECTED_SKILLS)
    def test_skill_file_exists(self, skill_file):
        """Mỗi skill file phải tồn tại và có nội dung."""
        prompt = load_skill_prompt(skill_file)
        assert len(prompt) > 50, f"Skill file '{skill_file}' quá ngắn"

    @pytest.mark.parametrize("skill_file", EXPECTED_SKILLS)
    def test_skill_has_frontmatter(self, skill_file):
        """Mỗi skill file phải có frontmatter (name, description)."""
        prompt = load_skill_prompt(skill_file)
        assert "name:" in prompt.lower() or "---" in prompt

    def test_build_system_prompt_merges_claude_and_skill(self):
        """System prompt = claude.md + skill.md."""
        prompt = build_system_prompt("security_scout_skill.md")
        # Phải chứa nội dung từ claude.md
        assert "CRITICAL" in prompt
        # Phải chứa nội dung từ security skill
        assert "SAST" in prompt or "OWASP" in prompt or "security" in prompt.lower()


class TestPipelineConfig:
    """Test pipeline.yaml."""

    def test_loads_successfully(self):
        cfg = load_pipeline_config()
        assert "project" in cfg
        assert "thresholds" in cfg
        assert "enabled_agents" in cfg
        assert "squads" in cfg

    def test_thresholds_in_range(self):
        cfg = load_pipeline_config()
        for key, val in cfg["thresholds"].items():
            assert 0 <= val <= 10, f"Threshold '{key}' = {val} ngoài khoảng 0-10"

    def test_security_threshold_is_highest(self):
        """Security phải có ngưỡng cao nhất."""
        cfg = load_pipeline_config()
        t = cfg["thresholds"]
        security = t.get("security", 0)
        others = [v for k, v in t.items() if k not in ("security", "overall")]
        assert security >= max(others)

    def test_squads_defined(self):
        cfg = load_pipeline_config()
        squads = cfg["squads"]
        assert "brain" in squads
        assert "technical" in squads
        assert "experience" in squads
        assert "gatekeeper" in squads

    def test_all_agents_enabled_by_default(self):
        cfg = load_pipeline_config()
        for key in EXPECTED_AGENT_KEYS:
            assert cfg["enabled_agents"].get(key, False), f"Agent '{key}' should be enabled"


class TestTaskDefinitions:
    """Test pr_scan.yaml."""

    def test_loads_successfully(self):
        tasks = load_task_definitions()
        assert len(tasks) >= 7, "Phải có ít nhất 7 tasks"

    def test_orchestrator_is_last(self):
        tasks = load_task_definitions()
        assert tasks[-1]["agent_key"] == "orchestrator_agent"

    def test_requirement_specialist_is_first(self):
        tasks = load_task_definitions()
        assert tasks[0]["agent_key"] == "requirement_specialist"

    def test_qa_reviewer_depends_on_all_testers(self):
        tasks = load_task_definitions()
        qa = next(t for t in tasks if t["agent_key"] == "qa_reviewer_agent")
        deps = qa.get("depends_on", [])
        assert "code_review_agent" in deps
        assert "security_scout_agent" in deps
        assert "performance_architect_agent" in deps
        assert "functional_uat_agent" in deps
        assert "compatibility_ui_agent" in deps

    def test_orchestrator_depends_on_qa(self):
        tasks = load_task_definitions()
        orch = next(t for t in tasks if t["agent_key"] == "orchestrator_agent")
        assert "qa_reviewer_agent" in orch.get("depends_on", [])

    def test_each_task_has_required_fields(self):
        tasks = load_task_definitions()
        for task in tasks:
            assert "agent_key" in task, f"Task thiếu agent_key"
            assert "skill_file" in task, f"Task thiếu skill_file"
            assert "description" in task, f"Task thiếu description"
            assert "squad" in task, f"Task thiếu squad"

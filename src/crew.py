"""
Nơi lắp ráp CrewAI:
1. Đọc pipeline.md → squads, enabled agents, thresholds
2. Đọc pr_scan.yaml → task definitions (description, depends_on, expected_output)
3. Đọc claude.md + skill.md → ghép thành backstory cho mỗi Agent
4. Gán tools phù hợp theo squad/agent role
5. Khởi tạo Agent + Task + Crew → kickoff()

Luồng thực thi:
  requirement_specialist
       ↓
  code_review + security_scout + performance  (song song trong squad)
  functional_uat + compatibility_ui           (song song trong squad)
       ↓
  qa_reviewer
       ↓
  orchestrator → DECISION: PASS / FAIL
"""
from __future__ import annotations

import os
from crewai import Agent, Task, Crew, Process

from .utils.file_helpers import (
    build_system_prompt,
    load_pipeline_config,
    load_task_definitions,
    load_specification,
)
from .utils.logger import log_agent_start, log_agent_result, log_decision
from .tools import (
    BashRunnerTool,
    FileReaderTool,
    FetchTicketTool,
    GetPRDiffTool,
    RequestEvidenceTool,
)


def _llm_model() -> str:
    """
    Model string cho CrewAI (LiteLLM format).
    Nếu LLM_MODEL đã chứa '/' (VD: gemini/gemini-2.0-flash) → dùng nguyên.
    Nếu chỉ là tên model (VD: claude-sonnet-4-6) → tự thêm prefix anthropic/.
    """
    model = os.getenv("LLM_MODEL") or os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6")
    return model if "/" in model else f"anthropic/{model}"


# ── Tool sets per squad/role ─────────────────────────────────
# Mỗi agent chỉ nhận tools phù hợp với nhiệm vụ (Progressive Disclosure)

TOOL_MAP = {
    "requirement_specialist": lambda: [FetchTicketTool(), FileReaderTool()],
    "code_review_agent":      lambda: [BashRunnerTool(), FileReaderTool()],
    "security_scout_agent":   lambda: [BashRunnerTool(), FileReaderTool()],
    "performance_architect_agent": lambda: [FileReaderTool()],
    "functional_uat_agent":   lambda: [FileReaderTool()],
    "compatibility_ui_agent": lambda: [BashRunnerTool()],
    "qa_reviewer_agent":      lambda: [RequestEvidenceTool(), FileReaderTool()],
    "orchestrator_agent":     lambda: [FileReaderTool()],
}

# Agent roles (ngắn gọn, dùng cho CrewAI display)
AGENT_ROLES = {
    "requirement_specialist":      "Requirement Specialist — Phân tích đặc tả",
    "code_review_agent":           "Code Review & Unit Test — Kiểm tra code + chạy test",
    "security_scout_agent":        "Security Scout — Quét lỗ hổng SAST",
    "performance_architect_agent": "Performance Architect — Phân tích Big O & bottleneck",
    "functional_uat_agent":        "Functional & UAT — Đối chiếu nghiệp vụ",
    "compatibility_ui_agent":      "Compatibility & UI — Visual regression",
    "qa_reviewer_agent":           "QA Reviewer — Thẩm phán độc lập (Gatekeeper)",
    "orchestrator_agent":          "Orchestrator — Điều phối & Quyết định cuối cùng",
}


def build_context_block(
    pipeline_cfg: dict,
    changed_files: list[str],
    diff_content: str,
    specification: str,
) -> str:
    """Tạo khối context chung inject vào mọi task description."""
    project = pipeline_cfg.get("project", {})
    files_str = "\n".join(changed_files) if changed_files else "(không có file thay đổi)"

    return f"""
=== DỰ ÁN ===
Tên: {project.get('name', 'N/A')}
Ngôn ngữ: {project.get('language', 'N/A')} | Framework: {project.get('framework', 'N/A')}

=== FILES THAY ĐỔI ===
{files_str}

=== ĐẶC TẢ HỆ THỐNG ===
{specification}

=== CODE DIFF ===
{diff_content}
"""


def run_review(
    changed_files: list[str],
    diff_content: str,
    specification: str | None = None,
    verbose: bool = False,
) -> tuple[bool, str]:
    """
    Chạy toàn bộ review crew.

    Returns:
        (passed, report) — passed=True → cho phép push (Exit 0)
    """
    # ── 1. Load config ──
    pipeline_cfg = load_pipeline_config()
    task_defs = load_task_definitions()
    spec_text = specification or load_specification()
    thresholds = pipeline_cfg.get("thresholds", {})
    enabled_agents = pipeline_cfg.get("enabled_agents", {})

    # ── 2. Build context block ──
    context_block = build_context_block(pipeline_cfg, changed_files, diff_content, spec_text)

    llm = _llm_model()

    # ── 3. Tạo Agents & Tasks theo thứ tự từ YAML ──
    agents: dict[str, Agent] = {}
    tasks: list[Task] = []
    task_map: dict[str, Task] = {}

    for task_def in task_defs:
        agent_key = task_def["agent_key"]
        skill_file = task_def["skill_file"]

        # Kiểm tra agent có bật không
        # orchestrator + qa_reviewer luôn bật
        always_on = agent_key in ("orchestrator_agent", "qa_reviewer_agent")
        if not always_on and not enabled_agents.get(agent_key, True):
            continue

        # ── System prompt = claude.md + skill.md ──
        system_prompt = build_system_prompt(skill_file)
        log_agent_start(agent_key, skill_file)

        # ── Tools theo role ──
        tools = TOOL_MAP.get(agent_key, lambda: [])()

        # ── Tạo Agent ──
        agent = Agent(
            role=AGENT_ROLES.get(agent_key, agent_key),
            goal=f"Thực hiện nhiệm vụ '{agent_key}' theo đúng skill và quy trình được cung cấp.",
            backstory=system_prompt,
            llm=llm,
            tools=tools,
            verbose=verbose,
            allow_delegation=False,
        )
        agents[agent_key] = agent

        # ── Tạo Task ──
        description = task_def["description"].replace("{context}", context_block)
        for key, val in thresholds.items():
            description = description.replace(f"{{thresholds[{key}]}}", str(val))

        # Resolve depends_on
        depends_on = task_def.get("depends_on", [])
        context_tasks = [task_map[dep] for dep in depends_on if dep in task_map]

        task = Task(
            description=description,
            expected_output=task_def.get("expected_output", "JSON report"),
            agent=agent,
            context=context_tasks if context_tasks else None,
        )
        tasks.append(task)
        task_map[agent_key] = task

    # ── 4. Lắp ráp Crew ──
    crew = Crew(
        agents=list(agents.values()),
        tasks=tasks,
        process=Process.sequential,
        verbose=verbose,
        memory=False,
    )

    # ── 5. Chạy ──
    result = crew.kickoff()
    report = result.raw if hasattr(result, "raw") else str(result)

    # ── 6. Ghi output từng agent vào log ──
    if hasattr(result, "tasks_output") and result.tasks_output:
        for task_output in result.tasks_output:
            agent_name = getattr(task_output, "agent", "unknown")
            output_text = getattr(task_output, "raw", str(task_output))
            log_agent_result(agent_name, output_text)
    else:
        log_agent_result("crew", report)

    # ── 7. Parse quyết định ──
    passed = _parse_decision(report)
    reason = ""
    if "REASON:" in report:
        reason = report.split("REASON:")[-1].strip()[:200]
    log_decision("PASS" if passed else "FAIL", reason)

    return passed, report


def _parse_decision(report: str) -> bool:
    """
    Parse DECISION từ output của orchestrator.
    Ưu tiên tìm QA_APPROVED/QA_REJECTED trước, rồi DECISION: PASS/FAIL.
    """
    upper = report.upper()

    # QA Reviewer verdict
    if "QA_REJECTED" in upper:
        return False

    # Orchestrator decision
    for line in report.splitlines():
        stripped = line.strip().upper()
        if stripped.startswith("DECISION:"):
            if "PASS" in stripped:
                return True
            if "FAIL" in stripped:
                return False

    # Fallback
    if "DECISION: PASS" in upper or "PASS ✓" in report:
        return True
    if "DECISION: FAIL" in upper or "FAIL ✗" in report:
        return False

    # Mặc định: FAIL (an toàn)
    return False

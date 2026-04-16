"""
Đọc và nối các file prompt:
  claude.md (global) + skill.md (agent-specific) → system prompt hoàn chỉnh.
Đọc pipeline.yaml và pr_scan.yaml.
"""
from __future__ import annotations

import os
from pathlib import Path

import yaml


def get_config_dir() -> Path:
    """Trả về đường dẫn tuyệt đối tới thư mục config/."""
    # Ưu tiên biến môi trường, fallback về relative path
    config_env = os.getenv("CONFIG_DIR")
    if config_env:
        return Path(config_env)
    # Relative từ project root (demo/)
    return Path(__file__).resolve().parent.parent.parent / "config"


def load_skill_prompt(skill_filename: str) -> str:
    """Đọc nội dung một file skill .md."""
    path = get_config_dir() / "skills" / skill_filename
    if not path.exists():
        raise FileNotFoundError(f"Skill file not found: {path}")
    return path.read_text(encoding="utf-8")


def build_system_prompt(skill_filename: str) -> str:
    """
    Ghép nối: claude.md + skill.md → system prompt hoàn chỉnh.
    Đây là prompt cuối cùng inject vào backstory của Agent.
    """
    global_prompt = load_skill_prompt("claude.md")
    skill_prompt = load_skill_prompt(skill_filename)

    return f"""{global_prompt}

---

{skill_prompt}"""


def load_pipeline_config() -> dict:
    """Đọc config/pipeline.yaml."""
    path = get_config_dir() / "pipeline.yaml"
    if not path.exists():
        raise FileNotFoundError(f"Pipeline config not found: {path}")
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_task_definitions(task_file: str = "pr_scan.yaml") -> list[dict]:
    """Đọc config/tasks/pr_scan.yaml và trả về danh sách task definitions."""
    path = get_config_dir() / "tasks" / task_file
    if not path.exists():
        raise FileNotFoundError(f"Task file not found: {path}")
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data.get("tasks", [])


def load_specification(spec_path: str | None = None) -> str:
    """
    Đọc file đặc tả hệ thống.
    Mặc định tìm ở config/specification.md, hoặc từ biến môi trường SPEC_FILE.
    """
    if spec_path:
        path = Path(spec_path)
    else:
        env_path = os.getenv("SPEC_FILE")
        if env_path:
            path = Path(env_path)
        else:
            path = get_config_dir() / "specification.md"

    if not path.exists():
        return "(Không tìm thấy file đặc tả)"

    return path.read_text(encoding="utf-8")

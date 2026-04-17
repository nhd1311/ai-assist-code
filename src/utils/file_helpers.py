"""
Đọc và nối các file prompt:
  claude.md (global) + skill.md (agent-specific) → system prompt hoàn chỉnh.
Đọc pipeline.md (YAML frontmatter) của tool và project context từ dự án người dùng.
"""
from __future__ import annotations

import os
from pathlib import Path

import yaml


def get_config_dir() -> Path:
    """Trả về đường dẫn tuyệt đối tới thư mục config/."""
    config_env = os.getenv("CONFIG_DIR")
    if config_env:
        return Path(config_env)
    return Path(__file__).resolve().parent.parent.parent / "config"


def load_skill_prompt(skill_filename: str) -> str:
    """Đọc nội dung một file skill .md."""
    path = get_config_dir() / "skills" / skill_filename
    if not path.exists():
        raise FileNotFoundError(f"Skill file not found: {path}")
    return path.read_text(encoding="utf-8")


def build_system_prompt(skill_filename: str) -> str:
    """Ghép nối: claude.md + skill.md → system prompt hoàn chỉnh."""
    global_prompt = load_skill_prompt("claude.md")
    skill_prompt = load_skill_prompt(skill_filename)
    return f"{global_prompt}\n\n---\n\n{skill_prompt}"


def _parse_md_frontmatter(path: Path) -> dict:
    """Parse YAML frontmatter từ file .md (nằm giữa hai dòng ---)."""
    content = path.read_text(encoding="utf-8")
    if not content.startswith("---"):
        raise ValueError(f"Không tìm thấy YAML frontmatter trong {path}")
    parts = content.split("---", 2)
    if len(parts) < 3:
        raise ValueError(f"Frontmatter không hợp lệ trong {path}")
    return yaml.safe_load(parts[1]) or {}


def load_pipeline_config() -> dict:
    """
    Đọc cấu hình kỹ thuật từ config/pipeline.md của tool (YAML frontmatter).
    Đây là cấu hình nội bộ — không liên quan đến dự án người dùng.
    """
    path = get_config_dir() / "pipeline.md"
    if not path.exists():
        raise FileNotFoundError(f"Pipeline config not found: {path}")
    return _parse_md_frontmatter(path)


def load_task_definitions(task_file: str = "pr_scan.yaml") -> list[dict]:
    """Đọc config/tasks/pr_scan.yaml và trả về danh sách task definitions."""
    path = get_config_dir() / "tasks" / task_file
    if not path.exists():
        raise FileNotFoundError(f"Task file not found: {path}")
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data.get("tasks", [])


def load_project_context(project_dir: Path) -> str:
    """
    Đọc context từ dự án người dùng:
      - specification.md (BẮT BUỘC) — yêu cầu nghiệp vụ
      - pipeline.md (tùy chọn) — mô tả workflow/conventions của team

    Raise FileNotFoundError nếu specification.md không tồn tại.
    """
    env_path = os.getenv("SPEC_FILE")
    if env_path:
        spec_path = Path(env_path)
        if not spec_path.exists():
            raise FileNotFoundError(f"SPEC_FILE trỏ đến file không tồn tại: {env_path}")
        return spec_path.read_text(encoding="utf-8")

    spec_path = project_dir / "specification.md"
    if not spec_path.exists():
        raise FileNotFoundError(
            "Không tìm thấy specification.md trong dự án.\n"
            "  → Hãy tạo file specification.md ở thư mục gốc của dự án cần review.\n"
            "  → Tham khảo mẫu tại: config/specification.md"
        )

    parts = [spec_path.read_text(encoding="utf-8")]

    pipeline_path = project_dir / "pipeline.md"
    if pipeline_path.exists():
        parts.append(pipeline_path.read_text(encoding="utf-8"))

    return "\n\n---\n\n".join(parts)

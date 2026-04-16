"""
Logger ghi lại luồng suy nghĩ của các Agent để debug.
Log file được lưu tại logs/review_<timestamp>.log
"""
from __future__ import annotations

import logging
import os
import sys
from datetime import datetime
from pathlib import Path


_logger: logging.Logger | None = None


def get_logger() -> logging.Logger:
    """Lấy hoặc tạo logger singleton."""
    global _logger
    if _logger is not None:
        return _logger

    _logger = logging.getLogger("code_review")
    _logger.setLevel(logging.DEBUG)

    # ── Console handler (chỉ WARNING+) ──
    console_handler = logging.StreamHandler(sys.stderr)
    console_handler.setLevel(logging.WARNING)
    console_fmt = logging.Formatter("[%(levelname)s] %(message)s")
    console_handler.setFormatter(console_fmt)
    _logger.addHandler(console_handler)

    # ── File handler (DEBUG — ghi tất cả) ──
    log_dir = Path(os.getenv("LOG_DIR", "logs"))
    log_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = log_dir / f"review_{timestamp}.log"

    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_fmt = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    file_handler.setFormatter(file_fmt)
    _logger.addHandler(file_handler)

    _logger.info(f"Log file: {log_file}")
    return _logger


def log_agent_start(agent_key: str, skill_file: str) -> None:
    get_logger().info(f"Agent '{agent_key}' started — skill: {skill_file}")


def log_agent_result(agent_key: str, result: str) -> None:
    logger = get_logger()
    logger.info(f"Agent '{agent_key}' completed")
    logger.debug(f"Agent '{agent_key}' output:\n{result}")


def log_decision(decision: str, reason: str) -> None:
    get_logger().info(f"DECISION: {decision} — {reason}")

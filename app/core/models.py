from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


@dataclass(slots=True)
class RunConfig:
    project_name: str
    mode: str
    context: str = ""
    problem: str = ""
    expected_output: str = ""
    goal: str = ""
    input_mode: str = "free-text"
    input_path: str = ""
    selected_tools: list[str] = field(default_factory=list)
    selected_providers: list[str] = field(default_factory=list)
    debug: bool = False


@dataclass(slots=True)
class RunResult:
    run_id: str
    started_at: str
    ended_at: str
    status: str
    selected_mode: str
    enabled_tools: list[str]
    enabled_providers: list[str]
    inputs_processed: list[str]
    warnings: list[str]
    failures: list[dict[str, Any]]
    final_summary: str
    artifacts: dict[str, str]
    metadata: dict[str, Any] = field(default_factory=dict)

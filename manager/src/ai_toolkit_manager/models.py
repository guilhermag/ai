from dataclasses import dataclass
from pathlib import Path

@dataclass
class TaskContext:
    project_root: Path
    project_id: str
    ai_root: Path
    user_prompt: str

@dataclass
class AgentResult:
    agent: str
    success: bool
    response: str
    tokens: int | None = None
    duration_seconds: float | None = None
    raw_output: str | None = None
    error: str | None = None
    workflow_state: str | None = None
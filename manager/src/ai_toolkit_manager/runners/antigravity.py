import json
import subprocess

from ai_toolkit_manager.models import AgentResult, TaskContext
from ai_toolkit_manager.workflow import detect_workflow_state


def run_antigravity(
    prompt: str,
    context: TaskContext,
) -> AgentResult:
    command = [
        "agy",
        "--add-dir",
        str(context.ai_root),
        "--print-timeout",
        "90m",
        "--output-format",
        "json",
        "-p",
        prompt,
    ]

    result = subprocess.run(
        command,
        cwd=context.project_root,
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        return AgentResult(
            agent="antigravity",
            success=False,
            response="",
            raw_output=result.stdout,
            error=result.stderr,
        )

    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError:
        return AgentResult(
            agent="antigravity",
            success=False,
            response="",
            raw_output=result.stdout,
            error="Falha ao interpretar resposta JSON do Antigravity.",
        )

    usage = data.get("usage", {})
    response = data.get("response", "").strip()

    return AgentResult(
        agent="antigravity",
        success=data.get("status") == "SUCCESS",
        response=response,
        tokens=usage.get("total_tokens"),
        duration_seconds=data.get("duration_seconds"),
        raw_output=result.stdout,
        error=result.stderr or None,
        workflow_state=detect_workflow_state(response),
    )
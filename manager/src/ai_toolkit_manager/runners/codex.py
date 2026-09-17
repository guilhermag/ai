import re
import subprocess

from ai_toolkit_manager.models import AgentResult, TaskContext


def run_codex(
    prompt: str,
    context: TaskContext,
) -> AgentResult:
    result = subprocess.run(
        [
            "codex",
            "exec",
            prompt,
        ],
        cwd=context.project_root,
        capture_output=True,
        text=True,
    )

    stdout = result.stdout or ""
    stderr = result.stderr or ""

    combined_output = "\n".join(
        part for part in [stdout, stderr] if part
    )

    tokens = extract_tokens(combined_output)

    response = extract_codex_response(
        stdout=stdout,
        stderr=stderr,
    )

    return AgentResult(
        agent="codex",
        success=result.returncode == 0,
        response=response,
        tokens=tokens,
        raw_output=combined_output,
        error=stderr if result.returncode != 0 else None,
    )


def extract_tokens(output: str) -> int | None:
    match = re.search(
        r"tokens used\s+([\d.,]+)",
        output,
        re.IGNORECASE,
    )

    if not match:
        return None

    raw_tokens = match.group(1)

    normalized = (
        raw_tokens
        .replace(".", "")
        .replace(",", "")
    )

    try:
        return int(normalized)
    except ValueError:
        return None


def extract_codex_response(
    stdout: str,
    stderr: str,
) -> str:
    if stdout.strip():
        return stdout.strip()

    marker = "\ncodex\n"

    if marker in stderr:
        content = stderr.rsplit(marker, 1)[1]

        if "\ntokens used\n" in content:
            content = content.split(
                "\ntokens used\n",
                1,
            )[0]

        return content.strip()

    return ""
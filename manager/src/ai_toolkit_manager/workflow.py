KNOWN_STATES = [
    "PREPARE_TASK_RECOMMENDED",
    "PROMPT_READY",
    "CAUSE_VERIFIED",
    "LIKELY_CAUSE_NEEDS_VALIDATION",
    "MULTIPLE_PLAUSIBLE_CAUSES",
    "INSUFFICIENT_EVIDENCE",
]


def detect_workflow_state(response: str) -> str | None:
    for state in KNOWN_STATES:
        if state in response:
            return state

    return None
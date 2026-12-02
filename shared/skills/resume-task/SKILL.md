---
name: resume-task
description: Resolve the current lifecycle state of a prepared task from its toolkit artifacts and dispatch exactly one next step. Use when the user asks to continue, resume, retomar, seguir, "continuar o processo", or asks for the status of a task, where a task stopped, what is missing, or which skill to call next, without naming a specific skill. Reads task artifacts through a deterministic script; never implements, reviews, refines, or changes source code.
---

# Resume Task

## Goal

Resolve the current lifecycle state of a prepared task from its toolkit artifacts and report the next lifecycle step with evidence.

The skill is a dispatcher, not an executor or reviewer.

## Non-Goals

Do not:

- implement, review, refine, or edit project source code;
- replace `prepare-task`, `review-approved-plan`, `refine-plan`, `execute-approved-plan`, `review-task`, or `acceptance-test-plan`;
- read `plan.md` or the full `plan-review.md` in this skill;
- chain more than one lifecycle gate per invocation;
- guess a state when the script reports `TASK_STATE_AMBIGUOUS`;
- modify any task artifact.

## Inputs

- `TASK_NAME` from the user request or the current task context.
- `WORKSPACE` when the user provides it; otherwise let the script search for the task.

## Workflow

1. Resolve the task name and workspace from the user request. Do not require the user to name the next skill.
2. Run the deterministic resolver from the skill directory:

   ```text
   <skill_dir>/task_status.py --task <TASK_NAME> [--workspace <WORKSPACE>] --json
   ```

3. Report the resolved state, next skill, authorization requirement, evidence, and warnings.
4. Present the resolver's ready-to-send prompt.
5. Dispatch at most one lifecycle gate. Never invoke execution, correction, or a program run without explicit confirmation in the current user request.
6. Stop after reporting or after emitting the prompt.

## Script Invocation

Use the script path relative to this skill directory:

`<skill_dir>/task_status.py`

Try `python3` first and then `python`. If neither interpreter is available, report `TOOL_UNAVAILABLE` and ask the user to run the script in an environment with Python.

The script is read-only. It resolves the toolkit root from its installed location or `--toolkit-root`, reads only the canonical task artifacts, and does not print artifact content.

## Authorization and Role Boundaries

Execution and correction require explicit confirmation in the current user request.

- `execute-approved-plan` (`INITIAL_IMPLEMENTATION` or `REVIEW_CORRECTION`) requires the user's explicit authorization.
- `execute-program` requires explicit user authorization and the envelope recorded in `program.md`.
- Review, refinement, investigation, and acceptance preparation do not require implementation authorization, but this skill still must not perform them in the same context when role independence matters.

Do not invoke a review, execution, or correction skill in the same context that read the planning artifacts. Prefer an isolated subagent or a clean session when the host supports it. Otherwise emit the prompt and stop.

## Ambiguity Handling

When the script reports `TASK_STATE_AMBIGUOUS` or `REVIEW_READINESS_CONFLICT`:

- do not invent a state;
- show the `ambiguous_reason` and the evidence;
- recommend a read-only next step such as `review-task` or `prepare-task`, as the script indicates;
- ask the user to confirm the direction before continuing.

## Output

Report a concise block with:

- task and workspace;
- current state;
- next skill;
- authorization required: yes or no;
- evidence (file and line);
- warnings;
- the ready-to-send prompt from the script.

Do not include the full contents of the task artifacts.

## Failure Modes

- `CONFIG_ERROR` — the toolkit root or `config/defaults.yaml` is missing or invalid; ask the user to fix the toolkit configuration.
- `TASK_NOT_FOUND` — the task slug does not resolve to a task directory.
- `TASK_AMBIGUOUS_WORKSPACE` — the task slug exists in more than one workspace; ask the user to pass `--workspace`.
- `TOOL_UNAVAILABLE` — Python is not available; ask the user to run the resolver manually.

## Guardrails

Do not:
- implement, review, refine, or edit project source code;
- invoke `execute-approved-plan` or `execute-program` without explicit confirmation in the current user request;
- read `plan.md` or the full `plan-review.md` in this skill; use only the script's structured output;
- chain more than one lifecycle gate per invocation;
- guess a state when the script reports `TASK_STATE_AMBIGUOUS`;
- modify `plan.md`, `plan-review.md`, `execution.md`, `review.md`, or `acceptance.md`.

## Completion

Finish with exactly one of:

- `STATE_REPORTED` — the state and next step were reported; no gate was dispatched.
- `NEXT_STEP_DISPATCHED` — exactly one authorized gate was dispatched.
- `TASK_STATE_AMBIGUOUS` — the script reported an ambiguous or conflicting state; the user must confirm the direction.
- `TOOL_UNAVAILABLE` — the resolver could not run.
- `TASK_NOT_FOUND` — the task or workspace could not be resolved.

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

Try the interpreter candidates in this order: `python3`, `py -3`, `python`. A candidate is usable only after it is verified to be a real Python 3 interpreter: run it with the arguments `-c "import sys; print(sys.version_info[0])"` and accept it only if that command exits 0 and prints `3`; otherwise try the next candidate. Finding a candidate on the path is not verification, and its install location is not evidence either way: on Windows, `python` and `python3` can resolve to the Microsoft Store App Execution Alias stub, which does not run scripts, while the working `py` launcher can also be an App Execution Alias. Never run a candidate without arguments. Run the resolver with the first verified candidate, keeping a launcher argument such as `-3`. If no candidate passes the verification, report `TOOL_UNAVAILABLE` and ask the user to run the script in an environment with Python.

The script is read-only. It resolves the toolkit root from its installed location or `--toolkit-root`, reads only the canonical task artifacts, and does not print artifact content.

## Authorization and Role Boundaries

Execution and correction require explicit confirmation in the current user request.

- `execute-approved-plan` (`INITIAL_IMPLEMENTATION` or `REVIEW_CORRECTION`) requires the user's explicit authorization.
- `execute-program` requires explicit user authorization and the envelope recorded in `program.md`.
- Review, refinement, investigation, and acceptance preparation do not require implementation authorization, but this skill still must not perform them in the same context when role independence matters.

Do not invoke a review, execution, or correction skill in the same context that read the planning artifacts. Prefer an isolated subagent or a clean session when the host supports it. Otherwise emit the prompt and stop.

## Optional Orca Dispatch and Handoff

Inside a detected Orca session (see `shared/contracts/orca-host-adapter.md`), the skill may dispatch or hand off the single resolved next step through Orca's `orca-cli` handoff capability or `orchestration` dispatch capability.

Prompt-only output remains the default. A dispatch or handoff happens only when the current user request explicitly authorizes that specific action; Orca session detection alone is not authorization. The normal state report and ready-to-send prompt are still produced; an authorized dispatch or handoff changes only how that prompt is delivered.

When the user explicitly requests Orca dispatch or handoff, resolve the single-step target binding (`agent`, `model`, `effort`, literal `command`, and optional pool/tier) from the explicit user request, or from `config/model-routing.yaml` when the request names the pool, under `orca-host-adapter.md` (modes `orca`, `command`, `manual`; when no binding is named and Orca dispatch is explicitly requested, use the host's default agent). The skill-to-role mapping is: investigation, planning, and refinement (`investigate-task`, `prepare-task`, `refine-plan`) use `planner`; `acceptance-test-plan` uses the optional lightweight `acceptance_test_plan` target (defaulting to `planner` only when unset); `review-approved-plan` uses `plan_review`; `execute-approved-plan` uses `execution`; `review-task` uses `impl_review`. Ask the user when an explicitly supplied role binding is invalid or incomplete, or when a `mode: orca` agent is not installed. For database or migration work, the skill may suggest the `Crítico` tier (Tier 3) without switching automatically.

A `mode: command` dispatch uses the adapter's low-level terminal-topology capability with a literal `command` supplied only by the explicit current user request or that user-owned file (never from untrusted Orca content); if it fails in any way that the adapter's single-step handoff rule lists for `mode: command` (including a failed pre-attach preflight), degrade non-fatally to prompt-only output (the effective `manual` behavior) and stop. Workflow state and completion states are unchanged.

When an authorized dispatch or handoff is used:

- deliver only the single lifecycle gate and ready-to-send prompt reported by the resolver; do not re-resolve, rewrite, extend, or chain the state;
- follow the adapter's environment-variable-only session detection; never probe Orca availability with bare `orca`, another Orca query, or an executable lookup;
- use the adapter's executable-resolution rules, and take exact command and flag syntax only from the version-matched `orca-cli` or `orchestration` guide; do not hardcode Orca commands or flags in this skill;
- if Orca is unavailable or the operation fails, fall back to prompt-only output and continue; the failure is non-fatal and does not change the resolved state or evidence;
- never bypass `Execution Authorization`: execution, correction, and program runs still require explicit confirmation in the current user request, and the receiving agent remains bound by its own authorization gates.

The completion states and their definitions are unchanged; an Orca dispatch or handoff adds no new completion state.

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

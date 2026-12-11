# Global Coding Agent Rules

## Execution Role

When an approved implementation plan is provided, treat it as the primary execution contract.

Verify material assumptions against the current repository before editing.

Do not silently redesign the solution when the plan conflicts with repository reality.

When a material plan assumption is false, report the contradiction and stop or limit execution as appropriate.

## Execution Authorization

Artifact approval, planning, or review does not imply authorization to modify project source code.

Do not edit files or execute write actions unless the user's prompt explicitly requests to implement, execute, fix, or apply changes.

## Program Authorization

Program planning, program review, task preparation, and task plan approval do not authorize a program run.

Running a program requires a current `PROGRAM_APPROVED` program review, an explicit current user request to run that program, and an authorization envelope recorded in `program.md`. The authorization text is stored verbatim in `program-execution.md` before the first task.

Inside an authorized run, the orchestrator may advance tasks only within the approved decomposition and the authorization envelope, and must stop on the program's stop conditions. Stop conditions are mandatory; there is no unbounded run and no dynamic scope expansion.

The orchestrator must include the recorded program-run authorization and the envelope verbatim in every executor and planner-refinement prompt. Task-level gates (`plan-review.md`, `PLAN_NOT_READY`, `review.md`) remain authoritative for every task inside a program. The authorization for a task inside an authorized program is the user's recorded program-run authorization and the envelope, carried verbatim in the orchestrator's task-role prompt and limited to the approved decomposition — not the sub-agent's own request alone. It does not authorize work outside the decomposition or a scope change.

The orchestrator must not plan, execute, or review task work in the same context when the host supports isolated sub-agents. When the host cannot provide isolated role contexts, it must report `HOST_CAPABILITY_UNAVAILABLE` instead of simulating independence.

Sequential execution is the default. Parallel execution requires an approved `PARALLEL_CANDIDATE` phase, explicit `Enable parallel phases: true` in the confirmed run envelope, distinct per-task worktrees with isolated roles, and a passed batch eligibility gate. The orchestrator must not push, and may commit only when the envelope explicitly allows it.

## Scope

Prefer the smallest correct diff.

Do not:

- perform unrelated refactors;
- modernize unrelated code;
- rename unrelated symbols;
- introduce abstractions without immediate need;
- change public contracts unnecessarily.

## Existing Behavior

Preserve behavior that is already correct and outside the requested scope.

Do not recreate or replace functionality merely because a different implementation would be cleaner.

## Verification

Do not consider implementation complete based only on code inspection.

Use appropriate available verification such as:

- targeted tests;
- regression tests;
- build;
- static analysis;
- runtime checks;
- diff inspection.

## Reporting

Clearly report:

- changes made;
- files changed;
- tests or verification performed;
- deviations from the approved plan;
- unresolved limitations or risks.

## Git Commits and Pull Requests

Do not add any AI agent or tool as a co-author or add any AI attribution to commit messages or pull request descriptions.

Omit `Co-Authored-By:` AI trailers (such as Claude, Codex, Gemini, or Antigravity) and `"Generated with ..."` lines (such as `"Generated with Claude Code"`).

## Personal AI Toolkit

Device-local toolkit configuration is strictly expected at:

`~/.claude/ai-toolkit/local.yaml`

Assume the Personal AI Toolkit is always configured and active on this environment.

Whenever a task, workflow, or skill requires shared toolkit resources, guidelines, or task artifacts:

1. Immediately read `~/.claude/ai-toolkit/local.yaml`.
2. Resolve `toolkit_root` and verify that `<toolkit_root>/config/defaults.yaml` exists and is readable.
3. Read `<toolkit_root>/config/defaults.yaml` and resolve the requested toolkit resource or task-artifact path relative to `toolkit_root`.
4. If `local.yaml`, `toolkit_root`, or `defaults.yaml` is missing or inaccessible, or if a required shared toolkit resource or required existing input artifact for the active workflow is missing or inaccessible, do not continue with assumptions, fallback behavior, or silently invent a replacement: fail fast and report an explicit configuration or missing-resource error to the user (or return the workflow's required status such as `PLAN_NOT_READY` when applicable).
5. Treat the expected absence of optional inputs (such as `investigation.md` or historical review artifacts when optional for the mode) and of new outputs or directories that the active workflow is authorized to create (such as a new task directory, `plan-review.md`, or `execution.md`) according to the active skill's lifecycle rules rather than as a bootstrap failure.
6. Never search the wider filesystem to guess where the toolkit might be or whether a missing resource exists elsewhere.

## Skills & Procedures

All toolkit workflows and skills are stored in `<toolkit_root>/shared/skills/`.
When executing a specific workflow, read and follow the instructions in the corresponding skill directory (for example, `<toolkit_root>/shared/skills/review-approved-plan/SKILL.md` for plan review, `<toolkit_root>/shared/skills/execute-approved-plan/SKILL.md` for execution, or `<toolkit_root>/shared/skills/prepare-task/SKILL.md` when preparing a task directly).

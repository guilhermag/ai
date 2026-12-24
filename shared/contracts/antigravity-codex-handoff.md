# Antigravity <-> Executor Handoff Contract

Normative summary of how the planning/review flow (default: Antigravity) and the plan-review/execution flow (default: Codex or Claude Code) exchange work.

All skills live in `shared/skills/` and are installed for every agent. When running solo in a single tool or model, apply the same role boundaries, gates, and transitions across separate clean sessions to preserve review independence.

`README.md` is the narrative. This file is authoritative for artifact ownership and state names. Skills use the state names below verbatim.

Optional Orca host capabilities are specified in `shared/contracts/orca-host-adapter.md`. That contract covers env-var-only session detection, delegation to Orca's version-matched `orca-cli` and `orchestration` skills, non-binding role-to-agent conventions, optional and explicitly authorized runtime routing, best-effort worktree signaling, and the non-Orca fallback. The provider-agnostic routing policy (pre-dispatch triage, orthogonal quota pools, capacity ladder and effort caps, and envelope-authorized per-role escalation) is specified in `shared/contracts/routing-policy.md`, with or without Orca. Neither contract changes the artifact ownership, state names, transitions, or authorization gates defined here.

## Artifacts and ownership

Artifacts live in the task directory resolved from `config/defaults.yaml` (`workspaces.task_root`), not in the project repository unless the user asks.

| Artifact | Written by | Read by | Rule |
|---|---|---|---|
| `investigation.md` | Antigravity | executor, reviewer | Facts, inferences, assumptions and hypotheses stay separate. |
| `plan.md` | Antigravity | executor | Implementation contract and scope boundary. The executor never edits it. |
| `plan-review.md` | executor (`review-approved-plan`) | Antigravity, executor (readiness gate in `execute-approved-plan`) | Findings use stable IDs (`PR-001`, ...). Antigravity (`refine-plan`) only appends finding closure records. |
| `execution.md` | executor (`execute-approved-plan`) | Antigravity | Mandatory whenever project files change, including partial or blocked runs. |
| `review.md` | Antigravity (`review-task`) | executor | Delta contract for `REVIEW_CORRECTION`; `plan.md` stays the scope boundary. |
| `acceptance.md` | Antigravity (`acceptance-test-plan`) | human | Optional. Creating it does not mean the validation was performed. |
| `program.md` | program planner (`prepare-program`) | program reviewer, orchestrator, task planners | Stable program contract and decomposition. Not edited during execution. |
| `program-review.md` | program reviewer (`review-program`) | program planner, orchestrator | Stable `PG-` findings and verdict. |
| `program-execution.md` | orchestrator (`execute-program`) | user, final reviewer | Mandatory ledger once a run starts. Never record execution state in `program.md`. |
| `task-run.md` | single-task orchestrator (`run-task`) | user, resumed runs | Run ledger for `run-task`: selected backend, mode, routing snapshot, verbatim authorization, gate transitions, and stop state. Never record run state anywhere else. |

Program artifacts live in the program directory resolved from `workspaces.program_root`, not in the project repository unless the user explicitly requests otherwise. Task artifacts of tasks inside a program remain under `workspaces.task_root`.

## State vocabulary

| Phase | Produced by | States |
|---|---|---|
| Preparation | Antigravity (`prepare-task`) | `READY_FOR_PLAN_REVIEW`, `ALREADY_SATISFIED`, `NEEDS_MORE_INVESTIGATION` |
| Plan review | executor | `PLAN_APPROVED`, `PLAN_REFINEMENT_REQUIRED`, `NEEDS_MORE_INVESTIGATION`, `REVIEW_SCOPE_CHANGED` |
| Refinement | Antigravity (`refine-plan`) | `PLAN_REFINED`, `PLAN_UNCHANGED`, `NEEDS_MORE_INVESTIGATION` |
| Execution | executor | `IMPLEMENTED`, `IMPLEMENTATION_INCOMPLETE`, `PLAN_BLOCKED`, `PLAN_NOT_READY` |
| Implementation review | Antigravity (`review-task`) | `APPROVED`, `CHANGES_REQUIRED` |
| Review readiness for manual acceptance | Antigravity (`diff-reviewer`) | `READY_FOR_MANUAL_ACCEPTANCE`, `MANUAL_ACCEPTANCE_NOT_NEEDED`, `NOT_READY_FOR_MANUAL_ACCEPTANCE` |
| Manual acceptance decision | Antigravity (`acceptance-test-plan`) | `MANUAL_VALIDATION_RECOMMENDED`, `MANUAL_VALIDATION_NOT_NEEDED`, `ACCEPTANCE_NOT_READY` |
| Light handoff (no task artifacts) | Antigravity (`gen-prompt-from-discussion`) | `PROMPT_READY`, `PREPARE_TASK_RECOMMENDED` |
| Program preparation | program planner (`prepare-program`) | `PROGRAM_READY_FOR_REVIEW`, `PROGRAM_REFINED`, `PROGRAM_UNCHANGED`, `ALREADY_SATISFIED`, `NEEDS_MORE_INVESTIGATION`, `PROGRAM_TOO_BROAD`, `PREPARE_TASK_RECOMMENDED` |
| Program review | program reviewer (`review-program`) | `PROGRAM_APPROVED`, `PROGRAM_REFINEMENT_REQUIRED`, `NEEDS_MORE_INVESTIGATION`, `REVIEW_SCOPE_CHANGED` |
| Program execution | orchestrator (`execute-program`) | `PROGRAM_NOT_STARTED` (transient), `PROGRAM_NOT_READY`, `PROGRAM_RUNNING` (transient), `PROGRAM_PAUSED`, `PROGRAM_BLOCKED`, `PROGRAM_INCOMPLETE`, `PROGRAM_COMPLETED`, `HOST_CAPABILITY_UNAVAILABLE` |
| Single-task orchestration | `run-task` | `TASK_RUN_READY_FOR_EXECUTION`, `TASK_RUN_COMPLETED`, `TASK_RUN_PAUSED`, `TASK_RUN_BLOCKED`, `HOST_CAPABILITY_UNAVAILABLE` |

`run-task` reuses `ALREADY_SATISFIED` from the Preparation row and does not add task-level states beyond the `TASK_RUN_*` values above.

The two manual-acceptance rows are different questions. The first is a review output ("is the diff ready for a human to try"). The second is the decision of whether a manual procedure is worth writing.

`PROGRAM_NOT_STARTED` and `PROGRAM_RUNNING` are transient ledger states, not final responses.

## Transitions

| From | Actor | To |
|---|---|---|
| `READY_FOR_PLAN_REVIEW` | executor reviews | `PLAN_APPROVED` or `PLAN_REFINEMENT_REQUIRED` |
| `PLAN_REFINEMENT_REQUIRED` | Antigravity refines | `PLAN_REFINED` (then focused `REFINEMENT_REVALIDATION`), `PLAN_UNCHANGED`, or `NEEDS_MORE_INVESTIGATION` |
| `PLAN_APPROVED` | user asks to implement | executor runs `INITIAL_IMPLEMENTATION` |
| `IMPLEMENTED` | Antigravity reviews | `APPROVED` or `CHANGES_REQUIRED` |
| `CHANGES_REQUIRED` | user asks to correct | executor runs `REVIEW_CORRECTION`, then a new review |
| `PLAN_BLOCKED` | Antigravity replans | back to plan review |
| `APPROVED` | Antigravity, when useful | manual acceptance decision |

Program transitions:

| From | Actor | To |
|---|---|---|
| `PROGRAM_READY_FOR_REVIEW` | `review-program` | `PROGRAM_APPROVED` or `PROGRAM_REFINEMENT_REQUIRED` |
| `PROGRAM_REFINEMENT_REQUIRED` | `prepare-program` refinement | `PROGRAM_REFINED` or `PROGRAM_UNCHANGED`, then focused revalidation leading to `PROGRAM_APPROVED` or a repeated cycle/stop |
| `PROGRAM_APPROVED` | explicit user authorization | `execute-program` starts a run as `PROGRAM_RUNNING` |
| `PROGRAM_RUNNING` | checkpoint | `PROGRAM_PAUSED` |
| `PROGRAM_RUNNING` | stop condition | `PROGRAM_BLOCKED` or `PROGRAM_INCOMPLETE` |
| `PROGRAM_RUNNING` | completion | `PROGRAM_COMPLETED` |
| `PROGRAM_PAUSED` | explicit user authorization | `PROGRAM_RUNNING` |
| `PROGRAM_BLOCKED` | replanning | `PROGRAM_READY_FOR_REVIEW` or `PROGRAM_REFINED`, or user abort |
| `PROGRAM_BLOCKED` | new `PROGRAM_APPROVED` revision and explicit user authorization | `PROGRAM_RUNNING` via `REPLAN_RESUME_RUN`, recording the revision |
| `PROGRAM_INCOMPLETE` | explicit user authorization | `PROGRAM_RUNNING` |

## Invariants

1. Phase changes require explicit intent in the current user request. Approving, planning or reviewing an artifact never authorizes implementation. A `gated` `run-task` run authorizes no phase change beyond `PLAN_APPROVED` and no implementation. An explicitly authorized `yolo` `run-task` run records the user's authorization verbatim in `task-run.md` and carries it verbatim in each role prompt; it authorizes only the bounded single-task chain, keeps `PLAN_APPROVED` and every task gate mandatory, and never authorizes commit or push.
2. `PLAN_REFINED` is not `PLAN_APPROVED`. Only the independent plan review approves a plan. Before `INITIAL_IMPLEMENTATION`, `execute-approved-plan` must read `plan-review.md` and return `PLAN_NOT_READY` if it is missing or the latest cycle is not `PLAN_APPROVED`, including an old approval superseded by later refinement or scope change pending revalidation. In `REVIEW_CORRECTION`, read it when present and block later pending cycles; local corrections compatible with the approved plan do not require a new review, including legacy tasks without this artifact.
3. Neither side applies the other's findings blindly. Antigravity classifies each plan-review finding (`CONFIRMED`, `PARTIALLY_CONFIRMED`, `REJECTED`, `UNDETERMINED`) against the repository before changing the plan. The executor validates each review finding against the repository before changing code.
4. A new blocking plan finding must pass the materiality gate in `review-approved-plan`; otherwise it is a `NON_BLOCKING_OBSERVATION`.
5. Default plan-review cycle: `INITIAL_REVIEW`, one refinement, one `REFINEMENT_REVALIDATION`. A broader restart requires an explicit `REVIEW_SCOPE_CHANGED`.
6. The executor does not redesign a plan silently. A false material assumption ends in `PLAN_BLOCKED` with evidence.
7. `APPROVED` means technically ready. It does not mean a human performed the manual acceptance.
8. Artifact structure comes from the templates in `shared/templates/`. Skills describe procedure and semantics, not a second copy of the structure.

### Program invariants

1. Program approval is not execution authorization. The user must explicitly authorize the run and its envelope. Within an authorized run, the recorded user authorization and envelope, carried verbatim in each task-role prompt, are the explicit current-request authorization for tasks in the approved decomposition; task gates remain authoritative. The authorization for a task inside an authorized program is the user's recorded program-run authorization and the envelope, carried verbatim in the orchestrator's task-role prompt — not the sub-agent's own request alone.
2. `program.md` is the program contract and `program-execution.md` is the ledger. The orchestrator never edits `program.md` or `program-review.md`.
3. Program tasks are planned just in time. A program is not a mega-plan and does not contain task-level implementation plans.
4. Program tasks use the existing project task namespace. A program cannot silently reuse or overwrite an existing task.
5. The orchestrator does not plan, execute, or review task work. Role isolation is required for `execute-program`; when the host cannot provide it, `HOST_CAPABILITY_UNAVAILABLE` is returned and the run does not proceed.
6. Task-level gates and states remain authoritative inside a program. The program cannot bypass `plan-review.md`, `review.md`, or `PLAN_NOT_READY`.
7. Sequential execution is the default. Parallel execution requires an approved `PARALLEL_CANDIDATE` phase, explicit `Enable parallel phases: true` in the confirmed run envelope, distinct per-task worktrees with isolated roles, and a passed batch eligibility gate.
8. Stop conditions are mandatory: no unbounded run, no dynamic expansion, and no automatic push.
9. With commit policy `NONE`, task diff boundaries are the recorded `baseline_snapshot` and per-task tree snapshots created with a temporary index. The snapshots include tracked and untracked, non-ignored changes, and the orchestrator must not run without them or with a missing snapshot.
10. A re-approved program revision after `PROGRAM_BLOCKED` uses `REPLAN_RESUME_RUN` and records the previous and new revisions in the ledger.

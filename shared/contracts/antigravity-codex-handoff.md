# Antigravity <-> Executor Handoff Contract

Normative summary of how the planning/review flow (default: Antigravity) and the plan-review/execution flow (default: Codex or Claude Code) exchange work.

All skills live in `shared/skills/` and are installed for every agent. When running solo in a single tool or model, apply the same role boundaries, gates, and transitions across separate clean sessions to preserve review independence.

`README.md` is the narrative. This file is authoritative for artifact ownership and state names. Skills use the state names below verbatim.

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

The two manual-acceptance rows are different questions. The first is a review output ("is the diff ready for a human to try"). The second is the decision of whether a manual procedure is worth writing.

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

## Invariants

1. Phase changes require explicit intent in the current user request. Approving, planning or reviewing an artifact never authorizes implementation.
2. `PLAN_REFINED` is not `PLAN_APPROVED`. Only the independent plan review approves a plan. Before `INITIAL_IMPLEMENTATION`, `execute-approved-plan` must read `plan-review.md` and return `PLAN_NOT_READY` if it is missing or the latest cycle is not `PLAN_APPROVED`, including an old approval superseded by later refinement or scope change pending revalidation. In `REVIEW_CORRECTION`, read it when present and block later pending cycles; local corrections compatible with the approved plan do not require a new review, including legacy tasks without this artifact.
3. Neither side applies the other's findings blindly. Antigravity classifies each plan-review finding (`CONFIRMED`, `PARTIALLY_CONFIRMED`, `REJECTED`, `UNDETERMINED`) against the repository before changing the plan. The executor validates each review finding against the repository before changing code.
4. A new blocking plan finding must pass the materiality gate in `review-approved-plan`; otherwise it is a `NON_BLOCKING_OBSERVATION`.
5. Default plan-review cycle: `INITIAL_REVIEW`, one refinement, one `REFINEMENT_REVALIDATION`. A broader restart requires an explicit `REVIEW_SCOPE_CHANGED`.
6. The executor does not redesign a plan silently. A false material assumption ends in `PLAN_BLOCKED` with evidence.
7. `APPROVED` means technically ready. It does not mean a human performed the manual acceptance.
8. Artifact structure comes from the templates in `shared/templates/`. Skills describe procedure and semantics, not a second copy of the structure.

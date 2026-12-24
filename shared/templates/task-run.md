# Task Run

## Task

## Parent Program

Optional one-way back-link only when this task belongs to a program; omit for standalone runs. Never store sibling links or shared multi-task state here.

## Operational Context (Optional)

- `worktree`:
- `branch`:
- `base_commit`:

## Mode

## Isolation Backend

<!-- host-subagents | orca-workers | none; source: request | envelope | default_backend | toolkit default -->

## Triage, Pool, and Routing Policy

- **Anchoring:** <!-- anchored | exploratory -->
- **Risk:** <!-- low | medium | high -->
- **Privacy / cloud restriction:** <!-- standard | restricted -->
- **Quota pool:** <!-- e.g. pessoal, work, or not specified; source: request | envelope | default_pool -->
- **Initial tier:** <!-- Light | Base | Escalonado | Crítico -->
- **Cross-pool fallback:** not permitted
- **Pre-authorized escalation policy:** <!-- disabled, or verbatim allowed target tiers/bindings per role and effort cap -->

## Profile and Resolved Routing

| Role | Mode | Agent | Model | Effort | Command |
|---|---|---|---|---|---|
| planner | | | | | |
| plan_review | | | | | |
| execution | | | | | |
| impl_review | | | | | |
| acceptance_test_plan | | | | | |

`acceptance_test_plan` is an optional lightweight routing target: record the explicit lightweight override when assigned, or `inherited from planner` when unset.

## Authorization Envelope

## Fallback Log

Frozen fallback chain (role: ordered targets), recorded before the first dispatch:

| Cycle | Role | Pool / tier | From target | To target | Trigger and evidence | Authorization or user confirmation | Idempotency key |
|---|---|---|---|---|---|---|---|
| | | | | | | | |


## Dispatches

| Idempotency key | Role | Cycle | Worktree | Dispatch ID | Host task ID | State | Timestamp | Notes |
|---|---|---|---|---|---|---|---|---|
| | | | | | | | | |

## Gate Transitions

| Cycle | Gate | Role | Outcome | Evidence |
|---|---|---|---|---|
| | | | | |

## Escalation Log

| Cycle | Role | From tier / target | To tier / target | Quota pool | Trigger and artifact evidence | Envelope authorization ref | Outcome |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

## Limitations / Stop Condition

## Calibration Note

Advisory only; never alters task state, `task_status.py`, or routing automatically.

- **Initial vs. final tier:**
- **Escalations triggered:**
- **Observed friction / effort / quota:**
- **Suggested default tweak (advisory):**

## Final State

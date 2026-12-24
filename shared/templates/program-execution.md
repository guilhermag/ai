# Program Execution

## Program

## Model / Effort

<!-- Isolation backend: host-subagents | orca-workers; source: request | envelope | default_backend | toolkit default. Quota pool: e.g. pessoal, work, or not specified; source: request | envelope | default_pool -->

## Program State

## Program Revision

## Authorization Envelope Used

## Program Baseline

## Program Plan Used

## Program Review Used

## Fallback Log

Frozen fallback chain (role: ordered targets), recorded before the first dispatch:

| Cycle | Role | Pool / tier | From target | To target | Trigger and evidence | Authorization or user confirmation | Idempotency key |
|---|---|---|---|---|---|---|---|
| | | | | | | | |


## Dispatches

| Idempotency key | Role | Cycle | Worktree | Dispatch ID | Host task ID | State | Timestamp | Notes |
|---|---|---|---|---|---|---|---|---|

## Phase Execution

| Phase ID | Declared mode | Effective mode (sequential or parallel) | phase_base_snapshot | Gate status and disposition reason | Evidence |
|---|---|---|---|---|---|

## Eligibility Matrix

| Phase ID | Task or pair | Planned modified files | Shared read-only files | Contracts consumed or changed | Shared verification and zero-failure evidence | Sibling assumptions | Behavior interactions and findings | Disposition and evidence | Batch refinement and revalidation used per task |
|---|---|---|---|---|---|---|---|---|---|

## Worktree Map

| Phase ID | Task slug | Worktree ID and path | Branch or detached HEAD | Starting tree | Expected base tree | Verified base or latest end tree | Stage and verification evidence |
|---|---|---|---|---|---|---|---|

## Task Ledger

| Task slug | Phase | Dependencies | Task state | Plan review state | Execution state | Implementation review state | Acceptance state | task_base_snapshot | task_end_snapshot | Changed files | Unrelated-change check | Evidence | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

## Integration Ledger

| Phase ID | Order | Integration worktree and base commit | phase_base_snapshot | Task slug | task_base_snapshot | task_end_snapshot | Actual paths and disjointness evidence | Predecessor tree | Expected target tree | Applied and observed trees | Step verification | Commit intent and verified commit (if authorized) | State (pending, INTEGRATED, or superseded) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

## Integration Events

| Event (DEPENDENCY_RELEASED, PENDING_INTEGRATION_CHECK, ASSUMPTION_VERIFIED, or delivery) | Producer and dependent or delivery target | Tree ID and evidence | Pending decision or supersession | Verbatim delivery authorization, resulting commit and remote ref if pushed | Timestamp |
|---|---|---|---|---|---|

## Close-Out Cleanup

| Program-owned resource and identity | Evidence and proposed disposition | User approval and outcome |
|---|---|---|

## Tasks Completed

## Tasks Deferred Or Skipped

## Integration Verification

## Global Acceptance Criteria

## Final Program Review

| Finding | Owner (task slug or `PROGRAM`) | Disposition | Verdict |
|---|---|---|---|

## Deviations From Program Plan

## Problems Encountered

## Remaining Limitations

## Remaining Risks

## Final Report

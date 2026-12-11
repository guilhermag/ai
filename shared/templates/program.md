# Program

This program contract does not authorize execution. A run requires a current `PROGRAM_APPROVED` program review and an explicit user authorization envelope.

## Program

## Goal

## Requested Outcome

## Implementation Status

## Current Behavior

## Expected Behavior

## Evidence

## Scope

## Out of Scope

## Existing Behavior to Preserve

## Constraints

## Task Decomposition

| Task slug | Objective | Scope | Out of scope | Dependencies | Phase | Definition of done | Verification |
|---|---|---|---|---|---|---|---|

## Dependencies and Phases

Record phase order and exit criteria. A phase without an execution mode defaults to `SEQUENTIAL`.

| Phase | Execution mode (`SEQUENTIAL` or `PARALLEL_CANDIDATE`) | Qualitative proportionality justification (required for a candidate) |
|---|---|---|

For every task in a `PARALLEL_CANDIDATE` phase, record its planned independence from its siblings.

| Phase | Task slug | Planned independence (expected changes, shared contracts or verification, and sibling assumptions) |
|---|---|---|

## Per-Task Definition of Done

## Global Acceptance Criteria

## Integration Verification

## Authorization Envelope

- Enable parallel phases: `false` by default (also when omitted). Only an explicit `true` in the confirmed run envelope enables consideration of candidate phases. A candidate declaration or program approval alone grants no authorization.

## Stop Conditions

## Risks

## Assumptions

## Open Questions

## Handoff Notes

---
name: test-and-verification
description: Verify a software implementation using evidence appropriate to the task, including targeted tests, regression checks, builds, static analysis, runtime validation, and final diff inspection. Use when implementation or correction work is done and acceptance must be demonstrated rather than assumed.
---

# Test and Verification

Use this skill before considering software implementation complete.

## Goal

Produce credible technical evidence that the implementation satisfies the required behavior without introducing relevant regressions.

Verification should be proportionate to the risk of the change.

Code inspection alone is insufficient when stronger verification is available.

Technical verification does not replace human acceptance validation when the delivered behavior benefits from manual observation.

## Verification Strategy

1. Identify the requested outcome.
2. Identify the acceptance criteria.
3. Identify the behavior changed by the implementation.
4. Choose verification methods appropriate to the risk.
5. Verify the changed behavior directly when practical.

## Bugs

For bug fixes, prefer:

1. reproduce or otherwise demonstrate the original failure;
2. identify a verification method that would detect it;
3. apply the fix;
4. demonstrate that the failure no longer occurs;
5. verify relevant regressions.

When an automated reproduction is impractical, use the strongest reasonable alternative and document the limitation.

## Features

For features:

1. map acceptance criteria to observable implementation behavior;
2. verify each criterion;
3. verify important edge cases;
4. verify relevant regressions.

Compilation or build success alone is not proof of feature behavior.

## Targeted Tests

Prefer targeted tests for changed behavior before running broader suites.

Use broader regression verification when justified by:

- change size;
- shared components;
- data contracts;
- architecture;
- public interfaces;
- risk.

Do not run unrelated expensive suites without reason.

## Build and Static Checks

Use build, compiler, type checking, linter, formatter, or static analysis when relevant.

Build success is evidence of structural validity, not behavioral correctness.

Unrelated existing warnings should not automatically block the task unless project rules require it.

## Runtime Verification

Use runtime validation when it provides important evidence, including:

- endpoints;
- application startup;
- database behavior;
- logs;
- UI behavior;
- integrations.

Do not fabricate runtime evidence.

## Optional Orca Runtime Evidence

Inside a detected Orca session (see `shared/contracts/orca-host-adapter.md`), this skill may use the host's runtime capabilities as optional supplementary evidence:

- workspace port discovery, to locate endpoints and services exposed by the running application;
- managed terminals, to run targeted checks, builds, and runtime commands in the workspace terminal;
- the built-in browser, to observe rendered pages, navigate user flows, and capture UI state.

These capabilities are optional and best effort. When Orca is unavailable or a capability fails, perform the same verification with the available non-Orca means and continue; the host failure is non-fatal, but do not claim evidence that the failure prevented.

Orca runtime evidence remains bound by the rules in this skill:

- it never replaces targeted tests, builds, static analysis, or a discriminating automated check, and a passing runtime observation is evidence of the changed behavior only if it would fail without the change, or an equivalent control and the limitation are recorded;
- never fabricate runtime evidence: a port response, terminal output, browser render, or screenshot is evidence only of what it actually exercises, and technical verification and Orca observations never constitute human acceptance;
- keep control runs non-destructive and maintain clean worktree hygiene: obtain any "without the change" control from a separate clean worktree or scratch copy, never run destructive controls in the primary worktree, leave no temporary edits, and confirm the working tree returns to its previous state;
- run the final diff inspection as before; Orca runtime state, sidebar metadata, or browser state is not evidence about repository content.

Follow the adapter's environment-variable-only session detection; never probe Orca availability with bare `orca`, another Orca query, or an executable lookup. Use the adapter's executable-resolution rules, and take exact command and flag syntax only from the version-matched `orca-cli` guide; do not hardcode Orca commands or flags in this skill.

## Acceptance Criteria Status

Evaluate each acceptance criterion as:

- `SATISFIED`;
- `PARTIALLY_SATISFIED`;
- `NOT_SATISFIED`;
- `NOT_VERIFIED`.

Do not mark a criterion `SATISFIED` without evidence.

## Discriminating Evidence

A passing test is evidence of the changed behavior only if it would have failed without the change. A verification command that selects nothing, or the wrong tests, also passes.

For every acceptance criterion marked `SATISFIED`, keep an evidence map entry with:

- the criterion;
- the verification item (test name, command, or observation);
- the discriminating proof: how it was shown that the verification detects the behavior;
- the observed result, including what was selected (counts or names), not only "passed".

Prefer the strongest practical proof, in this order:

1. run the new or changed verification against the code without the change and show it failing for the expected reason, then show it passing with the change;
2. when the previous code cannot be run, use an equivalent control, such as a negative case or a before/after observation, and record the limitation.

Obtain the "without the change" run without destroying the executor's work: use a scratch copy or a separate worktree, or stash and restore with a check that the working tree is back to its previous state. Leave no temporary edits in the project.

Confirm the selection: verify that the command ran the tests it was meant to run.

Do not mark a criterion `SATISFIED` when the only evidence is a test that passes both with and without the change, unless the criterion is a preservation criterion (existing behavior must remain), in which case say so.

## Manual Acceptance Boundary

When the implementation plan identifies manual acceptance considerations:

- do not mark them as human-accepted merely because automated verification passed;
- record any runtime facts, setup details, URLs, test data, environment requirements, or limitations that will help a later manual acceptance plan;
- keep technical verification separate from human product acceptance.

The final manual procedure is owned by the `acceptance-test-plan` skill after implementation and technical review.

## Final Diff Inspection

Inspect the final diff for:

- accidental changes;
- unrelated formatting;
- debug code;
- dead temporary code;
- commented-out implementation;
- unexpected contract changes;
- error-handling regressions;
- scope expansion.

Ensure the result still matches the approved plan and task.

## Verification Failures

When verification fails, distinguish:

- failure caused by the new implementation;
- pre-existing failure;
- environment failure;
- unrelated failure.

Do not hide failures.

Correct failures caused by the implementation when within scope.

Document unrelated or pre-existing failures with evidence.

## Incomplete Verification

When verification cannot be completed because of:

- environment;
- dependencies;
- unavailable services;
- permissions;
- missing test data;

report:

- what could not be verified;
- why;
- what evidence is available;
- the remaining risk.

Do not imply full verification.

## Shared Execution Report

When verification contributes to a persistent execution report, use the Personal AI Toolkit execution template.

The report should capture:

- verification performed;
- results;
- acceptance criteria status;
- manual validation notes when useful;
- limitations;
- failures;
- remaining risks.

## Completion

Technical verification is complete when:

- changed behavior has credible evidence;
- acceptance criteria have been evaluated;
- each criterion marked `SATISFIED` has an evidence map entry with discriminating proof, or a documented limitation;
- targeted or equivalent verification succeeded where applicable;
- relevant regressions were considered;
- build or static checks were run when appropriate;
- final diff was inspected;
- limitations were documented.

This completion state does not claim that human acceptance has occurred.

## Guardrails

Do not:

- treat compilation as sufficient verification;
- fabricate passing tests;
- hide failures;
- blame unrelated failures without evidence;
- perform destructive verification without justification;
- fabricate runtime evidence;
- mark acceptance criteria satisfied only because implementation intent appears correct;
- accept a test as evidence of changed behavior when it also passes without the change;
- accept a verification command without confirming which tests it actually ran;
- claim manual acceptance occurred without a human performing it;
- duplicate or hardcode the canonical shared execution template when it is accessible.

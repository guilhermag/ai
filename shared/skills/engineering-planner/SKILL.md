---
name: engineering-planner
description: Create a concrete implementation plan for a software task after the relevant existing behavior and constraints have been investigated. Use when investigation is sufficient, the expected behavior is clear, and another agent must execute the change with minimal rediscovery.
---

# Engineering Planner

Use this skill when the relevant software behavior has already been sufficiently investigated and an implementation plan is needed.

## Goal

Produce an implementation plan that another coding agent can execute with minimal rediscovery.

The plan should also identify which delivered behaviors may require human acceptance validation after implementation without prematurely writing the full manual test procedure.

## Preconditions

Before planning:

- understand the relevant existing behavior;
- verify important assumptions against repository evidence;
- identify the applicable project knowledge;
- understand the requested outcome.

If these conditions are not met, investigate before planning.

## Shared Template

When a persistent implementation plan artifact is required, use the canonical shared plan template.

Resolve the Personal AI Toolkit according to the global engineering rules.

From the toolkit defaults, use:

`templates.plan`

Treat the resolved shared template as authoritative for artifact structure.

If the toolkit configuration or plan template cannot be accessed, report the configuration problem explicitly instead of silently inventing another persistent plan format.

## Plan Content

When the canonical shared template is available, its structure is authoritative.

The sections below define the semantic information that a good implementation plan must contain, regardless of future template formatting changes.

### Goal

What must be achieved.

### Current Behavior

What the system currently does.

### Expected Behavior

What it should do after the change.

### Evidence

The evidence supporting the plan.

### Root Cause

For bugs, the proven or best-supported cause.

### Scope

What should change.

### Out of Scope

What must not be changed as part of the task.

### Existing Behavior to Preserve

Behavior outside the requested change that must keep working as it does today. For every contract the change consumes or modifies, record the semantics that must still hold, not only its names and types: the success and failure outcomes (such as resolve versus reject, or a return value versus a raised error), the error shape, and the side effects.

### Files Likely Affected

Known or likely areas of the repository involved.

### Implementation Steps

A concrete ordered sequence of changes.

### Test Plan

How the implementation should be verified technically.

This may include:

- automated tests;
- build;
- static analysis;
- runtime checks;
- integration verification;
- regression verification.

Also identify the three to five most likely implicit edge cases, error conditions, or failure modes outside the happy path relevant to the task, and ensure each critical scenario has a corresponding verification item. See Impact and Verification Coverage Check.

Do not use this section as a substitute for the final human acceptance procedure.

### Manual Acceptance Strategy

When the task produces user-visible, operational, integration, or business behavior, identify what should be manually validated after implementation.

Do not create the full manual test procedure during planning.

Record only:

- behaviors requiring manual confirmation;
- relevant actor or perspective;
- important preconditions;
- observable expected outcomes;
- scenarios that automated verification may not fully cover.

When manual validation clearly provides no additional value, state that explicitly.

The final executable manual validation procedure should be produced after implementation using the `acceptance-test-plan` skill.

### Acceptance Criteria

Observable conditions that determine completion.

### Verification Mapping

How each acceptance criterion will be demonstrated, and whether it can be demonstrated in the executor's environment. See Impact and Verification Coverage Check.

### Impact on Existing Tests

The existing tests and fixtures that encode behavior this plan changes, and what the plan does to each. See Impact and Verification Coverage Check.

### Risks

Regression risks, uncertainty, or sensitive areas.

### Assumptions

Any remaining assumptions the executor must verify.

## Impact and Verification Coverage Check

Run this check before the plan is handed to independent review. Its purpose is to remove, at planning time, the defects that independent review otherwise finds one cycle at a time: a plan that silently contradicts an existing test, a verification command that does not run the tests it claims to cover, and acceptance criteria that cannot be demonstrated where the executor works.

Base every item on repository evidence. Do not rely on memory or on naming intuition.

### Impact on existing tests

1. For each behavior the plan changes, locate the existing tests and fixtures that encode the current behavior. Search by changed symbols, changed outputs, changed states, and changed configuration values.
2. Classify each one:
   - `PRESERVED`: the plan keeps its assertion true;
   - `INTENTIONALLY_CHANGED`: the plan reverses or alters the asserted contract on purpose;
   - `UNDETERMINED`: it cannot be classified without further reading or running.
3. Name every `INTENTIONALLY_CHANGED` test in `Impact on Existing Tests` with the old contract, the new contract, and the reason. Give each one an explicit update step in `Implementation Steps`.
4. Resolve every `UNDETERMINED` test before handoff, or record it as an explicit risk.
5. Do not state or imply "no regressions expected" while an `INTENTIONALLY_CHANGED` or `UNDETERMINED` test is unaccounted for.

### Verification coverage

1. Confirm that each command in the Test Plan actually selects the tests it claims to cover. List or collect the selected tests (a dry-run or collect-only mode, when the tooling has one) and record the observed result. Filters based on name patterns are fragile; prefer explicit paths or identifiers.
2. Confirm that the selected tests currently pass on the unmodified repository, or record which ones already fail so the executor and reviewers can tell pre-existing failures apart.
3. Fill `Verification Mapping` with one row per acceptance criterion: the criterion, the verification item (test, command, or observation), and whether it is demonstrable in the executor's environment (`YES`, or `NO` with the reason: missing service, data, credential, runtime, or access).
4. A criterion that is not demonstrable in the executor's environment must be rewritten, split, or explicitly marked as requiring verification by someone with access. Do not leave it as an automated criterion.
5. By default, gate every suite run on zero failures as the runner reports them (such as exit code 0, an `ok` result, or `fail 0` and `cancelled 0` in the summary) or, when item 2 recorded pre-existing failures, on no failures beyond those; do not gate on a fixed total test count, because counts change legitimately when tests are added, removed, or skipped. Record the observed count as context only; assert a specific count only when the count itself is the behavior under test.

### Implicit failure modes

List the three to five most relevant implicit edge cases, error conditions, or failure modes outside the happy path, such as concurrent state, rollback paths, partial mocks or stubs, and contract boundaries. Base the list on repository evidence rather than on a generic checklist, and confirm that every critical scenario has a verification item in `Test Plan` or is recorded as a limitation in `Risks`.

If the check cannot be completed with the available access, say so in `Assumptions` or `Risks` instead of omitting it.

## Planning Rules

Prefer the smallest correct solution.

Do not add refactors or architecture changes without a concrete reason.

Do not create implementation steps unsupported by the investigation.

Plans should be detailed enough to execute, but should not prescribe trivial line-by-line edits unless necessary.

Do not hide uncertainty.

Manual acceptance considerations must remain outcome-focused during planning.

Do not prematurely encode detailed click-by-click procedures that may become stale after refinement or implementation.

## Guardrails

Do not:

- duplicate or hardcode the canonical shared template structure when the template is accessible;
- create manual validation scenarios merely for completeness;
- treat the manual acceptance strategy as authorization to execute tests or modify the implementation;
- state or imply that no regressions are expected while a test that encodes the changed behavior is unaccounted for;
- list a verification command whose selection of the affected tests was not confirmed.

Treat the resolved shared template as authoritative for artifact structure and this skill as authoritative for procedure, semantics, and quality requirements.

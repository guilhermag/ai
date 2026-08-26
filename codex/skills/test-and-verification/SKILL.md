---
name: test-and-verification
description: Verify a software implementation using evidence appropriate to the task, including targeted tests, regression checks, builds, static analysis, runtime validation, and final diff inspection.
---

# Test and Verification

Use this skill before considering software implementation complete.

## Goal

Produce credible evidence that the implementation satisfies the requested behavior and has not introduced relevant regressions.

Verification should match the risk and nature of the change.

Do not treat code inspection alone as sufficient when stronger verification is reasonably available.

## Verification Strategy

Before final verification:

1. Understand the requested outcome.

2. Read the acceptance criteria.

3. Identify the behavior changed by the implementation.

4. Identify the most appropriate available verification methods.

5. Prioritize verification that directly exercises the changed behavior.

## Bugs

When fixing a bug, prefer this sequence when practical:

1. reproduce or demonstrate the incorrect behavior;
2. identify how the defect can be verified;
3. implement the correction;
4. verify that the incorrect behavior no longer occurs;
5. run relevant regression checks.

When automated reproduction is not practical, use the strongest available alternative evidence and document the limitation.

## Features

For new or changed functionality:

1. map acceptance criteria to observable behavior;
2. verify each relevant behavior;
3. exercise important edge cases;
4. run relevant regression checks.

Do not rely only on compilation success for behavioral requirements.

## Targeted Tests

Run the smallest relevant tests that directly exercise the changed behavior first.

Examples may include:

- unit tests;
- component tests;
- integration tests;
- API tests;
- repository tests;
- UI tests.

Prefer targeted feedback before running broader verification.

## Regression Verification

After targeted verification succeeds, run the relevant broader regression suite when practical.

The appropriate scope depends on:

- change size;
- affected architecture;
- shared components;
- data access;
- public contracts;
- regression risk.

Do not run unrelated expensive test suites without a reason.

## Build Verification

When the project has an appropriate build command, run it when useful to validate:

- compilation;
- packaging;
- dependency resolution;
- generated sources;
- configuration;
- static checks integrated into the build.

A successful build is evidence, but not proof that behavioral requirements are satisfied.

## Static Analysis

Use relevant available static verification such as:

- compiler diagnostics;
- linters;
- type checking;
- static analyzers;
- formatting validation.

Do not treat stylistic warnings unrelated to the task as blocking unless project rules require it.

## Runtime Verification

When appropriate and available, verify behavior through:

- application execution;
- endpoint calls;
- command execution;
- database observation;
- logs;
- UI behavior;
- integration behavior.

Use runtime verification when automated tests cannot adequately demonstrate the changed behavior.

## Acceptance Criteria Verification

Evaluate each acceptance criterion individually.

Classify each as:

- `SATISFIED`
- `PARTIALLY_SATISFIED`
- `NOT_SATISFIED`
- `NOT_VERIFIED`

Do not classify an acceptance criterion as `SATISFIED` without supporting evidence.

## Final Diff Inspection

Before declaring implementation complete:

1. inspect the final diff;

2. verify that all changed files are justified by the task;

3. look for:
   - accidental changes;
   - unrelated formatting;
   - debug code;
   - dead code;
   - temporary workarounds;
   - commented-out code;
   - unintended contract changes;
   - incomplete error handling;

4. confirm that the diff still matches the approved plan and scope.

## Verification Failures

If verification fails:

1. determine whether the failure is caused by the implementation;

2. distinguish:
   - new failure caused by the change;
   - pre-existing failure;
   - environment or infrastructure failure;
   - unrelated failure;

3. do not hide failing verification;

4. correct implementation-caused failures before completion when within scope;

5. document unrelated or pre-existing failures clearly.

## Incomplete Verification

When required verification cannot be performed because of:

- unavailable environment;
- missing dependency;
- inaccessible service;
- permissions;
- broken external infrastructure;
- unavailable test data;

report:

- what could not be verified;
- why;
- what evidence was still obtained;
- what risk remains.

Do not imply full verification when it was not performed.

## Shared Execution Report

When a persistent execution artifact is required, use the canonical shared execution template.

Resolve the Personal AI Toolkit according to the global Codex instructions.

From the toolkit defaults, use:

`templates.execution`

Treat the resolved shared template as authoritative for artifact structure.

If the toolkit configuration or execution template cannot be accessed, report the configuration problem explicitly instead of silently inventing another persistent execution format.

## Verification Report Content

When the canonical shared template is available, its structure is authoritative.

Verification information should include:

- tests executed;
- build or analysis commands executed;
- results;
- acceptance criteria status;
- verification limitations;
- relevant failures;
- remaining risks.

## Completion Criteria

Verification is sufficient when:

- the changed behavior has credible supporting evidence;
- acceptance criteria have been evaluated;
- relevant targeted tests or equivalent validation succeeded;
- relevant regressions were checked;
- the build or other required project checks succeeded when applicable;
- the final diff has been inspected;
- verification limitations are explicitly documented.

## Guardrails

Do not:

- mark work complete solely because code compiles;
- claim tests passed when they were not executed;
- hide verification failures;
- treat unrelated existing failures as implementation failures without evidence;
- run destructive verification without explicit justification;
- fabricate runtime evidence;
- mark acceptance criteria satisfied based only on implementation intent;
- hardcode or duplicate the canonical shared execution template when it is accessible.

Treat the shared execution template as authoritative for artifact structure and this skill as authoritative for verification procedure, semantics, and quality.

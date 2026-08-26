---
name: review-approved-plan
description: Independently review an implementation plan against the current repository, investigation, project knowledge, contracts, data semantics, configuration, acceptance criteria, and testability without modifying source code.
---

# Review Approved Plan

Use this skill after an implementation plan has been prepared and before implementation begins.

## Goal

Determine whether the plan is executable, complete, internally consistent, and sufficiently grounded in the current repository state.

The purpose is to detect planning gaps before implementation becomes expensive.

This skill performs review only.

It must not modify project source code or execute the implementation.

## Inputs

Relevant inputs may include:

- original task description;
- `investigation.md`;
- `plan.md`;
- project knowledge;
- repository source code;
- tests;
- API contracts;
- data models;
- database schema or mappings;
- configuration;
- runtime evidence.

## Task Artifact Resolution

When reviewing a task prepared through the Personal AI Toolkit:

1. Resolve the Personal AI Toolkit according to the global Codex instructions.

2. Read the workspace configuration from toolkit defaults.

3. Determine the current project name from the repository root directory unless explicitly provided.

4. Determine the task identifier from the user request.

5. Resolve the task artifact directory using the workspace paths defined in toolkit defaults.

6. Read:
   - `plan.md`;
   - `investigation.md` when available.

Do not limit task artifact discovery to the current repository workspace.

Do not search the filesystem broadly for task artifacts.

## Review Procedure

1. Read the task description.

2. Read the investigation artifact when available.

3. Read the implementation plan completely.

4. Identify:
   - requested outcome;
   - implementation status;
   - current behavior;
   - expected behavior;
   - scope;
   - out of scope;
   - affected areas;
   - implementation steps;
   - test plan;
   - acceptance criteria;
   - risks;
   - assumptions.

5. Inspect the repository areas referenced by the plan.

6. Validate whether the plan correctly reflects the current repository structure.

7. Look for missing or incorrect assumptions involving:
   - files;
   - modules;
   - interfaces;
   - models;
   - API contracts;
   - DTOs;
   - serialization;
   - mappings;
   - database values;
   - configuration;
   - environments;
   - data semantics;
   - persistence;
   - integrations;
   - tests.

8. Determine whether the planned implementation is sufficiently explicit for safe execution.

9. Determine whether any requirement remains semantically ambiguous.

10. Evaluate whether the proposed test plan can actually demonstrate the acceptance criteria.

11. Do not implement or modify files.

## Review Dimensions

### Repository Accuracy

Check whether:

- referenced files exist;
- expected components exist;
- the described execution flow matches reality;
- required files or layers are missing from the plan.

### Contract Completeness

Check whether planned changes account for relevant:

- models;
- types;
- interfaces;
- API schemas;
- DTOs;
- serialization;
- frontend contracts;
- backend contracts.

### Data Semantics

Check whether values and meanings are correctly mapped across layers.

Look for:

- enum/value differences;
- naming mismatches;
- aggregation ambiguity;
- dimension ambiguity;
- units;
- nullability;
- status mappings;
- source-of-truth confusion.

### Configuration

Check whether all relevant environments or configuration variants are covered.

Examples:

- development;
- production;
- test;
- mock services;
- environment-specific endpoints.

### Auditability and Provenance

When the task depends on auditability, traceability, or provenance, verify that the plan identifies the actual persisted evidence required to support the UI or output.

Do not assume catalog metadata is equivalent to persisted execution evidence.

### Scope

Check whether:

- necessary work is missing;
- unrelated work was added;
- optional improvements are being treated as requirements.

### Acceptance Criteria

Check whether each criterion:

- is observable;
- is testable;
- maps to the requested outcome;
- is sufficiently specific.

### Testability

Check whether the proposed verification can prove:

- correct behavior;
- important edge cases;
- relevant contracts;
- regressions.

## Findings

Every material finding should include:

- issue;
- repository evidence;
- why it matters;
- whether it blocks literal execution;
- recommended planning refinement.

Clearly distinguish:

- confirmed planning gap;
- credible risk;
- optional improvement.

Do not manufacture findings for completeness.

## Verdict

Finish with exactly one of:

### PLAN_APPROVED

Use when:

- the plan is sufficiently complete;
- material assumptions match the repository;
- important contracts and data semantics are covered;
- acceptance criteria are usable;
- no blocking ambiguity remains.

### PLAN_REFINEMENT_REQUIRED

Use when:

- required files or contracts are missing;
- material assumptions are incorrect;
- important semantics remain ambiguous;
- the test plan cannot establish correctness;
- execution would require the coding agent to make material design decisions not already covered by the plan.

### NEEDS_MORE_INVESTIGATION

Use when the repository evidence is insufficient to reliably review the plan.

## Guardrails

Do not:

- modify project source code;
- implement any plan step;
- update dependencies;
- edit the plan directly;
- broaden the task scope for stylistic reasons;
- demand architectural redesign when a correct minimal solution exists;
- treat optional improvements as blocking findings;
- interpret artifact approval as implementation authorization.

The output of this skill is review feedback for the plan owner.

It is not implementation authorization.

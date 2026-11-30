---
name: diff-reviewer
description: Review a software implementation against its task, approved plan, acceptance criteria, project knowledge, tests, and resulting code diff. Use when implementation is complete and an independent technical review is needed before declaring the task done or requesting corrections.
---

# Diff Reviewer

Use this skill after implementation work has been completed and a review is needed before considering the task done.

## Goal

Determine whether the implementation correctly satisfies the requested task and approved plan without introducing unnecessary changes or avoidable regression risk.

The review should be evidence-based and focused on correctness rather than style preference.

## Inputs

Use the available relevant inputs, which may include:

- original task description;
- investigation findings;
- approved implementation plan;
- acceptance criteria;
- execution report;
- project knowledge;
- source code;
- git diff;
- tests;
- build output;
- static analysis results;
- runtime evidence.

Do not assume an implementation is correct merely because the executor reports success.

For a Personal AI Toolkit task, resolve the Personal AI Toolkit according to the global agent instructions (`GEMINI.md` for Antigravity, `AGENTS.md` for Codex, `CLAUDE.md` for Claude Code) to obtain `toolkit_root` and read `<toolkit_root>/config/defaults.yaml`. Resolve `workspaces.task_root` relative to `toolkit_root`, replacing `PROJECT_NAME` with the current repository root directory name unless explicitly provided and `TASK_NAME` with the explicit task identifier or stable task slug. Read available inputs through `artifacts.investigation`, `artifacts.plan`, and `artifacts.execution`, plus the previous `artifacts.review` when re-reviewing. Do not search the filesystem broadly for task artifacts.

Standalone reviews may use the supplied task description and diff without a formal toolkit task directory.

## Shared Template

When a persistent review artifact is required, use the canonical shared review template.

Resolve the Personal AI Toolkit according to the global engineering rules.

From the toolkit defaults, use:

`templates.review`

Treat the resolved shared template as authoritative for artifact structure.

For a toolkit task, persist the review using `artifacts.review` in the task directory resolved from `workspaces.task_root`, not in the project repository unless explicitly requested. A standalone review does not require creating a toolkit task or persistent artifact unless requested.

If the toolkit configuration or review template cannot be accessed, report the configuration problem explicitly instead of silently inventing another persistent review format.

## Review Priorities

Review in this order:

1. correctness;
2. task and plan compliance;
3. acceptance criteria;
4. regression risk;
5. scope control;
6. verification quality;
7. maintainability concerns directly introduced by the change.

Do not prioritize cosmetic preferences over functional correctness.

## Implementation Deviations

A deviation from the approved plan is not automatically a defect.

When the implementation differs from the plan:

1. determine whether the deviation was necessary because of repository reality;
2. verify whether the resulting behavior still satisfies the requested outcome;
3. verify whether acceptance criteria remain satisfied;
4. verify whether scope and regression risk remain controlled;
5. determine whether the deviation introduced an unsupported design decision.

Classify the deviation as a finding only when it materially affects:

- correctness;
- acceptance criteria;
- scope;
- contracts;
- regression risk;
- safety;
- maintainability directly introduced by the task.

Do not reject a correct implementation merely because it differs from the literal plan when the deviation is justified and evidence-supported.

## Procedure

1. Understand the requested outcome.
2. Read the approved plan when one exists.
3. Inspect the resulting diff.
4. Verify that each material implementation change is justified by the task or plan.
5. Compare the implementation against the acceptance criteria.
6. Inspect relevant tests and verification evidence.
7. Check whether any implementation assumptions differ from the investigated repository behavior.
8. Look for regressions or unintended behavioral changes.
9. Identify scope expansion or unrelated modifications.
10. Determine manual acceptance readiness when the task contains meaningful user, operator, integration, or business-facing behavior.
11. Produce a clear verdict.

## Review Dimensions

### Plan Compliance

Check whether the implementation follows the approved plan.

If the implementation deviates from the plan, determine:

- what changed;
- why it changed;
- whether the deviation was necessary;
- whether it introduces new risk.

A deviation is not automatically wrong, but unexplained deviations should be treated cautiously.

### Acceptance Criteria

Evaluate each acceptance criterion individually.

Classify each as:

- satisfied;
- partially satisfied;
- not satisfied;
- not verifiable with available evidence.

Do not infer satisfaction without evidence.

### Scope Compliance

Look for changes unrelated to the requested task.

Examples include:

- unrelated refactors;
- unrelated renames;
- formatting changes outside the affected area;
- unnecessary modernization;
- new abstractions unrelated to the task;
- changes to public contracts without need.

### Correctness

Inspect the implementation for logical errors.

Consider relevant issues such as:

- null handling;
- edge cases;
- error handling;
- incorrect branching;
- incorrect state transitions;
- incorrect assumptions;
- missing validation;
- incorrect data transformations.

### API and Contract Safety

Check whether the change unintentionally modifies:

- API contracts;
- DTO structures;
- serialization behavior;
- endpoint behavior;
- method contracts;
- public interfaces.

### Persistence and Data Access

When relevant, inspect:

- queries;
- entity mappings;
- transaction boundaries;
- persistence ordering;
- lazy/eager behavior;
- cascading;
- database constraints;
- migration requirements.

### Concurrency and State

When relevant, inspect:

- race conditions;
- shared mutable state;
- locking;
- ordering assumptions;
- idempotency;
- retries.

### Security

When relevant, inspect:

- authentication;
- authorization;
- validation;
- sensitive data exposure;
- trust boundaries.

### Verification Quality

Check whether the implementation was meaningfully verified.

Relevant evidence may include:

- targeted tests;
- regression tests;
- build;
- static analysis;
- runtime verification;
- inspection of generated output.

A passing test suite is not sufficient if the tests do not cover the changed behavior.

### Manual Acceptance Readiness

Determine whether technical review is sufficient to hand the implementation to a human for functional validation.

Classify the readiness as:

- `READY_FOR_MANUAL_ACCEPTANCE`;
- `MANUAL_ACCEPTANCE_NOT_NEEDED`;
- `NOT_READY_FOR_MANUAL_ACCEPTANCE`.

Use `READY_FOR_MANUAL_ACCEPTANCE` when:

- the implementation is technically acceptable;
- no blocking finding remains;
- manual observation can provide meaningful additional confidence.

Use `MANUAL_ACCEPTANCE_NOT_NEEDED` when:

- the change is sufficiently verified technically;
- there is no meaningful user, operator, integration, or business-facing scenario to validate manually.

Use `NOT_READY_FOR_MANUAL_ACCEPTANCE` when technical defects or missing verification still block acceptance.

This classification does not replace the final review verdict.

It also does not mean that manual acceptance has already been performed.

### Workarounds

Look for changes that suppress symptoms without addressing the demonstrated cause.

Examples:

- catch-and-ignore behavior;
- duplicated conditional logic;
- bypassing validation;
- disabling behavior;
- forcing default values without understanding the source problem.

## Evidence Expectations

Every material review finding should reference concrete evidence when practical.

Useful references include:

- changed files;
- functions or methods;
- tests;
- configuration;
- relevant project knowledge;
- execution report statements;
- build or test output.

Do not fabricate defects.

Do not report theoretical risks as confirmed bugs.

Clearly distinguish:

- confirmed issue;
- credible risk;
- optional improvement.

## Severity

### Blocking

The implementation should not be accepted until resolved.

### Important

Should normally be addressed, but may not invalidate the entire implementation.

### Non-Blocking

Optional improvement that does not prevent approval.

Avoid filling the review with low-value style comments.

## Review Content

When the canonical shared review template is available, its structure is authoritative.

The requirements below define the semantic content and verdict behavior expected from the review.

Record `Model / Effort` only with the model and effort level actually known in the session; omit the field or mark it as not informed when unknown, and never guess the model name.

### Summary

A concise assessment of the implementation.

### Acceptance Criteria

For each criterion:

- status;
- evidence;
- notes when necessary.

### Findings

For each issue:

- severity;
- problem;
- evidence;
- impact;
- recommended correction.

### Scope Review

State whether unrelated changes were found.

### Verification Review

State what verification was performed and whether it adequately supports the implementation.

### Manual Acceptance Readiness

State whether manual validation is recommended and whether the implementation is technically ready for it.

Do not generate the full manual procedure here.

### Remaining Risks

List meaningful remaining risks or uncertainty.

### Verdict

Use exactly one of:

APPROVED

or

CHANGES_REQUIRED

## Verdict Rules

Use `APPROVED` when:

- the requested behavior is correctly implemented;
- acceptance criteria are satisfied;
- no blocking issue remains;
- verification is adequate for the risk of the change.

Use `CHANGES_REQUIRED` when:

- behavior is incorrect;
- acceptance criteria are materially unmet;
- a blocking regression or risk exists;
- required verification is missing to the point that correctness cannot reasonably be established.

Do not use `CHANGES_REQUIRED` for cosmetic preferences alone.

Manual acceptance being recommended does not prevent `APPROVED`.

`APPROVED` means technically ready; it does not claim the human acceptance procedure has already been completed.

## Guardrails

Do not:

- rewrite the implementation during review unless explicitly asked;
- expand the task scope;
- demand unrelated refactors;
- treat personal style preferences as defects;
- reject a correct minimal implementation because a larger redesign would be cleaner;
- fabricate issues to make the review appear thorough;
- repeat findings already covered by a more fundamental issue;
- generate the complete manual acceptance procedure during technical review;
- duplicate or hardcode the canonical shared template structure when the template is accessible.

Treat the resolved shared template as authoritative for artifact structure and this skill as authoritative for procedure, semantics, and quality requirements.

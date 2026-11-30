---
name: review-approved-plan
description: Independently review an implementation plan against the current repository, investigation, authoritative project knowledge, contracts, data semantics, configuration, acceptance criteria, and testability without modifying source code. Use when a plan is ready for review and before implementation begins, to catch material gaps early.
---

# Review Approved Plan

Use this skill after an implementation plan has been prepared and before implementation begins.

## Goal

Determine whether the plan is executable, complete enough, internally consistent, and sufficiently grounded in the current repository and authoritative project context.

The purpose is to detect material planning gaps before implementation becomes expensive.

This skill performs review only.

It must not modify project source code or execute the implementation.

## Inputs

Relevant inputs may include:

- original task description;
- `investigation.md`;
- `plan.md`;
- previous `plan-review.md`;
- project knowledge;
- architecture documents;
- repository rules;
- public contracts;
- repository source code;
- tests;
- API contracts;
- data models;
- database schema or mappings;
- configuration;
- runtime evidence.

## Task Artifact Resolution

When reviewing a task prepared through the Personal AI Toolkit:

1. Resolve the Personal AI Toolkit according to the global agent instructions (`GEMINI.md` for Antigravity, `AGENTS.md` for Codex, `CLAUDE.md` for Claude Code).
2. Read `<toolkit_root>/config/defaults.yaml`.
3. Resolve the task directory from `workspaces.task_root`.
4. Replace `PROJECT_NAME` and `TASK_NAME` using the current project and task identifiers.
5. Read:
   - the artifact configured as `artifacts.plan`;
   - `artifacts.investigation` when available;
   - `artifacts.plan_review` when available.
6. Resolve the canonical review template from `templates.plan_review`.

Do not search the filesystem broadly for task artifacts.

## Review Mode

Determine the review mode before reviewing.

### INITIAL_REVIEW

Use when no previous independent plan review has completed for the current review basis.

Perform one broad review of the plan against all currently available authoritative inputs.

### REFINEMENT_REVALIDATION

Use when:

- a previous review returned `PLAN_REFINEMENT_REQUIRED`;
- the plan owner refined the plan;
- the review basis has not materially changed.

In this mode, do not restart a general open-ended review.

Re-evaluate:

1. the previously reported material findings;
2. the changes made to resolve them;
3. material contradictions directly introduced or exposed by those changes.

### REVIEW_SCOPE_CHANGED

Use when the basis of review materially changed after the previous review.

Examples:

- new architecture documentation;
- new product requirements;
- new acceptance criteria;
- new public contracts;
- significant repository changes;
- newly identified authoritative project rules.

When this occurs:

1. state which new authoritative input changed the review basis;
2. record `REVIEW_SCOPE_CHANGED` in `plan-review.md`;
3. restart a full review under the expanded basis.

Do not silently turn a focused revalidation into another full review.

## Initial Review Completeness

During `INITIAL_REVIEW`, make a serious effort to raise together the material issues that are discoverable from the current review basis.

Before producing the verdict, consider all currently available authoritative inputs relevant to the task:

- task description;
- investigation;
- implementation plan;
- project knowledge;
- architecture documents;
- repository rules;
- public contracts;
- relevant source code;
- tests and configuration.

Do not intentionally defer discoverable material concerns to later cycles.

The goal is not perfect prediction.

The goal is to avoid serially discovering obvious issues one review at a time.

## Review Procedure

1. Determine review mode.
2. Read the task description.
3. Read the investigation artifact when available.
4. Read the implementation plan completely.
5. Read relevant authoritative project knowledge and architecture documents that are already available or explicitly referenced.
6. Read the previous `plan-review.md` when in revalidation mode.
7. Identify:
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
8. Inspect repository areas necessary to validate the plan.
9. Validate whether the plan reflects repository reality and authoritative contracts.
10. Evaluate whether execution would require material design decisions not already resolved.
11. Evaluate whether verification can demonstrate the acceptance criteria.
12. Apply the New Finding Materiality Gate before introducing any new blocking finding.
13. Persist or update `plan-review.md`.
14. Do not implement or modify project source files.

## Review Dimensions

### Repository Accuracy

Check whether:

- referenced files exist;
- expected components exist;
- described execution flow matches reality;
- required files or layers are missing from the plan.

### Architecture and Authority

When authoritative architecture or project contracts exist, verify that the plan does not claim guarantees that contradict them.

Distinguish between:

- a minimal/transitional implementation;
- a stable product/public contract.

Do not force a broader architecture when the task explicitly asks for a narrower transitional solution and that solution satisfies the stated acceptance criteria.

### Contract Completeness

Check relevant:

- models;
- types;
- interfaces;
- API schemas;
- DTOs;
- serialization;
- frontend contracts;
- backend contracts.

### Data Semantics

Check:

- enum/value differences;
- naming mismatches;
- aggregation ambiguity;
- dimension ambiguity;
- units;
- nullability;
- status mappings;
- source-of-truth confusion.

### Configuration

Check relevant development, production, test, mock, and environment-specific variants.

### Auditability and Provenance

When the task depends on auditability, traceability, or provenance, verify that the plan identifies actual persisted evidence.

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

## New Finding Materiality Gate

A reviewer may discover a new issue during revalidation.

A new issue may block approval only when at least one of the following is true:

1. **Correctness:** literal execution of the refined plan can produce incorrect behavior, runtime failure, data corruption, or materially wrong output.
2. **Acceptance:** the issue prevents a stated acceptance criterion or requested outcome from being satisfied or demonstrated.
3. **Contract:** the issue creates or preserves a material contradiction in a public/internal contract that the task explicitly promises to stabilize.
4. **Security or Safety:** the issue creates a meaningful security, privacy, data-integrity, authorization, or operational safety problem.
5. **Execution Decision:** the executor would still need to make a material product, domain, architecture, persistence, aggregation, or API decision that should belong in planning.
6. **Refinement Regression:** the issue was directly introduced or exposed by the refinement made to resolve a previous finding.
7. **New Authority:** the issue follows from authoritative requirements or documentation that became available only after the previous review.

If none applies, classify the observation as:

`NON_BLOCKING_OBSERVATION`

and do not return `PLAN_REFINEMENT_REQUIRED` because of it.

## Anti-Perfectionism Test

Before creating a new blocking finding, ask:

> If this point were left exactly as planned, could a competent executor implement the task safely and satisfy the stated outcome and acceptance criteria without making a new material design decision?

If the answer is **yes**, the point is normally non-blocking.

Examples that normally do not block:

- a cleaner abstraction exists;
- another naming scheme is preferable;
- more future-proof architecture is possible;
- additional edge cases could be tested but current evidence is adequate for the stated risk;
- documentation could be more polished;
- a future task could generalize the solution;
- the reviewer would personally choose a different design.

Do not confuse "could be better" with "not executable or not correct".

## Refinement Revalidation Boundary

During `REFINEMENT_REVALIDATION`:

- prioritize closure of previous blocking findings;
- verify the resolutions actually work against repository reality;
- check for contradictions introduced by the refinement;
- apply the New Finding Materiality Gate to any newly discovered issue.

Do not introduce a new finding merely because deeper inspection reveals an improvement that was already discoverable during the initial review.

A new finding is legitimate when it meets the materiality gate.

A non-blocking observation should not restart the refinement cycle.

## Convergence Policy

Default cycle:

1. one `INITIAL_REVIEW`;
2. one `refine-plan`;
3. one `REFINEMENT_REVALIDATION`.

If focused revalidation still finds a material blocker:

- return `NEEDS_MORE_INVESTIGATION` when evidence is insufficient;
- return `REVIEW_SCOPE_CHANGED` when new authoritative context changed the basis;
- return `PLAN_REFINEMENT_REQUIRED` only when the blocker is a direct unresolved prior finding, a refinement regression, or another issue that clearly passes the materiality gate.

Do not continue indefinite review/refinement ping-pong.

A plan does not need to be perfect.

It needs to be sufficiently correct, explicit, scoped, testable, and safe for execution.

## Findings

Every material finding should include:

- stable finding ID such as `PR-001`;
- issue;
- repository or authoritative evidence;
- why it matters;
- materiality-gate reason;
- whether it blocks literal execution;
- recommended planning refinement.

Clearly distinguish:

- `BLOCKING_FINDING`;
- `CREDIBLE_RISK`;
- `NON_BLOCKING_OBSERVATION`.

Do not manufacture findings for completeness.

## Persistent Plan Review Artifact

Use the canonical template configured as:

`templates.plan_review`

Persist or update the artifact configured as:

`artifacts.plan_review`

in the task directory.

The artifact should preserve:

- task;
- model and effort, when known in the session (optional; never guessed);
- review mode;
- review cycle;
- review basis;
- previous review reference;
- findings with stable IDs;
- finding closure status;
- new material findings;
- scope-change information;
- convergence status;
- verdict.

Stable finding IDs are important for focused revalidation.

## Verdict

Finish with exactly one of:

### PLAN_APPROVED

Use when:

- previous blockers are resolved;
- no new issue passes the blocking materiality gate;
- material assumptions match the repository and authoritative contracts;
- acceptance criteria are usable;
- the executor can proceed without material redesign.

Optional improvements and non-blocking observations do not prevent approval.

### PLAN_REFINEMENT_REQUIRED

Use when a material planning defect remains and it passes the New Finding Materiality Gate.

### NEEDS_MORE_INVESTIGATION

Use when evidence is insufficient to review or resolve a material issue safely.

### REVIEW_SCOPE_CHANGED

Use when new authoritative context materially changes the basis of review and a new full review is required.

## Guardrails

Do not:

- modify project source code;
- implement any plan step;
- update dependencies;
- edit the plan directly;
- broaden task scope for stylistic reasons;
- demand architectural redesign when a correct scoped solution satisfies the task;
- treat optional improvements as blocking findings;
- restart an open-ended review during focused revalidation without `REVIEW_SCOPE_CHANGED`;
- equate future-proofing with current correctness;
- interpret artifact approval as implementation authorization.

The output of this skill is review feedback for the plan owner.

It is not implementation authorization.

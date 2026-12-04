---
name: review-task
description: Review a completed implementation against its task, plan, acceptance criteria, verification evidence, and resulting diff. Use when an implementation is finished and needs an independent verdict on completeness, correctness, and regression risk before acceptance.
---

# Review Task

## Goal

Independently determine whether the implementation is ready for acceptance.

## Workflow

1. Identify the task.
2. Read available investigation, plan, execution report, and project knowledge.
3. Inspect the current diff and verification evidence.
4. Use `diff-reviewer`.
5. Persist `review.md` using the Personal AI Toolkit task-artifact configuration when appropriate.

When implementation deviations exist, use `diff-reviewer` to determine whether they are justified before treating them as defects.

## Task Artifact Resolution

Resolve the Personal AI Toolkit according to the global agent instructions (`GEMINI.md` for Antigravity, `AGENTS.md` for Codex, `CLAUDE.md` for Claude Code), then read `<toolkit_root>/config/defaults.yaml`.

Resolve `workspaces.task_root` relative to `toolkit_root`, replacing:

- `PROJECT_NAME` with the current repository root directory name unless explicitly provided;
- `TASK_NAME` with the explicit task identifier or stable task slug.

Read the available inputs from the resolved task directory using `artifacts.investigation`, `artifacts.plan`, and `artifacts.execution`. For a re-review, also read the previous review configured by `artifacts.review` when available.

Use `templates.review` from the same defaults as the canonical review structure. Persist the review to `artifacts.review` in the resolved task directory, not in the project repository unless explicitly requested.

Do not search the filesystem broadly for task artifacts. Report inaccessible required toolkit resources explicitly; do not invent replacement paths or formats.

## Review Convergence

The purpose of this workflow is to determine whether the implemented task is acceptable, not to restart planning or redesign the solution.

Focus on:

- correctness;
- approved plan compliance;
- acceptance criteria;
- regression risk;
- verification quality;
- unintended scope expansion.

Do not introduce new architectural preferences, alternative designs, or optional improvements unless they expose a concrete defect, unmet acceptance criterion, regression, or material risk.

A correct implementation should not be rejected merely because another implementation could be cleaner or more elegant.

## Re-Review After Corrections

When reviewing an implementation that was previously classified as `CHANGES_REQUIRED`, prioritize revalidation of the previously reported findings and the changes made to address them.

Do not restart an open-ended review by default.

Check for new issues only when they are materially introduced by the corrective changes or directly affect task correctness.

## Changes Required Threshold

Use `CHANGES_REQUIRED` only when at least one material issue exists, such as:

- incorrect behavior;
- an unmet acceptance criterion;
- a material deviation from the approved plan;
- a regression;
- an unsafe contract change;
- insufficient verification that prevents correctness from being established.

Do not use `CHANGES_REQUIRED` for:

- optional refactors;
- stylistic preferences;
- speculative future improvements;
- architecture cleanup outside the task;
- documentation polish that does not affect correctness.

## Post-Review Handoff

When the final verdict is `APPROVED`, determine whether the approved plan, execution report, or implementation indicates meaningful manual acceptance validation.

Do not generate the manual acceptance procedure inside this workflow.

When manual validation is useful, report that the task is ready for the `acceptance-test-plan` skill.

When manual validation is unnecessary, do not create artificial acceptance work.

Technical approval means the implementation is ready for manual acceptance validation when applicable.

It does not mean a human has already accepted the delivered behavior.

### Post-Approval Knowledge Consolidation (Advisory)

After technical approval, when the delivered change introduced or materially changed durable contracts, domain rules, architecture decisions, operational boundaries, or non-obvious traps, include a brief, strictly advisory plain-prose recommendation in the review response. The recommendation may suggest `repository-cartographer` in post-delivery consolidation mode as an optional follow-up that requires separate explicit authorization.

Skip this recommendation for routine bugfixes, cosmetic tweaks, purely internal local refactors, or changes already reflected in existing project documentation.

This handoff is advisory only. Do not invoke `repository-cartographer`, edit project documentation or source code, modify the structure of `shared/templates/review.md`, or introduce any new formal or all-caps state token.

This recommendation never authorizes repository edits and does not change the completion verdict.

## Completion

Finish exactly with:

`APPROVED`

or

`CHANGES_REQUIRED`

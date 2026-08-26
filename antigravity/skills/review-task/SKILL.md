---
name: review-task
description: Review a completed implementation against its task, plan, acceptance criteria, verification evidence, and resulting diff.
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

## Completion

Finish exactly with:

`APPROVED`

or

`CHANGES_REQUIRED`

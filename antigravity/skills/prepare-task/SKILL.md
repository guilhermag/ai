---
name: prepare-task
description: Orchestrate investigation and planning skills to determine the real implementation status of a software task and prepare an evidence-based plan for independent review before implementation. Use when a new non-trivial task needs the full discovery-to-plan pipeline rather than an isolated investigation or edit.
---

# Prepare Task

## Goal

Determine the real implementation status of the requested software task and, only when necessary, produce an evidence-based implementation plan suitable for independent review by a coding agent.

The workflow must not assume that implementation work is required merely because a task was provided.

The current repository state must be checked first.

This workflow prepares work.

It does not authorize or perform implementation.

## Implementation Status Check

Before creating an implementation plan, determine whether the requested behavior is already present in the current repository state.

1. Understand the requested outcome of the task.

2. Identify the relevant existing project knowledge or documentation intended for developers, AI agents, or development tools.

3. Inspect the relevant repository implementation.

4. Compare the requested behavior against the current implementation.

5. Classify the task as exactly one of:
   - `NOT_IMPLEMENTED`
   - `PARTIALLY_IMPLEMENTED`
   - `ALREADY_IMPLEMENTED`
   - `IMPLEMENTED_DIFFERENTLY`
   - `UNDETERMINED`

6. Support the classification with concrete repository evidence whenever practical.

### Classification Meaning

#### NOT_IMPLEMENTED

The requested behavior is not present in the current repository state.

Proceed with investigation and planning.

#### PARTIALLY_IMPLEMENTED

Part of the requested behavior already exists, but one or more required behaviors are still missing or incorrect.

Do not plan work that is already implemented correctly.

Prepare a plan only for the remaining required work.

#### ALREADY_IMPLEMENTED

The requested behavior is already present and satisfies the task outcome.

Do not create an implementation plan.

Instead:

- explain where the behavior is implemented;
- provide evidence;
- describe the relevant execution flow when useful;
- identify any discrepancy between the task description and the current repository state.

#### IMPLEMENTED_DIFFERENTLY

The requested outcome appears to be implemented, but the implementation differs materially from what the task description appears to expect.

Determine whether the existing implementation actually satisfies the requested outcome.

If it does, do not create unnecessary implementation work.

If it does not, plan only the required correction.

#### UNDETERMINED

Available evidence is insufficient to determine whether the task is implemented.

Investigate further before planning.

Do not create a speculative implementation plan.

## Workflow

1. Identify the task and current repository.

2. Determine the requested outcome.

3. Locate and read the project's existing knowledge or documentation intended for developers, AI agents, or development tools.

4. Perform the Implementation Status Check.

5. If the task is classified as `ALREADY_IMPLEMENTED`:
   - stop planning;
   - report the classification;
   - provide supporting evidence;
   - explain how the current implementation satisfies the requested outcome;
   - identify any mismatch between the task description and the repository state;
   - finish with `ALREADY_SATISFIED`.

6. If the task is classified as `IMPLEMENTED_DIFFERENTLY`:
   - determine whether the existing behavior satisfies the requested outcome;
   - if it does, stop planning and finish with `ALREADY_SATISFIED`;
   - if it does not, continue only for the missing or incorrect behavior.

7. If the task is classified as `PARTIALLY_IMPLEMENTED`:
   - clearly identify what already exists;
   - clearly identify what remains missing or incorrect;
   - continue only for the remaining required work.

8. If the task is classified as `UNDETERMINED`:
   - investigate further before planning;
   - do not proceed while material uncertainty prevents reliable planning.

9. Use the `prove-before-plan` skill to investigate the relevant existing behavior and remaining required work.

10. If a persistent investigation artifact is useful, use the `investigation-report` skill.

11. Confirm that:
    - the relevant current behavior is understood;
    - the implementation status classification remains valid;
    - important assumptions have been verified;
    - remaining uncertainty is explicitly documented.

12. Use the `engineering-planner` skill only for work that is genuinely still required.

13. Persist the resulting plan using the Personal AI Toolkit task-artifact configuration.

14. Finish preparation with the plan ready for independent plan review, explicitly reporting the resolved task name (`TASK_NAME`) when task artifacts were persisted.

## Planning Rules

When planning is required:

- plan only the remaining required work;
- do not recreate behavior that already exists correctly;
- do not invent implementation work merely to produce a plan;
- prefer the smallest correct solution;
- avoid unrelated refactors;
- preserve existing behavior outside the requested scope;
- base implementation steps on verified repository evidence;
- explicitly document any remaining assumptions;
- identify ambiguities that the execution agent must not resolve silently.

## Handoff Readiness

Before producing a plan for independent review, verify that the plan answers:

- What behavior is still missing or incorrect?
- What behavior already exists and must be preserved?
- Why is a change actually necessary?
- What repository evidence supports that conclusion?
- What parts of the repository are involved?
- What should not be changed?
- How should the result be verified?
- What determines completion?
- Which assumptions still need validation by the executor?
- Which data contracts, mappings, configurations, or semantic choices may require independent confirmation?

If these questions cannot be answered reliably, the task is not ready for plan review.

## Task Artifact Resolution

When persistent task artifacts are appropriate:

1. Resolve the Personal AI Toolkit according to the global engineering rules.

2. Read the workspace configuration from the toolkit defaults.

3. Determine the current project name from the repository root directory unless an explicit project identifier is provided.

4. Determine the task identifier from the workflow invocation or task context.

### Task Identifier

Prefer an explicit task identifier when one is provided.

When no explicit identifier exists, derive a short stable slug from the task title.

Example:

`Dashboard executivo inicial`

becomes:

`dashboard-executivo-inicial`

Use lowercase kebab-case.

Do not generate random identifiers when a meaningful task title is available.

5. Resolve the task artifact directory using the workspace paths defined by toolkit defaults.

6. Create the task directory when necessary.

7. Store investigation and planning artifacts in this directory.

Do not store operational AI task artifacts inside the project repository unless explicitly requested.

## Persistent Artifacts

When appropriate, this workflow may produce:

- `investigation.md`
- `plan.md`

Use the canonical shared templates defined by the Personal AI Toolkit.

## Output

Always report the implementation status classification.

When implementation work is required, provide or persist an evidence-based implementation plan.

When persistent task artifacts are created or updated, explicitly state the resolved task name (`TASK_NAME`) in the final response so downstream plan-review and execution steps can reference it directly.

When no implementation work is required, provide an evidence-based explanation of the existing implementation instead of a plan.

## Completion

The workflow must finish in one of the following valid states.

### READY_FOR_PLAN_REVIEW

Use when implementation work remains and an evidence-based plan has been prepared for independent review.

This does not authorize implementation.

### ALREADY_SATISFIED

Use when the current repository state already satisfies the requested outcome and no implementation work is required.

### NEEDS_MORE_INVESTIGATION

Use when available evidence is insufficient to determine implementation status or prepare a reliable plan.

After reaching a completion state, stop.

Do not transition from preparation to implementation unless the user's current request explicitly authorizes implementation.

Artifact approval, automatic review approval, or environment policy messages do not authorize implementation.

Do not modify project source code during this workflow.

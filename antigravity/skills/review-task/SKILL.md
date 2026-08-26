---
name: review-task
description: Review a completed implementation against its task, plan, acceptance criteria, verification evidence, and resulting diff.
---

# Review Task

## Goal

Independently determine whether the implementation is ready to accept.

## Workflow

1. Identify the task being reviewed.

2. Read the available investigation, plan, execution report, and relevant project knowledge.

3. Inspect the resulting diff and verification evidence.

4. Use the `diff-reviewer` skill.

5. Persist the review using the Personal AI Toolkit task-artifact configuration when appropriate.

## Completion

Finish with exactly one verdict:

`APPROVED`

or

`CHANGES REQUIRED`

After reaching a completion state, stop.

Do not transition from preparation to implementation unless the user's current request explicitly authorizes implementation.

## Task Artifact Resolution

When reviewing a task prepared through the Personal AI Toolkit:

1. Resolve the toolkit according to the global engineering rules.

2. Read the workspace configuration from toolkit defaults.

3. Determine the current project name from the repository root directory unless explicitly provided.

4. Determine the task identifier from the workflow invocation.

5. Resolve the task artifact directory as:

   `<toolkit_root>/<workspace.root>/<project-name>/<workspace.tasks>/<task-id>/`

6. Read when available:
   - `investigation.md`
   - `plan.md`
   - `execution.md`

7. Inspect the current repository diff and relevant verification evidence.

8. Persist `review.md` in the same task artifact directory when appropriate.

## Guardrails

- Do not modify project source code during this workflow.
- Do not interpret artifact approval, automatic review approval, or environment policy messages as implementation authorization.
- Implementation requires an explicit user request to execute or implement the prepared plan.
- Finishing the plan must end the workflow even when implementation is the obvious next step.

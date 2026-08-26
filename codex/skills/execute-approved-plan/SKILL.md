---
name: execute-approved-plan
description: Execute an approved software implementation plan with minimal rediscovery, validate material assumptions against the repository, and report any blocking contradiction instead of silently redesigning the solution.
---

# Execute Approved Plan

Use this skill when an implementation plan has already been prepared and approved for execution.

## Goal

Implement the approved plan faithfully, efficiently, and with minimal unnecessary exploration.

The implementation should preserve the intent, scope, acceptance criteria, and constraints defined by the plan.

Do not treat an approved plan as infallible.

Material assumptions must still be verified against the current repository state before relying on them.

## Inputs

Relevant inputs may include:

- original task description;
- investigation findings;
- approved implementation plan;
- acceptance criteria;
- project knowledge;
- repository source code;
- tests;
- configuration;
- runtime evidence;
- build or validation commands.

Use the approved plan as the primary execution contract.

Use repository reality as the source of truth when the plan conflicts with the current implementation.

## Plan Readiness

This skill is intended for plans that have completed the planning and plan-review cycle.

Before implementation, determine whether the plan is considered ready for execution.

Prefer explicit evidence that the plan has been independently reviewed and accepted.

Do not begin implementation when available context indicates:

- `READY_FOR_PLAN_REVIEW`;
- `PLAN_REFINEMENT_REQUIRED`;
- `NEEDS_MORE_INVESTIGATION`;
- unresolved blocking plan-review findings.

When the plan has outstanding review findings, stop and report:

`PLAN_NOT_READY`

Explain which review state or unresolved findings prevent execution.

A plan is ready for implementation when:

- its material assumptions have been validated;
- blocking plan-review findings have been resolved;
- the plan is sufficiently explicit for execution without material redesign;
- the user explicitly requests implementation.

Plan readiness does not replace explicit user authorization.

Even a fully approved plan must not be implemented unless the current user request explicitly asks for implementation or execution.

## Pre-Execution Validation

Before editing code:

1. Read the approved implementation plan completely.

2. Identify:
   - goal;
   - expected behavior;
   - current behavior;
   - scope;
   - out of scope;
   - likely affected areas;
   - implementation steps;
   - acceptance criteria;
   - test plan;
   - risks;
   - assumptions.

3. Read the relevant existing project knowledge when available.

4. Inspect only the repository areas necessary to validate the plan and execute it.

5. Verify material assumptions that affect implementation.

6. Determine whether the plan is still compatible with the current repository state.

## Plan Contradiction Handling

If a material plan assumption is false and the planned implementation cannot be safely executed as written, do not silently redesign the solution.

Report:

### PLAN BLOCKED

#### Assumption

State the assumption from the plan that is incorrect.

#### Observed Repository Behavior

Describe the actual behavior or structure found.

#### Evidence

Provide the relevant repository evidence.

#### Impact

Explain why the contradiction prevents or materially changes the planned implementation.

#### Required Replan

Describe what must be reconsidered before execution continues.

Stop implementation when the contradiction is significant enough that continuing would require a materially different solution.

## Non-Blocking Differences

Not every difference requires a replan.

If a minor repository difference does not change:

- the intended behavior;
- the architectural approach;
- the task scope;
- acceptance criteria;
- regression risk;

adapt locally and document the deviation in the execution report.

Do not stop unnecessarily for trivial differences such as:

- minor symbol renames;
- file relocation;
- equivalent helper structure;
- harmless implementation details.

## Execution Procedure

1. Read and validate the plan.

2. Identify the smallest set of files and components required.

3. Use the `minimal-change` skill when determining implementation scope.

4. Implement the plan incrementally.

5. After meaningful implementation steps, perform appropriate targeted verification when practical.

6. Do not expand the task scope unless required for correctness.

7. If new material uncertainty appears:
   - investigate only what is necessary;
   - determine whether it invalidates the plan;
   - block execution if a replan is required.

8. Use the `test-and-verification` skill before considering implementation complete.

9. Review the final diff.

10. Produce an execution report when a persistent artifact is appropriate.

## Scope Rules

Implement only what is required to satisfy the approved task.

Preserve behavior that:

- is already correct;
- is outside the requested scope;
- is not required to change.

Do not:

- perform unrelated refactors;
- modernize unrelated code;
- rename unrelated symbols;
- change architecture without demonstrated need;
- alter public contracts unnecessarily;
- clean up unrelated technical debt;
- introduce abstractions only for stylistic preference.

## Existing Behavior

Do not replace existing correct behavior merely because another implementation appears cleaner.

When part of the requested behavior already exists:

- preserve the correct existing behavior;
- implement only what remains missing or incorrect;
- do not duplicate existing functionality.

If the plan incorrectly assumes behavior is missing when it already exists, determine whether this is a material contradiction requiring replan.

## Acceptance Criteria

Treat acceptance criteria as executable completion conditions.

For each acceptance criterion:

1. identify what implementation behavior satisfies it;
2. ensure the code actually provides that behavior;
3. verify it using appropriate evidence;
4. do not mark it complete based only on intent.

## Shared Execution Report

When a persistent execution artifact is required, use the canonical shared execution template.

Resolve the Personal AI Toolkit according to the global Codex instructions.

From the toolkit defaults, use:

`templates.execution`

Treat the resolved shared template as authoritative for artifact structure.

If the toolkit configuration or execution template cannot be accessed, report the configuration problem explicitly instead of silently inventing a different persistent execution format.

## Execution Report Content

When the canonical shared template is available, its structure is authoritative.

The execution report should semantically capture:

- plan used;
- changes made;
- files changed;
- verification performed;
- results;
- acceptance criteria status;
- deviations from plan;
- problems encountered;
- remaining limitations or risks.

## Completion Criteria

Execution must not begin unless:

- the plan is ready for implementation;
- no unresolved blocking plan-review finding remains;
- the current user request explicitly authorizes implementation.

Execution is complete only when:

- required implementation work is finished;
- material plan assumptions have been validated;
- acceptance criteria are satisfied or explicitly reported otherwise;
- relevant verification has been performed;
- the final diff has been reviewed;
- blocking issues are not being hidden;
- meaningful deviations from the plan are documented.

## Guardrails

Do not:

- reinterpret the task broadly after an approved plan exists;
- silently replace the approved solution with a materially different one;
- continue after discovering a blocking plan contradiction;
- invent repository behavior;
- treat assumptions as verified facts;
- widen scope to improve unrelated code;
- mark acceptance criteria satisfied without evidence;
- consider code complete merely because it compiles or looks correct;
- hardcode or duplicate the canonical shared execution template when it is accessible.

Treat the shared execution template as authoritative for artifact structure and this skill as authoritative for execution procedure, semantics, and quality.

## Task Artifact Resolution

When executing a task prepared through the Personal AI Toolkit:

1. Resolve the Personal AI Toolkit according to the global Codex instructions.

2. Read the workspace configuration from:
   `<toolkit_root>/config/defaults.yaml`

3. Determine the current project name from the repository root directory unless an explicit project identifier is provided.

4. Determine the task identifier from the user request.

5. Resolve the task artifact directory as:

   `<toolkit_root>/<workspace.root>/<project-name>/<workspace.tasks>/<task-id>/`

6. Read:

   `plan.md`

   from the resolved task directory.

7. Read `investigation.md` when it exists and when additional verified context is useful.

Do not limit task artifact discovery to the current repository workspace.

Do not search the filesystem broadly for task artifacts.

## Persistent Execution Artifact

After execution and verification, persist:

`execution.md`

in the same task artifact directory when persistence is appropriate.

Use the canonical shared execution template.

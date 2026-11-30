---
name: execute-approved-plan
description: Execute an approved software implementation plan or apply focused corrections from a completed implementation review, with minimal rediscovery, controlled scope, verification, and a mandatory persistent execution report whenever source code is changed. Use when a plan is approved and the user explicitly requests implementation or reviewed corrections.
---

# Execute Approved Plan

Use this skill when an implementation plan has already completed the planning and plan-review cycle and the user explicitly requests implementation, or when a completed implementation received `CHANGES_REQUIRED` and the user explicitly requests the reviewed corrections.

## Goal

Implement the approved plan faithfully, efficiently, and with minimal unnecessary exploration.

When correcting an already implemented task after review, address the validated review findings without restarting the implementation from scratch.

Preserve the intent, scope, acceptance criteria, and constraints defined by the approved plan.

Do not treat an approved plan or review as infallible.

Repository reality remains the source of truth when an artifact conflicts with the current implementation.

## Inputs

Relevant inputs may include:

- original task description;
- `investigation.md`;
- approved `plan.md`;
- `plan-review.md` (required for `INITIAL_IMPLEMENTATION`; read when present in `REVIEW_CORRECTION`);
- `review.md` when correcting a reviewed implementation;
- existing `execution.md` when present;
- acceptance criteria;
- project knowledge;
- repository source code;
- tests;
- configuration;
- runtime evidence;
- build or validation commands.

Use the approved plan as the primary execution contract.

When operating after `CHANGES_REQUIRED`, use the latest review as the focused correction contract while preserving the approved plan as the task boundary.

## Execution Mode

Determine the execution mode from the available task artifacts and the user's current request.

### INITIAL_IMPLEMENTATION

Use when:

- the approved plan is ready for implementation;
- no implementation review requiring corrections is currently active;
- the user explicitly requests implementation or execution.

Execute the approved plan according to this skill.

### REVIEW_CORRECTION

Use when:

- a `review.md` exists for the task;
- its latest verdict is `CHANGES_REQUIRED`;
- the user explicitly requests correction, continuation, or execution considering that review.

In this mode:

1. Read the approved `plan.md`.
2. Read the latest `review.md` completely.
3. Read the existing `execution.md` when available.
4. Inspect the current repository state and diff.
5. Validate the material review findings against repository reality before changing code.
6. Correct the blocking and important findings required for task correctness and acceptance.
7. Do not restart the full implementation or reapply already-correct plan steps.
8. Do not expand scope to optional improvements that are not necessary to resolve the review.
9. Re-run verification affected by the corrections.
10. Update the canonical `execution.md` with the correction work and verification results.

A review finding is not automatically correct merely because it appears in `review.md`.

If a finding conflicts with repository evidence, document the contradiction instead of blindly implementing it.

## Plan Readiness

Before initial implementation, read `plan-review.md` resolved from `artifacts.plan_review` and confirm that the latest review cycle has verdict `PLAN_APPROVED`.

Read the complete review history in chronological order. An earlier `PLAN_APPROVED` does not establish readiness if a later cycle or section records refinement, scope change, or finding closure pending independent revalidation (including `RESOLVED_IN_PLAN_PENDING_REVALIDATION`). A later cycle without a verdict also supersedes the earlier approval. Historical pending states do not block a subsequent completed `PLAN_APPROVED` cycle.

Do not begin initial implementation when available context indicates:

- `READY_FOR_PLAN_REVIEW`;
- `PLAN_REFINEMENT_REQUIRED`;
- `PLAN_REFINED`;
- `PLAN_UNCHANGED` pending independent revalidation;
- `NEEDS_MORE_INVESTIGATION`;
- `REVIEW_SCOPE_CHANGED` pending independent revalidation;
- missing `plan-review.md`, or a latest review cycle without `PLAN_APPROVED`;
- unresolved blocking plan-review findings.

When any readiness requirement fails, stop before modifying any project file and report:

`PLAN_NOT_READY`

Explain which review state or unresolved findings prevent execution.

A plan is ready for implementation when:

- `plan-review.md` exists and its latest review cycle is `PLAN_APPROVED`, with no later refinement or scope-change section pending revalidation;
- its material assumptions have been validated;
- blocking plan-review findings have been resolved;
- the plan is sufficiently explicit for execution without material redesign;
- the user explicitly requests implementation.

Plan readiness does not replace explicit user authorization.

Even a fully approved plan must not be implemented unless the current user request explicitly asks for implementation or execution.

For `REVIEW_CORRECTION`, read `plan-review.md` when it exists. Local corrections compatible with the approved plan do not require a new plan-review cycle; legacy tasks without this artifact may still receive such corrections. Return `PLAN_NOT_READY` before editing if the artifact records a later refinement or scope-change cycle pending revalidation after the last `PLAN_APPROVED`, or if resolving the implementation findings requires a material redesign or invalidates a material plan assumption.

## Pre-Execution Validation

Before editing code:

1. Read the approved implementation plan completely and read/check `plan-review.md` according to Plan Readiness before validating assumptions or editing any project file.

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

3. In `REVIEW_CORRECTION`, also identify:
   - each blocking or important finding;
   - the evidence cited by the review;
   - the expected correction;
   - which acceptance criteria are affected.

4. Read the relevant existing project knowledge when available.

5. Inspect only the repository areas necessary to validate and execute the required work.

6. Verify material assumptions that affect implementation.

7. Determine whether the approved plan and, when applicable, the review remain compatible with the current repository state.

## Plan Contradiction Handling

If a material plan assumption is false and the planned implementation cannot be safely executed as written, do not silently redesign the solution.

Report:

### PLAN_BLOCKED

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

If source code was already changed before the contradiction was discovered, persist `execution.md` before finishing.

## Review Finding Contradiction Handling

In `REVIEW_CORRECTION`, if a material review finding is contradicted by current repository evidence:

- do not implement the proposed correction blindly;
- document the finding and contradictory evidence in `execution.md`;
- continue with other independent findings when safe;
- stop with `IMPLEMENTATION_INCOMPLETE` when acceptance cannot be established without resolving the contradiction;
- use `PLAN_BLOCKED` only when the contradiction also invalidates a material assumption of the approved plan and requires replanning.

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

1. Resolve and read the task artifacts.

2. Determine `INITIAL_IMPLEMENTATION` or `REVIEW_CORRECTION`.

3. Read/check `plan-review.md` according to Plan Readiness before any project edit, then validate the plan and relevant review findings.

4. Identify the smallest set of files and components required.

5. Use the `minimal-change` skill when determining implementation scope.

6. Implement incrementally.

7. After meaningful implementation steps, perform appropriate targeted verification when practical.

8. Do not expand task scope unless required for correctness.

9. If new material uncertainty appears:
   - investigate only what is necessary;
   - determine whether it invalidates the plan;
   - block execution only when a replan is actually required.

10. Use the `test-and-verification` skill before considering implementation complete.

11. Review the final diff.

12. Persist `execution.md` whenever project source code, tests, configuration, dependencies, or project documentation were changed.

13. Finish with the appropriate execution state.

## Scope Rules

Implement only what is required to satisfy the approved task or resolve material findings from its implementation review.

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
- introduce abstractions only for stylistic preference;
- reimplement already-correct plan steps during correction mode.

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

During `REVIEW_CORRECTION`, re-evaluate every acceptance criterion materially affected by the review findings or corrective changes.

## Shared Execution Report

Use the canonical shared execution template for the persistent execution artifact.

Resolve the Personal AI Toolkit according to the global agent instructions (`GEMINI.md` for Antigravity, `AGENTS.md` for Codex, `CLAUDE.md` for Claude Code).

From the toolkit defaults, use:

`templates.execution`

Treat the resolved shared template as authoritative for artifact structure.

If the toolkit configuration or execution template cannot be accessed after source code has been changed, report the configuration problem explicitly and do not silently omit the execution artifact.

## Execution Report Content

When the canonical shared template is available, its structure is authoritative.

The execution report should semantically capture:

- task;
- model and effort, when known in the session (optional; never guessed);
- execution state;
- plan used;
- review used when operating in correction mode;
- changes made;
- files changed;
- review findings addressed;
- verification performed;
- verification results;
- acceptance criteria status;
- acceptance criteria evidence map (criterion, verification item, discriminating proof, observed result);
- manual validation notes;
- deviations from plan;
- problems encountered;
- remaining limitations;
- remaining risks.

When correcting a previously reviewed implementation, update the canonical execution report so that it represents the latest implementation state rather than leaving the reviewer to reconstruct corrections from the diff alone.

## Task Artifact Resolution

When executing a task prepared through the Personal AI Toolkit:

1. Resolve the Personal AI Toolkit according to the global agent instructions (`GEMINI.md` for Antigravity, `AGENTS.md` for Codex, `CLAUDE.md` for Claude Code).

2. Read:

   `<toolkit_root>/config/defaults.yaml`

3. Determine the current project name from the repository root directory unless an explicit project identifier is provided.

4. Determine the task identifier from the user request.

5. Resolve `workspaces.task_root` from toolkit defaults.

6. Replace:
   - `PROJECT_NAME` with the resolved project name;
   - `TASK_NAME` with the resolved task identifier.

7. Resolve the final task directory relative to `toolkit_root`.

8. Resolve artifact filenames from `artifacts.*` in toolkit defaults.

9. Read the plan artifact identified by `artifacts.plan` and the plan-review artifact identified by `artifacts.plan_review`. The latter is required before `INITIAL_IMPLEMENTATION` and read when present in `REVIEW_CORRECTION`; apply Plan Readiness before validating assumptions or editing project files. In execution mode, never modify `plan.md` or `plan-review.md`.

10. Read the investigation artifact identified by `artifacts.investigation` when available and useful.

11. Read the review artifact identified by `artifacts.review` when it exists and is relevant to the requested execution mode.

12. Read the existing execution artifact identified by `artifacts.execution` when it exists.

Do not assume a `tasks/` directory exists at toolkit root.

Do not reconstruct workspace paths using deprecated `workspace.root` or `workspace.tasks` keys when `workspaces.task_root` is available.

Do not limit task artifact discovery to the current repository workspace.

Do not search the filesystem broadly for task artifacts.

## Persistent Execution Artifact

Whenever this skill changes project source code, tests, configuration, dependencies, or project documentation, persist the canonical execution artifact before finishing.

Resolve its filename from:

`artifacts.execution`

and store it in the resolved task directory.

Persistence is mandatory after project changes, including when:

- implementation succeeds;
- verification fails;
- only part of the plan was completed;
- review corrections were applied;
- execution becomes blocked after some changes were already made.

Do not omit `execution.md` merely because implementation did not reach a successful final state.

If an execution artifact already exists, update it to represent the latest implementation and verification state.

## Execution Completion States

Finish with exactly one of the following execution states.

### IMPLEMENTED

Use when:

- all required implementation or correction work is complete;
- material assumptions remain valid;
- required verification has been performed;
- acceptance criteria are satisfied or explicitly accounted for;
- no blocking implementation defect remains;
- the canonical execution artifact has been persisted when changes were made.

### IMPLEMENTATION_INCOMPLETE

Use when implementation or correction work started but cannot be considered complete because of:

- failing verification caused by the implementation;
- unresolved implementation defects;
- incomplete required plan steps;
- incomplete required review corrections;
- environment limitations that prevent required verification;
- missing dependencies or services;
- other execution-stage blockers that do not invalidate the approved plan itself.

Persist the execution artifact before finishing when changes were made.

### PLAN_BLOCKED

Use when a material approved-plan assumption conflicts with repository reality and safe continuation requires replanning.

Persist the execution artifact before finishing when changes were already made.

### PLAN_NOT_READY

Use before implementation when the plan has not completed the required plan-review cycle or still has unresolved blocking plan-review findings.

In `INITIAL_IMPLEMENTATION`, this includes missing `plan-review.md`, a latest cycle without `PLAN_APPROVED` (including `READY_FOR_PLAN_REVIEW`, `PLAN_REFINEMENT_REQUIRED`, `PLAN_REFINED`, `PLAN_UNCHANGED`, `NEEDS_MORE_INVESTIGATION` or `REVIEW_SCOPE_CHANGED`), or an earlier approval superseded by a later cycle/section pending revalidation. In `REVIEW_CORRECTION`, apply the conditions and legacy-artifact exception in Plan Readiness.

Do not modify project files in this state.

## Manual Acceptance Handoff

When the approved plan contains manual acceptance considerations:

- do not treat automated verification as completed human acceptance;
- record practical runtime details that help later validation;
- include relevant environment, URLs, setup, test data, observable behavior, and known limitations under `Manual Validation Notes` in `execution.md`;
- do not generate the full manual acceptance procedure during execution.

The final manual validation procedure is produced after technical review by the `acceptance-test-plan` skill when appropriate.

## Completion Criteria

Execution must not begin unless:

- the plan passes the `plan-review.md` gate in Plan Readiness, or the task is in valid `REVIEW_CORRECTION` mode and passes that mode's readiness checks;
- the current user request explicitly authorizes implementation or correction.

Execution is complete only when:

- required implementation or correction work is finished;
- material plan assumptions have been validated;
- acceptance criteria are satisfied or explicitly reported otherwise;
- relevant verification has been performed;
- the final diff has been reviewed;
- blocking issues are not being hidden;
- meaningful deviations from the plan are documented;
- the canonical execution artifact has been persisted whenever project changes were made.

## Guardrails

Do not:

- execute without checking `plan-review.md` as required by Plan Readiness for the execution mode;
- treat `PLAN_REFINED`, pending revalidation, or an old `PLAN_APPROVED` superseded by a later cycle as current approval;
- modify `plan.md` or `plan-review.md` during execution;
- reinterpret the task broadly after an approved plan exists;
- silently replace the approved solution with a materially different one;
- continue after discovering a blocking plan contradiction;
- blindly implement a review finding contradicted by repository evidence;
- restart a complete implementation when only focused review corrections are required;
- invent repository behavior;
- treat assumptions as verified facts;
- widen scope to improve unrelated code;
- mark acceptance criteria satisfied without evidence;
- consider code complete merely because it compiles or looks correct;
- omit the execution artifact after changing the project;
- hardcode or duplicate the canonical shared execution template when it is accessible.

Treat the shared execution template as authoritative for artifact structure and this skill as authoritative for execution procedure, correction behavior, semantics, and quality.

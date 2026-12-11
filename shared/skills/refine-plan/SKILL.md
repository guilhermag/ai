---
name: refine-plan
description: Validate external technical review feedback against the repository and refine an existing implementation plan without modifying project source code. Use when a plan review returned refinement findings or a change in repository evidence requires updating the plan before execution.
---

# Refine Plan

Use this skill when an existing implementation plan has received technical review feedback and needs to be validated and refined before implementation.

## Goal

Improve an existing implementation plan using independently produced review feedback while preserving evidence-based planning and avoiding blind acceptance of reviewer suggestions.

The plan owner remains responsible for validating every material refinement against repository reality.

This skill modifies planning artifacts only.

It does not implement the plan.

## Inputs

Relevant inputs may include:

- original task description;
- `investigation.md`;
- current `plan.md`;
- `plan-review.md`;
- external plan review;
- project knowledge;
- architecture documents;
- repository source code;
- tests;
- configuration;
- data contracts;
- runtime evidence.

## Review Feedback Validation

Do not assume reviewer feedback is correct merely because it was produced by another coding agent.

For every material review finding:

1. Understand the reviewer's claim.
2. Inspect the relevant repository or authoritative project evidence.
3. Classify the finding as one of:
   - `CONFIRMED`
   - `PARTIALLY_CONFIRMED`
   - `REJECTED`
   - `UNDETERMINED`
4. Record the evidence supporting the classification.
5. Modify the plan only when the feedback is confirmed or a partially confirmed finding reveals a real planning gap.
6. Do not add work solely because the reviewer suggested it.

## Refinement Procedure

1. Identify the task and resolve its Personal AI Toolkit task directory.
2. Read:
   - `investigation.md`, when available;
   - current `plan.md`;
   - current `plan-review.md`, when available.
3. Read the external plan review.
4. Revisit relevant project knowledge or architecture when necessary.
5. Validate each material review finding.
6. Identify:
   - missing affected files or components;
   - incorrect assumptions;
   - missing mappings;
   - ambiguous data semantics;
   - incomplete configuration changes;
   - missing contracts;
   - missing acceptance criteria;
   - insufficient test coverage;
   - scope errors;
   - unsupported reviewer suggestions.
7. Update the existing plan only where evidence justifies refinement.
8. Preserve correct portions of the existing plan.
9. Re-evaluate scope, affected areas, steps, tests, acceptance criteria, risks, assumptions, and manual acceptance strategy when affected.
10. Ensure the resulting plan is internally consistent. Re-run the Impact and Verification Coverage Check defined in `engineering-planner` for every area the refinement touched, because refinement is a common source of new contract inversions and stale verification commands.
11. Persist the refined `plan.md`.
12. Record finding closure in `plan-review.md` when present using append-only updates. Preserve prior independent review findings, cycles, and verdicts.

## Plan Ownership

The planning flow owns the canonical implementation plan.

External review feedback is advisory until validated.

Do not allow reviewer feedback to directly redefine:

- task scope;
- architecture;
- data semantics;
- contracts;
- acceptance criteria;

without evidence from the task, repository, or authoritative project documentation.

## Refinement Completion Meaning

`PLAN_REFINED` means:

> the provided review findings were validated and the canonical plan was updated accordingly.

It does **not** mean:

- the plan has independently passed review;
- the plan is approved;
- the plan is definitively ready for execution.

Do not describe a refined plan as "approved", "fully validated", or "ready for execution" until the independent reviewer returns `PLAN_APPROVED`.

After `PLAN_REFINED`, the normal next step is focused revalidation.

## Shared Template

Use the canonical plan template configured as:

`templates.plan`

When a persistent plan review exists, use:

`templates.plan_review`

for review-state structure.

## Refinement Quality

A refined plan should clearly distinguish:

- previous findings that remain valid;
- findings resolved;
- newly confirmed planning gaps;
- assumptions corrected;
- ambiguities resolved;
- reviewer suggestions rejected;
- remaining unresolved risks.

Do not rewrite correct sections unnecessarily.

## Handoff Readiness

Before completing refinement, verify:

- every blocking reviewer concern was evaluated;
- confirmed concerns are reflected in the plan;
- rejected concerns are not silently incorporated;
- implementation steps reflect repository reality;
- affected files or contracts are sufficiently identified;
- acceptance criteria cover the refined behavior;
- the test plan verifies important changes;
- no refinement introduced an inverted test contract that is missing from `Impact on Existing Tests`;
- every verification command still selects the tests it claims to cover;
- remaining assumptions are explicit.

## Convergence Requirement

Resolve each confirmed blocking finding to a deterministic execution decision.

Do not leave material alternatives such as:

- "A or B";
- "for example";
- "preferably";
- "could use";
- "choose whichever fits";
- multiple possible mappings or architectural choices that the executor must decide.

For each confirmed blocker, do exactly one:

1. resolve it with a concrete evidence-supported decision;
2. mark `NEEDS_MORE_INVESTIGATION` when evidence is insufficient.

The purpose of refinement is convergence, not expansion.

## Blocking Finding Closure

Append closure records to `plan-review.md`. Preserve the original findings, cycle history, and independent review verdicts.

For each blocking finding, record:

- stable finding ID;
- validation result;
- chosen resolution;
- repository or authoritative evidence;
- plan sections updated;
- closure state.

Do not finish with `PLAN_REFINED` unless every blocking finding received from the review is either:

- resolved deterministically; or
- explicitly escalated to `NEEDS_MORE_INVESTIGATION`.

## Scope-Change Handling

If review feedback depends on new authoritative context that was not part of the previous review basis, do not silently absorb a major redesign as an ordinary refinement.

Record that the review basis changed and preserve the evidence.

The next independent review should use `REVIEW_SCOPE_CHANGED` / a new full review basis when appropriate.

## Output

Finish with exactly one refinement state.

When `plan-review.md` exists, record the final refinement state (`PLAN_REFINED`, `PLAN_UNCHANGED`, or `NEEDS_MORE_INVESTIGATION`) in `plan-review.md` at the end of the append-only finding closure update (preserving prior independent review findings, cycles, and verdicts): append a `Convergence Status` heading (`##` or `###`) after any per-finding closure records, with the canonical state token alone on its own line and no subsequent cycle or closure heading, so the task-status resolver reads it directly.

### PLAN_REFINED

Use when one or more validated findings required material plan changes.

### PLAN_UNCHANGED

Use when the existing plan remains correct after validating the review feedback.

### NEEDS_MORE_INVESTIGATION

Use when material uncertainty cannot be resolved reliably.

## Guardrails

Do not:

- edit, delete, or overwrite existing findings, prior cycles, or independent review verdicts in `plan-review.md`;
- modify project source code;
- implement any part of the plan;
- blindly apply reviewer feedback;
- widen task scope without evidence;
- turn optional improvements into required implementation work;
- replace a correct minimal solution with a larger redesign merely because the reviewer prefers it;
- claim independent approval after refinement;
- treat plan artifact approval as implementation authorization.

After refinement is complete, stop.

Implementation requires a separate explicit user request and `PLAN_APPROVED`.

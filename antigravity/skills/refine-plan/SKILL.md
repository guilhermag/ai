---
name: refine-plan
description: Validate external technical review feedback against the repository and refine an existing implementation plan without modifying project source code.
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
- external plan review;
- project knowledge;
- repository source code;
- tests;
- configuration;
- data contracts;
- runtime evidence.

## Review Feedback Validation

Do not assume reviewer feedback is correct merely because it was produced by another coding agent.

For every material review finding:

1. Understand the reviewer's claim.

2. Inspect the relevant repository evidence.

3. Classify the finding as one of:
   - `CONFIRMED`
   - `PARTIALLY_CONFIRMED`
   - `REJECTED`
   - `UNDETERMINED`

4. Record or explain the evidence supporting the classification.

5. Modify the plan only when the feedback is confirmed or when a partially confirmed finding reveals a real planning gap.

6. Do not add work to the plan solely because the reviewer suggested it.

## Refinement Procedure

1. Identify the task and resolve its Personal AI Toolkit task directory.

2. Read the existing:
   - `investigation.md`, when available;
   - `plan.md`.

3. Read the external plan review.

4. Revisit relevant project knowledge when necessary.

5. Validate each material review finding against the current repository.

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

7. Update the existing plan only where repository evidence justifies refinement.

8. Preserve correct portions of the existing plan.

9. Re-evaluate:
   - scope;
   - out of scope;
   - affected areas;
   - implementation steps;
   - test plan;
   - acceptance criteria;
   - risks;
   - assumptions.

10. Ensure the resulting plan is internally consistent.

11. Persist the refined plan by updating the existing `plan.md`.

## Plan Ownership

The Antigravity planning flow owns the canonical implementation plan.

External review feedback is advisory until validated.

Do not allow reviewer feedback to directly redefine:

- task scope;
- architecture;
- data semantics;
- contracts;
- acceptance criteria;

without repository evidence supporting the change.

## Shared Template

When updating the persistent plan artifact, use the canonical shared plan template.

Resolve the Personal AI Toolkit according to the global engineering rules.

From the toolkit defaults, use:

`templates.plan`

Treat the resolved shared template as authoritative for artifact structure.

## Refinement Quality

A refined plan should clearly distinguish:

- original findings that remain valid;
- newly confirmed planning gaps;
- assumptions that were corrected;
- ambiguities that were resolved;
- reviewer suggestions that were rejected;
- remaining unresolved risks.

Do not rewrite correct sections unnecessarily.

## Handoff Readiness

Before completing refinement, verify:

- every blocking reviewer concern was evaluated;
- confirmed concerns are reflected in the plan;
- rejected concerns are not silently incorporated;
- implementation steps reflect the actual repository;
- affected files or contracts are sufficiently identified;
- acceptance criteria cover the refined behavior;
- the test plan verifies the important changes;
- remaining assumptions are explicit.

## Output

Finish with exactly one refinement state:

### PLAN_REFINED

Use when one or more validated review findings required material plan changes.

### PLAN_UNCHANGED

Use when the existing plan remains correct after validating the review feedback.

### NEEDS_MORE_INVESTIGATION

Use when review feedback reveals material uncertainty that cannot yet be resolved reliably.

## Convergence Requirement

When refining a plan after independent review, resolve each confirmed blocking finding to a deterministic execution decision.

Do not leave material alternatives such as:

- "A or B";
- "for example";
- "preferably";
- "could use";
- "choose whichever fits";
- multiple possible mappings or aggregation rules.

For every confirmed blocking finding, do exactly one of:

1. Resolve it with a concrete, evidence-supported decision.
2. Mark it as `NEEDS_MORE_INVESTIGATION` when repository evidence is insufficient to choose safely.

A refinement is not complete while the executor would still need to make a material product, domain, contract, aggregation, or architectural decision.

The purpose of refinement is convergence, not expansion.

## Blocking Finding Closure

For each previously blocking finding, record:

- finding;
- validation result;
- chosen resolution;
- repository evidence;
- plan sections updated.

Do not finish with `PLAN_REFINED` unless every blocking finding is either:

- resolved deterministically; or
- explicitly escalated to `NEEDS_MORE_INVESTIGATION`.

## Guardrails

Do not:

- modify project source code;
- implement any part of the plan;
- blindly apply reviewer feedback;
- widen task scope without repository evidence;
- turn optional improvements into required implementation work;
- replace a correct minimal solution with a larger redesign merely because the reviewer prefers it;
- treat plan artifact approval as implementation authorization.

After refinement is complete, stop.

Implementation requires a separate explicit user request.

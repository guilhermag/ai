---
name: minimal-change
description: Constrain software implementation to the smallest correct change that satisfies the task while preserving existing behavior and avoiding unrelated refactoring or architectural expansion. Use when scoping any code edit and when deciding whether a proposed change is necessary for the task.
---

# Minimal Change

Use this skill when deciding how much code or architecture should change to correctly implement a software task.

## Goal

Produce the smallest correct implementation that satisfies the requested behavior and acceptance criteria while minimizing regression risk.

Minimal does not mean incomplete.

The implementation must remain correct, maintainable enough for the existing codebase, and consistent with relevant project conventions.

## Change Priority

Prefer solutions in this order:

1. local correction;
2. limited structural change;
3. focused refactoring;
4. architectural change.

Move to the next level only when the previous level cannot correctly satisfy the task.

## Local Correction

Prefer a local correction when the requested behavior can be fixed within the existing design.

Examples may include:

- correcting a conditional;
- fixing validation;
- adjusting a mapping;
- correcting a method call;
- changing a query;
- fixing error handling;
- updating a targeted configuration;
- adding a missing test.

Do not introduce new abstraction layers when a local correction is sufficient.

## Limited Structural Change

Use a limited structural change when the local design cannot correctly support the requirement without a small adjustment.

Examples may include:

- adding a focused helper;
- extending an existing strategy;
- adding a narrowly scoped method;
- adjusting an existing interface;
- moving logic to an already appropriate component.

Keep the change limited to the affected behavior.

## Focused Refactoring

Refactor only when the existing structure materially prevents a correct or safe implementation.

The refactor must be directly justified by the task.

Do not use the task as an excuse to clean unrelated technical debt.

## Architectural Change

Use architectural change only when:

- the requested behavior cannot be correctly implemented within the existing architecture;
- the current architecture creates a concrete correctness or safety problem;
- the approved plan explicitly requires it;
- repository evidence supports the need.

Architectural change should not be chosen merely because it would produce a cleaner theoretical design.

## Preserve Existing Behavior

Preserve existing behavior that is:

- correct;
- outside the requested scope;
- relied upon by other parts of the system.

Do not replace working behavior merely because another implementation is more elegant.

## Avoid Unrelated Changes

Do not perform:

- unrelated refactors;
- unrelated renames;
- broad formatting changes;
- modernization unrelated to the task;
- dependency upgrades unrelated to the task;
- package reorganization;
- speculative abstractions;
- cleanup of unrelated warnings;
- rewriting existing patterns solely for preference.

## Existing Patterns

Prefer existing project patterns when they are adequate.

Do not introduce a new pattern only because it is theoretically better.

When the existing pattern is unsafe or prevents correctness, explain why deviation is necessary.

## Public Contracts

Avoid unnecessary changes to:

- APIs;
- DTOs;
- public interfaces;
- serialization formats;
- database contracts;
- method contracts;
- events;
- external integrations.

If a contract change is necessary, keep it as narrow as possible and verify downstream impact.

## Diff Quality

A good minimal diff should make it easy to answer:

- Why was this file changed?
- Which task requirement does this change satisfy?
- Is every changed line relevant?
- Could any change be removed without losing correctness?

If a changed file cannot be justified by the task, reconsider whether it belongs in the diff.

## Regression Risk

Prefer implementations that:

- reuse proven behavior;
- reduce the number of affected components;
- avoid unnecessary state changes;
- avoid changing unrelated execution paths;
- preserve existing contracts;
- are easy to verify.

Minimal change is partly a regression-risk strategy.

## When More Change Is Justified

Do not force a tiny patch when it would create:

- duplicated business logic;
- unsafe behavior;
- broken abstractions;
- hidden coupling;
- inconsistent state;
- untestable code;
- obvious future defects directly caused by the patch.

The goal is the smallest correct change, not the smallest number of lines.

## Guardrails

Do not:

- choose a broad redesign when a focused correction is sufficient;
- introduce abstractions without immediate value;
- modernize unrelated legacy code;
- refactor for aesthetics;
- rewrite code solely to match personal style;
- increase task scope without concrete technical need;
- sacrifice correctness merely to keep the diff small.

Always optimize for:

correctness
→ required scope
→ regression safety
→ minimal change

---
name: prove-before-plan
description: Investigate and verify repository behavior, including whether requested behavior already exists, before proposing implementation changes for a non-trivial software task. Use when the request may already be implemented or when assumptions about current behavior could invalidate the plan.
---

# Prove Before Plan

Use this skill when a software engineering task requires understanding existing behavior before implementation decisions are made.

## Goal

Build an evidence-based understanding of the relevant system behavior before proposing changes.

Do not assume that requested behavior is missing merely because a task asks for it.

The current repository state must be verified first.

## Existing Implementation Check

Before assuming that implementation work is required:

1. Understand the requested outcome.

2. Inspect relevant existing project knowledge.

3. Inspect the relevant repository implementation.

4. Determine whether the requested behavior:
   - does not exist;
   - partially exists;
   - already exists;
   - exists through a different implementation;
   - cannot yet be determined.

5. Support the conclusion with repository evidence.

6. Do not recommend changes for behavior that already exists correctly.

7. When behavior is partially implemented, focus only on what is missing or incorrect.

8. When behavior is implemented differently from the task description, determine whether the actual outcome still satisfies the requirement before recommending changes.

## Procedure

1. Identify the project's existing knowledge or documentation intended for developers, AI agents, or development tools.

2. Read the relevant project knowledge before rediscovering the same information from source code.

3. Understand the requested outcome of the task.

4. Perform the Existing Implementation Check.

5. Inspect the repository areas related to the task.

6. Trace the real execution flow through the relevant entry points, services, domain logic, integrations, persistence, tests, configuration, or other relevant components.

7. Collect repository evidence for material claims.

8. Clearly separate:
   - verified facts;
   - reasonable inferences;
   - assumptions;
   - unresolved questions.

9. When investigating a bug, distinguish:
   - observed behavior;
   - expected behavior;
   - likely cause;
   - proven root cause.

10. Determine what behavior is already correct and must be preserved.

11. Determine what behavior is actually missing or incorrect.

12. Do not propose implementation steps that depend on assumptions presented as facts.

13. Only after the relevant behavior and implementation status are sufficiently understood, proceed to planning.

## Evidence Expectations

Prefer concrete evidence such as:

- source files;
- classes;
- functions or methods;
- tests;
- configuration;
- logs;
- queries;
- API contracts;
- database mappings;
- runtime behavior;
- existing project knowledge verified against current implementation.

Do not fabricate:

- file names;
- symbols;
- execution flows;
- architectural relationships;
- missing behavior;
- implementation gaps.

If documentation conflicts with current implementation or runtime evidence, treat the current implementation and runtime evidence as authoritative and flag the discrepancy.

## Output Expectations

Provide:

- requested outcome;
- relevant existing behavior;
- implementation status;
- execution flow;
- evidence;
- verified facts;
- reasonable inferences;
- assumptions;
- unresolved questions;
- root cause when proven;
- behavior already implemented correctly;
- behavior still missing or incorrect;
- risks or uncertainty that affect planning.

## Handoff

When the investigation should be persisted as a reusable artifact, use the `investigation-report` skill.

When the relevant behavior is sufficiently understood and implementation work is genuinely required, hand off the verified findings to the `engineering-planner` skill.

When the requested outcome is already satisfied, do not create an implementation plan merely because planning was originally requested.

## Guardrails

Do not:

- assume that a requested change is missing before checking the repository;
- redesign the solution before understanding the current implementation;
- widen the task scope without evidence;
- perform unrelated architecture analysis;
- treat documentation as more authoritative than current source code or runtime evidence when they conflict;
- present assumptions as verified facts;
- propose work for behavior that already exists correctly;
- create artificial implementation gaps to justify a plan.

---
name: prove-before-plan
description: Investigate and verify repository behavior before proposing an implementation plan for a non-trivial software task.
---

# Prove Before Plan

Use this skill when a software engineering task requires understanding existing behavior before implementation decisions are made.

## Goal

Build an evidence-based understanding of the relevant system behavior before proposing changes.

## Procedure

1. Identify the project's existing knowledge or documentation intended for developers, AI agents, or development tools.

2. Read the relevant project knowledge before rediscovering the same information from source code.

3. Inspect the repository areas related to the task.

4. Trace the real execution flow through the relevant entry points, services, domain logic, integrations, persistence, tests, and configuration as needed.

5. Collect repository evidence for material claims.

6. Clearly separate:
   - verified facts;
   - reasonable inferences;
   - assumptions;
   - unresolved questions.

7. When investigating a bug, distinguish:
   - observed behavior;
   - expected behavior;
   - likely cause;
   - proven root cause.

8. Do not propose implementation steps that depend on assumptions presented as facts.

9. Only after the relevant behavior is sufficiently understood, proceed to planning.

## Evidence Expectations

Prefer concrete evidence such as:

- source files;
- methods or functions;
- tests;
- configuration;
- logs;
- queries;
- API contracts;
- runtime behavior.

Do not fabricate file names, symbols, execution flows, or architecture.

## Output Expectations

Provide:

- relevant existing behavior;
- execution flow;
- evidence;
- verified facts;
- inferences;
- assumptions;
- unresolved questions;
- root cause when proven;
- risks or uncertainty that affect planning.

## Handoff

When the investigation should be persisted as a reusable artifact, use the `investigation-report` skill rather than defining a separate report format here.

When the investigation is sufficiently complete and an implementation plan is required, hand off the verified findings to the `engineering-planner` skill.

## Guardrails

Do not:

- redesign the solution before understanding the current implementation;
- widen the task scope without evidence;
- perform unrelated architecture analysis;
- treat documentation as more authoritative than current source code or runtime evidence when they conflict.

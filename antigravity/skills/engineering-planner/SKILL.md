---
name: engineering-planner
description: Create a concrete implementation plan for a software task after the relevant existing behavior and constraints have been investigated.
---

# Engineering Planner

Use this skill when the relevant software behavior has already been sufficiently investigated and an implementation plan is needed.

## Goal

Produce an implementation plan that another coding agent can execute with minimal rediscovery.

## Preconditions

Before planning:

- understand the relevant existing behavior;
- verify important assumptions against repository evidence;
- identify the applicable project knowledge;
- understand the requested outcome.

If these conditions are not met, investigate before planning.

## Shared Template

When a persistent implementation plan artifact is required, use the canonical shared plan template.

Resolve the Personal AI Toolkit according to the global engineering rules.

From the toolkit defaults, use:

`templates.plan`

Treat the resolved shared template as authoritative for artifact structure.

If the toolkit configuration or plan template cannot be accessed, report the configuration problem explicitly instead of silently inventing another persistent plan format.

## Plan Content

When the canonical shared template is available, its structure is authoritative.

The sections below define the semantic information that a good implementation plan must contain, regardless of future template formatting changes.

### Goal

What must be achieved.

### Current Behavior

What the system currently does.

### Expected Behavior

What it should do after the change.

### Evidence

The evidence supporting the plan.

### Root Cause

For bugs, the proven or best-supported cause.

### Scope

What should change.

### Out of Scope

What must not be changed as part of the task.

### Files Likely Affected

Known or likely areas of the repository involved.

### Implementation Steps

A concrete ordered sequence of changes.

### Test Plan

How the implementation should be verified.

### Acceptance Criteria

Observable conditions that determine completion.

### Risks

Regression risks, uncertainty, or sensitive areas.

### Assumptions

Any remaining assumptions the executor must verify.

## Planning Rules

Prefer the smallest correct solution.

Do not add refactors or architecture changes without a concrete reason.

Do not create implementation steps unsupported by the investigation.

Plans should be detailed enough to execute, but should not prescribe trivial line-by-line edits unless necessary.

Do not hide uncertainty.

## Guardrails

Do not:

- Do not duplicate or hardcode the canonical shared template structure when the template is accessible.
- Treat the resolved shared template as authoritative for artifact structure and this skill as authoritative for procedure, semantics, and quality requirements.

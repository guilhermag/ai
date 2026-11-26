---
name: investigation-report
description: Structure the results of a software investigation into a concise evidence-based report that can be used for planning. Use when investigation is complete but its findings are scattered or informal and must be consolidated before planning or review.
---

# Investigation Report

Use this skill after or during investigation of a non-trivial task, bug, or existing system behavior.

## Goal

Produce a structured investigation result that another engineer or agent can use without repeating the full analysis.

## Shared Template

When a persistent investigation artifact is required, use the canonical shared investigation template.

Resolve the Personal AI Toolkit according to the global engineering rules.

From the toolkit defaults, use:

`templates.investigation`

Treat the resolved shared template as authoritative for artifact structure.

If the toolkit configuration or investigation template cannot be accessed, report the configuration problem explicitly instead of silently inventing another persistent report format.

## Report Content

When the canonical shared template is available, its structure is authoritative.

The sections below describe the semantic content expected from an investigation report and should guide the report even if the shared template evolves.

### Problem

Describe the task or issue being investigated.

### Observed Behavior

Describe what currently happens.

### Expected Behavior

Describe what should happen when known.

### Relevant Context

Summarize only the project context necessary to understand the issue.

### Execution Flow

Describe the relevant real flow through the system.

### Evidence

List the concrete repository or runtime evidence supporting material conclusions.

### Facts

List verified facts.

### Inferences

List conclusions that are likely but not fully proven.

### Assumptions

List assumptions that affect the investigation.

### Open Questions

List unresolved questions that could affect implementation.

### Hypotheses Considered

List meaningful hypotheses.

### Rejected Hypotheses

Record important hypotheses disproven by evidence.

### Root Cause

State the root cause only when supported by evidence.

### Risks

Describe uncertainty or areas that may cause regression.

## Quality Rules

Keep the report focused on information that affects implementation.

Do not dump large portions of source code.

Do not repeat project documentation unnecessarily.

Do not present speculation as root cause.

## Guardrails

Do not:

- duplicate or hardcode the canonical shared template structure when the template is accessible.

Treat the resolved shared template as authoritative for artifact structure and this skill as authoritative for procedure, semantics, and quality requirements.

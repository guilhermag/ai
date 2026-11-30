---
name: codebase-briefing
description: Produce a concise, volatile, read-only executive briefing of an unfamiliar repository area, module, service, or POC using breadth-first sampling—explaining current structure, contracts, main flow, and candidate hotspots without modifying files or mutating project documentation. Use when onboarding to unknown code or before deeper investigation, planning, or risk auditing.
---

# Codebase Briefing

Use this skill when you need fast, executive orientation over an unfamiliar repository area, module, service, or POC at rest without modifying files or creating permanent documentation.

## Goal

Build an accurate, concise executive mental model of the selected area using minimal context budget, without mutating source files, project documentation, or toolkit workspaces.

## When to Use

Use this skill when one or more of the following are true:

- you are opening an unfamiliar directory, module, service, or legacy area;
- you need to quickly evaluate a POC or inherited/external code;
- you need to explain the current state of an area to the user or team in a volatile summary;
- you want to scout a broad area and select specific hotspots before running `codebase-risk-audit`;
- you want to decide whether an area actually warrants permanent documentation via `repository-cartographer`.

## When Not to Use

Do not use this skill when:

- you want to create or update durable project documentation — use `repository-cartographer`;
- you are investigating a specific ticket, requirement, or requested change — use `prove-before-plan` or `investigate-task`;
- you want a deep, skeptical audit of latent defects and structural risks — use `codebase-risk-audit`;
- you are diagnosing an observed runtime failure, stack trace, or failing test — use `debug-and-deduce` or `debug-task`;
- you are reviewing an implementation diff against a plan — use `diff-reviewer` or `review-task`.

## Core Principle

Breadth-first, surface-first orientation.

Optimize for a clear mental model—purpose, entry points, public contracts, main end-to-end flow, external boundaries, and visible coupling—rather than exhaustive line-by-line inspection or proving bugs.

## Breadth-First Sampling Procedure & Stop Rule

### Step 0 — Scope Gate

Confirm the target area.

If the target is too broad for a coherent executive briefing (for example, an entire large repository or multi-domain monorepo with no subsystem focus), inspect only the top-level structure and high-level documentation, then stop and return `SCOPE_TOO_BROAD` with 2–5 concrete candidate slices.

### Step 1 — Existing Project Knowledge First

Check whether the repository already documents the target area for developers or AI agents.

Use existing knowledge as initial context, treat source code as authoritative when documentation conflicts with implementation, and flag obvious documentation drift.

### Step 2 — Surface Structure & Boundaries

Inspect:

- directory layout and key configuration or manifest files;
- entry points (routers, controllers, handlers, CLI commands, exported facades, graph/workflow definitions);
- public contracts, schemas, and key interfaces;
- external and persistence boundaries (databases, HTTP clients, queues, filesystems, subprocesses).

### Step 3 — Primary End-to-End Flow

Sample only the central orchestrators, services, domain models, and state transitions needed to trace the primary (happy-path) execution flow end-to-end.

Note the presence and shape of existing tests without reading test suites exhaustively.

### Hard Stop Rule

Stop **before** sinking into secondary utilities, defensive edge-case branches, internal query nuances, or deep defect verification.

If something looks fragile, suspicious, or risky during surface reading, do **not** audit or diagnose it here—record it briefly as a **Candidate Hotspot** pointer and move on.

## Evidence & Epistemic Discipline

Distinguish clearly between:

- `VERIFIED` — directly read in source files, configuration, schemas, or entry points;
- `INFERRED` — reasonably deduced from structure, naming, or imports without deep body inspection;
- `NOT_INSPECTED` — explicitly left outside the sampling boundary.

Never fabricate architecture, execution flows, or contracts to make the briefing appear complete.

## Volatility & Zero-Mutation Rule

The conversation response itself is the briefing report.

This skill is strictly read-only:

- never modify project source code;
- never create or edit permanent project documentation (`repository-cartographer` owns durable knowledge);
- never create directories or artifacts under `workspaces/<PROJECT>/tasks/`.

## Candidate Hotspot Discipline

Include `Candidate Hotspots` only when surface inspection reveals notable areas worth closer attention.

- Cap at **3–5 Candidate Hotspots** maximum.
- Keep each entry strictly a surface pointer: `file/area`, what was noticed on the surface, and why it may merit deeper inspection.
- Do **not** turn hotspots into severity-rated audit findings, confirmed bugs, or fix prescriptions.

## Completion Boundary

`codebase-briefing` orients and explains; it does not orchestrate downstream workflows.

Never automatically invoke `codebase-risk-audit`, `repository-cartographer`, `/prepare-task`, `gen-prompt-from-discussion`, or an executor. Present the briefing and suggested next step, then stop.

## Output

Return **exactly one** primary completion state at the top:

- `BRIEFING_COMPLETE` — a coherent executive briefing was produced for the requested area;
- `PARTIAL_BRIEFING` — the area is large enough that only a bounded subset was sampled; explicitly records inspected vs. `NOT_INSPECTED` subareas;
- `SCOPE_TOO_BROAD` — the target is too wide for a useful briefing; proposes 2–5 bounded slices instead of burning context randomly.

Typical output shape (include only sections that add value):

```text
<PRIMARY_STATE>

## Purpose & Responsibility
## Surface Map
## Primary End-to-End Flow
## State, Dependencies & Coupling
## Documentation Drift
## Candidate Hotspots
## Coverage & Uninspected Areas
## Suggested Next Step
```

- `Documentation Drift`: include only when existing project documentation conflicts with inspected code.
- `Candidate Hotspots`: optional, maximum 3–5 surface pointers (not audited).
- `Coverage & Uninspected Areas`: explicitly list what was sampled (`VERIFIED`/`INFERRED`) vs. `NOT_INSPECTED`.
- `Suggested Next Step`: e.g. stop here, promote durable knowledge with `repository-cartographer`, run `codebase-risk-audit` on a specific hotspot, or frame a task for `/prepare-task`.

## Guardrails

Do not:

- modify project source code;
- create or update permanent project documentation;
- create `workspaces/<PROJECT>/tasks/` folders or task artifacts (`investigation.md`, `plan.md`);
- drift into deep risk auditing, bug hunting, or patch design;
- exhaustively read secondary utilities or test file bodies;
- present `INFERRED` relationships as `VERIFIED` facts;
- invent architecture or flows not supported by inspected files;
- invoke downstream skills automatically;
- treat a briefing as authorization to implement changes.

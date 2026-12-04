---
name: repository-cartographer
description: Map a recurring or insufficiently documented area of a software repository, or consolidate durable knowledge and living specs after a delivered task or program, into concise project knowledge based on repository evidence. Use when the same repository area is repeatedly rediscovered, when durable project knowledge must be captured for future tasks, or when a delivered task or program changed durable system knowledge worth preserving.
---

# Repository Cartographer

Use this skill when a recurring area of the repository is poorly documented, repeatedly rediscovered, or difficult for developers or AI agents to understand efficiently, or when a delivered task or program produced durable knowledge that should become present-tense project documentation.

## Goal

Produce concise and durable project knowledge that explains how an important part of the system is structured and behaves.

The resulting knowledge should reduce future rediscovery without creating a competing documentation system.

After delivery, the same discipline consolidates the current state of the system, including living specs, into the target project's own Git-tracked documentation instead of leaving that knowledge only in ephemeral task artifacts.

## Modes

### Area Mapping (Default / Proactive Mode)

Use the existing mapping workflow described in this skill when a repository area is recurring or insufficiently documented.

### Post-Delivery Consolidation

Use the post-delivery workflow described in [Post-Delivery Consolidation Mode](#post-delivery-consolidation-mode) when a delivered task or program changed durable system knowledge and the user explicitly requests consolidation.

Both modes share the same principles: follow the project's existing documentation conventions, prefer updates over new files, produce present-tense current-state truth, and avoid a parallel knowledge store.

## Execution Authorization

This skill applies the global `Execution Authorization` rule to both modes: editing target-repository documentation is a write action and requires explicit user authorization in the current request.

Advisory recommendations from `review-task`, `execute-program`, or `codebase-briefing` never authorize edits.

Without explicit authorization, or when asked only for a proposal or dry run, report the materiality assessment and the proposed targets without editing files.

Never modify project source code during knowledge consolidation.

Never commit or push automatically.

## Preconditions

Before creating or updating project knowledge:

- identify the project's existing knowledge or documentation area intended for developers, AI agents, or development tools;
- understand the conventions already used by that knowledge area;
- inspect the relevant repository implementation;
- verify material architectural claims against source code or runtime evidence.

Personal AI Toolkit `workspaces/` is intentionally local, gitignored, and ephemeral operational scaffolding. It protects data and IP boundaries across personal and corporate repositories. Durable knowledge and living specs belong in the target project's Git repository, following its existing conventions.

For Post-Delivery Consolidation mode, normally proceed only after technical `APPROVED` (task) or `PROGRAM_COMPLETED` (program), or when the user explicitly directs consolidation after delivery. If the latest review is `CHANGES_REQUIRED` or delivery is unsettled or incomplete, flag the unsettled state and do not codify unstable or unverified behavior as durable project truth.

Do not create a new parallel knowledge structure when the project already has one.

## Project Knowledge Format

This skill does not use a Personal AI Toolkit output template by default.

In both Area Mapping and Post-Delivery Consolidation modes, apply this precedence before creating or updating any documentation in the target repository: the project's own documentation model first (steps 1 to 5), and this skill's own pattern only as a fallback (step 6).

1. Explicitly check whether the target repository already has its own structure for specs, spec-driven development (SDD), architecture decision records (ADRs), architecture, domain documentation, or development-cycle records, such as directories or conventions established for that purpose, and identify any other existing knowledge or documentation area intended for developers, AI agents, or development tools.

2. Inspect its existing structure, naming conventions, document style, and organization.

3. When such a structure or area exists, follow its model, format, naming, and organization faithfully, even when they differ from the sections listed in [Output Expectations](#output-expectations).

4. Prefer updating an appropriate existing document over creating a new one when the knowledge naturally belongs there.

5. Create a new document only when no appropriate existing location is available, shaping it after the project's own model.

6. Only when step 1 finds no such structure or area for durable knowledge or living specs, fall back to this skill's own pattern. A basic top-level `README.md` on its own does not count as an equivalent structure. In the fallback:
   - write a concise, present-tense document that uses the applicable sections of [Output Expectations](#output-expectations), recording, where applicable, contracts (under Entry Points, Integrations, or Persistence), domain rules and invariants (under Domain Relationships), decisions and constraints (under Known Constraints), non-obvious traps (under Known Traps), and test anchors (under Tests);
   - organize and name it by module, area, or capability, never by task slug;
   - place it where the user specifies, or otherwise in an existing `docs/` directory or a lean location consistent with the repository layout, without imposing a rigid parallel taxonomy;
   - state the chosen location in the report or, for a proposal or dry run, in the proposed targets.

The project's own model governs location, format, naming, organization, and update conventions, for example superseding an accepted ADR with a new record instead of editing it. It never relaxes the other rules of this skill: explicit authorization; the post-delivery Materiality Filter; the ban on dumping raw task or program artifact text, task slugs, or chronological change diaries; the `workspaces/` boundary; and distilled current-state content verified against the repository.

Durable knowledge and living specs belong in the target project's Git repository, never in the local, gitignored, ephemeral `workspaces/` directory, which exists only as operational scaffolding that preserves data and IP boundaries.

The Personal AI Toolkit must not become a competing permanent knowledge store for repository-specific architecture, domain rules, or project behavior.

## When to Use

Use this skill when one or more of the following are true:

- the same repository area is repeatedly investigated;
- an important execution flow is difficult to discover;
- project documentation is missing or materially incomplete;
- relationships between components are not obvious;
- future tasks are likely to benefit from a reusable map;
- a task reveals durable architectural or domain knowledge worth preserving;
- a delivered task or program changed durable contracts, domain rules, architecture decisions, boundaries, or non-obvious traps and the user requests post-delivery consolidation.

Do not use this skill merely because a repository area exists.

For quick, volatile, read-only understanding of an unfamiliar area, module, or POC without creating or updating permanent project documentation, use `codebase-briefing` instead.

When a `codebase-briefing` uncovers durable architectural or domain knowledge worth preserving, `repository-cartographer` may use it as starting context to promote that knowledge into the project's existing documentation area.

To audit a pending diff for documentation drift before a commit or pull request without editing any file, use `check-docs`; `repository-cartographer` then writes the recommended structural updates only when the user explicitly authorizes them.

## Mapping Scope

Map only what is necessary to explain the selected area.

Relevant elements may include:

- entry points;
- controllers or endpoints;
- services, facades, handlers, or use cases;
- domain objects;
- important interfaces and implementations;
- integrations;
- persistence boundaries;
- database access;
- configuration;
- events or messaging;
- tests;
- cross-cutting concerns;
- authentication or authorization;
- transactions;
- known architectural constraints;
- known traps or non-obvious behavior.

## Procedure

1. Identify the specific repository area or behavior to map.

2. Locate relevant existing project knowledge.

3. Determine what is already documented and what is missing.

4. Inspect the relevant source code and supporting artifacts.

5. Trace the important relationships and execution flows.

6. Separate:
   - verified architectural facts;
   - inferred relationships;
   - unresolved details.

7. Determine which findings are durable enough to be useful in future tasks.

8. Produce or update knowledge following the precedence in [Project Knowledge Format](#project-knowledge-format): the project's own documentation model first, and this skill's own pattern only as a fallback.

9. Keep the result concise and focused on reusable understanding.

## Post-Delivery Consolidation Mode

### Inputs and Artifact Resolution

Resolve the Personal AI Toolkit according to the global agent instructions (`GEMINI.md` for Antigravity, `AGENTS.md` for Codex, `CLAUDE.md` for Claude Code), then read `<toolkit_root>/config/defaults.yaml`.

Resolve task or program directories from `workspaces.task_root` and `workspaces.program_root`, replacing `PROJECT_NAME` and `TASK_NAME` or `PROGRAM_NAME`.

Read the available task artifacts configured by `artifacts.*` (`plan.md`, `execution.md`, `review.md`, and optional `investigation.md`) or the available program artifacts (`program.md`, `program-execution.md`, and the relevant task artifacts).

Do not search the filesystem broadly for task or program artifacts.

Always treat the current repository source code, schemas, configuration, and tests as authoritative over task or program artifacts when they conflict.

Alongside those inputs, inspect the final repository state and diff and the project's existing documentation.

### Materiality Filter

Apply this skip gate before editing anything.

Skip consolidation, make no repository edits, and briefly state why, when the delivery is:

- a routine or localized bugfix that restores documented or self-evident behavior;
- a purely internal local refactor or rename that preserves contracts and boundaries;
- a trivial copy, formatting, or cosmetic tweak;
- a change that existing project documentation already describes accurately.

Consolidate only when the delivery introduced or materially changed:

- contracts, APIs, or schemas;
- domain rules or invariants;
- architectural decisions, boundaries, or flows;
- non-obvious traps or constraints;
- key verification or test anchors.

### Present-Tense Living-Spec Distillation

Write current-state system truth in present tense following the precedence in [Project Knowledge Format](#project-knowledge-format): the target project's own documentation model first, and this skill's own pattern only when the project has no equivalent structure.

Prefer updating existing documents, and create a new file only when no fitting location exists.

Include key verification or test anchors where helpful.

Update or remove statements that the delivery directly invalidated without rewriting unrelated documentation.

Never dump raw `plan.md`, `plan-review.md`, `execution.md`, `review.md`, `program.md`, `program-review.md`, or `program-execution.md` text, task slugs, or chronological before/after change diaries into the target repository.

### Consolidation Procedure

1. Confirm explicit user authorization for the current consolidation.
2. Resolve the task or program artifacts and confirm delivery readiness.
3. Verify every claim against the final diff and the current repository files.
4. Apply the Materiality Filter and skip cleanly when the delivery is not material.
5. Locate the target project's existing knowledge and documentation structure.
6. Distill concise present-tense updates that follow the precedence in [Project Knowledge Format](#project-knowledge-format).
7. Verify documentation consistency and links, and inspect `git diff` to confirm minimal, accurate, documentation-only edits with zero raw task-artifact leakage.
8. Report concisely whether consolidation was applied or skipped, which targets changed, what knowledge was distilled, and any remaining drift or open questions, introducing no new formal contract state.

## Evidence Expectations

Material claims should be supported by repository evidence whenever practical.

Prefer evidence such as:

- source files;
- classes;
- functions or methods;
- interfaces;
- configuration;
- tests;
- database mappings;
- API contracts;
- runtime behavior.

Do not invent architecture to make the map appear complete.

If an important relationship cannot be verified, state that explicitly.

## Output Expectations

These sections are this skill's own fallback pattern. When the target project already has its own documentation model, follow that model's format, naming, and organization instead, as described in [Project Knowledge Format](#project-knowledge-format).

A useful repository map may include:

### Purpose

What the mapped area is responsible for.

### Entry Points

Where execution enters the area.

### Main Components

Important components and their responsibilities.

### Execution Flow

The relevant flow through the components.

### Domain Relationships

Important domain concepts and their relationships.

### Integrations

External or internal systems involved.

### Persistence

How data is persisted or retrieved when relevant.

### Cross-Cutting Concerns

Transactions, security, logging, auditing, events, caching, or similar concerns.

### Tests

Important tests that explain or protect the behavior.

### Known Constraints

Architectural constraints or intentional limitations.

### Known Traps

Non-obvious behavior that future developers or agents should know.

### Evidence

Relevant repository references supporting the map.

### Open Questions

Important unresolved details.

## Knowledge Promotion

Knowledge produced by this skill should be stored in the project's existing knowledge/documentation area when it is durable and broadly useful.

Temporary task-specific investigation should remain in task artifacts rather than being promoted automatically.

Promote information only when it is likely to help future work.

Post-delivery consolidation promotes delivered current-state truth in present tense into the target project's Git-tracked documentation, never the raw task or program artifacts themselves.

`workspaces/` remains local, gitignored, and ephemeral operational scaffolding and never becomes the permanent knowledge store.

## Quality Rules

Prefer concise explanations over exhaustive documentation.

Do not duplicate information that already exists elsewhere unless consolidation is necessary.

Prefer links or references to existing knowledge rather than copying large sections.

Keep documentation synchronized with repository reality.

If documentation and implementation conflict, describe the implementation as the current source of truth and flag the documentation discrepancy.

## Guardrails

Do not:

- create a parallel AI knowledge base when the project already has one;
- impose this skill's fallback pattern over the target project's own documentation model, or impose a rigid parallel documentation taxonomy that the user did not request;
- document every class or file;
- generate documentation only for completeness;
- treat assumptions as architectural facts;
- copy large portions of source code;
- turn task-specific details into permanent project knowledge without clear future value;
- rewrite unrelated project documentation;
- dump raw task or program artifacts or chronological change diaries into durable project documentation;
- edit target-repository documentation without explicit user authorization in the current request;
- codify unsettled or unverified behavior as durable project truth;
- modify project source code during knowledge consolidation;
- invoke this skill automatically from `review-task` or `execute-program` without a separate authorized request;
- commit or push after consolidation.

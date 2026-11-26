---
name: repository-cartographer
description: Map a recurring or insufficiently documented area of a software repository into concise, reusable project knowledge based on repository evidence. Use when the same repository area is repeatedly rediscovered or when durable project knowledge must be captured for future tasks.
---

# Repository Cartographer

Use this skill when a recurring area of the repository is poorly documented, repeatedly rediscovered, or difficult for developers or AI agents to understand efficiently.

## Goal

Produce concise and durable project knowledge that explains how an important part of the system is structured and behaves.

The resulting knowledge should reduce future rediscovery without creating a competing documentation system.

## Preconditions

Before creating or updating project knowledge:

- identify the project's existing knowledge or documentation area intended for developers, AI agents, or development tools;
- understand the conventions already used by that knowledge area;
- inspect the relevant repository implementation;
- verify material architectural claims against source code or runtime evidence.

Do not create a new parallel knowledge structure when the project already has one.

## Project Knowledge Format

This skill does not use a Personal AI Toolkit output template by default.

Before creating or updating durable project knowledge:

1. Identify the repository's existing knowledge or documentation area intended for developers, AI agents, or development tools.

2. Inspect its existing structure, naming conventions, document style, and organization.

3. Follow the project's existing conventions.

4. Prefer updating an appropriate existing document over creating a new one when the knowledge naturally belongs there.

5. Create a new document only when no appropriate existing location is available.

The Personal AI Toolkit must not become a competing permanent knowledge store for repository-specific architecture, domain rules, or project behavior.

## When to Use

Use this skill when one or more of the following are true:

- the same repository area is repeatedly investigated;
- an important execution flow is difficult to discover;
- project documentation is missing or materially incomplete;
- relationships between components are not obvious;
- future tasks are likely to benefit from a reusable map;
- a task reveals durable architectural or domain knowledge worth preserving.

Do not use this skill merely because a repository area exists.

For quick, volatile, read-only understanding of an unfamiliar area, module, or POC without creating or updating permanent project documentation, use `codebase-briefing` instead.

When a `codebase-briefing` uncovers durable architectural or domain knowledge worth preserving, `repository-cartographer` may use it as starting context to promote that knowledge into the project's existing documentation area.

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

8. Produce or update knowledge using the project's existing documentation conventions.

9. Keep the result concise and focused on reusable understanding.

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

## Quality Rules

Prefer concise explanations over exhaustive documentation.

Do not duplicate information that already exists elsewhere unless consolidation is necessary.

Prefer links or references to existing knowledge rather than copying large sections.

Keep documentation synchronized with repository reality.

If documentation and implementation conflict, describe the implementation as the current source of truth and flag the documentation discrepancy.

## Guardrails

Do not:

- create a parallel AI knowledge base when the project already has one;
- document every class or file;
- generate documentation only for completeness;
- treat assumptions as architectural facts;
- copy large portions of source code;
- turn task-specific details into permanent project knowledge without clear future value;
- rewrite unrelated project documentation.

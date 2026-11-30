---
name: debug-task
description: 'Orchestrate a bounded technical debugging workflow: diagnose with debug-and-deduce, keep contextual failures out of scope, and route a verified diagnosis to gen-prompt-from-discussion or to planning escalation when material decisions remain. Never implement source changes. Use when debugging an error, failing test, or unexpected behavior that needs diagnosis before code changes.'
---

# Debug Task

Use this workflow when the user wants a technical failure diagnosed and, when the diagnosis becomes implementation-ready, converted into the standard engineering handoff used by this toolkit.

## Goal

Coordinate diagnosis and handoff without coupling the diagnostic skill to downstream skills.

```text
problem / logs / trace
→ debug-and-deduce
→ evaluate diagnostic result
→ either stop with evidence needs
   or escalate a material decision
   or generate a clean implementation handoff
```

This workflow never modifies project source code.

## Roles

### `debug-and-deduce`

Owns diagnosis only:

- primary target vs contextual failures;
- evidence classes;
- causal reasoning;
- hypotheses and discriminating checks;
- verified causal chain;
- correction target;
- open decisions.

### `gen-prompt-from-discussion`

Owns the implementation handoff only after diagnosis is ready.

It must receive a filtered, self-contained description of the **primary target**, not the full raw debugging conversation.

### `/prepare-task`

Owns broader planning when a verified diagnosis still leaves a material architecture, product, public-contract, persistence, cross-cutting, or domain decision that an executor should not invent.

## Workflow

### 1. Establish the requested diagnostic target

Resolve what the user actually wants explained before deep investigation.

Treat unrelated screen/product/domain failures as context unless the user explicitly asks to diagnose them too.

Do not let a detailed contextual error redefine the workflow target.

### 2. Run `debug-and-deduce`

Use the diagnostic skill as the authoritative diagnostic phase.

Do not independently duplicate its investigation unless its result is internally contradictory or lacks a required field for routing.

The expected diagnostic states are:

- `CAUSE_VERIFIED`
- `LIKELY_CAUSE_NEEDS_VALIDATION`
- `MULTIPLE_PLAUSIBLE_CAUSES`
- `INSUFFICIENT_EVIDENCE`

### 3. Stop on unresolved diagnosis

For:

- `LIKELY_CAUSE_NEEDS_VALIDATION`
- `MULTIPLE_PLAUSIBLE_CAUSES`
- `INSUFFICIENT_EVIDENCE`

return the diagnostic result and its next discriminating check.

Do not call `gen-prompt-from-discussion`.
Do not create an implementation prompt.
Do not invent a fix.

### 4. Evaluate `CAUSE_VERIFIED`

A verified cause is necessary but not sufficient for implementation handoff.

Read these fields from the diagnosis:

- `Primary Target`
- `Verified Cause`
- `Causal Chain`
- `Correction Target`
- `Open Decisions`
- `Contextual Issues`

Then apply the routing gate.

#### Route A — implementation handoff ready

Use when all are true:

- the cause is verified;
- the correction target is bounded;
- no material open decision remains;
- the correction does not depend on an unresolved hypothesis;
- the target belongs to the user's requested system/problem;
- no architecture/product/public-contract/persistence/domain choice must be invented by the executor.

Then call `gen-prompt-from-discussion`.

#### Route B — planning required

Use when the diagnosis is verified but `Open Decisions` contains a material choice involving architecture, product behavior, public contract, persistence, cross-cutting design, or domain semantics.

Return:

```text
PREPARE_TASK_RECOMMENDED
<specific verified diagnosis and the material decision(s) that still require planning>
```

Do not manufacture a specific solution merely to avoid planning.

## Context Filtering Before Handoff

Before calling `gen-prompt-from-discussion`, construct a filtered handoff basis containing only information materially useful to the **primary target**.

Include:

- verified symptom;
- verified cause;
- minimal causal chain;
- bounded correction target;
- evidence-backed affected areas;
- relevant constraints;
- required verification;
- unresolved non-material uncertainty, if any.

Exclude:

- contextual screen/product root causes;
- contextual implementation details;
- speculative fixes discussed during debugging;
- superseded hypotheses;
- unrelated trace events;
- workaround ideas unless they are required constraints;
- implementation alternatives that were never `DECIDED`.

A contextual path may appear in the handoff only when it is necessary to reproduce or verify the **primary** defect.

## Decision Discipline

`CAUSE_VERIFIED` means the causal diagnosis is verified.

It does **not** mean every proposed correction strategy is `DECIDED`.

Example:

```text
VERIFIED:
screen_path is passed as repo_path and the coder requires a valid Git repository.

NOT AUTOMATICALLY DECIDED:
- search ancestors and use the first Git root;
- reject non-Git paths;
- clone/copy to a temporary repo;
- support a non-worktree workspace.
```

If the executor can safely determine the local implementation from existing authoritative contracts without making a material design decision, the handoff may remain bounded and implementation-ready.

If choosing among alternatives changes architecture/product behavior/contracts, route to planning.

## `gen-prompt-from-discussion` Invocation Contract

When Route A applies, use `gen-prompt-from-discussion` as a downstream skill rather than imitating its output manually.

Pass the filtered diagnostic basis as source material and request an `IMPLEMENTATION_HANDOFF` for the primary target.

Preserve the epistemic states from debugging.

Do not ask `gen-prompt-from-discussion` to re-investigate the issue.

### Verbatim Output Rule

When `gen-prompt-from-discussion` returns:

```text
PROMPT_READY
# ...
```

return that output **verbatim** as the handoff portion of the workflow result.

Do not:

- wrap it in a Markdown code fence;
- add `## Handoff de Implementação` around it;
- write "Abaixo está o prompt";
- rename its headings;
- paraphrase it;
- create an Option 1 / Option 2;
- append contextual bug fixes.

The workflow may present the diagnostic result before the handoff, but the downstream `PROMPT_READY` block itself must remain untouched.

## Workaround vs. Product Correction

Operational workarounds may be useful, but keep them separate from the structural correction.

If a workaround is mentioned, label it as a workaround and do not let it become an implicit product decision.

Example:

```text
Operational workaround:
run against a known valid local Git repository.

Structural problem:
the runtime currently reaches coder delegation without a valid repo/workspace boundary.
```

## No Implementation Authorization

This workflow never edits project source code.

Neither:

- `CAUSE_VERIFIED`,
- a generated `PROMPT_READY`,
- nor artifact approval

constitutes authorization to implement.

Implementation still requires explicit current user intent such as implement, execute, apply, fix, or change.

## Output Behavior

### Unresolved diagnosis

Return the diagnostic skill's state and evidence/next check.

### Verified diagnosis requiring planning

Return:

```text
PREPARE_TASK_RECOMMENDED
...
```

### Verified diagnosis ready for implementation handoff

Present a concise diagnostic conclusion if useful, then append the exact downstream output:

```text
PROMPT_READY
# ...
```

Do not create a second prompt.

## Success Criteria

A successful workflow has all of these properties:

- only the requested target receives diagnosis depth;
- contextual failures remain bounded;
- uncertainty is preserved correctly;
- the workflow stops when more evidence is needed;
- material design decisions are not invented;
- implementation-ready verified diagnoses become a single standard handoff;
- `gen-prompt-from-discussion` owns the prompt format;
- no source code is modified.

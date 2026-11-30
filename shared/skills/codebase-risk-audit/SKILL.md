---
name: codebase-risk-audit
description: Conduct a skeptical, depth-first risk audit of a bounded repository module, directory, or flow at rest—identifying concrete latent defects and structural fragilities prioritized by severity and formatted as actionable backlog candidates for downstream toolkit workflows without modifying source code. Use when a code area matters and needs a prioritized defect inventory before planning work.
---

# Codebase Risk Audit

Use this skill when you want to proactively audit a bounded module, directory, service, or critical flow at rest—before a runtime incident or ticket exists—to uncover latent defects and high-impact structural fragilities.

## Goal

Inspect code at rest with a skeptical, failure-mode-driven lens to uncover concrete latent defects and structural fragilities before they cause runtime incidents or silently block safe change, turning passive findings into prioritized, evidence-backed backlog candidates ready for human triage and downstream toolkit routing.

## When to Use

Use this skill when one or more of the following are true:

- you want to know what the most fragile parts of a bounded module or directory are and how they could fail;
- you want to drill deeply into specific hotspots surfaced by `codebase-briefing`;
- you are auditing critical or legacy code before planning changes or building a hardening/technical-debt backlog grounded in evidence.

## When Not to Use

Do not use this skill when:

- you need broad executive orientation over an unfamiliar area — use `codebase-briefing`;
- you are diagnosing an observed runtime failure, exception, log, or failing test — use `debug-and-deduce` or `debug-task`;
- you are reviewing an implementation diff against an approved plan — use `diff-reviewer` or `review-task`;
- you are investigating or planning an already-defined task — use `prove-before-plan` or `prepare-task`;
- the target is an entire large repository without a bounded slice — return `AUDIT_SCOPE_TOO_BROAD` and recommend `codebase-briefing` or a narrower slice first.

## Core Principle

Skeptical, failure-mode-driven reading.

Do not summarize the happy path. Ask:

> Under what realistic inputs, state transitions, partial failures, concurrency, resource limits, or future changes will this code fail silently, corrupt state, leak resources, violate contracts, or block safe modification?

Every finding must be anchored in directly inspected code—never generic checklists or style preferences.

## Scope Gate & Intentional Constraints

1. Confirm a bounded target (module, directory, service, critical flow, or hotspot list) and optional focus lens (e.g., resilience/concurrency, persistence, contracts, security, or balanced).
2. Consult existing project knowledge first to identify documented intentional constraints or accepted trade-offs so intentional limitations are not misreported as defects. Still flag code-vs-doc drift if implementation contradicts stated guarantees.
3. If the target is too large for honest depth-first inspection within context, stop and return `AUDIT_SCOPE_TOO_BROAD` with concrete slices or recommend running `codebase-briefing` first.

## Audit Lenses

Apply only the lenses genuinely relevant to the audited target (never force irrelevant categories):

- **Silent Failure Modes & Error Handling**: swallowed exceptions, `catch-and-ignore`, misleading fallbacks, partial failures reported as success, broken domain invariants.
- **State, Concurrency, Async & Resource Lifecycle**: shared mutable state, race conditions, ordering assumptions, missing `await`, unclosed resources/connections/tasks/files, non-idempotent retries, missing timeouts or bounds.
- **Boundaries, Contracts & Drift**: unvalidated external or boundary inputs, implicit cross-module contracts, silent schema/API/documentation divergence.
- **Persistence & Data Integrity**: misplaced transaction boundaries, unbounded queries or N+1 hot paths, multi-step writes without atomicity or compensation, unsafe cascading or ordering assumptions.
- **Security & Trust Boundaries** *(when applicable)*: authentication/authorization gaps, injection or path traversal, sensitive data exposure, untrusted boundary inputs.
- **Structural Fragility & Verification Blind Spots**: tight coupling or god-orchestrators with high blast radius, critical business invariants completely unprotected by tests.

## Epistemic Classification & Anti-Noise Discipline

### Epistemic Classes

Every material finding MUST declare **exactly one** epistemic class:

- `CONFIRMED_DEFECT` — latent bug directly proven by the inspected code (e.g., reachable wrong branch, guaranteed resource leak, violated contract, unreachable guard);
- `VERIFIED_FRAGILITY` — concrete structural risk with a demonstrable failure mechanism in the inspected code (e.g., non-atomic read-modify-write, unbounded loop/query, swallowed exception across a critical boundary);
- `HYPOTHESIS_NEEDS_CHECK` — credible high-impact concern whose confirmation depends on uninspected callers, external config, schema, or runtime state (**mandatory**: state the exact cheapest discriminating check to confirm or falsify it).

Do not upgrade `HYPOTHESIS_NEEDS_CHECK` to `CONFIRMED_DEFECT` without direct code evidence.

### Severity Tiers

Rank findings by `Severity × Realism × Blast Radius`:

- `CRITICAL` — credible risk of data corruption, silent wrong business outcome, security breach, outage/hang, or irreversible failure;
- `HIGH` — credible production incident risk, major fragility under failure, edge, or load conditions, or severe impediment to safe change;
- `MEDIUM` — meaningful structural weakness or maintenance hazard worth planned hardening.

### Focus Cap & Consolidation

Report at most **5–7 material findings** by default, ordered highest priority first.

Consolidate repeated occurrences of the same underlying pattern into one finding with multiple evidence anchors rather than inflating the count.

### Anti-Noise Rules

- Never report cosmetic style, formatting, naming preferences, missing docstrings, or generic theoretical risks without concrete code anchors.
- Never manufacture findings merely to avoid returning `NO_MATERIAL_RISKS_FOUND`.

## Actionable Backlog Format & Downstream Routing

Assign stable sequential IDs within the audit: `RA-001`, `RA-002`, ...

Include for each finding:

- **ID + concise title**
- **Severity** (`CRITICAL` | `HIGH` | `MEDIUM`) + **Epistemic Status** (`CONFIRMED_DEFECT` | `VERIFIED_FRAGILITY` | `HYPOTHESIS_NEEDS_CHECK`)
- **Evidence**: concrete `file:symbol/lines` anchors
- **Failure Mechanism**: concrete trigger → inspected code path → failure outcome
- **Impact / Blast Radius**
- **Next Check** *(mandatory when `HYPOTHESIS_NEEDS_CHECK`)*
- **Recommended Route** *(recommendation only—never invoked automatically)*:
  - `PREPARE_TASK` — for structural, architectural, contract, persistence, or multi-module changes with material design choices; include a compact **Task Seed** (suggested kebab-case slug/title, bounded problem statement, and anchor files) ready to pass to `/prepare-task`;
  - `GEN_PROMPT_FROM_DISCUSSION` — only for a `CONFIRMED_DEFECT` that is local, bounded, and has an unambiguous correction direction without open design decisions;
  - `VERIFY_FIRST` — for `HYPOTHESIS_NEEDS_CHECK` requiring a targeted code/runtime check or `debug-task` before becoming a task;
  - `ACCEPT_OR_MONITOR` — when the risk is real but current remediation cost outweighs practical impact.

## Volatility, Completion Boundary & No Implementation Authorization

- Strictly **volatile and read-only**: the conversation response itself is the audit report.
- Never create `workspaces/<PROJECT>/tasks/` directories, `investigation.md`, `plan.md`, or standalone files.
- Never modify project source code.
- Never invoke `/prepare-task`, `gen-prompt-from-discussion`, `debug-task`, or an executor automatically.
- Never prescribe patch-level code as `DECIDED`; an audit identifies problems and routes them for human triage.

## Output

Return **exactly one** primary completion state at the top:

- `AUDIT_COMPLETE` — prioritized material findings produced for user triage;
- `NO_MATERIAL_RISKS_FOUND` — inspected area is healthy under the applied lenses (explicitly lists inspected scope and lenses evaluated);
- `AUDIT_SCOPE_TOO_BROAD` — target is too wide for honest deep inspection (proposes bounded slices or running `codebase-briefing` first).

Typical output shape (include only sections that add value):

```text
<PRIMARY_STATE>

## Audit Scope & Lenses
## Prioritized Findings
## Backlog Triage Summary
## Secondary Observations
```

- `Audit Scope & Lenses`: target inspected, lenses applied, intentional constraints respected, and uninspected boundaries.
- `Prioritized Findings`: `RA-001` .. `RA-00N` using the backlog format above.
- `Backlog Triage Summary`: compact Markdown table (`ID | Severity | Status | Recommended Route | Task Seed / Next Step`).
- `Secondary Observations`: optional, maximum 2–3 brief bullets for non-material notes.

## Guardrails

Do not:

- modify project source code;
- create task artifacts (`investigation.md`, `plan.md`) or permanent project documentation;
- invoke downstream skills automatically;
- report cosmetic style, formatting, or naming preferences as findings;
- report generic theoretical risks without concrete code anchors;
- promote hypotheses to `CONFIRMED_DEFECT` without direct evidence;
- pad lists beyond the focus cap instead of consolidating patterns;
- manufacture defects when `NO_MATERIAL_RISKS_FOUND` is accurate;
- prescribe patch-level implementations as `DECIDED`;
- treat audit findings as authorization to implement changes.

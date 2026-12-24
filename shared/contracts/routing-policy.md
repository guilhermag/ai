# Routing Policy

Provider-agnostic, fail-closed policy for `host-subagents` and `orca-workers`. It adds discipline, never authorization. Targets are validated by the selected backend's rules (for Orca workers, the mode rules in `shared/contracts/orca-host-adapter.md`).

**Only exception:** when the request, the recorded authorization, or the user's `default_backend` key selects Orca workers, or a specific Orca agent/model is requested, the adapter's `Model-routing preferences and authorized fallback` section is the only exception to this policy's rules on binding sources, target replacement, and stopping or pausing on an unavailable or out-of-quota target. `host-subagents` runs have no such exception and do not need to open the adapter.

## Pre-dispatch triage (advisory)

- **Anchoring:** `anchored` (concrete files, symbols, or closed plan/diff known; favors starting at `Base`) vs. `exploratory` (broad/open-ended discovery or ambiguous contract; may justify higher starting effort or `Escalonado` when selected by the user or envelope).
- **Risk:** `low` (docs, templates, localized refactor/test), `medium` (multi-file logic, shared contracts, API/UI wiring), or `high` (DB schemas/queries/migrations, auth/security, concurrency, destructive ops, public/wire-contract changes).
- **Privacy / cloud restriction:** `standard` (cloud/hosted providers allowed per host/account) vs. `restricted` (local-only, no external/third-party cloud model, or restricted account/pool boundary). `restricted` narrows eligible targets to compliant options at **all** tiers; never silently route restricted content to an unapproved cloud model or pool. If no compliant option is available, stop with `HOST_CAPABILITY_UNAVAILABLE` (or pause to ask the user).

Triage never auto-switches backend, never selects `yolo`, never auto-overrides an explicit user agent/model/profile, and never bypasses authorization gates.

**Database/migration work** maps to `risk: high`, leaving existing DB/migration rules unchanged. When a task touches database schemas, queries, or migrations and no explicit tier or override was named, dispatching skills may suggest the `Crítico` tier for the user to decide; they never switch automatically.

## Quota pools

- The quota pool (`pessoal`, `work`, or any user-named opaque label) is **orthogonal** to capacity tier and task risk. Tier changes stay **within** the active pool unless the recorded authorization envelope explicitly authorizes cross-pool fallback.
- If a pool hits quota or rate limits with no pre-authorized cross-pool fallback, stop with `TASK_RUN_PAUSED` / `PROGRAM_PAUSED` (resumable limit) and ask the user; never silently switch pools (e.g., `pessoal` ↔ `work`).
- Pool labels live only in the user request, authorization envelope, run ledger, or the optional `config/model-routing.yaml`. Never add pool keys to `local.yaml` or `config/defaults.yaml`.
- Record the active pool label (or `not specified` / `host-default` when unset) in `task-run.md` (`## Triage, Pool, and Routing Policy`) and `program-execution.md` (`## Model / Effort`).

## Capacity ladder and effort caps

Concrete agent/model/effort bindings come from the user request, authorization envelope, or live host discovery via version-matched guides.

- **`Light` (optional, below Tier 1):** cheapest entry tier for small, anchored, low-risk work, used only when the request or envelope names it; its next step is `Base`.
- **`Base` (Tier 1):** fast, economical default for anchored, low-to-medium risk work and lightweight synthesis (`acceptance_test_plan`).
- **`Escalonado` (Tier 2):** stronger step after an objective gate failure at `Base`, or starting tier when explicitly selected for exploratory / medium-high risk work.
- **`Crítico` (Tier 3):** highest tier, for high-risk tasks or after an objective gate failure at `Escalonado` (within the envelope's authorized cap).
- **Effort cap (anti-overthinking):** avoid `xhigh` / `max` (or provider-equivalent maximum) as a default starting effort on any role or tier. Prefer `low`–`medium` for anchored reviews/synthesis and `medium`–`high` for planning/execution where warranted; allow `xhigh` / `max` only when explicitly named in the user request or authorization envelope for a specific `Crítico` role/step.

## Envelope-authorized per-role escalation

Silent agent substitution is forbidden. Switching a role's agent, model, effort, tier, or pool mid-run is permitted **only** when **all** six conditions hold:

1. **Pre-authorized verbatim:** the recorded authorization/envelope explicitly enables per-role escalation and specifies the allowed target tier/agent/model/effort, and whether cross-pool fallback is permitted (default: **not permitted**). Without pre-authorization, keep the role frozen and follow existing pause/stop rules.
2. **Objective, artifact-confirmed gate failure (never worker mail alone):**
   - The affected role is the one whose output failed the gate, never the reviewer that reported the failure.
   - `planner`: `PLAN_REFINEMENT_REQUIRED` with structural/material failure (or `PLAN_UNCHANGED` failing convergence), or `NEEDS_MORE_INVESTIGATION`.
   - `execution`: `PLAN_BLOCKED` (only when staying within approved scope and envelope; plan/contract changes still stop per existing gates), `IMPLEMENTATION_INCOMPLETE` (including circuit-breaker stops), or `CHANGES_REQUIRED` from `impl_review` (material or repeated defects).
   - `plan_review` / `impl_review`: no gate verdict escalates them; a stronger reviewer requires an explicit binding in the request or envelope.
   - **Not triggers:** infrastructure/host failures (uninstalled agent, `mode: manual`, failed pre-attach preflight, `agent_prompt_blocked`, idle timeout, ambiguous/open `Dispatches` row) and `acceptance_test_plan` override unavailability; they retain `HOST_CAPABILITY_UNAVAILABLE` / `TASK_RUN_PAUSED` / `PROGRAM_PAUSED`.
3. **One tier at a time:** escalate only the affected role, at most one tier (`Light` → `Base` → `Escalonado` → `Crítico`) within the envelope's authorized ladder/cap; never bulk-upgrade unaffected roles.
4. **Same pool and privacy boundary:** targets respect the active quota pool (unless cross-pool fallback is explicitly pre-authorized) and the triage privacy/cloud restriction across every tier.
5. **Pre-dispatch validation and gate preservation:** validate the escalated target under the selected backend's rules. If unavailable, uninstalled, `mode: manual`, or failing at runtime, stop with `HOST_CAPABILITY_UNAVAILABLE` without inventing another fallback. Escalation never bypasses `PLAN_APPROVED`, `PROGRAM_APPROVED`, DB/migration confirmation, write-ahead `Dispatches` reconciliation, or plan-review / implementation-review cycle limits.
6. **Audit logging first:** log the escalation in the run ledger **before** creating the escalated dispatch's write-ahead `INTENT_UNCONFIRMED` row.

A logged, authorized escalation meeting all six is not silent substitution; any unauthorized or unlogged switch is strictly forbidden.

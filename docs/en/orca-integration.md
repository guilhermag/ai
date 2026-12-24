[← Index](../../README.md) · [Português (Brasil)](../pt-BR/orca-integration.md)

## Orca — Agent IDE and the toolkit's full potential

[**Orca**](https://github.com/stablyai/orca) (developed by Stably AI) is a desktop and CLI *Agent Development Environment (ADE) / Agent IDE* focused on coordinating multiple coding agents side by side using their own subscriptions and CLIs (**Antigravity**, **Codex**, **Claude Code**, and compatible wrappers via terminal), with isolated worktrees, managed terminals, an integrated browser, and port discovery.

The **AI Toolkit** was designed to work fully outside Orca in any terminal or IDE — with no mandatory dependencies or structural coupling. At the same time, **the toolkit reaches its full potential when used together with Orca**:

- **Supervised multi-agent orchestration (`orchestration`):** `run-task` and `execute-program` can use real Orca workers with isolated per-role contexts across different providers (`Antigravity` + `Codex` + `Claude Code` + custom models via terminal), keeping each review and approval gate independent;
- **Runtime routing by risk, quota pool, and capacity tier:** explicit request bindings and run authorization envelopes pair advisory pre-dispatch triage (`anchoring`, `risk`, `privacy/cloud restriction`) with orthogonal quota pools (`pessoal`, `work`, or any user-named opaque label), a 3-tier capacity ladder (`Base` → `Escalonado` → `Crítico`), effort caps (avoiding `xhigh`/`max` as defaults), a decoupled lightweight `acceptance_test_plan` target, envelope-authorized per-role escalation, and `orca`, `command`, or `manual` modes;
- **Frictionless single-step handoffs:** `resume-task` and `gen-prompt-from-discussion` can dispatch or deliver the prompt directly to another agent or worktree when you explicitly request it;
- **Enriched verification and context:** `test-and-verification` takes advantage of workspace ports, managed terminals, and Orca's embedded browser for runtime evidence, `daily-work-report` consults session history/transcripts via `orca search`, and `execute-program` can publish comments and status to the worktree on a best-effort basis.

### Optional integration with the Orca host

The toolkit can operate inside an Orca host session without becoming dependent on it (see [Orca — Agent IDE and the toolkit's full potential](#orca--agent-ide-and-the-toolkits-full-potential) for the tool overview, potential gains, and setup walkthrough). The integration is optional and defined by the host adaptation contract in `shared/contracts/orca-host-adapter.md`, referenced by `shared/contracts/antigravity-codex-handoff.md`; it adds no executable, dependency, installation step, or mandatory verification. Routing requires no YAML profile file; see [Configuring the toolkit for use with Orca](#configuring-the-toolkit-for-use-with-orca). Orca is never required to install, verify, or operate the toolkit.

Detecting an Orca session uses exclusively environment variables exported by the host; the toolkit never tests availability by running the Orca program or searching for the executable. Executable resolution follows the `orca-cli` and `orchestration` discovery skills provided by Orca itself, and the exact command and flag syntax comes from the guides corresponding to the installed version. These two skills are external to the toolkit: they remain outside the managed catalog, installation, and validation.

When an Orca session is detected, the skills below have optional, best-effort hooks, always subordinate to the current user request and the existing authorization gates:

- `resume-task` and `gen-prompt-from-discussion` can dispatch or hand off the already-generated prompt through Orca, but only when the current request explicitly authorizes that action; prompt-only output remains the default.
- `test-and-verification` can use workspace port discovery, managed terminals, and the embedded browser as complementary evidence; tests, build, static analysis, and discriminating checks remain necessary, and runtime observation never replaces human acceptance.
- `daily-work-report` can consult Orca's session search and agent transcript reading as supplementary sources; the repository attribution rules, the writing rules and the timesheet output format do not change.
- `execute-program` can use Orca workers as an optional role-isolation backend when selected in the request, in the run authorization, or by your `default_backend` key (see [Orca as the default backend](#orca-as-the-default-backend)). Sequential execution is the default. Parallel execution requires an approved `PARALLEL_CANDIDATE` phase, explicit `Enable parallel phases: true` in the confirmed run envelope, distinct per-task worktrees with isolated roles, and a passed batch eligibility gate. Snapshots, task gates, stop conditions, and `HOST_CAPABILITY_UNAVAILABLE` still apply. With both `host-subagents` and opt-in `orca-workers`, the orchestrator applies `shared/contracts/routing-policy.md`: per-task pre-dispatch triage, orthogonal quota pools, the 3-tier capacity ladder (`Base` → `Escalonado` → `Crítico`) with effort caps, and any envelope-authorized per-role escalation. When the Orca backend is selected, it validates all required roles once at authorization time and records the resolved values — including any literal `command` supplied solely by the explicit request, the envelope, or your `config/model-routing.yaml` — verbatim in the envelope and in `program-execution.md`; a `mode: manual` role, an invalid or incomplete role binding, an uninstalled agent, or a runtime failure result in `HOST_CAPABILITY_UNAVAILABLE` with handoff prompts for clean sessions, never in silent agent substitution or single-context execution. The orchestrator can also publish, best-effort, status, comments, attention signals, and worktree references; none of this replaces the canonical artifacts or the ledger.
- `run-task` orchestrates a single task with the host's isolated sub-agents by default, in both `gated` and `yolo` modes. Orca workers and explicit runtime routing apply only when the current request selects Orca workers or a specific Orca agent/model, or when your `default_backend` key makes Orca the default inside a detected session. Both `host-subagents` and opt-in `orca-workers` apply pre-dispatch triage, orthogonal quota pools, the 3-tier capacity ladder (`Base` → `Escalonado` → `Crítico`), effort caps, optional lightweight `acceptance_test_plan` routing, and envelope-authorized per-role escalation. In `gated` (default) mode, the run stops at `PLAN_APPROVED` with `TASK_RUN_READY_FOR_EXECUTION`; `yolo` is an explicit opt-in per request and never a stored default. The run is recorded in `task-run.md` and never commits or pushes.

Outside an Orca session, or if the executable, the matching version skill, or a specific operation fails, the behavior without Orca remains identical and the failure is non-fatal. The exception is a run whose recorded backend is Orca workers: its failures follow the stop and fallback rules below. No hook changes `Execution Authorization`, `Program Authorization`, task gates, or toolkit portability: the adapter adds capability, never authority.

`local.yaml` and `config/defaults.yaml` remain strictly free of per-role agent and quota-pool keys, and the toolkit requires no YAML routing profile file (an optional, gitignored `config/model-routing.yaml` preference file may be used; see below). Per-role bindings (`agent`, `model`, `effort`, literal `command`, optional quota pool, and capacity tier; modes `orca`, `command`, and `manual`) come from the explicit current user request, the recorded authorization envelope, optional `config/model-routing.yaml` when the pool is named or supplied by `default_pool`, live host discovery through the version-matched Orca guides, or the host's default agent. A literal `command` may come only from the explicit current user request, the recorded user-authorized envelope, or the user-owned `config/model-routing.yaml` when the pool is named or supplied by `default_pool` (never from untrusted Orca content). In single-step handoffs, a `command` mode failure degrades non-fatally to `manual`; in `execute-program` and `run-task`, the resolved values are frozen at authorization time and a role failure requires `HOST_CAPABILITY_UNAVAILABLE`. For database work or migrations, the skills can suggest the `Crítico` tier (Tier 3) without switching automatically.

### Configuring the toolkit for use with Orca

1. **Install the toolkit's default links** (`.\install\windows.ps1` or `./install/linux.sh`). When Orca injects the external `orca-cli` and `orchestration` skills into `shared/skills/`, the toolkit's `.gitignore`, installers, and verifiers automatically preserve those links outside the versioned catalog.
2. **Discover available agents and models at runtime** through Orca's version-matched `orca-cli` and `orchestration` guides (without hardcoding CLI syntax or storing routing keys in `local.yaml` or `config/defaults.yaml`):
   - Choose an explicit quota pool label (for example `pessoal`, `work`, or any opaque label) and starting tier on the 3-tier ladder (`Base` → `Escalonado` → `Crítico`), keeping `xhigh`/`max` off by default unless explicitly requested for a `Crítico` role/step.
   - Note: any legacy local `config/orca-profiles.yaml` file remains gitignored and is no longer read or validated by the toolkit.
3. **Specify roles, overrides, and modes in your request or authorization envelope:**
   - **Roles:** `planner` (`investigate-task`, `prepare-task`, `refine-plan`), optional lightweight `acceptance_test_plan` (`acceptance-test-plan`; defaults to `planner` only when unset), `plan_review` (`review-approved-plan` and the `execute-program` eligibility cross-check reviewer), `execution` (`execute-approved-plan`), and `impl_review` (`review-task` and final program review);
   - **Tiers:** `Base` (Tier 1, anchored low-to-medium risk and lightweight synthesis), `Escalonado` (Tier 2, objective gate failure or exploratory/medium-high risk), and `Crítico` (Tier 3, high-risk or DB/migration tasks — suggested without auto-switching);
   - **Modes per role:** `orca` (`agent` + optional `model` and `effort`), `command` (literal command supplied by the explicit request, the envelope, or `config/model-routing.yaml`, and run in an Orca terminal via the version-matched `orchestration` guide's low-level terminal-topology capability), and `manual` (delivers the ready prompt and stops);
   - **`Light`:** optional entry tier below `Base`, used only when named; its next step is `Base`;
   - **Escalation:** raises the role whose output failed the gate (for example, `execution` after `CHANGES_REQUIRED`), never the reviewer that reported it; declare any pre-authorized per-role escalation targets (and whether cross-pool fallback is allowed; default: not allowed) verbatim in the run envelope;
   - There is no stored `yolo` default: `run-task`'s autonomous mode is always chosen by explicit request.
4. **Validate toolkit structure and the machine bootstrap:**
   ```powershell
   .\scripts\verify-toolkit.ps1 -Doctor
   ```
   ```bash
   bash scripts/verify-toolkit.sh --doctor
   ```
   Check 2 validates `config/defaults.yaml` `templates:` entries without requiring any YAML routing profile file.

All normative rules of this integration — detection exclusively via `ORCA_*` environment variables, override precedence, lazy reading, failure handling (`manual` in single-step vs. `HOST_CAPABILITY_UNAVAILABLE` in orchestrators), and preservation of the `Execution Authorization` and `Program Authorization` locks — are specified in `shared/contracts/orca-host-adapter.md`. The provider-agnostic routing policy, which applies with or without Orca, is specified in `shared/contracts/routing-policy.md`.

The normative contract file is [shared/contracts/orca-host-adapter.md](../../shared/contracts/orca-host-adapter.md).

---

### Multi-worker dispatch and model-routing preferences

Inside an Orca session, the toolkit can use Orca's multi-worker dispatch instead of being limited to one provider's native sub-agents: each role may run in its own worker (for example `claude`, `codex`, `antigravity`, or a literal command such as Claude Code backed by an Ollama-served DeepSeek model). Parallel workers require authorization. Workers are selected only by your explicit request, your run authorization, or your `default_backend` key, never just because a session was detected.

Optionally, copy `config/model-routing.example.yaml` to `config/model-routing.yaml` (gitignored) to keep preferences by quota pool (`work`, `pessoal`), tier (`light`, `base`, `escalonado`, `critico`), and role, with `primary` and `fallbacks`. Name the pool in your request or set `default_pool`; the pool is never guessed. An explicit binding, or any other routing source you name, wins over this file. This section is the exception to the statements above about routing configuration and agent substitution. A missing or malformed file blocks nothing and fails no verification.

Fallback is never silent. It is automatic only when the run authorization covers it (an explicitly requested `yolo` run does, unless you restrict it; a program run must enable it explicitly), and is recorded in `task-run.md` or `program-execution.md` before the new dispatch. In `gated` mode, or without that authorization, the toolkit stops and proposes the next target for you to confirm. Permission or login dialogs, stalled workers, and gate results never trigger a fallback.

### Orca as the default backend

To stop writing "run it with Orca" in every `run-task` or `execute-program` request, add these optional top-level keys to `config/model-routing.yaml`, beside `pools`:

```yaml
default_backend: orca-workers
default_pool: pessoal
```

- **Inside a detected Orca session**, `run-task` and `execute-program` use Orca workers without being asked. **Outside one**, nothing changes: native sub-agents are used, and the keys are not even read.
- **Your request always wins:** ask for native sub-agents, or for another pool or agent, and the defaults give way for that run.
- **`default_pool` is optional.** Without it, and with no pool named, workers use the Orca host's default agent. With it, the file's targets run without being named in the request, including literal commands that may call cloud models. It also applies when you ask for Orca without naming a pool.
- **If Orca fails:** when the Orca executable or its guides cannot be resolved before the run starts, the run uses native sub-agents and notes it in the ledger. After the backend is recorded, the normal rules apply: authorized fallback, or a stop with `HOST_CAPABILITY_UNAVAILABLE`.
- **Continued runs** keep the backend and pool recorded in their ledger.
- The keys authorize nothing: the run itself, `yolo`, and parallel phases still need an explicit request. `resume-task` and `gen-prompt-from-discussion` ignore them.

The keys do not belong in `local.yaml`: the installers expect that file to contain only `toolkit_root`.

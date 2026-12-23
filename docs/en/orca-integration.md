[← Index](../../README.md) · [Português (Brasil)](../pt-BR/orca-integration.md)

## Orca — Agent IDE and the toolkit's full potential

[**Orca**](https://github.com/stablyai/orca) (developed by Stably AI) is a desktop and CLI *Agent Development Environment (ADE) / Agent IDE* focused on coordinating multiple coding agents side by side using their own subscriptions and CLIs (**Antigravity**, **Codex**, **Claude Code**, and compatible wrappers via terminal), with isolated worktrees, managed terminals, an integrated browser, and port discovery.

The **AI Toolkit** was designed to work fully outside Orca in any terminal or IDE — with no mandatory dependencies or structural coupling. At the same time, **the toolkit reaches its full potential when used together with Orca**:

- **Supervised multi-agent orchestration (`orchestration`):** `run-task` and `execute-program` can use real Orca workers with isolated per-role contexts across different providers (`Antigravity` + `Codex` + `Claude Code` + custom models via terminal), keeping each review and approval gate independent;
- **Routing by cost, speed, and risk profile:** `config/orca-profiles.yaml` allows choosing among `barato`, `default`, and `critico` for `planner`, `plan_review`, `execution`, and `impl_review` using `orca`, `command` (for example `ollama launch claude ...`), or `manual` modes;
- **Frictionless single-step handoffs:** `resume-task` and `gen-prompt-from-discussion` can dispatch or deliver the prompt directly to another agent or worktree when you explicitly request it;
- **Enriched verification and context:** `test-and-verification` takes advantage of workspace ports, managed terminals, and Orca's embedded browser for runtime evidence, `daily-work-report` consults session history/transcripts via `orca search`, and `execute-program` can publish comments and status to the worktree on a best-effort basis.

### Optional integration with the Orca host

The toolkit can operate inside an Orca host session without becoming dependent on it (see [Orca — Agent IDE and the toolkit's full potential](#orca--agent-ide-and-the-toolkits-full-potential) for the tool overview, potential gains, and setup walkthrough). The integration is optional and defined by the host adaptation contract in `shared/contracts/orca-host-adapter.md`, referenced by `shared/contracts/antigravity-codex-handoff.md`; it adds no executable, dependency, installation step, or mandatory verification. The only optional routing configuration is the `config/orca-profiles.yaml` file described in [Configuring the toolkit for use with Orca](#configuring-the-toolkit-for-use-with-orca). Orca is never required to install, verify, or operate the toolkit.

Detecting an Orca session uses exclusively environment variables exported by the host; the toolkit never tests availability by running the Orca program or searching for the executable. Executable resolution follows the `orca-cli` and `orchestration` discovery skills provided by Orca itself, and the exact command and flag syntax comes from the guides corresponding to the installed version. These two skills are external to the toolkit: they remain outside the managed catalog, installation, and validation.

When an Orca session is detected, the skills below have optional, best-effort hooks, always subordinate to the current user request and the existing authorization gates:

- `resume-task` and `gen-prompt-from-discussion` can dispatch or hand off the already-generated prompt through Orca, but only when the current request explicitly authorizes that action; prompt-only output remains the default.
- `test-and-verification` can use workspace port discovery, managed terminals, and the embedded browser as complementary evidence; tests, build, static analysis, and discriminating checks remain necessary, and runtime observation never replaces human acceptance.
- `daily-work-report` can consult Orca's session search and agent transcript reading as supplementary sources; the repository attribution rules, the writing rules and the timesheet output format do not change.
- `execute-program` can use Orca workers as an optional role-isolation backend when explicitly selected in the request or run authorization. Sequential execution is the default. Parallel execution requires an approved `PARALLEL_CANDIDATE` phase, explicit `Enable parallel phases: true` in the confirmed run envelope, distinct per-task worktrees with isolated roles, and a passed batch eligibility gate. Snapshots, task gates, stop conditions, and `HOST_CAPABILITY_UNAVAILABLE` still apply. When the Orca backend is explicitly chosen, the orchestrator can resolve roles from the optional profiles (`barato`, `default`, `critico`) once at authorization time and records the resolved values — including the literal `command` — verbatim in the envelope and in `program-execution.md`; a `mode: manual` role, a missing profile or role, an uninstalled agent, or a runtime failure result in `HOST_CAPABILITY_UNAVAILABLE` with handoff prompts for clean sessions, never in silent agent substitution or single-context execution. The orchestrator can also publish, best-effort, status, comments, attention signals, and worktree references; none of this replaces the canonical artifacts or the ledger.
- `run-task` orchestrates a single task with the host's isolated sub-agents by default, in both `gated` and `yolo` modes, regardless of Orca and `config/orca-profiles.yaml`. Orca workers and routing profiles apply only when the current request explicitly selects workers, a profile, or an Orca agent/model; invoking `run-task` alone does not read the profiles file. In `gated` (default) mode, the run stops at `PLAN_APPROVED` with `TASK_RUN_READY_FOR_EXECUTION`; `yolo` is an explicit opt-in per request and never a stored default. The run is recorded in `task-run.md` and never commits or pushes.

Outside an Orca session, or if the executable, the matching version skill, or a specific operation fails, the behavior without Orca remains identical and the failure is non-fatal. No hook changes `Execution Authorization`, `Program Authorization`, task gates, or toolkit portability: the adapter adds capability, never authority.

`local.yaml` and `config/defaults.yaml` remain strictly free of per-role agent keys. The only routing configuration is the optional `config/orca-profiles.yaml` file at the toolkit root (profiles `barato`, `default`, and `critico`; roles `planner`, `plan_review`, `execution`, and `impl_review`; modes `orca`, `command`, and `manual`), read only after the current request explicitly selects Orca dispatch or workers. Profiles never select the backend or trigger dispatch on their own. In single-step handoffs, a `command` mode failure degrades non-fatally to `manual`; in `execute-program` and `run-task`, the values are frozen at authorization time and a role failure requires `HOST_CAPABILITY_UNAVAILABLE`. For database work or migrations, the skills can suggest `critico` without switching automatically. The schema is documented by `config/orca-profiles.example.yaml` and validated by Check 2.

### Configuring the toolkit for use with Orca

1. **Install the toolkit's default links** (`.\install\windows.ps1` or `./install/linux.sh`). When Orca injects the external `orca-cli` and `orchestration` skills into `shared/skills/`, the toolkit's `.gitignore`, installers, and verifiers automatically preserve those links outside the versioned catalog.
2. **Create your personal profiles file in the `config/` folder** (optional):
   ```powershell
   Copy-Item config/orca-profiles.example.yaml config/orca-profiles.yaml
   ```
   ```bash
   cp config/orca-profiles.example.yaml config/orca-profiles.yaml
   ```
   - The `config/orca-profiles.yaml` file is personal and ignored by Git (`.gitignore`); `config/local.yaml` and `config/defaults.yaml` remain strictly free of routing keys.
   - Without this file, the toolkit continues to work normally with the host's default agent.
3. **Adjust roles and modes according to your installed subscriptions/CLIs:**
   - **Profiles:** `barato` (economical and fast), `default` (cost-benefit), and `critico` (strongest for sensitive tasks; for database/migrations the skills suggest `critico` without switching on their own);
   - **Roles:** `planner` (`investigate-task`, `prepare-task`, `refine-plan`, `acceptance-test-plan`), `plan_review` (`review-approved-plan` and the `execute-program` eligibility cross-check reviewer), `execution` (`execute-approved-plan`), and `impl_review` (`review-task` and final program review);
   - **Modes per role:** `orca` (`agent` + optional `model` and `effort`), `command` (literal command in the Orca terminal via `low-level-topology.md`), and `manual` (delivers the ready prompt and stops);
   - There is no stored `yolo` default: `run-task`'s autonomous mode is always chosen by explicit request.
4. **Validate the schema and the machine bootstrap:**
   ```powershell
   .\scripts\verify-toolkit.ps1 -Doctor
   ```
   ```bash
   bash scripts/verify-toolkit.sh --doctor
   ```
   Check 2 validates `config/orca-profiles.example.yaml` always and validates `config/orca-profiles.yaml` when present.

All normative rules of this integration — detection exclusively via `ORCA_*` environment variables, override precedence, lazy reading, failure handling (`manual` in single-step vs. `HOST_CAPABILITY_UNAVAILABLE` in orchestrators), and preservation of the `Execution Authorization` and `Program Authorization` locks — are specified in `shared/contracts/orca-host-adapter.md`.

The normative contract file is [shared/contracts/orca-host-adapter.md](../../shared/contracts/orca-host-adapter.md).

---

### Multi-worker dispatch and model-routing preferences

Inside an Orca session, the toolkit can use Orca's multi-worker dispatch instead of being limited to one provider's native sub-agents: each role may run in its own worker (for example `claude`, `codex`, `antigravity`, or a literal command such as Claude Code backed by an Ollama-served DeepSeek model). Parallel workers require authorization. Workers are selected only by your explicit request or run authorization, never just because a session was detected.

Optionally, copy `config/model-routing.example.yaml` to `config/model-routing.yaml` (gitignored) to keep preferences by quota pool (`work`, `pessoal`), tier (`light`, `base`, `escalonado`, `critico`), and role, with `primary` and `fallbacks`. Name the pool in your request; the pool is never guessed. An explicit binding, or any other routing source you name, wins over this file. This section is the exception to the statements above about routing configuration and agent substitution. A missing or malformed file blocks nothing and fails no verification.

Fallback is never silent. It is automatic only when the run authorization covers it (an explicitly requested `yolo` run does, unless you restrict it; a program run must enable it explicitly), and is recorded in `task-run.md` or `program-execution.md` before the new dispatch. In `gated` mode, or without that authorization, the toolkit stops and proposes the next target for you to confirm. Permission or login dialogs, stalled workers, and gate results never trigger a fallback.

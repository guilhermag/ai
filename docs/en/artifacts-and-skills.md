[← Index](../../README.md) · [Português (Brasil)](../pt-BR/artifacts-and-skills.md)

## Toolkit structure

```text
.ai/
├── README.md
├── docs/
│   ├── en/
│   │   ├── workflows.md
│   │   ├── artifacts-and-skills.md
│   │   ├── orca-integration.md
│   │   ├── bootstrap-and-homologation.md
│   │   └── principles-and-antipatterns.md
│   └── pt-BR/
│       ├── README.md
│       ├── workflows.md
│       ├── artifacts-and-skills.md
│       ├── orca-integration.md
│       ├── bootstrap-and-homologation.md
│       └── principles-and-antipatterns.md
├── install/
│   ├── windows.ps1
│   └── linux.sh
├── scripts/
│   ├── verify-toolkit.ps1
│   └── verify-toolkit.sh
├── config/
│   ├── defaults.yaml
│   └── local.example.yaml
├── shared/
│   ├── contracts/
│   ├── skills/
│   └── templates/
│       ├── investigation.md
│       ├── plan.md
│       ├── plan-review.md
│       ├── execution.md
│       ├── review.md
│       ├── acceptance.md
│       ├── program.md
│       ├── program-review.md
│       ├── program-execution.md
│       ├── task-run.md
│       ├── dispatch-planner.md
│       ├── dispatch-plan-review.md
│       ├── dispatch-refinement.md
│       ├── dispatch-refinement-revalidation.md
│       ├── dispatch-execution.md
│       ├── dispatch-impl-review.md
│       ├── dispatch-eligibility-cross-check.md
│       └── dispatch-final-program-review.md
├── antigravity/
│   └── GEMINI.md
├── codex/
│   └── instructions/
├── claude/
│   └── instructions/
└── workspaces/
    └── PROJECT_NAME/
        ├── tasks/
        │   └── TASK_NAME/
        │       ├── investigation.md
        │       ├── plan.md
        │       ├── plan-review.md
        │       ├── execution.md
        │       ├── review.md
        │       ├── acceptance.md
        │       └── task-run.md
        └── programs/
            └── PROGRAM_NAME/
                ├── program.md
                ├── program-review.md
                └── program-execution.md
```

### Responsibilities by area

`install/`  
Idempotent bootstrap scripts to prepare a new machine, create the `local.yaml` files, and configure the global links for Antigravity, Codex, and Claude Code.

`scripts/` contains the local verifiers for the toolkit's structural integrity.

`config/`  
Versionable structural configuration of the toolkit (`config/defaults.yaml` and `config/local.example.yaml`), strictly free of per-role agent or quota-pool keys.

`shared/templates/`  
Canonical artifact templates shared by the agents.

`shared/skills/`  
Single catalog of managed skills, shared by Antigravity, Codex, and Claude Code (single source). External skills injected by hosts, such as Orca's `orca-cli` and `orchestration`, may appear in this folder as links, but they remain outside the managed catalog and are neither installed nor validated by the toolkit.

`antigravity/`  
Global rules (`GEMINI.md`) specific to Antigravity.

`codex/`  
Rules specific to Codex.

`claude/`  
Rules (`CLAUDE.md`) specific to Claude Code.

`shared/contracts/`  
Toolkit contracts. `shared/contracts/antigravity-codex-handoff.md` defines artifact ownership, states, transitions, and invariants. `shared/contracts/routing-policy.md` defines the provider-agnostic routing policy (pre-dispatch triage, quota pools, capacity ladder, effort caps, and envelope-authorized escalation). `shared/contracts/orca-host-adapter.md` defines the optional integration with the Orca host, without changing the handoff contract or the authorization gates.

`workspaces/`  
Local, gitignored (`/workspaces/*/`), and ephemeral operational state of tasks. It protects data and IP boundaries across personal and corporate repositories. It does not replace the official documentation of the projects.

---

## Project knowledge vs. toolkit knowledge

Each project can have its own knowledge area for AI agents and tools.

This structure remains the durable knowledge source for that project.

The personal toolkit must not compete with it.

```text
Project knowledge
= how the system works

.ai
= how the user works with agents

.ai/workspaces
= operational state of tasks
```

When an investigation reveals durable, reusable knowledge about the project, the `repository-cartographer` skill can help promote it to the knowledge area already existing in the repository.

Consolidation has two triggers. During investigation, `repository-cartographer` can promote durable knowledge found in the repository. After delivery, the same skill can distill the current state of the system, including living specs, from a delivered task or program into the target repository's existing documentation.

Post-delivery consolidation writes present-tense current-state truth, applies a materiality filter that skips trivial changes, and never dumps raw `plan.md`, `plan-review.md`, `execution.md`, `review.md`, `program.md`, `program-review.md`, or `program-execution.md` text into the repository. It requires explicit user authorization and is never invoked automatically.

---

## Artifacts of a task

### `investigation.md`

Produced mainly by Antigravity.

Records:

- problem;
- requested outcome;
- current implementation state;
- observed behavior;
- relevant flow;
- evidence;
- verified facts;
- inferences;
- hypotheses;
- root cause when proven;
- existing behavior that must be preserved;
- missing or incorrect behavior;
- risks.

### `plan.md`

Owner: Antigravity.

It is the implementation contract.

It must state:

- objective;
- current behavior;
- expected behavior;
- evidence;
- root cause when applicable;
- scope;
- out of scope;
- existing behavior to preserve;
- affected areas;
- implementation steps;
- technical test plan;
- manual acceptance strategy;
- acceptance criteria;
- risks;
- assumptions;
- notes for handoff.

### `plan-review.md`

Owner: Codex or Claude Code as independent plan reviewer.

Records the persistent state of the plan review cycle:

- model and effort used in the session (when known);
- review mode (`INITIAL_REVIEW`, `REFINEMENT_REVALIDATION`, or scope change);
- current cycle;
- authoritative basis used in the review;
- findings with stable IDs (`PR-001`, `PR-002`, ...);
- closure of previous findings;
- new material findings;
- non-blocking observations;
- review scope change;
- convergence state;
- verdict.

The goal is to allow focused revalidation without reopening a full audit each cycle.

### `execution.md`

Owner: Codex or Claude Code.

Records:

- execution state;
- model and effort used in the session (when known);
- plan used;
- review used, when applicable;
- changes made;
- files changed;
- review findings addressed, when applicable;
- tests and verifications;
- results;
- acceptance criteria;
- deviations from the plan;
- problems encountered;
- remaining limitations and risks.

### `review.md`

Owner: Antigravity.

Records:

- model and effort used in the session (when known);
- adherence to the plan;
- acceptance criteria;
- findings;
- scope control;
- verification quality;
- readiness for manual validation;
- regression risks;
- final verdict.

### `acceptance.md`

Owner: Antigravity, as the generator of the human validation script.

It is optional and should be created only when the task benefits from manual validation by a user, developer, QA, or operator.

Records:

- decision on the need for manual validation;
- environment and preconditions;
- test data;
- `USER_MANUAL` scenarios;
- `DEVELOPER_MANUAL` scenarios;
- `OPERATOR_MANUAL` scenarios;
- expected results;
- evidence to capture;
- known limitations;
- final human acceptance checklist.

Creating the file does not mean the manual tests have already been executed.

### `task-run.md`

Owner: single-task orchestrator (`run-task`).

It is the ledger of a `run-task` run (`gated` or `yolo` mode):

- user authorization recorded verbatim;
- isolation backend selected (`host-subagents` or `orca-workers`, or `none` when no backend remained usable);
- mode (`gated` or `yolo`);
- triage, active quota pool, initial tier, and pre-authorized escalation policy;
- resolved per-role routing snapshot (including the optional lightweight `acceptance_test_plan` target and any literal `command` when applicable);
- database/migration confirmation when applicable;
- stop conditions;
- log of gate transitions;
- escalation log (updated before any escalated dispatch);
- advisory calibration note (non-binding);
- write-ahead dispatch ledger with role, idempotency key, intent and reconciled host result;
- final state.

The file is created only when `run-task` is used; creation does not authorize execution, and each task gate remains in force.

`task-run.md` and `program-execution.md` also carry a `## Fallback Log`: each model or agent fallback, its trigger, and its authorization are recorded there before the new dispatch. The optional routing preferences live in `config/model-routing.yaml` (personal, gitignored), documented by `config/model-routing.example.yaml`.

### `program.md`

Owner: program planner (`prepare-program`).

It is the stable program contract:

- objective and requested outcome;
- current state and expected behavior;
- evidence;
- scope and out of scope;
- decomposition into ordered tasks grouped into phases;
- phase execution mode (`SEQUENTIAL` by default or `PARALLEL_CANDIDATE` with proportionality justification and planned independence);
- dependencies and phase exit criteria;
- definition of done per task;
- global acceptance criteria;
- integration verification;
- authorization envelope;
- `Enable parallel phases` in the envelope, with default `false`;
- stop conditions;
- risks, assumptions, and open questions.

`program.md` does not authorize execution and is not a mega-plan: the detailed plans for each task are created just in time.

### `program-review.md`

Owner: independent program reviewer (`review-program`).

Records the persistent state of the program review:

- review mode (`INITIAL_REVIEW`, `REFINEMENT_REVALIDATION`, or scope change);
- current cycle;
- authoritative basis used;
- findings with stable IDs (`PG-001`, ...);
- closure of previous findings;
- non-blocking observations;
- convergence state;
- verdict.

### `program-execution.md`

Owner: orchestrator (`execute-program`).

It is the mutable ledger of a program execution:

- program state and review used;
- envelope and user authorization recorded;
- baseline (`baseline_head`, `baseline_snapshot`, `baseline_status`);
- write-ahead dispatch ledger, declared and effective phase modes, eligibility matrix, and worktree map;
- task ledger with states, base and end snapshots, and changed files;
- integration ledger and events, including dependency release, and close-out cleanup listing;
- completed, deferred, or skipped tasks;
- integration verification;
- global acceptance criteria;
- final program review;
- deviations, problems, limitations, and remaining risks.

Program artifacts live in `workspaces/PROJECT_NAME/programs/PROGRAM_NAME/`; each task's artifacts remain in `workspaces/PROJECT_NAME/tasks/TASK_NAME/`.

---

## Discovery, planning, and review skills (`shared/skills/`)

Although historically associated with the Antigravity flow, all these skills are also available in Codex and Claude Code:

### Specialized skills

- `codebase-briefing`  
  Produces a fast, volatile, read-only executive briefing of a folder, module, service, or POC at rest (broad sampling, main flow, and candidate *hotspots*), without changing code or generating permanent documentation.

- `codebase-risk-audit`  
  Performs a skeptical, deep audit of a bounded module, folder, or flow at rest to discover latent defects and prioritized structural fragilities (`RA-001`, ...), with recommended routes to feed `/prepare-task`, `gen-prompt-from-discussion`, or `debug-task`.

- `check-docs`  
  Audits a pending diff (staged, working tree, or `<base>..HEAD`) against the project's existing documentation, specs, ADRs, and agent instructions before a commit or PR, reporting contradictions, material omissions, and bilingual or cross-reference parity gaps in a volatile, read-only report (`DOCS_UP_TO_DATE`, `DOCS_UPDATE_RECOMMENDED`, `DOCS_AUDIT_INCOMPLETE`, `NO_DIFF_TO_CHECK`, `SCOPE_TOO_BROAD`). It never edits files; structural updates are handed to `repository-cartographer`.

- `prove-before-plan`  
  Investigates and verifies the real behavior before planning.

- `investigation-report`  
  Structures a persistent investigation.

- `engineering-planner`  
  Turns evidence into an executable plan.

- `repository-cartographer`  
  Maps recurring repository areas and, after delivery, consolidates present-tense durable knowledge and living specs into the project's existing documentation model (falling back to a concise pattern organized by module, area, or capability only when none exists) when this really adds value.

- `product-anatomy`  
  Creates, reaudits, and validates self-contained anatomy packages in Spec v1 (`mapa.md`, `anatomia.md`, optional platform `ficha`, and `anexo`), with its own spec, deterministic validator, and fixtures, for a single repository or a repository family. Generated artifacts default to pt-BR or the target project's documentation language. Unlike `codebase-briefing` (quick, volatile, read-only orientation that can serve as input) and `repository-cartographer` (durable knowledge in the target project's own documentation model), it owns standardized operational packages designed for on-demand AI consumption, requires explicit write authorization, and its folder is self-contained and portable outside the toolkit.

- `diff-reviewer`  
  Reviews the implementation against the task, plan, tests, and diff.

- `refine-plan`  
  Validates external technical feedback and hones the plan without changing code.

- `acceptance-test-plan`  
  Generates the final manual validation script for a dev/user/operator after technical approval. Commands match the system where the validation will run: PowerShell on Windows, bash on Linux. Without an explicit choice from you, it uses the system of the host where the skill runs.

- `debug-and-deduce`  
  Investigates technical failures by separating facts from hypotheses, ranking plausible causes, and choosing the next verification that best discriminates among them.

- `daily-work-report`  
  Reconstructs the day's activities from task artifacts, local agent sessions, and Git, generating a professional summary for time tracking.

- `gen-prompt-from-discussion`  
  Turns an already-matured technical discussion into a self-contained prompt for another agent, without requiring `/prepare-task` when the problem is already sufficiently understood. Avoids overfitting to examples: concrete cases are treated as context/evidence unless they are in fact the specific target.


### Orchestration skills

- `investigate-task`  
- `prepare-task`  
- `review-task`  
- `resume-task`  
  Resolves the current state of a task from the artifacts and indicates the next skill, with evidence, authorization need, and a ready message. It does not implement, review, or change source code.
- `run-task`  
  Orchestrates a single task with isolated per-role contexts in `gated` (default) and `yolo` (explicit opt-in) modes. Uses the host's isolated sub-agents by default; Orca workers and runtime routing enter only when the current request or your `default_backend` key selects them. Records the run in `task-run.md` and never commits or pushes.
- `debug-task`  
  Orchestrates bounded debugging: diagnoses with `debug-and-deduce`, keeps contextual failures out of scope, and routes the verified diagnosis to `gen-prompt-from-discussion` or to planning escalation. Never changes source code.

These skills should be invoked explicitly when the complete flow is desired.

### Program orchestration skills

- `prepare-program`  
  Verifies the current repository state and decomposes a large objective into unique, ordered tasks grouped into phases, with a definition of done, global acceptance criteria, integration verification, authorization envelope, and stop conditions. It does not implement, does not create task artifacts, and does not authorize execution.

- `review-program`  
  Independently reviews `program.md`, persists `program-review.md` with stable findings (`PG-001`, ...), and returns `PROGRAM_APPROVED`, `PROGRAM_REFINEMENT_REQUIRED`, `NEEDS_MORE_INVESTIGATION`, or `REVIEW_SCOPE_CHANGED`. It does not implement and does not edit the program.

- `execute-program`  
  Executes an authorized program as orchestrator: drives each task through the existing cycle with isolated per-role contexts, applies the task gates, records baseline and per-task snapshots, updates `program-execution.md`, pauses at checkpoints, and stops at the stop conditions. It is not a planner or executor.

Optional integration with the Orca host is documented in [Orca — Agent IDE and the toolkit's full potential](./orca-integration.md).

---

## Plan review, execution, and verification skills (`shared/skills/`)

Although historically associated with the executors (Codex and Claude Code), all these skills are available to the three agents from the single source (`shared/skills/`). The global rules live in `codex/instructions/AGENTS.md` and `claude/instructions/CLAUDE.md`.

Keep the two executor instruction files identical, except for the `local.yaml` path. The prohibition of AI attribution in commits and PRs and the bootstrap and resource resolution rules also apply to `antigravity/GEMINI.md`.

- `review-approved-plan`  
  Performs an independent plan review without implementing.

- `execute-approved-plan`  
  Executes a sufficiently refined and authorized plan.

- `minimal-change`  
  Prioritizes the smallest correct change and avoids unnecessary scope expansion.

- `test-and-verification`  
  Requires appropriate evidence before considering the implementation complete.

- `resolve-merge-conflicts`  
  Resolves merge, rebase, cherry-pick, or revert conflicts while preserving semantic intent, without defaulting to `ours`/`theirs`.

---

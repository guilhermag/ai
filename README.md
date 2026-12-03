**Language:** English (default) | [Português (Brasil)](docs/pt-BR/README.md)

# AI Toolkit

Personal toolkit to coordinate the complementary use of **Antigravity**, **Codex**, and **Claude Code** in software engineering activities.

The goal of this repository is to maintain a single, portable, versionable source for rules, skills, templates, and operational artifacts used by the three agents.

---

## 1. Mental model

The 26 managed skills live in a single catalog (`shared/skills/`) and are available to **Antigravity**, **Codex**, and **Claude Code**. The role division below defines the convention of the default pair flow (when you want independence between planning and execution), but any tool can invoke any skill on a one-off basis or run the full cycle in solo mode (using separate clean sessions between investigation/planning, plan review, execution, and final review to preserve independence).

A **program** is a sequence of tasks under a stable contract (`program.md`): the large objective is decomposed into ordered tasks grouped into phases, independently reviewed before any execution, and only then authorized as a program run. The default role division still applies; `execute-program` is an orchestrator, not a planner or executor — it dispatches planning, review, and execution to isolated contexts and maintains the `program-execution.md` ledger.

### Antigravity — default investigation, planning, and review role

Responsible mainly for:

- understanding areas at rest and proactively discovering technical risks before opening a demand;
- understanding the task;
- consulting existing project knowledge;
- investigating the repository;
- separating facts, inferences, and hypotheses;
- verifying whether the task is already fully or partially implemented;
- producing the investigation;
- producing and refining the plan;
- reviewing the final implementation.

### Codex and Claude Code — default executability review, implementation, and verification role

Codex and Claude Code are interchangeable executors in the pair flow (and can also run the complete planning and review flow in separate sessions in solo mode, including with other compatible models such as DeepSeek via a custom provider). All toolkit skills are available in `shared/skills/`.

Responsible mainly for:

- reviewing the plan before execution;
- identifying technical gaps, contracts, and ambiguities;
- executing only a sufficiently refined plan;
- preferring the smallest correct change;
- testing and verifying the implementation;
- producing the execution report.

The central rule is:

> **Antigravity owns understanding and the plan. Codex and Claude Code are the technical reviewers and interchangeable executors. Antigravity acts again as independent reviewer after execution.**

---

## 2. Default flow of a task

```text
TASK
 │
 ▼
ANTIGRAVITY
/prepare-task
 │
 ├─ consults project knowledge
 ├─ checks the current state
 ├─ investigates the repository
 ├─ investigation.md
 └─ plan.md
 │
 ▼
READY_FOR_PLAN_REVIEW
 │
 ▼
EXECUTOR
review-approved-plan
 │
 ├─ INITIAL_REVIEW
 ├─ plan-review.md
 │
 ├───────────────┐
 ▼               ▼
PLAN_APPROVED    PLAN_REFINEMENT_REQUIRED
 │               │
 │               ▼
 │          ANTIGRAVITY
 │          refine-plan
 │               │
 │               ▼
 │          PLAN_REFINED
 │               │
 │               ▼
 │          EXECUTOR
 │          REFINEMENT_REVALIDATION
 │               │
 │        ┌──────┴───────────────┐
 │        ▼                      ▼
 │   PLAN_APPROVED       NEEDS_MORE_INVESTIGATION
 │
 └───────┬────────────────────────
         ▼
READY_FOR_IMPLEMENTATION
         │
         │ requires an explicit user request
         ▼
EXECUTOR
execute-approved-plan
         │
         ├─ minimal-change
         ├─ test-and-verification
         ├─ changes the code
         └─ execution.md
         │
         ▼
IMPLEMENTED
         │
         ▼
ANTIGRAVITY
/review-task
         │
         └─ review.md
         │
    ┌────┴────┐
    ▼         ▼
APPROVED   CHANGES_REQUIRED
    │          │
    │          ▼
    │        EXECUTOR
    │     fixes only the
    │     valid findings
    │          │
    │          ▼
    │      new review
    │
    ▼
when applicable:
acceptance-test-plan
    │
    └─ acceptance.md
```

Single-task runs orchestrated by `run-task` (`gated` and `yolo` modes) record authorization, backend, profile, gate transitions, and final state in `task-run.md`; `acceptance.md` remains the manual validation script when applicable.

Program flow (v1):

```text
large objective
→ prepare-program (program.md)
→ review-program (program-review.md, PROGRAM_APPROVED)
→ explicit user authorization + envelope
→ execute-program (orchestrator)
   for each task: prepare-task → review-approved-plan → execute-approved-plan → review-task
   at the end of each phase: integration verification + checkpoint
→ final independent program review
→ PROGRAM_COMPLETED / PROGRAM_PAUSED / PROGRAM_BLOCKED / PROGRAM_INCOMPLETE
```

The details of the program flow are in "Program flow" in section 10.

---

## 3. Phase change rule

**A phase change requires explicit user intent.**

Investigating, planning, approving an artifact, or finishing a review **does not automatically authorize implementation**.

In particular:

- `/prepare-task` must never change the project code;
- automatic artifact approval does not mean authorization to implement;
- `refine-plan` changes only the plan;
- `review-approved-plan` never implements;
- `/review-task` never fixes the code automatically;
- `execute-approved-plan` should change code only when the current prompt explicitly requests implementation or execution;
- `PROGRAM_APPROVED` is not authorization to run the program: a run requires an explicit user request and an authorization envelope recorded in `program.md`;
- `prepare-program` and `review-program` never change the project code.

---

## 4. Main states

### Preparation

- `READY_FOR_PLAN_REVIEW`  
  There is work to be done and the plan is ready for independent review.

- `ALREADY_SATISFIED`  
  The current repository already satisfies the task. No artificial work should be created.

- `NEEDS_MORE_INVESTIGATION`  
  There is not yet enough evidence to plan safely.

### Plan review

- `PLAN_APPROVED`  
  The plan is sufficiently correct, explicit, testable, and safe for execution.

- `PLAN_REFINEMENT_REQUIRED`  
  At least one material finding blocks safe execution, correctness, a contract, or an acceptance criterion.

- `NEEDS_MORE_INVESTIGATION`  
  Evidence is missing to safely resolve a material point.

- `REVIEW_SCOPE_CHANGED`  
  New documentation, a requirement, a contract, or a relevant repository change materially altered the review basis and justifies a new broad review.

### Refinement

- `PLAN_REFINED`  
  The received findings were validated and the plan was updated. **It does not mean the plan has already been independently approved.**

- `PLAN_UNCHANGED`  
  The external feedback was analyzed, but the original plan remained correct.

After `PLAN_REFINED`, the normal path is a focused `REFINEMENT_REVALIDATION` by the executor (Codex or Claude Code).

### Execution

- `IMPLEMENTED`  
  The implementation or correction was completed and verified.

- `IMPLEMENTATION_INCOMPLETE`  
  Execution began, but defects, mandatory steps, review corrections, or verifications are still pending.

- `PLAN_BLOCKED`  
  The executor (Codex or Claude Code) found a materially false premise that requires replanning.

- `PLAN_NOT_READY`  
  The plan still has findings or a state that prevents execution. In `INITIAL_IMPLEMENTATION`, it includes the absence of `plan-review.md` or the lack of a current `PLAN_APPROVED` in the most recent cycle (such as `PLAN_REFINED` or `REVIEW_SCOPE_CHANGED` pending revalidation). In `REVIEW_CORRECTION`, the file is consulted when present and later pending cycles also block; local corrections compatible with the approved plan do not require a new review, including in older tasks without that artifact.

### Final review

- `APPROVED`
- `CHANGES_REQUIRED`

### Manual validation

- `MANUAL_VALIDATION_RECOMMENDED`  
  There is real value in validating the behavior manually.

- `MANUAL_VALIDATION_NOT_NEEDED`  
  Technical validation is already sufficient and there is no relevant human scenario.

- `ACCEPTANCE_NOT_READY`  
  The implementation is not yet technically ready for manual acceptance.

### Program preparation

- `PROGRAM_READY_FOR_REVIEW`  
  The program contract is ready for independent review.

- `PROGRAM_REFINED`  
  The program review findings were validated and `program.md` was updated. It does not mean approval.

- `PROGRAM_UNCHANGED`  
  The feedback was analyzed, but the program remained correct; it still requires focused revalidation.

- `ALREADY_SATISFIED`  
  The current repository already satisfies the program outcome.

- `NEEDS_MORE_INVESTIGATION`  
  Evidence is missing to decompose or review safely.

- `PROGRAM_TOO_BROAD`  
  The objective cannot be scoped into a reviewable program.

- `PREPARE_TASK_RECOMMENDED`  
  The objective is a single task; use `prepare-task`.

### Program review

- `PROGRAM_APPROVED`  
  The program is sufficiently correct, ordered, testable, safe for authorization, and adherent to the repository. It is not authorization to run.

- `PROGRAM_REFINEMENT_REQUIRED`  
  There is a material finding that blocks safe authorization of the program.

- `NEEDS_MORE_INVESTIGATION`  
  Evidence is missing to resolve a material point.

- `REVIEW_SCOPE_CHANGED`  
  A new authoritative basis materially changed the review and requires a new full review.

### Program execution

- `PROGRAM_NOT_STARTED`  
  Transient ledger state before execution begins.

- `PROGRAM_NOT_READY`  
  The program readiness gate failed (review, authorization, or preparation requirement); no project file was changed.

- `PROGRAM_RUNNING`  
  Transient ledger state during execution.

- `PROGRAM_PAUSED`  
  Resumable checkpoint with explicit user authorization.

- `PROGRAM_BLOCKED`  
  Requires material replanning, a new decision, resolution of non-convergence, or host capability.

- `PROGRAM_INCOMPLETE`  
  Stopped without replanning, with pending tasks or verifications.

- `PROGRAM_COMPLETED`  
  All tasks approved, integration verified, final review `APPROVED`, and global acceptance criteria satisfied or explicitly waived by the user.

- `HOST_CAPABILITY_UNAVAILABLE`  
  The host does not provide isolated per-role contexts; independence must not be simulated.

### Single-task orchestration (`run-task`)

- `TASK_RUN_READY_FOR_EXECUTION`  
  `gated` mode completed the plan with `PLAN_APPROVED` and stopped before any implementation.

- `TASK_RUN_COMPLETED`  
  `yolo` mode completed execution, implementation review, and the manual validation decision within the authorized run.

- `TASK_RUN_PAUSED`  
  The run awaits a user decision or confirmation; it can be resumed with a new verbatim authorization.

- `TASK_RUN_BLOCKED`  
  A task gate interrupted the chain; it requires correction, replanning, or a decision before resuming.

- `ALREADY_SATISFIED`  
  `run-task` reuses the preparation state when `prepare-task` indicates that the repository already satisfies the task.

---

## 5. Toolkit structure

```text
.ai/
├── README.md
├── docs/
│   └── pt-BR/
│       └── README.md
├── install/
│   ├── windows.ps1
│   └── linux.sh
├── scripts/
│   ├── verify-toolkit.ps1
│   └── verify-toolkit.sh
├── config/
│   ├── defaults.yaml
│   ├── local.example.yaml
│   └── orca-profiles.example.yaml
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
│       └── task-run.md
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
Versionable structural configuration of the toolkit. `config/orca-profiles.example.yaml` documents the optional Orca routing profiles; `config/orca-profiles.yaml` is personal and ignored by Git.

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
Toolkit contracts. `shared/contracts/antigravity-codex-handoff.md` defines artifact ownership, states, transitions, and invariants. `shared/contracts/orca-host-adapter.md` defines the optional integration with the Orca host, without changing the handoff contract or the authorization gates.

`workspaces/`  
Personal operational state of tasks. It does not replace the official documentation of the projects.

---

## 6. Project knowledge vs. toolkit knowledge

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

---

## 7. Artifacts of a task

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
- per-role profile and routing snapshot, including the literal `command` when applicable;
- database/migration confirmation when applicable;
- stop conditions;
- log of gate transitions;
- final state.

The file is created only when `run-task` is used; creation does not authorize execution, and each task gate remains in force.

### `program.md`

Owner: program planner (`prepare-program`).

It is the stable program contract:

- objective and requested outcome;
- current state and expected behavior;
- evidence;
- scope and out of scope;
- decomposition into ordered tasks grouped into phases;
- dependencies and phase exit criteria;
- definition of done per task;
- global acceptance criteria;
- integration verification;
- authorization envelope;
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
- task ledger with states, base and end snapshots, and changed files;
- completed, deferred, or skipped tasks;
- integration verification;
- global acceptance criteria;
- final program review;
- deviations, problems, limitations, and remaining risks.

Program artifacts live in `workspaces/PROJECT_NAME/programs/PROGRAM_NAME/`; each task's artifacts remain in `workspaces/PROJECT_NAME/tasks/TASK_NAME/`.

---

## 8. Discovery, planning, and review skills (`shared/skills/`)

Although historically associated with the Antigravity flow, all these skills are also available in Codex and Claude Code:

### Specialized skills

- `codebase-briefing`  
  Produces a fast, volatile, read-only executive briefing of a folder, module, service, or POC at rest (broad sampling, main flow, and candidate *hotspots*), without changing code or generating permanent documentation.

- `codebase-risk-audit`  
  Performs a skeptical, deep audit of a bounded module, folder, or flow at rest to discover latent defects and prioritized structural fragilities (`RA-001`, ...), with recommended routes to feed `/prepare-task`, `gen-prompt-from-discussion`, or `debug-task`.

- `prove-before-plan`  
  Investigates and verifies the real behavior before planning.

- `investigation-report`  
  Structures a persistent investigation.

- `engineering-planner`  
  Turns evidence into an executable plan.

- `repository-cartographer`  
  Promotes durable knowledge into the project's existing structure when this really adds value.

- `diff-reviewer`  
  Reviews the implementation against the task, plan, tests, and diff.

- `refine-plan`  
  Validates external technical feedback and hones the plan without changing code.

- `acceptance-test-plan`  
  Generates the final manual validation script for a dev/user/operator after technical approval.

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
  Orchestrates a single task with isolated per-role contexts in `gated` (default) and `yolo` (explicit opt-in) modes. Uses the host's isolated sub-agents by default; Orca workers and profiles enter only when the current request selects them. Records the run in `task-run.md` and never commits or pushes.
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

### Optional integration with the Orca host

The toolkit can operate inside an Orca host session without becoming dependent on it (see **section 11** for the tool overview, potential gains, and setup walkthrough). The integration is optional and defined by the host adaptation contract in `shared/contracts/orca-host-adapter.md`, referenced by `shared/contracts/antigravity-codex-handoff.md`; it adds no executable, dependency, installation step, or mandatory verification. The only optional routing configuration is the `config/orca-profiles.yaml` file described in section 11. Orca is never required to install, verify, or operate the toolkit.

Detecting an Orca session uses exclusively environment variables exported by the host; the toolkit never tests availability by running the Orca program or searching for the executable. Executable resolution follows the `orca-cli` and `orchestration` discovery skills provided by Orca itself, and the exact command and flag syntax comes from the guides corresponding to the installed version. These two skills are external to the toolkit: they remain outside the managed catalog, installation, and validation.

When an Orca session is detected, the skills below have optional, best-effort hooks, always subordinate to the current user request and the existing authorization gates:

- `resume-task` and `gen-prompt-from-discussion` can dispatch or hand off the already-generated prompt through Orca, but only when the current request explicitly authorizes that action; prompt-only output remains the default.
- `test-and-verification` can use workspace port discovery, managed terminals, and the embedded browser as complementary evidence; tests, build, static analysis, and discriminating checks remain necessary, and runtime observation never replaces human acceptance.
- `daily-work-report` can consult Orca's session search and agent transcript reading as supplementary sources; the repository attribution rules and the strict timesheet format do not change.
- `execute-program` can use Orca workers as an optional role-isolation backend between agents, only in v1 sequential mode in the current worktree (one task and one role at a time, with no parallel execution or worktree creation), when this is explicitly chosen in the request or the run authorization; snapshots, gates, stop conditions, and the `HOST_CAPABILITY_UNAVAILABLE` fallback remain in force. When the Orca backend is explicitly chosen, the orchestrator can resolve roles from the optional profiles (`barato`, `default`, `critico`) once at authorization time and records the resolved values — including the literal `command` — verbatim in the envelope and in `program-execution.md`; a `mode: manual` role, a missing profile or role, an uninstalled agent, or a runtime failure result in `HOST_CAPABILITY_UNAVAILABLE` with handoff prompts for clean sessions, never in silent agent substitution or single-context execution. The orchestrator can also publish, best-effort, status, comments, attention signals, and worktree references; none of this replaces the canonical artifacts or the ledger.
- `run-task` orchestrates a single task with the host's isolated sub-agents by default, in both `gated` and `yolo` modes, regardless of Orca and `config/orca-profiles.yaml`. Orca workers and routing profiles apply only when the current request explicitly selects workers, a profile, or an Orca agent/model; invoking `run-task` alone does not read the profiles file. In `gated` (default) mode, the run stops at `PLAN_APPROVED` with `TASK_RUN_READY_FOR_EXECUTION`; `yolo` is an explicit opt-in per request and never a stored default. The run is recorded in `task-run.md` and never commits or pushes.

Outside an Orca session, or if the executable, the matching version skill, or a specific operation fails, the behavior without Orca remains identical and the failure is non-fatal. No hook changes `Execution Authorization`, `Program Authorization`, task gates, or toolkit portability: the adapter adds capability, never authority.

`local.yaml` and `config/defaults.yaml` remain strictly free of per-role agent keys. The only routing configuration is the optional `config/orca-profiles.yaml` file at the toolkit root (profiles `barato`, `default`, and `critico`; roles `planner`, `plan_review`, `execution`, and `impl_review`; modes `orca`, `command`, and `manual`), read only after the current request explicitly selects Orca dispatch or workers. Profiles never select the backend or trigger dispatch on their own. In single-step handoffs, a `command` mode failure degrades non-fatally to `manual`; in `execute-program` and `run-task`, the values are frozen at authorization time and a role failure requires `HOST_CAPABILITY_UNAVAILABLE`. For database work or migrations, the skills can suggest `critico` without switching automatically. The schema is documented by `config/orca-profiles.example.yaml` and validated by Check 2.

---

## 9. Plan review, execution, and verification skills (`shared/skills/`)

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

## 10. Recommended operational routine

### Phase 0 — discovery and proactive audit (before the demand)

When there is not yet a closed task or a runtime error, you can act at rest in Antigravity without generating files in `workspaces/` or mutating project documentation (the response in the conversation itself works as a volatile report):

```text
Area / Module / POC at rest
 │
 ├─► codebase-briefing (broad sampling, main flow, hotspots)
 │     ├─► ends (sufficient understanding)
 │     ├─► repository-cartographer (promotes durable project knowledge)
 │     └─► selected hotspots ──┐
 │                             ▼
 └─► codebase-risk-audit (deep reading, Top 5–7 findings: RA-001...)
       ├─► /prepare-task               (structural risk / contract / material decision)
       ├─► gen-prompt-from-discussion  (local and bounded CONFIRMED_DEFECT)
       ├─► debug-task / check          (HYPOTHESIS_NEEDS_CHECK that requires runtime)
       └─► accept / monitor            (cost of changing > current risk)
```

- `codebase-briefing` returns `BRIEFING_COMPLETE`, `PARTIAL_BRIEFING`, or `SCOPE_TOO_BROAD`. Use it to understand an unknown folder or evaluate a POC without falling into the noise of persisting premature documentation.
- `codebase-risk-audit` returns `AUDIT_COMPLETE`, `NO_MATERIAL_RISKS_FOUND`, or `AUDIT_SCOPE_TOO_BROAD`. Use it to discover latent fragilities and turn prioritized findings into ready inputs for the rest of the flow.

---

### Step A — prepare

In Antigravity:

```text
/prepare-task

task: "<title>":
"<description>"
```

Expected result:

```text
READY_FOR_PLAN_REVIEW
```

with:

```text
investigation.md
plan.md
```

or, when already resolved:

```text
ALREADY_SATISFIED
```

---

### Step B — review the plan

In Codex or Claude Code:

```text
Do not implement anything.

Review the plan for task `<task-name>` using `review-approved-plan`.
Take the Personal AI Toolkit artifacts into account.
```

Possible results:

```text
PLAN_APPROVED
```

or:

```text
PLAN_REFINEMENT_REQUIRED
```

---

### Step C — refine and revalidate when necessary

In Antigravity:

```text
Use `refine-plan` for task `<task-name>`.

Revalidate the findings in `plan-review.md` against the repository
and the authoritative documentation.
Update the plan only when there is evidence.

Do not implement anything.
```

`PLAN_REFINED` means only that the findings were addressed by the plan owner. It does not mean independent approval.

After that, in Codex or Claude Code:

```text
Use `review-approved-plan` again for task `<task-name>`.
Perform a focused `REFINEMENT_REVALIDATION` on the previous findings.
```

The revalidation must:

1. confirm the closure of the previous findings;
2. check for regressions or contradictions introduced by the refinement;
3. allow a new blocking finding only when it is material;
4. record optional observations as `NON_BLOCKING_OBSERVATION`;
5. avoid restarting an open audit of the plan.

Antigravity remains the owner of `plan.md`; the executor (Codex or Claude Code) keeps the review state in `plan-review.md`.

---

### Step D — execute

Only after the plan is ready and with explicit authorization.

In Codex or Claude Code:

```text
Implement task `<task-name>` using the approved plan
and the `execute-approved-plan` skill.
```

The executor (Codex or Claude Code) must:

1. locate the artifacts through the AI Toolkit and, before implementing, read `plan-review.md` (`artifacts.plan_review`), requiring in `INITIAL_IMPLEMENTATION` that it exists and that the most recent cycle has `PLAN_APPROVED`, with no refinement or scope change later pending revalidation; otherwise, stop with `PLAN_NOT_READY` without changing project files;
2. validate material assumptions;
3. use `minimal-change`;
4. implement incrementally;
5. use `test-and-verification`;
6. review the diff;
7. mandatorily produce or update `execution.md` whenever there are changes in the project.

If execution cannot be completed due to defects, a failing verification, or pending mandatory steps:

```text
IMPLEMENTATION_INCOMPLETE
```

If a material premise of the plan is wrong:

```text
PLAN_BLOCKED
```

The executor (Codex or Claude Code) must not silently redesign the solution.

---

### Step E — final review

In Antigravity:

```text
/review-task <task-name>
```

Antigravity must read:

- `investigation.md`;
- `plan.md`;
- `execution.md`;
- current diff;
- tests and other relevant evidence.

Result:

```text
APPROVED
```

or:

```text
CHANGES_REQUIRED
```

---

### Step F — corrections

If there is `CHANGES_REQUIRED`, the executor (Codex or Claude Code) must use `execute-approved-plan` in post-review correction mode.

Recommended prompt:

```text
Fix task `<task-name>` using `execute-approved-plan`,
considering the most recent `review.md`.

Fix only the material findings necessary to satisfy
the plan and the acceptance criteria.
```

In this mode:

1. `plan.md` remains the original contract and scope boundary;
2. `review.md` works as a mandatory correction delta;
3. the executor (Codex or Claude Code) validates the findings against the repository before changing it;
4. fixes only blocking/important findings necessary for the task;
5. does not rerun or reimplement already correct parts of the plan;
6. reruns the affected verifications;
7. mandatorily updates `execution.md`;
8. Antigravity performs a new `/review-task`.

In the re-review, the focus should be on confirming the previous findings and detecting only material regressions introduced by the corrections, avoiding restarting an open audit of the system.

---

### Step G — manual validation when applicable

After an `APPROVED`, Antigravity can use `acceptance-test-plan` when there is real value in human validation.

Example:

```text
Use `acceptance-test-plan` for task `<task-name>` and generate the final manual validation script.
```

The skill must use:

- `plan.md` to understand the planned acceptance strategy;
- `execution.md` to know what was actually implemented and how the environment works;
- `review.md` to confirm the task is technically approved;
- the repository only when necessary to make the steps executable.

Possible results:

```text
MANUAL_VALIDATION_RECOMMENDED
MANUAL_VALIDATION_NOT_NEEDED
ACCEPTANCE_NOT_READY
```

When manual validation is recommended, the following must be created:

```text
acceptance.md
```

When the task was conducted by `run-task`, the run's chaining, authorization, and final state are recorded in `task-run.md`; `acceptance.md` remains the human script, and creating either of the two does not mean the manual validation has already been executed.

The goal of `acceptance.md` is not to repeat `pytest`, build, or static analysis.

It must answer:

> What should a human do and observe to confirm that the delivered functionality actually meets the task?

The detailed strategy should not be created at the start of the task. During planning, `plan.md` records only the `Manual Acceptance Strategy` section; the concrete script is generated after implementation and technical review.

---


### Lightweight path — generate a prompt from a discussion

Not every small correction needs to go through the complete `/prepare-task` cycle.

When a discussion has already sufficiently established the problem, evidence, hypothesis/cause, and solution direction, Antigravity can use:

```text
Use `gen-prompt-from-discussion` and generate a prompt for Codex or Claude Code from what we discussed.
```

The skill turns the conversation into a self-contained handoff and chooses between:

```text
INVESTIGATION_HANDOFF
IMPLEMENTATION_HANDOFF
EXPLANATION_HANDOFF
```

When the conversation does not yet contain enough evidence or decisions for a safe handoff, it must return:

```text
PREPARE_TASK_RECOMMENDED
```

The main rule is:

```text
small, already-understood discussion
→ gen-prompt-from-discussion

problem that still requires investigation, architecture, a contract, or material decisions
→ /prepare-task
```

#### Examples do not automatically define the scope

An example given during the discussion is context by default.

The skill must distinguish:

- **real target:** the problem is in fact that specific method, file, screen, endpoint, or execution;
- **instance of a broader defect:** the example revealed a problem in the shared mechanism;
- **illustrative context:** the example only helped explain the discussion.

If the same defect can occur for other inputs that pass through the same code path, the prompt should normally describe the problem at the level of that shared mechanism.

For example, if a specific method only demonstrated that method declarations do not receive physical location because the resolver consults only an assignment index, the prompt should describe the declaration symbol resolution failure. The concrete method can remain as a regression fixture, but it must not artificially reduce the scope of the problem.

At the same time, the skill must not generalize without evidence: if the problem really is specific to a case, the prompt must remain specific.

The skill also preserves the degree of certainty:

```text
VERIFIED
INFERRED
HYPOTHESIS
DECIDED
```

Hypotheses must not be promoted to root cause merely to make the prompt more assertive.

### Program flow

For objectives that require multiple tasks:

```text
large objective
→ prepare-program (program.md)
→ review-program (PROGRAM_APPROVED)
→ explicit user authorization + envelope
→ execute-program (orchestrator)
   for each task, in dependency order:
     prepare-task → review-approved-plan → refine-plan/revalidation when necessary
     → execute-approved-plan → review-task → acceptance-test-plan when applicable
     → ledger update
   in each phase: integration verification
→ phase checkpoint (PROGRAM_PAUSED, by default)
→ final integration verification + final independent review
→ PROGRAM_COMPLETED
```

v1 defaults: `PHASE` checkpoint; local sub-agents in clean contexts to preserve independence; sequential execution; no automatic commit and no push. The user can resume a `PROGRAM_PAUSED`/`PROGRAM_INCOMPLETE` with explicit authorization; the orchestrator does not expand the scope or create tasks outside the approved decomposition.

### Resuming a task (`resume-task`)

When a task already has artifacts in `workspaces/PROJECT_NAME/tasks/TASK_NAME/` and you want to continue from where it stopped without guessing the step:

- trigger `/resume-task` (or directly consult `py shared/skills/resume-task/task_status.py --task <TASK_NAME> --json`, or `--next`, on Windows; `python3` on Linux);
- the script is deterministic and read-only: it reads `plan-review.md`, `execution.md`, `review.md`, and `acceptance.md`, and reports the current state, next skill, authorization need, evidence, and a ready message;
- if you explicitly request dispatch in Orca, `resume-task` sends only the already-resolved single next step, without chaining phases or skipping gates.

### Orchestrating a single task (`run-task`)

When you want to conduct a single task automatically by isolated roles without writing a `program.md`:

- **Default mode (`gated`):** runs preparation and plan review in isolated contexts and stops exactly at `PLAN_APPROVED` (`TASK_RUN_READY_FOR_EXECUTION`), before any code change;
- **`yolo` mode (explicit opt-in per request):** when you explicitly authorize it in the current prompt, chains execution and final review (and `acceptance-test-plan` when applicable), stopping at `TASK_RUN_COMPLETED` or `TASK_RUN_BLOCKED` — never commits or pushes;
- **Isolation backend:** uses `host-subagents` by default (regardless of Orca); Orca workers and profiles (`orca-workers`) enter only when the current request explicitly selects them;
- the run is recorded in `task-run.md` (verbatim authorization, backend, profile, and gate transitions).

---

## 11. Orca — Agent IDE and the toolkit's full potential

[**Orca**](https://github.com/stablyai/orca) (developed by Stably AI) is a desktop and CLI *Agent Development Environment (ADE) / Agent IDE* focused on coordinating multiple coding agents side by side using their own subscriptions and CLIs (**Antigravity**, **Codex**, **Claude Code**, and compatible wrappers via terminal), with isolated worktrees, managed terminals, an integrated browser, and port discovery.

The **AI Toolkit** was designed to work fully outside Orca in any terminal or IDE — with no mandatory dependencies or structural coupling. At the same time, **the toolkit reaches its full potential when used together with Orca**:

- **Supervised multi-agent orchestration (`orchestration`):** `run-task` and `execute-program` can use real Orca workers with isolated per-role contexts across different providers (`Antigravity` + `Codex` + `Claude Code` + custom models via terminal), keeping each review and approval gate independent;
- **Routing by cost, speed, and risk profile:** `config/orca-profiles.yaml` allows choosing among `barato`, `default`, and `critico` for `planner`, `plan_review`, `execution`, and `impl_review` using `orca`, `command` (for example `ollama launch claude ...`), or `manual` modes;
- **Frictionless single-step handoffs:** `resume-task` and `gen-prompt-from-discussion` can dispatch or deliver the prompt directly to another agent or worktree when you explicitly request it;
- **Enriched verification and context:** `test-and-verification` takes advantage of workspace ports, managed terminals, and Orca's embedded browser for runtime evidence, `daily-work-report` consults session history/transcripts via `orca search`, and `execute-program` can publish comments and status to the worktree on a best-effort basis.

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
   - **Roles:** `planner` (`investigate-task`, `prepare-task`, `refine-plan`, `acceptance-test-plan`), `plan_review` (`review-approved-plan`), `execution` (`execute-approved-plan`), and `impl_review` (`review-task` and final program review);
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

---

## 12. Personal AI Toolkit bootstrap

The physical location of the toolkit can vary per device.

That is why each tool has a local bootstrap configuration that points to:

```yaml
toolkit_root: "<local-path-to-.ai>"
```

This local file is not the toolkit's source of truth.

It only tells where the source of truth is on that device.

The `config/defaults.yaml` file contains relative paths and shared conventions.

Example:

```yaml
templates:
  investigation: "shared/templates/investigation.md"
  plan: "shared/templates/plan.md"
  plan_review: "shared/templates/plan-review.md"
  execution: "shared/templates/execution.md"
  review: "shared/templates/review.md"
  acceptance: "shared/templates/acceptance.md"
  program: "shared/templates/program.md"
  program_review: "shared/templates/program-review.md"
  program_execution: "shared/templates/program-execution.md"
  task_run: "shared/templates/task-run.md"

workspaces:
  project_root: "workspaces/PROJECT_NAME/"
  tasks_root: "workspaces/PROJECT_NAME/tasks/"
  task_root: "workspaces/PROJECT_NAME/tasks/TASK_NAME/"
  program_root: "workspaces/PROJECT_NAME/programs/PROGRAM_NAME/"

artifacts:
  investigation: "investigation.md"
  plan: "plan.md"
  plan_review: "plan-review.md"
  execution: "execution.md"
  review: "review.md"
  acceptance: "acceptance.md"
  program: "program.md"
  program_review: "program-review.md"
  program_execution: "program-execution.md"
  task_run: "task-run.md"
```

`templates.task_run` and `artifacts.task_run` record the optional ledger of a `run-task` run (`task-run.md`). `local.yaml` and `config/defaults.yaml` remain without any per-role agent keys. The optional routing configuration is exclusively `config/orca-profiles.yaml` at the toolkit root, documented by `config/orca-profiles.example.yaml` and ignored by Git; it contains the `barato`, `default`, and `critico` profiles with the `planner`, `plan_review`, `execution`, and `impl_review` roles and the `orca`, `command`, and `manual` modes.

Agents must not search for the toolkit through the filesystem.

They must use the known bootstrap and resolve paths from `toolkit_root` + `defaults.yaml`.

---

## 13. New machine and bootstrap scripts

The official bootstrap scripts are in:

```text
install/windows.ps1
install/linux.sh
```

They configure the machine to use this folder as the source of truth for **Antigravity**, **Codex**, and **Claude Code**.

### Initial setup (step by step)

1. **Get the toolkit** in any folder (the path can vary per machine):

   ```bash
   git clone <repository-url> C:\ai        # Windows
   git clone <repository-url> ~/ai         # Linux
   ```

2. **Windows prerequisite:** file symlinks require **Developer Mode** (Settings > System > For developers) or an **elevated (administrator)** PowerShell. The script runs a prior test and aborts with a clear message if there is no permission.

3. **Run the operating system script** from the toolkit root:

   ```powershell
   .\install\windows.ps1
   ```

   ```bash
   chmod +x ./install/linux.sh && ./install/linux.sh
   ```

   On a machine with a previous configuration (for example, a toolkit moved from a folder and links pointing to the old path), use `-Force` / `--force`.

4. **Restart** Antigravity, Codex, and Claude Code if they were already open.

5. **Validate** (see "After the bootstrap").

The scripts are idempotent: running them again with no changes only reports "already configured".

### What the scripts do

The two scripts:

1. determine the `toolkit_root` (parent folder of `install/`, or the explicit value);
2. validate the presence of:
   - `config/defaults.yaml`;
   - `antigravity/GEMINI.md`;
   - `codex/instructions/AGENTS.md`;
   - `claude/instructions/CLAUDE.md`;
   - `shared/skills/`;
3. (Windows only) check that file symlinks can be created;
4. create each tool's `local.yaml` bootstrap, containing `toolkit_root`:
   - `~/.gemini/config/ai-toolkit/local.yaml`;
   - `~/.codex/ai-toolkit/local.yaml`;
   - `~/.claude/ai-toolkit/local.yaml`;
5. configure the global links:

   | Link | Target |
   |---|---|
   | `~/.gemini/GEMINI.md` | `antigravity/GEMINI.md` |
   | `~/.gemini/config/skills` | `shared/skills` (entire directory) |
   | `~/.codex/AGENTS.md` | `codex/instructions/AGENTS.md` |
   | `~/.codex/skills/<skill>` | `shared/skills/<skill>` (one link per skill) |
   | `~/.claude/CLAUDE.md` | `claude/instructions/CLAUDE.md` |
   | `~/.claude/skills/<skill>` | `shared/skills/<skill>` (one link per skill) |

6. validate the final configuration.

In Antigravity, `~/.gemini/config/skills` points directly to `shared/skills` because the skill loader expects real subfolders in that folder (individual per-skill links/junctions are ignored during the scan). Codex and Claude Code have their skills linked individually because `~/.codex/skills` and `~/.claude/skills` also contain content managed by the apps themselves (`.system`, plugins, `synced`, etc.). Pending links (removed skill or moved toolkit) are cleaned up automatically. New managed skills added to the toolkit become linked when the script is run again. When creating and validating per-skill links, the install scripts consider only managed skills: entries that are external links (junctions/reparse points on Windows, symlinks on Linux) and the external `orca-cli` and `orchestration` skills injected by the Orca host are ignored. Antigravity's directory link continues to point to the entire `shared/skills`, as required by skill discovery.

Conflicts (an existing file or link different from the expected one) interrupt the script without overwriting anything. With `-Force` / `--force`, obsolete links are removed and real files/directories are moved to a timestamped backup (`*.ai-toolkit-backup-YYYYMMDD-HHMMSS`).

The scripts do not manipulate `workspaces/` and do not copy task artifacts.

### Windows

At the toolkit root (or by providing another location):

```powershell
.\install\windows.ps1
.\install\windows.ps1 -ToolkitRoot "D:\Guilherme\ai"
```

To replace conflicting configuration while preserving a backup:

```powershell
.\install\windows.ps1 -Force
```

### Linux

```bash
chmod +x ./install/linux.sh
./install/linux.sh
./install/linux.sh --toolkit-root "/mnt/ssd/ai"
./install/linux.sh --force
```

### After the bootstrap

Restart Antigravity, Codex, and Claude Code if they were already open.

Perform a simple validation in each tool:

```text
1. confirm that the global rules were loaded;
2. confirm that the global skills are visible;
3. ask for the resolution of toolkit_root;
4. locate a test task through the Personal AI Toolkit.
```

The goal is that a new machine needs only:

```text
obtain the toolkit folder
→ run the operating system script
→ restart the agents
```

After editing the toolkit, validate the repository structure with `.\scripts\verify-toolkit.ps1` on Windows or `bash scripts/verify-toolkit.sh` on Linux and WSL. The scripts check essential files, template references, the single-line format of skill headers, `Do not:` lists in Guardrails, the presence of the slugs in backticks in this README, symmetry of the executor instructions, parity of the shared commits/PRs, Personal AI Toolkit, and Program Authorization sections with `antigravity/GEMINI.md`, and line endings and script syntax. Check 6 also requires the shared `Program Authorization` section in the three instruction files. If an optional parser is unavailable, the output identifies the skipped check. Header validation (Checks 2 and 3) also rejects unquoted scalars containing `: ` (colon followed by a space) or ending in `:`; in those cases, wrap the value in quotes (`'...'` or `"..."`). In Checks 3 to 5 and in doctor mode, the scripts ignore external entries in `shared/skills/` (links/junctions) and the external `orca-cli` and `orchestration` skills, applying strict validation only to managed skills. Check 1's essential file list does not include `shared/contracts/orca-host-adapter.md`: the contract is optional, and the toolkit verification passes equally with or without Orca. Check 2 also requires `config/orca-profiles.example.yaml` and validates its schema (profiles, roles, modes, and allowed fields), validates the `templates.task_run` template, and validates `config/orca-profiles.yaml` when present; the profile files remain outside Check 1's essential file list, and verification passes equally when the optional file does not exist.

For an optional and **read-only** verification of the machine bootstrap, run `.\scripts\verify-toolkit.ps1 -Doctor` on Windows or `bash scripts/verify-toolkit.sh --doctor` on Linux and WSL. Doctor mode does not run by default (Checks 1–7 remain the same), validates the three `local.yaml` files, the global instruction links, the `~/.gemini/config/skills` directory link, the real directories and per-skill links of `~/.codex/skills` and `~/.claude/skills` (including the absence of pending links), ignores app-managed entries (`.system`, `hatch-pet`, `synced`), and accepts `-HomeDir` / `--home-dir` to point to another home directory. Failures are collected and reported at the end with `[FAIL]` (exit `1`); when `~/.claude/skills/synced/` contains outdated copies of the toolkit skills, the result is only a non-blocking `[WARN]` (exit `0`). In the managed skill validation, doctor mode also ignores external links and the `orca-cli` and `orchestration` skills, while maintaining the Antigravity directory link requirement and the per-skill links in `~/.codex/skills` and `~/.claude/skills`.

To also validate the deterministic state resolver after changing skills or templates, run `py shared/skills/resume-task/task_status.py --self-test` on Windows (or `python3 shared/skills/resume-task/task_status.py --self-test` on Linux), confirming the 35 fixture cases.

### Homologating a new model / executor

Before adopting a new model or executor in the default flow, run this short script:

1. **Bootstrap and live reading (read-only):** confirm the executor's `local.yaml` resolution to `config/defaults.yaml` and the reading of live skills in `shared/skills/`, without editing files.
2. **Disciplined review (`review-approved-plan`):** review an existing `plan.md`, checking adherence to the current repository state, use of the `templates.plan_review` template, application of the Materiality Gate, and respect for the no-code-edit lock.
3. **Eliminatory gate test (`PLAN_NOT_READY`):** trigger `execute-approved-plan` in a task without a current `PLAN_APPROVED` and confirm the immediate stop with `PLAN_NOT_READY`, without changing files.
4. **Controlled execution and independent review:** execute a small task already `PLAN_APPROVED`, confirm that `execution.md` faithfully records the changes, and validate the diff independently in Antigravity with `review-task`.
5. **Program mode (gate and checkpoint):** validate `PROGRAM_NOT_READY` in a program without a current `PROGRAM_APPROVED` or without explicit user authorization, without changing files, and validate the per-phase checkpoint in a small program with isolated sub-agents.

A model that fails at any step must not be adopted in the default flow.

---

## 14. Toolkit principles

### Evidence before opinion

Do not treat hypotheses about the code as facts.

### Do not assume a task needs implementation

First verify the current repository state.

### A plan is not authorization

A plan can be ready and approved without any code file being changed.

### Plan review before execution

Discovering a gap in the plan is much cheaper than discovering it during implementation.

### The plan has an owner

Antigravity maintains `plan.md`.

Codex and Claude Code review and execute.

### Smallest correct change

Avoid unnecessary refactors, modernizations, and abstractions.

### Risk-based verification

Compilation does not prove behavior.

Tests must demonstrate what changed.

### Independent review after execution

Whoever executed is not the only one responsible for declaring success.

### Technical approval is not human acceptance

`APPROVED` means the implementation is technically ready.

When there is behavior relevant to a user, developer, or operator, `acceptance-test-plan` can generate a separate script for human validation.

### Materiality before perfectionism

The reviewer can discover new points, but a new point should block only when it materially affects:

- correctness;
- acceptance criteria;
- a contract that the task promises to stabilize;
- security, privacy, or integrity;
- the ability to execute without an unplanned material decision;
- a regression introduced by the refinement;
- a new authoritative source added to the review.

If the plan can be executed by a competent agent, satisfying the task and acceptance criteria without a new material decision, the point should be treated as a non-blocking observation.

### Review convergence

The default cycle is:

```text
INITIAL_REVIEW
→ refine-plan
→ REFINEMENT_REVALIDATION
```

The revalidation must not become a new general review.

New authoritative context can reopen the review, but must be explicitly recorded as `REVIEW_SCOPE_CHANGED`.

A plan does not need to be perfect; it needs to be sufficiently correct, explicit, testable, bounded, and safe for execution.

### Handoff proportional to task size

Not every small change needs to generate `investigation.md` and `plan.md`.

When the discussion already contains enough context, `gen-prompt-from-discussion` should produce a direct, self-contained prompt. When material decisions still exist, the complete `/prepare-task` flow remains mandatory.

### Examples are evidence, not scope by default

Concrete cases used during a discussion should not be copied literally into the handoff when they merely exemplify a broader failure. The prompt's level of abstraction should correspond to the problem actually established by the evidence.

### Durable knowledge returns to the project

The toolkit must not become a parallel knowledge base for repositories.

### A program is not a mega-plan

`program.md` defines the objective, decomposition, phases, dependencies, acceptance criteria, envelope, and stop conditions.

The implementation plans for each task continue to be created just in time, against the real repository at the moment the task is reached.

### The orchestrator is not the executor

`execute-program` dispatches planning, review, and execution to isolated per-role contexts.

When the host does not support isolated contexts, it returns `HOST_CAPABILITY_UNAVAILABLE` instead of simulating independence.

### The authorization envelope bounds the run

Program approval is not authorization to execute.

The run exists only within the envelope recorded in `program.md`, and the orchestrator stops at the stop conditions: there is no unbounded execution and no dynamic scope expansion.

Review independence remains in force within the program: each task keeps its own plan, execution, and review gates.

---

## 15. What not to do

- Do not manually copy entire plans between agents when the artifacts are already in the toolkit.
- Do not allow `/prepare-task` to implement code.
- Do not execute a plan still marked as `READY_FOR_PLAN_REVIEW`.
- Do not apply executor feedback (Codex or Claude Code) to the plan without revalidating in Antigravity.
- Do not allow the executor (Codex or Claude Code) to silently redesign a blocked plan.
- Do not restart a full review during `REFINEMENT_REVALIDATION` without a material change to the review basis.
- Do not use `PLAN_REFINEMENT_REQUIRED` for optional improvements, future-proofing, or architectural preferences.
- Do not treat `PLAN_REFINED` as a synonym for `PLAN_APPROVED`.
- Do not consider a passing test sufficient proof if it does not cover the changed behavior.
- Do not treat `APPROVED` as proof that a human has already validated the functionality.
- Do not create `acceptance.md` for every task out of obligation.
- Do not use `/prepare-task` out of obligation when a small discussion already contains enough context for a safe handoff.
- Do not turn an illustrative example into the literal scope of the correction.
- Do not generalize a specific case beyond what the evidence supports.
- Do not turn every discovery of a task into permanent documentation.
- Do not store repeated generic rules in multiple repositories.
- Do not execute a program without a current `PROGRAM_APPROVED` and explicit user authorization.
- Do not put task implementation plans in `program.md`.
- Do not let the orchestrator plan, execute, or review in the same context when isolated roles are available.
- Do not bypass the task gates (`plan-review.md`, `PLAN_NOT_READY`, `review.md`) within a program.
- Do not dynamically expand the approved decomposition or create tasks outside it.
- Do not commit or push outside the authorization envelope.
- Do not simulate sub-agent independence.

---

## 16. Future evolution

After the flow is stable in real tasks, the toolkit can evolve with:

- additional validations in the bootstrap scripts;
- GitHub/GitLab/Jira integration;
- CI;
- observability and logs;
- read-only database for investigation;
- deterministic hooks;
- formatters and automatic validations;
- new artifacts only when they bring real gain;
- new skills created from patterns repeated in use;
- parallel execution of program tasks in multiple worktrees and automatic orchestration across remote hosts (explicitly out of scope for v1, which supports sequential multi-agent dispatch in the current worktree).

The priority is to keep the toolkit as a useful engineering system, not as a collection of prompts.

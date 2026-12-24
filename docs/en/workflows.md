[← Index](../../README.md) · [Português (Brasil)](../pt-BR/workflows.md)

## Default flow of a task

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

Single-task runs orchestrated by `run-task` (`gated` and `yolo` modes) record authorization, backend, triage, quota pool, initial tier, routing snapshot, escalation log, gate transitions, advisory calibration note, and final state in `task-run.md`; `acceptance.md` remains the manual validation script when applicable.

After `APPROVED`, optional post-delivery knowledge consolidation through `repository-cartographer` may be advised alongside `acceptance-test-plan`; this adds no new formal state and requires explicit user authorization.

Program flow:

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

The details of the program flow are in [Program flow](#program-flow).

---

## Phase change rule

**A phase change requires explicit user intent.**

Investigating, planning, approving an artifact, or finishing a review **does not automatically authorize implementation**.

In particular:

- `/prepare-task` must never change the project code;
- automatic artifact approval does not mean authorization to implement;
- `refine-plan` changes only the plan and only appends finding closure records to `plan-review.md`;
- `review-approved-plan` never implements;
- `/review-task` never fixes the code automatically;
- `repository-cartographer` edits target-repository documentation only with explicit user authorization; post-delivery recommendations from `/review-task` and `execute-program` are strictly advisory;
- `check-docs` is strictly read-only: it reports documentation drift in a pending diff and never edits documentation or source code;
- `execute-approved-plan` should change code only when the current prompt explicitly requests implementation or execution;
- `PROGRAM_APPROVED` is not authorization to run the program: a run requires an explicit user request and an authorization envelope recorded in `program.md`;
- `prepare-program` and `review-program` never change the project code.

---

## Main states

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

## Recommended operational routine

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

### Step H — post-delivery knowledge consolidation when applicable

After a technical `APPROVED` or a `PROGRAM_COMPLETED`, `repository-cartographer` can consolidate durable knowledge and living specs into the target project's own Git-tracked documentation.

Inputs are the task artifacts (`plan.md`, `execution.md`, `review.md`) or program artifacts (`program.md`, `program-execution.md`, plus the relevant task artifacts) resolved through the toolkit configuration, together with the final diff.

Before editing, the skill applies a materiality filter. Routine bugfixes, cosmetic tweaks, purely internal local refactors, and changes already documented accurately are skipped. Consolidation is limited to durable contracts, domain rules, architecture decisions, boundaries, non-obvious traps, and verification anchors.

The output is present-tense current-state truth that follows the target project's existing documentation conventions. When the project already has its own documentation model for specs, SDD, ADRs, architecture, or development cycles, the skill follows it; only when no equivalent structure exists does it fall back to its own concise pattern, organized by module, area, or capability. Raw `plan.md`, `plan-review.md`, `execution.md`, `review.md`, `program.md`, `program-review.md`, and `program-execution.md` text, task slugs, and chronological change diaries are never dumped into the repository.

This step adds no new formal state. It runs only when the user explicitly authorizes it in a separate request, and it never modifies project source code, commits, or pushes.

---

### Pre-commit or pre-PR documentation drift check (`check-docs`)

Before a commit or pull request, `check-docs` audits a pending diff (staged changes, the working tree, or a `<base>..HEAD` range) against the target project's existing documentation, specs, SDD, ADRs, READMEs, and agent instructions (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`).

It applies a quick materiality filter, then reports evidence-based contradictions, stale statements, material omissions (such as changed CLI flags, endpoints, schemas, environment variables, flows, or traps), and bilingual or cross-reference parity gaps. It reads documentation from the same snapshot as the audited diff (the index for staged changes, the target commit for a range), and runs the project's documentation checks only when they are established as non-mutating and the audited snapshot is the working tree; otherwise it reports them as skipped. It never lets Git run a configured clean or process filter or a filesystem monitor hook, and it reports a changed filtered path as not audited instead of up to date.

The report is volatile and stays in the conversation. It returns `DOCS_UP_TO_DATE`, `DOCS_UPDATE_RECOMMENDED`, `DOCS_AUDIT_INCOMPLETE`, `NO_DIFF_TO_CHECK`, or `SCOPE_TOO_BROAD`. None of these is a formal handoff state, and the skill creates nothing in `workspaces/`.

`check-docs` never edits documentation or source code. Recommended structural updates or living-spec consolidation are written separately by `repository-cartographer`, only with explicit user authorization.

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
   sequential path, in dependency order:
     prepare-task → review-approved-plan → refine-plan/revalidation when necessary
     → execute-approved-plan → review-task → acceptance-test-plan when applicable
     → ledger update
   in each phase: integration verification
→ phase checkpoint (PROGRAM_PAUSED, by default)
→ final integration verification + final independent review
→ PROGRAM_COMPLETED
```

The defaults are checkpoint `PHASE`, local sub-agents in clean contexts (Orca workers inside a detected Orca session when `default_backend: orca-workers` is set; see [Orca as the default backend](./orca-integration.md#orca-as-the-default-backend)), sequential execution, and commit policy `NONE`. The orchestrator never pushes.

Sequential execution is the default. Parallel execution requires an approved `PARALLEL_CANDIDATE` phase, explicit `Enable parallel phases: true` in the confirmed run envelope, distinct per-task worktrees with isolated roles, and a passed batch eligibility gate. A `TASK` checkpoint uses the sequential path. For a parallel candidate, verify a common base in each worktree and require current `PLAN_APPROVED` for all execution candidates before the batch eligibility gate. The gate combines mechanical checks and an isolated semantic cross-check. The ledger records the effective mode and the reason. Under `NONE`, the orchestrator integrates deltas between recorded task trees through a temporary index, verifies tree identity, and creates no commits. Dependencies are released only after applicable integration checks pass.

The user can resume a `PROGRAM_PAUSED`/`PROGRAM_INCOMPLETE` with explicit authorization; the orchestrator does not expand the scope or create tasks outside the approved decomposition.

After `PROGRAM_COMPLETED`, `execute-program` may include a strictly read-only advisory recommendation to run `repository-cartographer` post-delivery consolidation in a separate authorized invocation.

### Resuming a task (`resume-task`)

When a task already has artifacts in `workspaces/PROJECT_NAME/tasks/TASK_NAME/` and you want to continue from where it stopped without guessing the step:

- trigger `/resume-task` (or directly consult `py -3 shared/skills/resume-task/task_status.py --task <TASK_NAME> --json`, or `--next`, on Windows; `python3` on Linux);
- the script is deterministic and read-only: it reads `plan-review.md`, `execution.md`, `review.md`, and `acceptance.md`, and reports the current state, next skill, authorization need, evidence, and a ready message;
- if you explicitly request dispatch in Orca, `resume-task` sends only the already-resolved single next step, without chaining phases or skipping gates.

### Orchestrating a single task (`run-task`)

When you want to conduct a single task automatically by isolated roles without writing a `program.md`:

- **Default mode (`gated`):** runs preparation and plan review in isolated contexts and stops exactly at `PLAN_APPROVED` (`TASK_RUN_READY_FOR_EXECUTION`), before any code change;
- **`yolo` mode (explicit opt-in per request):** when you explicitly authorize it in the current prompt, chains execution and final review (and `acceptance-test-plan` when applicable), stopping at `TASK_RUN_COMPLETED` or `TASK_RUN_BLOCKED` — never commits or pushes;
- **Isolation backend:** uses `host-subagents` by default; Orca workers (`orca-workers`) and explicit runtime routing enter only when the current request selects them, or when `default_backend: orca-workers` is set and an Orca session is detected (see [Orca as the default backend](./orca-integration.md#orca-as-the-default-backend));
- the run is recorded in `task-run.md` (verbatim authorization, backend, triage, quota pool, tier, routing snapshot, escalation log, gate transitions, and advisory calibration note).

---

[← Index](../../README.md) · [Português (Brasil)](../pt-BR/principles-and-antipatterns.md)

## Toolkit principles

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

`workspaces/` is local, gitignored, and ephemeral operational scaffolding that protects data and IP boundaries across personal and corporate repositories. It is not project documentation.

After delivery, present-tense current-state knowledge and living specs are distilled into the target project's own Git-tracked documentation, following its existing conventions. Post-delivery consolidation applies a materiality filter and skips trivial changes. Raw task or program artifacts and chronological change diaries are never copied into durable project documentation.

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

## What not to do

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
- Do not dump raw task artifacts or chronological change diaries into the target project's durable documentation; distill current-state truth in present tense.
- Do not treat `workspaces/` as permanent project documentation or run `repository-cartographer` automatically from `review-task` or `execute-program` without explicit user authorization.
- Do not store repeated generic rules in multiple repositories.
- Do not execute a program without a current `PROGRAM_APPROVED` and explicit user authorization.
- Do not put task implementation plans in `program.md`.
- Do not let the orchestrator plan, execute, or review in the same context when isolated roles are available.
- Do not bypass the task gates (`plan-review.md`, `PLAN_NOT_READY`, `review.md`) within a program.
- Do not dynamically expand the approved decomposition or create tasks outside it.
- Do not commit or push outside the authorization envelope.
- Do not simulate sub-agent independence.

---

## Future evolution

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

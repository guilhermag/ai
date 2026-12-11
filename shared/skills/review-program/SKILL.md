---
name: review-program
description: Independently review a program contract for repository accuracy, decomposition completeness, ordering, dependency acyclicity, scope, testability, authorization-envelope safety, and stop-condition coverage, persisting stable PG- findings and a verdict without implementing or editing the program. Use when a program contract is ready for independent review and before any program run is authorized.
---

# Review Program

## Goal

Independently determine whether the program contract is decomposable, complete, ordered, testable, scoped, safe to authorize, and grounded in the current repository.

This workflow performs review only.

It must not implement anything and must not edit `program.md`.

Program approval is not execution authorization.

## Inputs

Relevant inputs may include:

- the original program request;
- `program.md`;
- previous `program-review.md`;
- project knowledge;
- the repository source code;
- existing task artifacts;
- contracts;
- configuration;
- runtime evidence.

## Program Artifact Resolution

When reviewing a program prepared through the Personal AI Toolkit:

1. Resolve the Personal AI Toolkit according to the global agent instructions (`GEMINI.md` for Antigravity, `AGENTS.md` for Codex, `CLAUDE.md` for Claude Code).
2. Read `<toolkit_root>/config/defaults.yaml`.
3. Resolve `workspaces.program_root`, `artifacts.program`, and `artifacts.program_review` from the toolkit defaults, replacing `PROJECT_NAME` and `PROGRAM_NAME`.
4. Resolve the canonical review template from `templates.program_review`.
5. Fail fast when a required toolkit resource or input artifact is missing or inaccessible.

Do not search the filesystem broadly for program artifacts.

## Review Mode

Determine the review mode before reviewing.

### INITIAL_REVIEW

Use when no previous independent program review has completed for the current review basis.

Perform one broad review of the program contract against all currently available authoritative inputs, raising together the material issues discoverable from that basis.

### REFINEMENT_REVALIDATION

Use when:

- a previous review returned `PROGRAM_REFINEMENT_REQUIRED`;
- the program planner refined `program.md`;
- the review basis has not materially changed.

Re-evaluate:

1. the previously reported material findings;
2. the changes made to resolve them;
3. material contradictions directly introduced or exposed by those changes.

Do not restart a general open-ended review.

### REVIEW_SCOPE_CHANGED

Use when the basis of review materially changed after the previous review, for example new authoritative documentation, new requirements, new contracts, significant repository changes, or newly identified authoritative rules.

Record `REVIEW_SCOPE_CHANGED` in `program-review.md` and restart a full review under the expanded basis.

## Review Procedure

1. Determine the review mode.
2. Read the program request.
3. Read the program contract completely.
4. Read the previous `program-review.md` when in revalidation mode.
5. Inspect the repository areas necessary to validate the program contract.
6. Evaluate every review dimension below against repository reality.
7. Apply the materiality gate before introducing any new blocking finding.
8. Persist or update `program-review.md`.
9. Do not implement or modify project source files.

## Review Dimensions

Evaluate at least:

- program accuracy against the current repository;
- decomposition completeness;
- task independence and ordering;
- dependency acyclicity;
- phase coherence and phase exit criteria;
- phase execution mode (`SEQUENTIAL` or `PARALLEL_CANDIDATE`), treating omitted modes as `SEQUENTIAL` and accepting legacy contracts without candidate fields;
- for each candidate phase, whether its qualitative justification shows that expected overlap and planned independence outweigh coordination and integration cost, without applying a numeric threshold;
- for every task in a candidate phase, whether its planned independence claim is present and credible against repository evidence and sibling scopes, including expected changes, shared contracts or verification, and stated sibling assumptions. Distinguish a hard dependency on code or a new or changed contract from a stated assumption that an existing contract will be preserved. For a hard dependency involving a candidate phase task, verify that the consumer is in a later phase than the producer. Review of planned claims does not replace the later eligibility review;
- task slug uniqueness and collision handling;
- program-name and program-directory collision handling;
- scope and out-of-scope;
- preserved existing behavior;
- per-task definitions of done;
- global acceptance criteria;
- integration verification;
- authorization envelope, including baseline requirements, the baseline exclusion policy, and whether the parallel opt-in defaults to `false` when absent or is explicitly `true`. Candidates with the opt-in off are valid and remain sequential. Approval of the contract alone does not authorize parallel execution;
- feasibility of the per-task diff boundary under the selected commit policy;
- stop conditions;
- risks, assumptions, and open questions.

## Materiality Gate

A new finding may block approval only when it affects at least one of:

1. correctness of the program as an executable contract;
2. a stated acceptance criterion or the requested outcome;
3. a contract that the program explicitly promises to stabilize;
4. security, privacy, integrity, authorization, or operational safety;
5. an execution decision that should belong to planning;
6. a regression introduced by the refinement;
7. new authoritative context.

Otherwise classify the observation as `NON_BLOCKING_OBSERVATION`.

A program does not need to be perfect. It needs to be sufficiently correct, explicit, scoped, testable, and safe to execute.

## Findings

Every material finding must include:

- a stable finding ID such as `PG-001`;
- the issue;
- repository or authoritative evidence;
- why it matters;
- the materiality-gate reason;
- whether it blocks execution;
- the recommended planning refinement.

Clearly distinguish:

- `BLOCKING_FINDING`;
- `CREDIBLE_RISK`;
- `NON_BLOCKING_OBSERVATION`.

Do not manufacture findings for completeness.

## Convergence

Default cycle:

1. one `INITIAL_REVIEW`;
2. one `prepare-program` refinement;
3. one `REFINEMENT_REVALIDATION`.

Do not restart an open-ended review without `REVIEW_SCOPE_CHANGED`.

Do not continue indefinite review and refinement cycles. A later cycle that finds a material blocker may keep the review open only when the blocker is a direct unresolved prior finding, a refinement regression, or another issue that clearly passes the materiality gate.

## Persistent Program Review Artifact

Use the canonical template configured as `templates.program_review`.

Persist or update the artifact configured as `artifacts.program_review` in the program directory.

The artifact must preserve:

- program;
- model and effort, when known in the session (optional; never guessed);
- review mode;
- review cycle;
- review basis;
- previous review reference;
- findings with stable `PG-` IDs;
- finding closure status;
- new material findings;
- non-blocking observations;
- scope-change information;
- convergence status;
- verdict.

## Verdicts

Finish with exactly one of:

### PROGRAM_APPROVED

Use when:

- previous blockers are resolved;
- no new issue passes the blocking materiality gate;
- the decomposition is executable and ordered;
- the acceptance criteria and integration verification are usable;
- the authorization envelope and stop conditions are safe;
- the orchestrator can run the program without a material new design decision.

Optional improvements and non-blocking observations do not prevent approval.

### PROGRAM_REFINEMENT_REQUIRED

Use when a material program-contract defect remains and it passes the materiality gate.

### NEEDS_MORE_INVESTIGATION

Use when evidence is insufficient to review or resolve a material issue safely.

### REVIEW_SCOPE_CHANGED

Use when new authoritative context materially changes the basis of review and a new full review is required.

## Guardrails

Do not:

- modify project source code;
- implement any program or task step;
- edit `program.md`;
- review individual task plans in this workflow;
- demand optional improvement as a blocking finding;
- restart an open-ended review during focused revalidation without `REVIEW_SCOPE_CHANGED`;
- treat program approval as execution authorization.

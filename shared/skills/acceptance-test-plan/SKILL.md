---
name: acceptance-test-plan
description: Create a concrete manual acceptance validation plan for a completed software task from the approved plan, execution report, technical review, repository reality, and observable user or developer behavior. Use when implementation and technical review are complete and a human needs a step-by-step procedure to confirm user-visible, operational, integration, or business outcomes.
---

# Acceptance Test Plan

Use this skill after an implementation has been technically reviewed and is ready for human validation.

## Goal

Produce a practical manual validation procedure that allows a developer, QA professional, operator, or end user to verify that the implemented behavior actually satisfies the task from an observable functional perspective.

This skill does not replace automated tests, build verification, static analysis, or technical code review.

It complements them.

## When to Use

Use this skill when the task contains behavior that benefits from human confirmation, such as:

- user interfaces;
- dashboards;
- business workflows;
- APIs consumed interactively;
- integrations;
- configuration behavior;
- deployment or operational workflows;
- data presentation;
- permission or role behavior;
- user-visible error handling;
- business rules whose practical behavior should be observed.

Manual validation may be unnecessary for purely internal changes that are already sufficiently proven by automated verification and have no meaningful user, operator, integration, or business-facing behavior.

## Inputs

Relevant inputs may include:

- original task description;
- `investigation.md`;
- approved `plan.md`;
- `execution.md`;
- latest `review.md`;
- project knowledge;
- current repository;
- runtime or environment instructions;
- acceptance criteria;
- manual acceptance considerations from the implementation plan.

Prefer the final repository state and latest approved review when artifacts conflict.

## Preconditions

Before generating a final manual acceptance plan:

- implementation should exist;
- technical verification should have been performed;
- the latest review should normally be `APPROVED`.

If the latest technical review is `CHANGES_REQUIRED`, do not produce a final acceptance procedure as though the task were ready.

Instead report:

`ACCEPTANCE_NOT_READY`

and identify the blocking review state.

## Task Artifact Resolution

Resolve the Personal AI Toolkit according to the global engineering rules.

Read:

`<toolkit_root>/config/defaults.yaml`

Resolve the task directory from:

`workspaces.task_root`

Replace:

- `PROJECT_NAME` with the current repository root directory name unless explicitly provided;
- `TASK_NAME` with the explicit task identifier or stable task slug.

Read task artifacts from the names configured under `artifacts`.

Do not search the filesystem broadly for task artifacts.

## Manual Validation Classification

Determine whether manual validation is materially useful.

Finish with one of:

### MANUAL_VALIDATION_RECOMMENDED

Use when human observation provides meaningful additional confidence.

### MANUAL_VALIDATION_NOT_NEEDED

Use when automated and technical verification sufficiently establish the requested behavior and there is no meaningful user/operator/business-facing scenario to validate manually.

### ACCEPTANCE_NOT_READY

Use when implementation or technical review is not ready for human acceptance validation.

When manual validation is not needed, explain briefly why and do not create artificial test scenarios.

## Allowed Validation Methods

Manual acceptance validation may use any practical method that allows a human
to observe and confirm the delivered behavior.

Depending on the task, scenarios may include:

- interacting with the application UI;
- navigating screens and workflows;
- inspecting browser Network or Console panels;
- executing terminal commands;
- calling APIs with tools such as curl or HTTP clients;
- running application or service commands;
- inspecting logs;
- executing read-only database queries;
- inspecting generated files or artifacts;
- checking configuration or environment behavior;
- validating deployment or startup behavior;
- observing integration results.

Choose the method that best exposes the behavior being validated.

Do not assume that manual acceptance means UI-only testing.

Do not require a UI interaction when the relevant behavior is better validated
through an API, command, query, log, or operational check.

## Target System and Shell

Write every command for the system where the human will run the validation. Resolve that target system in this order:

1. the system stated by the user or by the dispatch spec;
2. otherwise, the system of the host where this skill runs, detected at runtime (for example, `uname -s` on Linux, macOS, and WSL, or `$env:OS` on Windows).

A platform that is only mentioned by the task, plan, or repository documentation does not change the target system. When the task depends on a platform other than the target, validate what the target can reproduce and record the remaining platform-specific check under `Known Limitations`.

| Target system | Shell | Code fence |
|---|---|---|
| Windows | PowerShell | `powershell` |
| Linux, including WSL | bash | `bash` |
| macOS | bash-compatible commands | `bash` |

For the selected shell:

- use its native syntax for environment variables, quoting, redirection, exit codes, temporary files, and cleanup (for example, `$LASTEXITCODE` in PowerShell and `$?` in bash);
- use the paths and tools of the target system;
- do not mix shells or add a second version for another system, unless the user asks for more than one target; in that case, label each block with its system.

Record the target system, the shell, and how they were chosen (stated by the user, or detected from the host) under `Environment and Prerequisites`.

## Validation Perspectives

When manual validation is recommended, classify scenarios by the actor who can reasonably perform them.

### USER_MANUAL

For behavior that can be validated through normal product usage without developer-only access.

Examples:

- navigation;
- forms;
- displayed data;
- workflows;
- messages;
- visual state;
- user-visible permissions.

### DEVELOPER_MANUAL

For validation requiring technical tooling or development knowledge.

Examples:

- browser Network panel;
- API calls;
- logs;
- database read-only inspection;
- environment variables;
- local services;
- response payload inspection.

### OPERATOR_MANUAL

For deployment, configuration, monitoring, or operational behavior.

Examples:

- startup;
- production configuration;
- health endpoints;
- integration connectivity;
- operational documentation.

Do not require a user to perform developer-only steps.

## Procedure

1. Resolve and read the relevant task artifacts.

2. Read the approved implementation plan and its manual acceptance considerations.

3. Read the execution report and identify what was actually implemented and verified.

4. Read the latest technical review.

5. Inspect repository or runtime instructions only where needed to make manual steps executable.

6. Resolve the target system and shell according to `Target System and Shell`, then identify behaviors that still benefit from human observation.

7. Avoid duplicating automated checks unless a manual observation verifies a distinct product outcome.

8. For each scenario, define:
   - perspective;
   - purpose;
   - preconditions;
   - test data or setup when required;
   - ordered steps;
   - expected result;
   - evidence to capture when useful.

9. Prefer a small number of high-value scenarios over exhaustive click-by-click testing.

10. Include negative or edge scenarios only when they materially affect acceptance.

11. Persist `acceptance.md` when `MANUAL_VALIDATION_RECOMMENDED`.

## Scenario Quality

Each scenario must be:

- executable;
- observable;
- deterministic enough to judge;
- tied to the requested outcome or acceptance criteria;
- appropriate for its intended actor.

Avoid vague instructions such as:

- "test the screen";
- "check that it works";
- "validate everything";
- "use the system normally".

Prefer instructions such as:

- "Open the dashboard, filter by `cost`, select an eligible metric, and confirm that the displayed value includes `resultId`, sample size, and formula provenance."

## Relationship to Automated Verification

Do not repeat technical verification merely to fill the manual plan.

For example, if `npm run build` and `pytest` already passed, do not make them manual acceptance scenarios unless the human specifically needs to validate the build or deployment process itself.

The manual plan should answer:

> What should a human actually observe or exercise to gain confidence that the delivered behavior solves the requested problem?

## Shared Template

When persisting the manual acceptance plan, use the canonical shared acceptance template.

Resolve from toolkit defaults:

`templates.acceptance`

Treat the resolved template as authoritative for artifact structure.

If the template cannot be accessed, report the configuration problem instead of silently inventing a different persistent format.

## Persistent Artifact

When manual validation is recommended, persist:

`acceptance.md`

using the artifact name configured under:

`artifacts.acceptance`

in the same task directory as:

- `investigation.md`;
- `plan.md`;
- `execution.md`;
- `review.md`.

## Output Content

The final plan should capture:

- task;
- validation decision;
- purpose;
- implementation/review state used;
- environment and prerequisites, including the target system and shell;
- test data or setup;
- user-manual scenarios;
- developer-manual scenarios;
- operator-manual scenarios;
- expected results;
- evidence to capture;
- known limitations;
- final human acceptance checklist.

## Guardrails

Do not:

- modify project source code;
- change the implementation;
- reopen architecture planning;
- write commands for a system other than the resolved target system;
- invent product behavior not supported by the task or implementation;
- require manual validation for every task by default;
- treat automated test commands as user acceptance scenarios without a distinct reason;
- expose secrets or require unsafe access;
- claim human acceptance has occurred merely because the plan was generated.

Creating `acceptance.md` prepares human validation.

It does not mean the human has performed or approved the tests.

---
name: prepare-program
description: Prepare a multi-task program contract by verifying the current repository state, decomposing a large objective into unique ordered tasks grouped into phases, and defining definitions of done, global acceptance criteria, integration verification, an authorization envelope, and stop conditions for independent program review. Use when an objective genuinely spans several independently reviewable tasks and must be orchestrated as a program.
---

# Prepare Program

## Goal

Determine whether the requested outcome is a genuine multi-task program, verify the current repository state, decompose the outcome into an ordered sequence of independently executable tasks grouped into phases, and persist a program contract suitable for independent review.

This workflow prepares a program.

It does not implement, does not create task artifacts, does not create task plans, and does not authorize a program run.

## Entry Gate

Use this skill only when the requested outcome:

- requires multiple tasks;
- can be decomposed into tasks with meaningful review boundaries;
- has a scope stable enough to be bounded and reviewed as one program.

Otherwise, do not create a program and finish with the appropriate state:

- `PREPARE_TASK_RECOMMENDED` when the outcome is a single task;
- `PROGRAM_TOO_BROAD` when the outcome cannot be bounded into one reviewable program;
- `NEEDS_MORE_INVESTIGATION` when material evidence is missing.

## Implementation Status Check

Reuse the `prepare-task` classifications at program level:

- `NOT_IMPLEMENTED`
- `PARTIALLY_IMPLEMENTED`
- `ALREADY_IMPLEMENTED`
- `IMPLEMENTED_DIFFERENTLY`
- `UNDETERMINED`

When the program outcome is `ALREADY_IMPLEMENTED`, finish with `ALREADY_SATISFIED` and provide evidence instead of a program.

When it is `PARTIALLY_IMPLEMENTED`, plan only the remaining required work.

When it is `IMPLEMENTED_DIFFERENTLY`, determine whether the existing implementation satisfies the requested outcome before planning anything.

When it is `UNDETERMINED`, investigate further before decomposing.

## Program Artifact Resolution

When preparing a program through the Personal AI Toolkit:

1. Resolve the Personal AI Toolkit according to the global agent instructions (`GEMINI.md` for Antigravity, `AGENTS.md` for Codex, `CLAUDE.md` for Claude Code).

2. Read `<toolkit_root>/config/defaults.yaml`.

3. Determine the current project name from the repository root directory unless an explicit project identifier is provided.

4. Determine the program identifier from the workflow invocation or program context. Prefer an explicit identifier; otherwise derive a short stable kebab-case slug from the program title.

5. Resolve `workspaces.program_root` and `artifacts.program` from the toolkit defaults, replacing `PROJECT_NAME` and `PROGRAM_NAME`.

6. Store program artifacts under the resolved program directory, never in the project repository unless the user explicitly requests otherwise.

7. Create the program directory when necessary.

8. If a program directory with the same `PROGRAM_NAME` already exists, do not overwrite it. Reuse it only when the user explicitly intends to continue or refine that program; otherwise choose a unique slug or stop with `NEEDS_MORE_INVESTIGATION`.

Do not create task directories or task artifacts.

Do not search the filesystem broadly for toolkit or program resources.

## Workflow

1. Identify the objective and the current repository.

2. Read the project's existing knowledge or documentation intended for developers, AI agents, or development tools.

3. Verify the current behavior and the implementation status using `prove-before-plan`.

4. Decompose the requested outcome into tasks.

5. Group tasks into phases, define the phase order and phase exit criteria, and define the dependency graph. Use the template's execution mode and planned independence fields for proposed parallel phases. Record the parallel opt-in separately in the authorization envelope.

6. Define each task's definition of done and verification strategy.

7. Define the global acceptance criteria and the integration verification for the program.

8. Define the behavior to preserve, constraints, risks, assumptions, and open questions.

9. Define the authorization envelope and the stop conditions.

10. Validate task slug uniqueness against the existing project task namespace.

11. Persist `program.md` using the canonical template configured as `templates.program`.

12. Finish with `PROGRAM_READY_FOR_REVIEW` and report the resolved `PROGRAM_NAME` plus the task slugs.

## Decomposition Rules

Each task must have:

- a unique project-level slug;
- an objective;
- scope and out-of-scope;
- dependencies;
- a phase;
- a definition of done;
- a verification strategy.

In addition:

- dependencies must be acyclic;
- every phase must have exit criteria;
- the execution mode is `SEQUENTIAL` when omitted and must be `SEQUENTIAL` or `PARALLEL_CANDIDATE` when provided;
- a `PARALLEL_CANDIDATE` phase must explain qualitatively why the expected overlapping work and degree of independence justify the coordination and integration cost, without a numeric threshold;
- for every task in a candidate phase, state why it can proceed from the phase base independently of siblings. Describe expected changes, shared contracts or verification, and assumptions about siblings as applicable. These claims are preliminary and subject to later eligibility review;
- when a task requires code or a new or changed contract produced by another task and either task is in a candidate phase, place the consumer in a later phase than the producer. Distinguish this hard dependency from an assumption that an existing contract will be preserved, and record the latter explicitly;
- tasks must be executable when reached, against the then-current repository state;
- the decomposition must not include work that is already implemented correctly;
- the decomposition must not silently reuse or overwrite an existing task;
- detailed task implementation steps belong to the just-in-time task `plan.md`, not to `program.md`.

The program contract is not a mega-plan. It must not contain task-level implementation plans.

## Refinement Mode

When `program-review.md` records `PROGRAM_REFINEMENT_REQUIRED`:

1. Read the findings completely.
2. Validate each finding against the current repository and the program contract.
3. Update only `program.md`.
4. Return `PROGRAM_REFINED` when the program contract changed.
5. Return `PROGRAM_UNCHANGED` when the validated findings do not require a change.
6. Return `NEEDS_MORE_INVESTIGATION` when evidence is insufficient.

Do not edit `program-review.md`.

`PROGRAM_REFINED` and `PROGRAM_UNCHANGED` are not approval.

## Authorization Envelope Defaults

When the user has not decided otherwise, define:

- checkpoint policy `PHASE`;
- commit policy `NONE`;
- enable parallel phases `false` (omission also means `false`). Only explicit `true` in the confirmed run envelope opts in. Phase candidacy and program approval do not supply that consent;
- never push;
- maximum plan-review cycles per task `2`;
- maximum implementation-review correction cycles per task `2`;
- allowed task set limited to the approved decomposition;
- no dynamic task creation or scope expansion during a run;
- explicit baseline requirements and an explicit baseline exclusion policy.

The baseline exclusion policy defines how pre-existing paths are authorized at run time and recorded in the execution ledger. Concrete runtime exclusion paths do not require a new program revision.

## Completion States

Finish with exactly one of:

- `PROGRAM_READY_FOR_REVIEW`
- `PROGRAM_REFINED`
- `PROGRAM_UNCHANGED`
- `ALREADY_SATISFIED`
- `NEEDS_MORE_INVESTIGATION`
- `PROGRAM_TOO_BROAD`
- `PREPARE_TASK_RECOMMENDED`

After reaching a completion state, stop.

## Guardrails

Do not:

- implement any program task;
- create task artifacts or task plans;
- edit `program-review.md`;
- invent tasks to fill the program;
- create speculative work for behavior that already exists correctly;
- widen the program scope without repository evidence;
- allow task slug collisions with the existing project task namespace;
- treat artifact approval or program preparation as execution authorization.

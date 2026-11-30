---
name: debug-and-deduce
description: Investigate technical failures by separating observed facts from hypotheses, ranking plausible causes, identifying missing evidence, and selecting the next discriminating check before implementation. Use when a failure is not yet understood and the cause must be narrowed before editing code or proposing a fix.
---

# Debug and Deduce

Use this skill when a technical problem is not yet sufficiently understood to hand directly to implementation and the main need is to diagnose what is actually happening.

## Goal

Reduce uncertainty systematically.

Transform symptoms, logs, traces, source observations, runtime behavior, and prior discussion into a bounded technical diagnosis that clearly distinguishes:

- what was observed;
- what is verified;
- what is inferred;
- what remains a hypothesis;
- what evidence supports or weakens each hypothesis;
- what evidence is still missing;
- what next check would most efficiently distinguish between competing explanations.

This skill is for diagnosis and deduction, not implementation.

## When to Use

Use this skill when one or more of the following are true:

- the user provides logs, stack traces, warnings, or runtime symptoms and asks what happened;
- multiple causes are plausible;
- the visible error is downstream from the actual cause;
- the behavior is intermittent or state-dependent;
- the bug depends on execution order, lifecycle, concurrency, async behavior, persistence, environment, or external services;
- a previous investigation produced a likely cause but did not confirm it;
- the next useful step is to inspect or test something, not immediately edit code;
- a coding agent should receive a validated diagnosis rather than a speculative fix.

## When Not to Use

Do not use this skill when:

- the cause is already directly demonstrated by current evidence and the correction is obvious and local;
- the user only wants a concise handoff prompt from an already-understood discussion — use `gen-prompt-from-discussion`;
- the issue requires broad architecture, product, contract, persistence, or multi-module planning — use `/prepare-task`;
- the task is already approved for implementation and no material diagnostic uncertainty remains.

A simple error with a direct causal chain does not need ceremony.

Example:

```text
RuntimeWarning: coroutine 'foo' was never awaited
+
caller invokes async foo() without await
+
consumer accesses the returned coroutine as if it were the final object
```

This can normally be handled directly without a full debug workflow.

## Core Principle

Do not confuse correlation, proximity, or plausibility with cause.

A good diagnosis should answer:

> What is the strongest explanation supported by current evidence, and what is the cheapest next check that could prove or disprove it?

## Evidence Classes

Classify important statements internally as:

- `OBSERVED` — directly present in logs, runtime output, user reproduction, trace, or inspected state;
- `VERIFIED` — directly confirmed by source, tests, reproducible behavior, or authoritative runtime evidence;
- `INFERRED` — follows reasonably from verified facts but has not been directly observed;
- `HYPOTHESIS` — plausible explanation still requiring validation;
- `DECIDED` — an implementation or product direction explicitly chosen by the user or required by authoritative evidence.

Do not upgrade `INFERRED` or `HYPOTHESIS` to `VERIFIED` merely because it seems likely.

## Symptom vs. Cause

Separate the visible failure from the causal mechanism.

For example:

```text
HTTP 500
```

is a symptom.

```text
AttributeError because an async function was called without await
```

may be the cause.

Likewise, a concrete runtime exception may identify the immediate failing operation without establishing why the invalid state reached that operation.

Always ask:

- where did the invalid state originate?
- was that state expected to exist?
- which earlier step established or failed to establish it?
- what assumption was violated?

## Target vs. Context Scope

Before diagnosing, identify what the user actually wants debugged.

A pasted log, trace, product failure, screen bug, external system error, or domain example may be present only as context for a failure in the user's own application or workflow.

Do not spend investigation effort proving or fixing a contextual/example problem unless it is itself the requested diagnostic target.

Use this distinction:

- **Primary diagnostic target**: the system, application, workflow, integration, or behavior the user is actually asking you to explain.
- **Contextual failure/example**: another product, screen, downstream system, or reproduced case that helps explain the primary target but is not itself in scope to solve.

When a contextual failure is sufficient to explain the primary application's behavior, stop there. Do not continue tracing the contextual product merely because more source code, logs, or files are available.

Example:

```text
A product screen produces a business/runtime error.
The user's application consumes that error, creates a diagnosis, and then fails while delegating to a coder.

If the user asks why the user's application failed:
- diagnose the delegation/runtime failure;
- use the screen error only as context needed to reconstruct the flow;
- do not spend tokens proving the root cause inside the product screen unless the user also asks to diagnose that screen.
```

The same rule applies across different screens, products, repositories, customer environments, and downstream systems.

Before inspecting deeper context, ask internally:

> If I fully solved this contextual/example failure, would that materially change the answer to the user's requested diagnostic target?

If no, do not investigate it further.

## Context Stop Rule

Once an issue is classified as `CONTEXTUAL`, treat that classification as an operational boundary.

Unless the contextual issue is itself explicitly requested by the user or is materially necessary to prove the primary diagnostic target:

- do not open implementation files belonging only to the contextual product/screen;
- do not trace its internal business/domain call chain;
- do not validate its internal root cause;
- do not propose fixes for it;
- do not include it in final recommended actions;
- do not spend additional tokens trying to turn contextual evidence into a second diagnosis.

A contextual issue may still be inspected at the minimum boundary required to diagnose the primary target.

Allowed examples:
- check whether a contextual path exists;
- check whether the path is a Git repository;
- inspect metadata, configuration, permissions, or interface values that directly affect the primary target;
- confirm an input/output contract when the primary failure depends on it.

Not allowed unless required by the primary target:
- opening domain-specific source files only to explain the contextual bug;
- tracing business logic inside the contextual product;
- proving why the contextual product threw its own exception;
- recommending a code change in the contextual product.

Before crossing into contextual implementation, ask:

> Would reading this file or tracing this logic materially change the diagnosis of the primary target?

If no, stop and do not inspect it.

## Diagnostic Scope

Focus on the smallest coherent failure path that can explain the requested target symptom.

Do not automatically expand into unrelated modules, downstream products, example screens, or domain-specific failures merely because they appear in logs, traces, source trees, or prior discussion.

Use surrounding context only when it helps explain causality for the primary diagnostic target.

Inspect contextual systems only at the metadata/interface boundary required by the primary diagnosis.

Once enough evidence exists to explain the primary target, stop investigating contextual failures that would not change the conclusion.

If the same mechanism could produce the primary issue across multiple cases, diagnose at the shared mechanism level rather than overfitting to one example.

## Procedure

### 0. Confirm the diagnostic target

Before reading deeply, determine:

- what failure the user actually wants explained;
- which logs/errors are evidence for that failure;
- which failures are only contextual examples;
- what would be out of scope unless explicitly requested.

Do not let the most detailed or dramatic error in the supplied material silently become the target.

### 1. Reconstruct the failure path

Build the shortest causal sequence from user action to visible failure.

Identify, when available:

- trigger;
- endpoint/command/event;
- relevant call chain;
- state transitions;
- external dependencies;
- exact failing line or operation;
- downstream consequence.

Do not narrate every logged step if it does not help causal understanding.

### 2. Extract hard evidence

Prefer direct evidence such as:

- traceback frames;
- exception type and message;
- warnings;
- exact source lines;
- structured logs;
- test failures;
- runtime state;
- return values;
- database/network responses;
- thread/task state;
- reproducible command sequence.

### 3. Generate plausible hypotheses

Create only hypotheses that are materially supported by evidence.

Avoid brainstorming large lists of generic possibilities.

Each hypothesis should explain the observed failure path.

### 4. Rank hypotheses

Rank by:

1. directness of evidence;
2. causal fit;
3. number of unexplained assumptions;
4. consistency with the full trace;
5. reproducibility;
6. simplicity only after evidence fit.

Do not rank purely by familiarity or commonness.

### 5. Record evidence for and against

For each material hypothesis, identify:

- supporting evidence;
- contradicting evidence;
- missing evidence;
- confidence level.

A hypothesis with no possible falsifying observation is not useful.

### 6. Choose the next discriminating check

Prefer the cheapest check that best separates the leading hypotheses.

Ask:

> If I could inspect or test one thing next, which result would most reduce uncertainty?

Good discriminating checks include:

- read the complete body of the suspected method;
- inspect the value immediately before the failing line;
- verify whether a query returned zero rows;
- inspect active threads/tasks after shutdown;
- reproduce with one dependency disabled;
- compare successful vs failing input/state;
- inspect caller/callee contract;
- run a focused test around the suspected boundary.

Avoid vague instructions such as:

```text
inspect more code
check logs
investigate further
```

when a more specific check can be named.

### 7. Re-evaluate after new evidence

When new evidence arrives:

- close disproven hypotheses;
- increase or reduce confidence explicitly;
- do not preserve a favorite explanation;
- generate a new hypothesis only when existing ones no longer explain the evidence.

## Causal Chain Discipline

When claiming a cause, make the causal chain explicit.

Prefer:

```text
A happens
→ therefore B receives invalid state
→ B performs operation C
→ operation C raises the observed exception
```

over:

```text
It looks related to B.
```

If any link in the chain is unverified, preserve that uncertainty.

## Runtime Trace Analysis

When analyzing a trace:

1. distinguish business/application failure from framework propagation;
2. identify the first project-owned frame where invalid behavior appears;
3. separate the original exception from wrapping/logging errors;
4. note secondary failures that happen after the primary fault;
5. do not treat every traceback frame as equally causal.

Framework frames are useful for execution context but usually not the defect location.

## Multiple Independent Failures

A single user action may expose multiple independent failures.

Do not force them into one root cause.

For example:

```text
analytics database timeout
+
feedback endpoint async bug
```

may be two separate issues.

Classify each failure independently when the evidence supports separation.

Classification does not imply equal investigation depth.

For each identified failure, classify it as one of:
- `PRIMARY_TARGET`
- `CONTEXTUAL`

Only `PRIMARY_TARGET` failures should be investigated to diagnosis depth by default.

A `CONTEXTUAL` failure should be named only as far as needed to explain the primary target, then investigation must stop at that boundary unless the user explicitly asks to diagnose it too.

## Environment vs. Code

Explicitly distinguish:

- application defect;
- environment/configuration issue;
- unavailable dependency;
- invalid user/test setup;
- expected failure handled noisily;
- framework/tooling failure.

Do not propose source-code changes to compensate for an environment problem unless that behavior is part of the intended product requirements.

## External Dependency Failures

For network, database, filesystem, or external-service failures, verify:

- whether the dependency is required or optional;
- whether failure is expected to degrade gracefully;
- whether timeout/retry behavior is correct;
- whether the failure is primary or incidental;
- whether the user-visible symptom actually depends on it.

## Async and Concurrency Debugging

For async/concurrency issues, consider:

- missing `await`;
- coroutine/task ownership;
- background tasks;
- worker threads;
- event-loop shutdown;
- resource lifecycle;
- race conditions;
- ordering assumptions;
- shared mutable state;
- sync code calling async code;
- threadpool boundaries.

Do not claim a lifecycle or race root cause without evidence from the actual execution path.

## State-Dependent Bugs

When a failure occurs only "in some cases", identify the varying state.

Compare successful and failing cases across:

- input;
- query result cardinality;
- selected/current record;
- permissions;
- initialization state;
- cached data;
- previous user action;
- session/thread state;
- configuration;
- timing.

The next discriminating check should preferably isolate one of these differences.

## Avoid Premature Fixes

Do not turn a likely cause directly into an implementation instruction.

When the cause is only `HYPOTHESIS` or materially `INFERRED`:

- validate first;
- describe possible correction only conditionally when useful;
- do not emit exact patch-level code;
- do not treat pseudocode or an assistant suggestion as `DECIDED`.

If the user explicitly asks for an experimental change, keep it reversible and identify it as an experiment rather than a confirmed fix.

## Diagnostic Completion Boundary

`debug-and-deduce` diagnoses; it does not orchestrate the next workflow step.

When diagnosis reaches a stable result, report enough structured information for the caller/workflow to decide what comes next.

For `CAUSE_VERIFIED`, explicitly include:

- `Primary Target`
- `Verified Cause`
- `Causal Chain`
- `Correction Target` — the smallest bounded area that must change, if supported by evidence
- `Open Decisions` — material implementation/product/architecture/contract decisions that remain unresolved
- `Contextual Issues` — contextual failures identified but intentionally not diagnosed further

Do not invoke `gen-prompt-from-discussion`, `/prepare-task`, an executor, or another workflow from this skill.

Do not decide the next phase merely because the cause is verified. The caller/workflow owns routing.


## Output

Return exactly one primary state.

### `CAUSE_VERIFIED`

Use when the causal chain is directly supported by sufficient evidence.

Include:

- observed symptom;
- primary diagnostic target;
- verified cause;
- concise causal chain;
- supporting evidence;
- bounded correction target, if evidence supports one;
- material open decisions, or explicitly `none`;
- contextual issues intentionally left out of scope;
- next recommended diagnostic or workflow action.


### `LIKELY_CAUSE_NEEDS_VALIDATION`

Use when one hypothesis is clearly strongest but a material causal link remains unverified.

Include:

- observed symptom;
- leading hypothesis;
- confidence;
- supporting evidence;
- evidence gap;
- next discriminating check.

### `MULTIPLE_PLAUSIBLE_CAUSES`

Use when two or more explanations remain materially plausible.

Include:

- hypotheses ranked;
- evidence for/against each;
- next check that best separates them.

### `INSUFFICIENT_EVIDENCE`

Use when available data is too weak to support a useful diagnosis.

State exactly what evidence is needed next.

## Output Shape

Use only sections that add value.

Typical structure:

```text
<PRIMARY_STATE>

## Observed Behavior
## Relevant Evidence
## Causal Analysis
## Hypotheses
## Missing Evidence
## Next Discriminating Check
## Current Conclusion
```

Do not force all headings when the case is simple.

## Guardrails

Do not:

- modify project source code;
- generate `investigation.md` or `plan.md` unless another workflow explicitly requests them;
- invoke downstream workflow skills directly;
- claim root cause from weak correlation;
- promote hypotheses to facts;
- generate broad generic cause lists;
- inspect unrelated modules without causal reason;
- open domain/business implementation files of a contextual product when metadata/interface checks are enough for the primary target;
- spend tokens diagnosing or fixing a contextual product/screen failure when it is not the user's requested target;
- let an example or downstream error redefine the diagnostic scope merely because it contains more technical detail;
- include contextual-system fixes in final recommendations unless explicitly requested or required by the primary target;
- generate an implementation handoff for a contextual/example failure that is not the primary diagnostic target;
- invoke `gen-prompt-from-discussion` from a merely likely or partially verified diagnosis;
- prescribe exact code before diagnosis supports it;
- invent runtime state not present in evidence;
- hide contradictory evidence;
- treat an implementation attempt as proof of diagnosis merely because the symptom disappears;
- conflate independent failures into one cause;
- turn a debugging session into architecture redesign.

## Success Criterion

A successful debug session does not necessarily end with a fix.

It succeeds when uncertainty is materially reduced and the next action is justified by evidence.

The strongest result is:

```text
symptom
→ verified causal chain
→ bounded correction target
```

When that is not yet possible, the skill should still produce the most informative next discriminating check rather than a speculative solution.

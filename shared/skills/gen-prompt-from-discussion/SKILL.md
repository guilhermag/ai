---
name: gen-prompt-from-discussion
description: Convert an already-developed technical discussion into a concise, self-contained prompt for another engineering agent without unnecessarily escalating to full task planning. Use when the design is settled in conversation and only an executable handoff prompt is missing.
---

# Generate Prompt From Discussion

Use this skill when a technical discussion has already produced enough shared understanding to hand the work to another agent without running the full `/prepare-task` workflow.

## Goal

Turn an existing discussion into one clean, self-contained prompt that another engineering agent can act on with minimal missing context.

The output should preserve:

- what was actually observed;
- what was inferred;
- what remains a hypothesis;
- what was decided;
- what the receiving agent should do;
- what must be verified.

This skill is a compression and handoff tool, not a substitute for investigation when important uncertainty remains.

## When to Use

Use this skill when:

- the problem is small or local;
- the relevant behavior has already been discussed;
- the discussion already contains enough technical context;
- the user wants a clean prompt for Codex or another engineering agent;
- running `/prepare-task` would add unnecessary ceremony.

## When Not to Use

Do not use this skill as a shortcut when producing a safe prompt would still require material investigation or planning involving architecture, product behavior, public contracts, persistence, cross-cutting behavior, multi-module redesign, unclear ownership, unresolved domain decisions, or significant scope ambiguity.

When the discussion is not sufficient, return:

`PREPARE_TASK_RECOMMENDED`

## Discussion Scope

Before generating the prompt, identify the single coherent discussion segment that corresponds to the user's current referent.

The full conversation is context, not automatic scope.

Prioritize scope resolution in this order:

1. an explicitly named subject in the current request;
2. an explicitly quoted or pasted discussion;
3. the immediately active technical topic;
4. earlier conversation context only when it materially clarifies that topic.

If the user says `this`, `this subject`, `what we discussed`, or similar, resolve that reference to the most recent coherent technical topic unless the current message clearly identifies another target.

Do not include unrelated previously discussed problems merely because they are still present in conversation history.

Conversation history is evidence available to the skill.

It is not the scope of the generated prompt.

If multiple unrelated issues exist in context, select only the one that matches the current request.

## Workflow-Provided Scope

When this skill is invoked by an orchestration workflow with an explicitly filtered handoff basis, treat that supplied basis as the authoritative current scope.

In that mode:

- do not re-expand scope from broader conversation history;
- do not recover contextual issues intentionally excluded upstream;
- preserve `PRIMARY_TARGET` / contextual boundaries supplied by the workflow;
- use earlier conversation only to clarify the supplied basis, never to enlarge it silently;
- preserve epistemic labels and open decisions carried by the workflow;
- do not re-investigate unless the supplied basis contains a material contradiction or is insufficient to produce a safe handoff.

A workflow-filtered handoff basis has higher scope authority than unrelated or older discussion context.

If the workflow intentionally omitted a contextual screen, product, repository, customer environment, or downstream-system issue, do not bring it back into the generated prompt unless it is strictly necessary to reproduce or verify the primary target.

## Single Handoff Default

Generate exactly one handoff prompt by default.

Do not produce:

- `Option 1` / `Option 2`;
- alternative prompts;
- prompts for adjacent issues;
- prompts for older discussion topics;
- multiple task descriptions;

unless the user explicitly asks for multiple outputs or the current request explicitly contains multiple independent targets.

When scope is ambiguous enough that choosing one subject would be unsafe, ask for clarification or return `PREPARE_TASK_RECOMMENDED` when the ambiguity reflects missing technical scope.

## Discussion as Source Material

Treat the discussion as source material, not as a script to copy.

Extract the stable technical meaning from the conversation.

Remove:

- conversational filler;
- repeated explanations;
- rhetorical questions;
- temporary guesses that were superseded;
- examples that were only illustrative;
- accidental wording tied to one occurrence when the underlying problem is broader.

Preserve only details that materially help the receiving agent understand and act on the problem.

## Example Abstraction Rule

Examples provided during discussion are context by default.

Do not assume that an example is the literal scope of the problem.

For every example-specific detail, determine whether it is:

1. **The actual target**
   - the task truly concerns that specific method, file, endpoint, value, screen, or execution;
   - preserve the detail.

2. **A reproduced instance of a broader defect**
   - the example revealed a general algorithmic, lifecycle, contract, mapping, parsing, or state problem;
   - describe the broader defect and keep the example only as supporting evidence when useful.

3. **Illustrative context only**
   - the example helped explain the discussion but is not part of the requested scope;
   - omit it from the final prompt.

Do not create a prompt that fixes only the demonstrated example when the discussion established a general defect.

Do not generalize a genuinely specific problem merely for abstraction.

The level of specificity must match the actual problem established by the discussion.

## Generic-vs-Specific Test

Before writing the prompt, ask:

> If another input, symbol, screen, request, session, or execution followed the same code path, could the same defect occur?

If yes, the prompt should normally describe the defect at that shared mechanism or code-path level.

If no, or if evidence supports only the one specific case, keep the prompt specific.

## Evidence Hierarchy

Classify important statements internally as:

- `VERIFIED`
- `INFERRED`
- `HYPOTHESIS`
- `DECIDED`

Do not upgrade `HYPOTHESIS` or `INFERRED` to `VERIFIED` merely to make the prompt sound more confident.

## Decision Qualification

A solution proposed during discussion is not automatically `DECIDED`.

Classify an implementation detail as `DECIDED` only when at least one of the following is true:

1. the user explicitly chose or approved that direction;
2. the discussion established that implementation as required by verified repository/runtime evidence;
3. an authoritative project contract requires that exact direction.

The following are not sufficient by themselves to classify something as `DECIDED`:

- a suggestion from the assistant;
- pseudocode;
- an example patch;
- a candidate method name;
- a speculative file location;
- a likely implementation direction;
- language such as `could`, `should probably`, `one option is`, or `the solution may be`.

Treat those as proposed directions unless later evidence or explicit user choice upgrades them.

When a proposed direction is not `DECIDED`, do not turn it into mandatory patch instructions in the generated prompt.

## Root Cause Discipline

Only describe something as the root cause when the discussion actually established it with sufficient evidence.

If the discussion only identified a likely cause, phrase the handoff accordingly:

- strong hypothesis;
- likely cause;
- validate whether;
- evidence suggests.

The receiving agent should validate material assumptions before editing code.

## Confidence Preservation in the Generated Prompt

The generated prompt must preserve epistemic status in its wording, not only internally.

When a mechanism is not proven, do not use headings or statements such as:

- `Root Cause`;
- `The bug is caused by...`;
- `This happens because...`;

unless the discussion contains sufficient direct evidence.

Prefer wording such as:

- `Primary Technical Hypothesis`;
- `Likely Mechanism`;
- `Current Understanding`;
- `Evidence suggests...`;
- `Validate whether...`.

For an `IMPLEMENTATION_HANDOFF`, a strong hypothesis may still justify a proposed correction, but the prompt must explicitly instruct the receiving agent to validate the material assumption against the current repository/runtime before modifying code.

If validation disproves the hypothesis, the receiving agent should stop following that proposed correction and report the contradiction rather than forcing the discussed solution.

## Hypothesis-Dependent Implementation

When the proposed implementation depends on a mechanism classified as `HYPOTHESIS` or materially `INFERRED`, the generated prompt must separate validation from implementation.

This rule is mandatory even when the discussion contains detailed pseudocode, exact method bodies, or a seemingly obvious fix.

Do not let specificity of the discussion override epistemic status.

Before emitting an `IMPLEMENTATION_HANDOFF`, explicitly check:

- Is the cause `VERIFIED`?
- Is the implementation direction truly `DECIDED`?
- Does the exact patch depend on an unverified mechanism?

If the cause is not `VERIFIED` or the implementation is not truly `DECIDED`, do not emit a mandatory patch-level implementation.

Apply these rules:

1. **Validation comes first**
   - explicitly instruct the receiving agent to validate the hypothesis against the current repository, runtime behavior, logs, active resources, or other relevant evidence before editing code.

2. **Implementation is conditional**
   - phrase the correction as:
     - `If this hypothesis is confirmed...`;
     - `If validation shows that...`;
     - `The proposed direction, subject to validation, is...`.
   - do not present the proposed correction as mandatory before the hypothesis is confirmed.

3. **Avoid patch-level prescription**
   - do not emit exact implementation code, full method bodies, concrete patches, or line-by-line edits when they depend on an unverified hypothesis.
   - describe the intended responsibility and outcome instead.

4. **Exact code requires stronger support**
   - patch-level code is appropriate only when the implementation detail is:
     - `DECIDED`;
     - supported by current repository evidence;
     - not dependent on a still-unverified mechanism.

5. **Preserve implementation freedom**
   - identify the intended ownership, lifecycle, contract, or behavior to correct;
   - allow the receiving agent to use the repository's existing abstractions when they are more appropriate than the implementation imagined during discussion.

6. **Contradiction stops the proposed path**
   - if validation disproves the hypothesis, instruct the receiving agent not to force the discussed correction.
   - the agent should report the contradiction and either:
     - continue investigating when the handoff mode permits it; or
     - stop and request a new decision when the real cause requires material scope or design changes.

### Example

Avoid:

> Add `aclose()` with exactly this implementation and register this exact FastAPI `lifespan`.

when the discussion has not yet proven that the unclosed async checkpointer is the actual cause of shutdown hanging.

Prefer:

> Evidence suggests that an async checkpointer resource may remain alive after server shutdown. First validate whether the async SQLite/checkpointer resource or its worker thread remains active after Uvicorn completes shutdown and whether the current application lifecycle leaves it unclosed. If confirmed, add explicit cleanup at the correct resource owner and integrate that cleanup into FastAPI shutdown, reusing existing lifecycle abstractions where possible.

The generated prompt may still name likely files, components, or methods as investigation anchors when they were established during discussion. They should not become mandatory patch instructions unless the implementation itself was already decided and evidence-supported.

## Handoff Modes

### INVESTIGATION_HANDOFF

Use when the discussion narrowed the likely cause but verification is still required.

### IMPLEMENTATION_HANDOFF

Use when the defect and intended correction are sufficiently established.

The prompt should ask the receiving agent to:

- validate material assumptions against current repository state;
- implement the scoped correction;
- preserve existing correct behavior;
- add or update focused verification;
- avoid unrelated refactors.

### EXPLANATION_HANDOFF

Use when the desired next output is explanation, issue description, documentation, or another non-implementation artifact.

## Prompt Construction

Build the final prompt from the discussion using only sections that add value.

Useful sections:

- Objective
- Problem
- Observed Behavior
- Expected Behavior
- Evidence
- Current Understanding
- Suggested Direction
- Likely Affected Areas
- Constraints
- Verification
- Instruction

## Prompt Quality Rules

The generated prompt must be:

- self-contained;
- concise enough to use directly;
- specific about the actual problem;
- generic enough not to overfit an illustrative example;
- honest about uncertainty;
- grounded in the discussion;
- executable without reading the entire prior conversation.

Do not produce a transcript summary.
Do not tell the receiving agent "as discussed above".
The prompt must stand alone.

## Avoid Example Overfitting

Bad:

> Fix `whenNewFormInstance` so that it resolves to `fct006.service.ts`.

when the discussion established that the resolver fails for method/function declarations generally.

Better:

> Correct symbol-to-code-location resolution so declared methods/functions are not resolved exclusively through the assignment index. When no assignment-backed location exists, use the existing symbol-to-source-file mapping as fallback. Add a regression test proving that a declared method resolves to a readable code location.

The concrete method may be retained as a regression fixture if useful, but it must not redefine the problem.

## Avoid Unjustified Generalization

Bad:

> Redesign the entire symbol resolver for every artifact type.

when evidence only supports one local missing fallback.

Better:

> Correct the symbol-resolution branch that currently fails to produce a code location for declaration-backed symbols without assignment entries.

Generalize only as far as evidence supports.

## Small-Task Boundary

This skill should keep small tasks small.

Do not expand a local correction into architecture redesign, broad cleanup, abstraction work, future-proofing, or unrelated refactoring.

If the handoff would require those decisions, return:

`PREPARE_TASK_RECOMMENDED`

## Output Formatting

Always generate the prompt in Brazilian Portuguese.

After `PROMPT_READY`, begin immediately with the first Markdown heading of the generated prompt.

Do not announce the format.

Do not write `markdown`, `text`, `prompt`, `Option 1`, or any explanatory sentence between `PROMPT_READY` and the first heading.

Output exactly one prompt unless the user explicitly asked for more than one.

Do not wrap the entire generated prompt in an outer fenced code block such as:

````text
```markdown
...
````

````

Use Markdown headings, lists, inline code, and inner code fences only where they are semantically required by the prompt content.

Do not emit renderer-specific artifacts, placeholder tokens, or presentation markers.

The intended shape is:

```text
PROMPT_READY

# Objective
...

## Problem
...
````

not a Markdown document embedded inside another Markdown code fence.

## Output

When the discussion is sufficient, output:

`PROMPT_READY`

followed by the generated prompt.

When it is not sufficient, output:

`PREPARE_TASK_RECOMMENDED`

followed by the specific missing decisions or evidence that justify using the full planning workflow.

## Optional Orca Dispatch and Handoff

Prompt-only output remains the default: generate and print exactly one prompt, as described above.

Inside a detected Orca session (see `shared/contracts/orca-host-adapter.md`), the generated prompt may be dispatched or handed off through Orca's `orca-cli` handoff capability or `orchestration` dispatch capability only when the current user request explicitly authorizes that specific dispatch or handoff. Orca session detection, or the existence of a generated prompt, is not authorization.

When the user explicitly requests Orca dispatch or handoff and names a target role (`planner`, `plan_review`, `execution`, `impl_review`, or optional lightweight `acceptance_test_plan`), resolve the target binding (`agent`, `model`, `effort`, literal `command`, and optional pool/tier) from the explicit user request, or from `config/model-routing.yaml` when the request names the pool, under `orca-host-adapter.md` (modes `orca`, `command`, `manual`; when no binding is named and Orca dispatch is explicitly requested, use the host's default agent). When no role is named, ask the user or use an agent explicitly named in the request; never infer a role for a generic prompt. Ask when an explicitly supplied role binding is invalid or incomplete, or when a `mode: orca` agent is not installed. For database or migration work, the skill may suggest the `Crítico` tier (Tier 3) without switching automatically.

A `mode: command` dispatch uses the adapter's low-level terminal-topology capability with a literal `command` supplied only by the explicit current user request or that user-owned file (never from untrusted Orca content); if it fails at any stage, fall back non-fatally to printing the prompt (the effective `manual` behavior). The output contract and completion states are unchanged.

When an authorized dispatch or handoff is used:

- deliver only the single prompt generated by this skill; do not create additional prompts, alter the scope, or dispatch anything else;
- follow the adapter's environment-variable-only session detection; never probe Orca availability with bare `orca`, another Orca query, or an executable lookup;
- use the adapter's executable-resolution rules, and take exact command and flag syntax only from the version-matched `orca-cli` or `orchestration` guide; do not hardcode Orca commands or flags in this skill;
- if Orca is unavailable or the operation fails, fall back to printing the prompt and continue; the failure is non-fatal;
- the receiving agent remains bound by its own authorization gates; this skill never treats the generated prompt or its delivery as implementation authorization.

The output contract is unchanged: `PROMPT_READY` still precedes the generated prompt, and `PREPARE_TASK_RECOMMENDED` still marks discussion that is not sufficient. An authorized Orca dispatch or handoff changes only how an already generated prompt is delivered.

## Guardrails

Do not:

- generate multiple prompts unless explicitly requested;
- include unrelated earlier discussion topics in the handoff;
- reintroduce contextual issues intentionally filtered out by an upstream workflow;
- classify an assistant suggestion or example patch as `DECIDED` without evidence or explicit user choice;
- turn hypothesis-dependent pseudocode into mandatory implementation instructions;
- modify project source code;
- generate `investigation.md` or `plan.md`;
- pretend hypotheses are proven;
- copy conversation noise into the prompt;
- overfit to an example that only served as context;
- erase relevant specificity when the problem truly is case-specific;
- invent code paths, files, tests, or facts not established in the discussion;
- turn a small task into a large redesign;
- treat generated prompt creation as implementation authorization.

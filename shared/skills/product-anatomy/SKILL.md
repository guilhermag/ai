---
name: product-anatomy
description: Create, reaudit, and validate self-contained product or repository anatomy packages in Spec v1 for context-budgeted AI consumption, covering a single repository, a repository family, shared platform fichas, and annexes.
---

# Product Anatomy

Create and reaudit operational anatomy packages that follow **Anatomy Spec v1** and pass the bundled deterministic validator.

The skill is fully self-contained under its own directory:

```text
<skill_dir>/
  SKILL.md
  spec-v1.md
  validate_anatomy.py
  fixtures/
```

Do not read or depend on `config/defaults.yaml`, `shared/templates/`, `workspaces/`, or any toolkit bootstrap file. Resolve `spec-v1.md`, `validate_anatomy.py`, and `fixtures/` relative to this skill directory. The folder can be copied on its own as an independent module.

Before creating or reauditing, read `spec-v1.md` in full; it is the normative contract for layers, frontmatter, evidence, section structure, budgets, gates, and validation rules.

## Goal

Produce or refresh a concise, evidence-grounded anatomy package that lets a future AI agent navigate a repository or product family with minimal context:

- **Layer 0 (`mapa.md`)** — mandatory 80/20 router, hard-limited to 65 lines and 5,120 bytes;
- **Layer 1 (`anatomia.md`)** — operational body with 8 mandatory core sections and optional modules;
- **Layer 2 (`_plataformas/<nome>.md`, `tipo: ficha`)** — optional shared platform sheet with N:M relationships;
- **Annex (`anexos/<nome>.md`, `tipo: anexo`)** — rare table catalog with no consultable authoritative source.

Generated anatomy artifacts are written in **pt-BR by default**, or in the target project's dominant documentation language when it differs. `SKILL.md` and `spec-v1.md` remain in English.

## Relationship to Other Skills

| Skill | Owns | Boundary with `product-anatomy` |
|---|---|---|
| `codebase-briefing` | Fast, volatile, read-only orientation over an unfamiliar area, main flow, and candidate hotspots. | Useful as a starting input. It does not produce a durable Spec v1 package; `product-anatomy` re-verifies critical claims and writes standardized artifacts only when authorized. |
| `repository-cartographer` | Durable documentation and living specs in the target repository's own documentation model. | It owns the target project's documentation conventions. `product-anatomy` owns standardized operational anatomy packages (router + body + optional ficha/anexo) with its own spec and validator, and does not replace the project's own documentation. |
| `codebase-risk-audit`, `check-docs`, task workflows | Deep risk auditing, diff/documentation drift checks, implementation. | They are not invoked by this skill. `product-anatomy` only creates or reaudits anatomy packages. |

Never invoke another skill automatically. Never treat this skill as authorization to modify source code or documentation outside the agreed anatomy package.

## Inputs

- **Mode**: Create or Reaudit. If the user does not state it, Create when the target package does not exist, Reaudit when an existing anatomy package is named, and ask when ambiguous.
- **Target**: repository/repositories to inspect; package destination directory; reference root when a family package spans product folders and `_plataformas/`.
- **Authorization**: explicit permission in the current request to write the anatomy artifacts in that destination.
- **Existing context**: briefings, conversations, or audit reports already supplied by the user.

## Execution Authorization

Writing files in the destination package is a write action. Do not create or edit any anatomy file unless the current user request explicitly authorizes it. Authorization covers only the agreed anatomy package destination.

- Never modify production source code, tests, build configuration, or unrelated documentation.
- Never commit, push, stage, create a branch, or open a pull request.
- Never overwrite an existing package in Create mode without confirming the target and mode; in Reaudit, update only what evidence supports.
- If authorization is missing, stop without writing and return `AUTHORIZATION_REQUIRED` with the proposed destination and scope.
- If the request is audit-only, produce a read-only report or prompt without editing any file.

## Mode 1 — Create

### Step 1 — Frame the package

Decide, from the user's request, existing context, and a quick repository check:

1. **Scope**: `repositorio-unico` vs `familia-repositorios`. A family package needs at least two sampled repositories or one sampled repository plus a shared library repository to reach `status: ativa`.
2. **Archetype**: a short structural slug (`arquetipo`) describing the product shape.
3. **Modules**: choose only useful optional modules from `spec-v1.md`: `ui-componentes`, `backend-contratos-dados`, `migracao-gerador`, `biblioteca-sdk`, `cli-automacao`, `monorepo`, `banco-plsql`.
4. **Ficha**: include a `tipo: ficha` only when several repositories/products share platform contracts or semantics with an N:M relationship. Do not create a ficha for per-repository details.
5. **Annex**: include `tipo: anexo` only when an extensive table/catalog is necessary and no consultable authoritative source exists in the target.
6. **Destination**: the package directory, product folder layout, and whether `_plataformas/` is shared at the package root.

### Step 2 — Consume context or scout the target

- Reuse context already extracted in the conversation (for example, a prior briefing or audit report) as input; still treat the repository as authoritative where they conflict.
- Otherwise perform breadth-first scouting: top-level structure, manifests, README/agent docs, entry points, main end-to-end flow, public contracts, tests, and authoritative sources (`.d.ts`, OpenAPI, schemas, DDL).
- Identify the dominant documentation language for the generated anatomy.
- Note existing anatomy artifacts; in Create mode, do not overwrite them blindly.

### Step 3 — Deepen selectively

Read only the code needed to close the Spec v1 gaps. For each planned section, gather anchored evidence:

- **Path + symbol/method/class** for `[codigo]` claims; line numbers only as a supplement.
- **Runtime/framework/database semantics** for `[runtime]` claims.
- Real technical uncertainty for `[a-confirmar]` claims (runtime not executed, inaccessible dependency, open divergence).
- For `familia-repositorios`, sample at least two repositories, or one repository plus the shared library, before claiming `status: ativa`. Compare variants explicitly in Section 5 instead of generalizing from one sample.
- For shared platform semantics, inspect the library/backend/generator sources and record stable IDs in a ficha rather than duplicating them in every anatomy.

### Step 4 — Ask only surgical questions

After inspecting the code and existing context, ask one short block of questions **only** for decisions the code cannot make:

1. Family scope vs single repository, if not already clear.
2. External artifacts outside the repository (server SQL, database, external contracts) that are relevant.
3. Variants present across the fleet/parque.
4. Explicit out-of-scope areas.
5. Team-known traps or constraints not visible in the code.
6. Destination directory and layout, and confirmation of write authorization.

Do not ask for facts already present in the code or supplied context. If the user already answered a topic, skip it. If the user asks to proceed without answers, keep genuinely undecided items as specific `[a-confirmar]` markers or keep the package in `status: rascunho`.

### Step 5 — Synthesize in Spec v1

Write the smallest complete package that satisfies `spec-v1.md`:

- `mapa.md` MUST respect the hard budget: **≤ 65 lines and ≤ 5,120 bytes**. Keep `fontes` compact and route detail to `anatomia.md`/`ficha`/`anexo`.
- `anatomia.md` SHOULD target **120–300 lines / ~10–27 KB**. A document over 100 lines MUST have an index with `Quando ler` and a coverage table.
- Use the 8 mandatory core sections, honest coverage states (`pronta`/`parcial`), and active module sections with `M1.`/`M2.` IDs.
- Use stable IDs `A1`..`An` for pitfalls and `O1`..`On` for ficha out-of-scope observations; never duplicate or renumber them.
- Link related artifacts in `relacionados` using relative paths that stay inside the reference root.
- Keep one canonical home for each table/rule; never copy volatile catalogs when an authoritative source exists; never leak local paths or workflow/harness names (see Editorial Rules).

### Step 6 — Single-repository case under family scope

When `escopo: familia-repositorios` is intended but only one repository is accessible:

- generate the package with `status: rascunho`;
- do not claim `ativa`, and record the missing family evidence in coverage/`[a-confirmar]`;
- after writing and validating, offer a ready-to-send **read-only static audit prompt** directed at the remaining `[a-confirmar]` items. The prompt should name the target repositories/paths to inspect, ask for path + symbol evidence, require read-only behavior, and explicitly say not to edit files or claim runtime confirmation.

Suggested prompt shape:

```text
Read-only static audit of the anatomy package at <destination> for <repositories and refs>.
Do not edit any file and do not claim runtime confirmation.
Verify only these [a-confirmar] items: <list of item IDs/locations and the exact question>.
For each item, inspect <repository>@<ref> and report the path + symbol/method evidence, what can be promoted to [codigo] or [runtime], and what must remain [a-confirmar] with the missing evidence.
Return a concise findings list; do not change the anatomy files.
```

### Step 7 — Validate and report

Run `validate_anatomy.py` after the last edit and fix all errors and address warnings before completing. Report files written, scope/status, validation result, remaining `[a-confirmar]` items, and any questions/limitations. If validation cannot pass, report `VALIDATION_FAILED` rather than claiming success.

## Mode 2 — Reaudit

Use Reaudit when an anatomy package already exists and needs drift correction, verification, or promotion.

### Step 1 — Resolve the package and authorization

- Locate the existing package, its `fontes`, `verificado_em`, coverage table, stable IDs, and `[a-confirmar]` items.
- Confirm the current user request authorizes editing the destination. Without it, perform a read-only audit report and stop.
- If the user supplies an external audit report, treat it as input to verify, not as ground truth.

### Step 2 — Verify drift against current sources

- Open each source repository at the current ref, or inspect the relevant files when refs are inaccessible; record commit/tag/version changes.
- Re-check every material claim that may have drifted, especially sections 1, 2, 4, and 5 and any `[a-confirmar]` item.
- Verify every finding from an external report against source code; report contradictions instead of copying the report.
- Respect existing language, curated content, module choices, and canonical homes. Do not regenerate from scratch unless the package is structurally unusable.

### Step 3 — Apply controlled updates

- Correct factual drift and broken/updated `relacionados` links.
- Promote `[a-confirmar]` to `[codigo]` only when path + symbol evidence confirms it; use `[runtime]` for runtime/framework/DB semantics; keep unresolved items as `[a-confirmar]`.
- Update `fontes` to the verified refs and update `verificado_em` only for files actually re-verified. Mark suspected/known drift `desatualizada` when it cannot be re-verified.
- Keep existing A/O IDs stable; append new IDs sequentially. Do not renumber or reuse IDs.
- Remove duplication/bloat found during reaudit; keep each rule/table in its single canonical home.
- Evaluate `rascunho` → `ativa` only when the quality gate is satisfied:
  - sections 1, 2, 4, 5 are `pronta` in the coverage table;
  - for `familia-repositorios`, `fontes` names at least two distinct repositories (two samples, or one sample plus the shared library).
  If the gate is not satisfied, keep `rascunho` and report the blockers.

### Step 4 — Validate and report

Run `validate_anatomy.py` after the last edit; fix errors and warnings; report drift corrected, promotions, unresolved `[a-confirmar]` items, and validation result.

## Validator Invocation

Use the script shipped with this skill:

```text
<skill_dir>/validate_anatomy.py <package-dir> [--reference-root <dir>] [--json]
```

Try interpreter candidates in this order: `python3`, `py -3`, `python`. A candidate is usable only after verifying Python 3.11+:

```text
<interpreter> -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 11) else 1)"
```

Run the validator with the first verified candidate and keep a launcher argument such as `-3`. Never run an unverified candidate without arguments (`python`/`python3` may be Microsoft Store aliases on Windows). If no candidate passes, report `TOOL_UNAVAILABLE` and do not claim validation passed.

Exit codes: `0` valid (warnings may be present), `1` validation errors, `2` invocation/IO error. The validator is read-only.

## Editorial Rules

### Anti-bloat and anti-duplication

- Every comparative table, catalog, or technical rule has **one canonical home**. Other sections reference it by link/section/ID instead of repeating it.
- `mapa.md` is a router: keep `fontes` compact (repo + ref) and never inflate it with details already in `anatomia.md`.
- Do not copy volatile catalogs when a consultable authoritative source exists in the target (`.d.ts`, OpenAPI, schemas, DDL, generated manifests). Cite the authoritative source and how to inspect it; keep only stable rules/examples.
- Use an annex only for an extensive table with no authoritative source in the target. Do not create a ficha for a single repository or an annex as a dumping ground.
- Keep generated artifacts concise, present-tense, and scoped.

### Anti-over-hedging

- Reserve `[a-confirmar]` for real technical uncertainty: runtime not executed, dependency/source inaccessible, or an open divergence.
- Do not mark `[a-confirmar]` just because an illustrative cell cites one family sample and another sample was not individually cited. Scope claims precisely instead.
- If a rule is verified in source, use `[codigo]`; do not dilute it with unnecessary uncertainty.

### Zero leakage

- Never write local absolute paths (`C:/Users/...`, `C:\Users\...`, `C:/dev/...`, `/Users/...`, `/home/...`) in anatomy artifacts.
- Never write temporary-folder UUIDs.
- Never write names of skills, workflows, or harnesses inside anatomy artifacts; use repo-relative paths, repository names, commits, tags, and versions.
- In the conversation report you may name the authorized destination path.

### Execution Authorization

- Never create or edit destination files without explicit authorization in the current user request.
- Never modify production source code, tests, or unrelated project files.
- Never commit or push; never stage or create branches.

## Output

Report concisely:

- mode, scope, archetype, active modules, and package destination;
- files written/updated and status (`rascunho`/`ativa`/`desatualizada`);
- validator command used and result (`VALID`/`INVALID`, errors/warnings, key codes);
- remaining `[a-confirmar]` items and any blocker;
- for a family draft created with one accessible repository, the ready-to-send read-only static audit prompt.

## Failure Modes

- `AUTHORIZATION_REQUIRED` — no explicit permission to write the destination; no file was changed.
- `TOOL_UNAVAILABLE` — no verified Python 3.11+ interpreter; validation cannot run.
- `VALIDATION_FAILED` — package was written but validation still reports errors; report them and do not claim completion.
- `TARGET_AMBIGUOUS` — Create/Reaudit, destination, or package layout cannot be resolved; ask a focused question.
- `SCOPE_UNRESOLVED` — single-repository vs family cannot be decided from code/context; ask before writing.

## Guardrails

Do not:
- create or edit files in the destination package without explicit authorization in the current request;
- modify production source code, tests, build configuration, or unrelated documentation;
- commit, push, stage changes, or create branches;
- overwrite an existing package in Create mode or regenerate a Reaudit from scratch without justification;
- write local absolute paths, temporary UUIDs, or skill/workflow/harness names into anatomy artifacts;
- duplicate comparative tables or technical rules instead of referencing their canonical home;
- copy volatile catalogs when the target has an authoritative source;
- mark `[a-confirmar]` merely because an illustrative cell omits another family sample;
- claim `status: ativa` when the quality gate is not met;
- renumber or reuse stable `A`/`O` IDs, or introduce duplicate IDs;
- report completion without running `validate_anatomy.py` after the last edit;
- read toolkit `config/defaults.yaml`, `shared/templates/`, or `workspaces/` as a dependency of this skill.

## Completion

Finish with exactly one primary state:

- `ANATOMY_CREATED` — new package written and validation passed.
- `ANATOMY_UPDATED` — existing package reaudited/updated and validation passed.
- `ANATOMY_DRAFTED` — package written as `rascunho` (including the single-repository-under-family-scope case) and validation passed; include the static audit prompt when applicable.
- `AUTHORIZATION_REQUIRED` — no write authorization; nothing changed.
- `VALIDATION_FAILED` — files written but validation still fails.
- `TOOL_UNAVAILABLE` — validator could not run.
- `TARGET_AMBIGUOUS` / `SCOPE_UNRESOLVED` — focused clarification needed before writing.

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

- **Layer 0 (`mapa.md`)** — mandatory 80/20 router, hard-limited to 5,120 bytes (no line cap);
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

All contract inputs are explicit; the skill never infers them from repository signals or searches the filesystem for them.

- **Mode**: `Create` or `Reaudit`.
- **Scope**: declared by the user as `repositorio-unico` or `familia-repositorios` (a `tipo: ficha` uses `plataforma-transversal` per Spec v1); in Reaudit, read from the existing package frontmatter.
- **Product**: product or family name.
- **Repositories**: explicit paths to member repositories (samples) and, when applicable, extra sources (shared library, API, backend, generator).
- **Host repository** (optional): explicit path to the version-control repository that contains the reference root when the package is written and consumed inside one; the skill never deduces it. Its classification, and its effect on `fontes` and the family minimum, are defined in the Invocation Contract.
- **Destination or reference root**: explicit package directory; for `familia-repositorios`, the reference root containing `<produto>/` and `_plataformas/`.
- **Existing fichas and packages** (optional): explicit paths supplied by the user; when omitted, treat them as none. Never discovered.
- **Authorization**: explicit permission in the current request to write the anatomy artifacts in that destination.
- **Existing context** (optional): briefings, conversations, or audit reports already supplied by the user; documents already present in the host repository (curated references, prior audits) are existing context, not provenance.

## Invocation Contract

The user must supply the required inputs explicitly before the skill reads or writes anything. The skill never infers scope, detects a family, discovers repositories, or searches the filesystem for `_plataformas/` or existing anatomy packages.

Required inputs by case:

- **Create, `repositorio-unico`**: mode, scope, product, repository path, destination package directory, write authorization.
- **Create, `familia-repositorios` with ≥ 2 members**: mode, scope, product, at least 2 member repository paths (samples) plus any explicit extra sources (shared library, API, backend, generator), reference root containing `<produto>/` and `_plataformas/`, write authorization. Extra sources do not count toward the member minimum.
- **Create, `familia-repositorios` with a declared single repository**: the same inputs with exactly 1 member repository and an explicit user declaration that the family has a single repository. The package is written as `status: rascunho` (Step 6).
- **Reaudit**: existing package path, destination/reference root, explicit paths and member/extra/host classification for the existing repositories to re-verify (the host repository is named explicitly when the reference root lives inside one), new samples listed explicitly by the user, an explicit single-repository declaration when applicable, and write authorization. Scope comes from the existing package frontmatter; the single-repository declaration is never stored in frontmatter.

Existing fichas and packages are optional in every case: list their paths when they exist; when omitted, the skill treats them as none and never searches for them. The host repository is also optional in every case: when the destination/reference root lives inside a version-control repository, the user may indicate that repository explicitly; the skill never deduces it.

A member repository is one distinct version-control repository. Several modules, packages, screens, or services inside the same repository count as one member; when each screen or module lives in its own repository, each repository is a separate member.

A host repository is the version-control repository where the package is written and from which it is consumed (the repository that contains the reference root, when the reference root lives inside one); a reference root outside any version-control repository has no host repository. Hosting a package does not make a repository a source: by default the host repository is not recorded in `fontes` and never counts toward the member minimum. The only exception is when the anatomy describes the host repository's own code; then the repository is classified by that real role, not by hosting. In `repositorio-unico`, it is simply the described repository (the common case of a package stored inside the repository it documents). In `familia-repositorios`, it is a member repository or an extra source and counts, or not, as such. Documents already present in the host repository (curated references, prior audits) are existing context, not provenance, and must be verified against the code.

Failures happen before any file is written:

- missing or unreadable scope → `SCOPE_UNRESOLVED`;
- Create of a `familia-repositorios` package with fewer than 2 member repositories, except exactly 1 with the explicit single-repository declaration → `INSUFFICIENT_SAMPLES`;
- missing or ambiguous mode, product, destination/reference root, source repository path, or package layout, or (in Reaudit) an existing `fontes` entry left without the required member/extra/host classification → `TARGET_AMBIGUOUS` (except the family sample-count rule above);
- missing write authorization → `AUTHORIZATION_REQUIRED` (an explicitly audit-only request produces a read-only report instead).

In Reaudit, the existing package target is resolved before reading frontmatter scope. A family package with fewer than 2 member repositories and no explicit single-repository declaration is not promoted and stays `rascunho`.

Example prompts (fictitious names):

Product-solo (`Create`):

```text
Create a repositorio-unico anatomy for product Agenda Simples, repository C:/work/agenda-simples, destination C:/work/agenda-simples/anatomy. No existing fichas or packages. Writing to that destination is authorized.
```

Family with two or more members (`Create`):

```text
Create a familia-repositorios anatomy for product Portal de Pedidos.
Members (samples): C:/work/pedido-vendas, C:/work/pedido-compras.
Extra sources: C:/work/lib-comum (shared library), C:/work/gerador-telas (generator).
Host repository: C:/work/conhecimento-tecnico.
Reference root: C:/work/conhecimento-tecnico/referencias/portal-de-pedidos-anatomy with portal-de-pedidos/ and _plataformas/.
Existing ficha: C:/work/conhecimento-tecnico/referencias/portal-de-pedidos-anatomy/_plataformas/plataforma-comum.md. No existing packages. Writing to that reference root is authorized.
```

Family with a declared single repository (`Create`):

```text
Create a familia-repositorios anatomy for product Frota Interna. I declare that this family has a single repository: C:/work/frota-interna.
Extra sources: none.
Reference root: C:/work/frota-interna-anatomy with frota-interna/ and _plataformas/.
No existing fichas or packages. Writing to that reference root is authorized.
```

Reaudit:

```text
Reaudit the anatomy package at C:/work/conhecimento-tecnico/referencias/portal-de-pedidos-anatomy/portal-de-pedidos (scope from its frontmatter).
Existing sources: C:/work/pedido-vendas, C:/work/pedido-compras (members); C:/work/lib-comum, C:/work/gerador-telas (extra sources).
Host repository: C:/work/conhecimento-tecnico.
New sample: C:/work/pedido-devolucoes.
Reference root: C:/work/conhecimento-tecnico/referencias/portal-de-pedidos-anatomy. Existing ficha: C:/work/conhecimento-tecnico/referencias/portal-de-pedidos-anatomy/_plataformas/plataforma-comum.md. Writing is authorized.
```

## Execution Authorization

Writing files in the destination package is a write action. Do not create or edit any anatomy file unless the current user request explicitly authorizes it. Authorization covers only the agreed anatomy package destination.

- Never modify production source code, tests, build configuration, or unrelated documentation.
- Never commit, push, stage, create a branch, or open a pull request.
- Never overwrite an existing package in Create mode without confirming the target and mode; in Reaudit, update only what evidence supports.
- If authorization is missing, stop without writing and return `AUTHORIZATION_REQUIRED` with the proposed destination and scope.
- If the request is audit-only, produce a read-only report or prompt without editing any file.

## Mode 1 — Create

### Step 1 — Frame the package

Start from the explicit Invocation Contract; do not infer scope or discover repositories from the filesystem or repository signals:

1. **Scope (declared)**: use the scope declared by the user, `repositorio-unico` or `familia-repositorios` (with the product name). The skill never detects a family or decides scope from a repository check. If scope is absent, return `SCOPE_UNRESOLVED` without writing anything.
2. **Repositories and samples**: use only the explicit repository paths. For `familia-repositorios`, count only member repositories toward the minimum of 2 samples. A member is a distinct repository: modules, screens, or services inside the same repository count as one member. Shared library, API, backend, and generator repositories are extra sources and do not count. Apply the host repository rule of the Invocation Contract: hosting the package alone never counts toward the minimum or puts a repository in `fontes`. If fewer than 2 member repositories are supplied, accept exactly 1 only when the user explicitly declares that the family has a single repository (Step 6); otherwise return `INSUFFICIENT_SAMPLES` without writing anything.
3. **Member-only packages (v1)**: when the declared scope is `familia-repositorios`, never create a package for an isolated member repository without the explicit single-repository declaration. To cover a screen or service of a family, the user declares `familia-repositorios` and supplies at least 2 member repositories (or the explicit declaration). A request declared `repositorio-unico` is always handled as solo; family signals only trigger the non-blocking warning in Output.
4. **Archetype**: a short structural slug (`arquetipo`) describing the product shape.
5. **Modules**: choose only useful optional modules from `spec-v1.md`: `ui-componentes`, `backend-contratos-dados`, `migracao-gerador`, `biblioteca-sdk`, `cli-automacao`, `monorepo`, `banco-plsql`.
6. **Ficha**: include a `tipo: ficha` only when several repositories/products share platform contracts or semantics with an N:M relationship. Reuse or link existing fichas supplied explicitly; never search for them. Do not create a ficha for per-repository details.
7. **Annex**: include `tipo: anexo` only when an extensive table/catalog is necessary and no consultable authoritative source exists in the target.
8. **Destination**: explicit package directory. For `familia-repositorios`, it is the explicit reference root that contains `<produto>/` and `_plataformas/`; existing fichas and packages are explicit inputs (omitted means none). Never search the filesystem for `_plataformas/` or existing anatomy packages. Missing or ambiguous destination → `TARGET_AMBIGUOUS`.

### Step 2 — Consume context or scout the target

- Reuse context already extracted in the conversation (for example, a prior briefing or audit report) as input; still treat the repository as authoritative where they conflict.
- Otherwise perform breadth-first scouting: top-level structure, manifests, README/agent docs, entry points, main end-to-end flow, public contracts, tests, and authoritative sources (`.d.ts`, OpenAPI, schemas, DDL).
- Identify the dominant documentation language for the generated anatomy.
- Existing fichas and packages are only those supplied explicitly in the Invocation Contract; never search the filesystem for them. In Create mode, do not overwrite an existing package blindly.

### Step 3 — Deepen selectively

Read only the code needed to close the Spec v1 gaps. For each planned section, gather anchored evidence:

- **Path + symbol/method/class** for `[codigo]` claims; line numbers only as a supplement.
- **Runtime/framework/database semantics** for `[runtime]` claims.
- Real technical uncertainty for `[a-confirmar]` claims (runtime not executed, inaccessible dependency, open divergence).
- For `familia-repositorios`, sample at least two member repositories before claiming `status: ativa`; shared library, API, backend, and generator repositories are extra sources and never count toward that minimum, and hosting the package alone does not make a repository a member (Invocation Contract). When the user explicitly declared a single-repository family, sample that repository and follow Step 6. Compare variants explicitly in Section 5 instead of generalizing from one sample.
- For shared platform semantics, inspect the explicitly supplied library/backend/generator sources and record stable IDs in the ficha (existing or created in the authorized destination) rather than duplicating them in every anatomy.

### Step 4 — Ask only surgical questions

After inspecting the code and existing context, ask one short block of questions **only** for decisions the code cannot make:

1. External artifacts outside the repository (server SQL, database, external contracts) that are relevant.
2. Variants present across the fleet/parque.
3. Explicit out-of-scope areas.
4. Team-known traps or constraints not visible in the code.

Do not ask for facts already present in the code or supplied context. If the user already answered a topic, skip it. If the user asks to proceed without answers, keep genuinely undecided items as specific `[a-confirmar]` markers or keep the package in `status: rascunho`.

### Step 5 — Synthesize in Spec v1

Write the smallest complete package that satisfies `spec-v1.md`:

- `mapa.md` MUST respect the hard budget: **≤ 5,120 bytes**; there is no line cap. Keep `fontes` compact and route detail to `anatomia.md`/`ficha`/`anexo`.
- `anatomia.md` is typically **120–300 lines / ~10–27 KB**; that range is not a minimum. A document over 100 lines MUST have an index with `Quando ler` and a coverage table.
- Use the 8 mandatory core sections, honest coverage states (`pronta`/`parcial`), and active module sections with `M1.`/`M2.` IDs.
- Use stable IDs `A1`..`An` for pitfalls and `O1`..`On` for ficha out-of-scope observations; never duplicate or renumber them.
- Link related artifacts in `relacionados` using relative paths that stay inside the reference root.
- Keep one canonical home for each table/rule; never copy volatile catalogs when an authoritative source exists; never leak local paths or workflow/harness names (see Editorial Rules).

### Step 6 — Declared single-repository family exception

This step applies only when the user declared `escopo: familia-repositorios` and explicitly declared that the family has a single repository. It does not apply when a multi-repository family has only one repository accessible or supplied; that case returns `INSUFFICIENT_SAMPLES` before writing.

- generate the package with `status: rascunho`; do not add a new frontmatter field for the exception;
- do not claim `ativa`, and record unverified family evidence as partial coverage/`[a-confirmar]`;
- after writing and validating, keep the offer of a ready-to-send **read-only static audit prompt** directed at the remaining `[a-confirmar]` items. The prompt should name the target repositories/paths to inspect, ask for path + symbol evidence, require read-only behavior, and explicitly say not to edit files or claim runtime confirmation.

Suggested prompt shape:

```text
Read-only static audit of the anatomy package at <destination> for <repositories and refs>.
Do not edit any file and do not claim runtime confirmation.
Verify only these [a-confirmar] items: <list of item IDs/locations and the exact question>.
For each item, inspect <repository>@<ref> and report the path + symbol/method evidence, what can be promoted to [codigo] or [runtime], and what must remain [a-confirmar] with the missing evidence.
Return a concise findings list; do not change the anatomy files.
```

### Step 7 — Validate and report

Run `validate_anatomy.py` after the last edit and fix all errors and address warnings before completing. Report files written, scope/status, validation result, remaining `[a-confirmar]` items, any questions/limitations, and the non-blocking family-signal warning when applicable (see Output). If validation cannot pass, report `VALIDATION_FAILED` rather than claiming success.

## Mode 2 — Reaudit

Use Reaudit when an anatomy package already exists and needs drift correction, verification, or promotion.

### Step 1 — Resolve the package and authorization

- Use the existing package path, destination/reference root, explicit source repository paths (members and extra sources), the explicit host repository path when the reference root lives inside a version-control repository, and related fichas/packages supplied by the user; never search the filesystem for repositories, packages, or `_plataformas/`. If the target is missing or ambiguous, return `TARGET_AMBIGUOUS`.
- Read `escopo` from the existing package frontmatter; if it is absent or invalid, return `SCOPE_UNRESOLVED` without writing. New samples are listed explicitly by the user, and an explicit single-repository declaration is supplied when applicable (never stored as a frontmatter field).
- Locate within the package its `fontes`, `verificado_em`, coverage table, stable IDs, and `[a-confirmar]` items. Classify every `fontes` entry with the explicit member/extra/host classification supplied by the user (in `repositorio-unico`, the supplied repository is the described repository and needs no further classification); if any entry is left unclassified, return `TARGET_AMBIGUOUS` with a focused question instead of keeping or removing it silently. The gate is re-evaluated by confirmed member repositories in Step 3, not by the distinct `repo` count alone.
- Confirm the current user request authorizes editing the destination. If the request is audit-only, perform a read-only audit report and stop; the report lists the required `fontes` corrections (including hosting-only entries) and any demotion required by the Step 3 gate. If editing was requested without write authorization, return `AUTHORIZATION_REQUIRED` without writing.
- If the user supplies an external audit report, treat it as input to verify, not as ground truth.

### Step 2 — Verify drift against current sources

- Open each explicitly supplied source repository at the current ref, or inspect the relevant files when refs are inaccessible; record commit/tag/version changes. Never search for missing source paths; if a required source path is absent or ambiguous, return `TARGET_AMBIGUOUS`.
- Re-check every material claim that may have drifted, especially sections 1, 2, 4, and 5 and any `[a-confirmar]` item.
- Verify every finding from an external report against source code; report contradictions instead of copying the report.
- Respect existing language, curated content, module choices, and canonical homes. Do not regenerate from scratch unless the package is structurally unusable.

### Step 3 — Apply controlled updates

- Correct factual drift and broken/updated `relacionados` links.
- Promote `[a-confirmar]` to `[codigo]` only when path + symbol evidence confirms it; use `[runtime]` for runtime/framework/DB semantics; keep unresolved items as `[a-confirmar]`.
- Update `fontes` to the verified refs and update `verificado_em` only for files actually re-verified. Apply the host repository rule of the Invocation Contract: remove an entry that is in `fontes` only because its repository hosts the package. Mark suspected/known drift `desatualizada` when it cannot be re-verified.
- Keep existing A/O IDs stable; append new IDs sequentially. Do not renumber or reuse IDs.
- Remove duplication/bloat found during reaudit; keep each rule/table in its single canonical home.
- Evaluate `rascunho` → `ativa` only when the quality gate is satisfied:
  - sections 1, 2, 4, 5 are `pronta` in the coverage table;
  - for `familia-repositorios`, `fontes` names at least two distinct member repositories (samples); shared library, API, backend, and generator repositories are extra sources and do not replace them, and hosting the package alone does not make a repository a member. A declared single-repository family stays `rascunho` until a reaudit supplies and verifies at least 2 distinct member repositories.
  If the gate is not satisfied, keep `rascunho` and report the blockers.
- Re-evaluate an existing `ativa` anatomy against the same gate. If it no longer satisfies it (for example, a family package created under an earlier rule that accepted one sample plus a shared library, or whose samples are modules of a single repository), demote it to `rascunho` and report the blockers; a passing validator alone does not keep it `ativa`. This includes a package that falls below 2 confirmed member repositories once a hosting-only `fontes` entry is removed. In an audit-only request, report the required `fontes` removal and demotion instead of writing them.
- In the anatomy's `fontes`, record each member repository as its own `repo` entry; do not group several repositories under one entry or split one repository into several entries by module, version, or label.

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
- **No padding.** Budgets and typical sizes are ceilings, never targets. Every line must carry information an agent uses (a route, an applicability signal, a location, an invariant, a rule, or evidence). Do not add filler comments, placeholder rows, redundant blank lines, restatements of content that already has a canonical home, generic advice not tied to the target, or prose that paraphrases an adjacent table. A small product gets a short package.

### Anti-over-hedging

- Reserve `[a-confirmar]` for real technical uncertainty: runtime not executed, dependency/source inaccessible, or an open divergence.
- Do not mark `[a-confirmar]` just because an illustrative cell cites one family sample and another sample was not individually cited. Scope claims precisely instead.
- If a rule is verified in source, use `[codigo]`; do not dilute it with unnecessary uncertainty.

### Family package genericity

- In packages with `escopo: familia-repositorios`, write names that depend on the member as placeholders (for example `<membro>`, `<modulo>`, `src/<membro>/<artefato>.ts`).
- Real names appear only as scoped examples (for example, `observado em X` in pt-BR artifacts or `observed in X` in English artifacts). Never turn one member's real name into a general rule.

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
- for a declared single-repository family draft, the ready-to-send read-only static audit prompt;
- when the declared scope is `repositorio-unico` and the skill observes typical family signals (dependency on an internal shared library, generator artifacts, file names derived from the repository name, or a shared internal build plugin), a non-blocking warning line (for example, `WARNING: family signals observed in a repositorio-unico package: ...`). The warning does not change behavior, scope, or package content and is never written to anatomy artifacts.

## Failure Modes

- `AUTHORIZATION_REQUIRED` — no explicit permission to write the destination; no file was changed.
- `TOOL_UNAVAILABLE` — no verified Python 3.11+ interpreter; validation cannot run.
- `VALIDATION_FAILED` — package was written but validation still reports errors; report them and do not claim completion.
- `TARGET_AMBIGUOUS` — Create/Reaudit mode, product, destination/reference root, repository path, or package layout is missing or ambiguous; ask a focused question.
- `SCOPE_UNRESOLVED` — scope was not declared for Create or cannot be read from the existing package frontmatter in Reaudit; nothing was written.
- `INSUFFICIENT_SAMPLES` — Create of a `familia-repositorios` package with fewer than 2 member repositories and no explicit user declaration that the family has a single repository; nothing was written.

## Guardrails

Do not:
- create or edit files in the destination package without explicit authorization in the current request;
- modify production source code, tests, build configuration, or unrelated documentation;
- commit, push, stage changes, or create branches;
- overwrite an existing package in Create mode or regenerate a Reaudit from scratch without justification;
- infer the scope, detect a family, or search the filesystem for repositories, `_plataformas/`, or existing anatomy packages;
- create a `familia-repositorios` package for an isolated member repository without the explicit single-repository declaration in v1;
- write local absolute paths, temporary UUIDs, or skill/workflow/harness names into anatomy artifacts;
- write the non-blocking family-signal warning into anatomy artifacts;
- use real member-dependent names as general rules in a family package instead of placeholders;
- duplicate comparative tables or technical rules instead of referencing their canonical home;
- pad artifacts with filler to reach a size, or treat a budget as a target;
- copy volatile catalogs when the target has an authoritative source;
- mark `[a-confirmar]` merely because an illustrative cell omits another family sample;
- claim `status: ativa` when the quality gate is not met, including for a declared single-repository family, or add a new frontmatter field for that exception;
- renumber or reuse stable `A`/`O` IDs, or introduce duplicate IDs;
- report completion without running `validate_anatomy.py` after the last edit;
- read toolkit `config/defaults.yaml`, `shared/templates/`, or `workspaces/` as a dependency of this skill.

## Completion

Finish with exactly one primary state:

- `ANATOMY_CREATED` — new package written and validation passed.
- `ANATOMY_UPDATED` — existing package reaudited/updated and validation passed.
- `ANATOMY_DRAFTED` — package written as `rascunho` (including the declared single-repository family exception) and validation passed; include the static audit prompt when applicable.
- `AUTHORIZATION_REQUIRED` — no write authorization; nothing changed.
- `VALIDATION_FAILED` — files written but validation still fails.
- `TOOL_UNAVAILABLE` — validator could not run.
- `INSUFFICIENT_SAMPLES` — Create of a `familia-repositorios` package with fewer than 2 member repositories and no declared single-repository family; nothing was written.
- `TARGET_AMBIGUOUS` — contract target or layout missing or ambiguous; focused clarification needed before writing.
- `SCOPE_UNRESOLVED` — scope missing or unreadable; focused clarification needed before writing.

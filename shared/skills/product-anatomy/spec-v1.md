# Anatomy Spec v1

Canonical specification for operational product and repository anatomy packages produced and reaudited by the `product-anatomy` skill.

The specification is self-contained and deliberately optimized for on-demand consumption by AI agents under a context budget: a small router (`mapa.md`), a structured operational body (`anatomia.md`), optional shared platform sheets (`ficha`), and rare annexes (`anexo`).

Normative terms are used as follows: **MUST** is a hard requirement (mechanically enforced where Section 10 specifies a check); **SHOULD** is a strong recommendation; **MAY** is optional.

---

## 1. Package layout and reference root

A package is a directory tree. The directory passed to the validator is the package directory; the reference root is that directory unless `--reference-root` is supplied.

```text
<package-root>/
  mapa.md                         # Layer 0 — router, mandatory
  anatomia.md                     # Layer 1 — operational body, mandatory for non-trivial repos
  anexos/<nome>.md                # Annex — optional, rare
  _plataformas/<nome>.md          # Layer 2 — transversal platform sheet, optional
```

For a family of repositories or a product family, keep one product folder per product at the package root:

```text
<package-root>/
  <produto>/
    mapa.md
    anatomia.md
    anexos/<nome>.md
  _plataformas/<nome>.md
```

Rules:

- `tipo: mapa` MUST be named `mapa.md`.
- `tipo: anatomia` MUST be named `anatomia.md`.
- `tipo: ficha` MUST live directly under a `_plataformas/` directory.
- `tipo: anexo` MUST live directly under an `anexos/` directory.
- A package MUST contain at least one `tipo: mapa`.
- `relacionados` links are relative to the declaring file and MUST stay inside the reference root.
- When validating a subpackage inside a larger package, pass `--reference-root <parent>` so links to sibling `_plataformas/` resolve without escaping the parent.

---

## 2. Layers and budgets

| Layer | File | Required | Purpose | Budget |
|---|---|---|---|---|
| 0 | `mapa.md` | Yes | 80/20 router: when to apply, where things live, critical invariants, on-demand references | **≤ 5,120 UTF-8 bytes** (hard error); no line cap |
| 1 | `anatomia.md` | Yes for non-trivial repos | Operational anatomy: founder principle, structure, units, state/flows, boundaries, conventions, traps, limits, optional modules | Typical **120–300 lines / ~10–27 KB** (not a minimum); warning above 300 lines or 30 KB (30,720 bytes) |
| 2 | `_plataformas/<nome>.md` (`ficha`) | No | Shared platform semantics, contracts, and conventions with N:M relation to products | No line cap; >100 lines needs index and coverage table |
| Annex | `anexos/<nome>.md` | No, rare | Extensive table or catalog with no consultable authoritative source in the target | No line cap; not a dumping ground |

Navigation rule: every `anatomia` or `ficha` with **more than 100 lines** MUST contain:

1. an index table with a **`Quando ler`** column (English label `When to read` is accepted by the validator);
2. a coverage table with **`Seção`** and **`Estado`** columns (English `Section` and `Status`/`State` accepted; state value `pronta` or `ready` accepted).

The `mapa.md` budget is measured on the whole file, including frontmatter, as the raw UTF-8 file size. There is no line cap: these artifacts are consumed mainly by AI agents, so the budget limits content (bytes), not layout. When the budget is tight, delete or move detail to `anatomia.md`, a `ficha`, or an `anexo`.

**No padding.** Budgets and typical sizes are ceilings, never targets. Every line of every artifact must carry information an agent uses (a route, an applicability signal, a location, an invariant, a rule, or evidence). Do not add filler comments, placeholder rows, decorative or redundant blank lines, restatements of content that already has a canonical home, generic advice not tied to the target, or prose that paraphrases an adjacent table. A small product gets a short package.

---

## 3. YAML frontmatter

Every anatomy artifact MUST start with a YAML frontmatter block delimited by `---` lines at the top of the file. The validator supports a strict, dependency-free YAML subset: mappings, block sequences (indented, or indentless under a mapping key), single-line flow sequences/mappings (`[...]`, `{...}`), quoted scalars, and full-line `#` comments. Tabs in indentation, duplicate keys, inline comments, anchors/aliases, tags, multi-document files, and multi-line block scalars (`|`, `>`) are rejected.

### 3.1 Common fields

| Field | Type / allowed values | Rule |
|---|---|---|
| `schema_version` | `1` | MUST be `1`. |
| `tipo` | `mapa` \| `anatomia` \| `ficha` \| `anexo` | Selects the layer and type-specific fields. |
| `id` | string | Stable non-empty identifier; unique within the package by convention. |
| `produto` | string | Product, product family, or platform name. |
| `escopo` | `repositorio-unico` \| `familia-repositorios` \| `plataforma-transversal` | Scope of the description. Use `plataforma-transversal` for a `ficha` shared by several products. |
| `status` | `rascunho` \| `ativa` \| `desatualizada` | Lifecycle state; see Section 8. |
| `verificado_em` | `YYYY-MM-DD` | Date of the last real verification. Do not change it without verifying. |
| `fontes` | non-empty list of mappings `{ repo, ref }` | `repo` names the repository/source; `ref` records commit, tag, version, or audit snapshot. Do not list a repository only because it hosts the package (host repository, Section 8). Keep this list compact; it is provenance, not a findings section. |
| `relacionados` | mapping | Relative links to related anatomy artifacts. Values may be strings or lists of strings. All links MUST resolve to files inside the reference root. |

### 3.2 Type-specific fields

`tipo: mapa`:

```yaml
aplicavel_quando:
  sinais_obrigatorios:
    - "verifiable signal in the target repository"
  excluir_quando:
    - "condition that excludes this product"
```

- `aplicavel_quando` MUST be a mapping with both keys.
- `sinais_obrigatorios` MUST be a non-empty list of non-empty strings.
- `excluir_quando` MUST be a list of non-empty strings (it may be empty only when no exclusion is known).

`tipo: anatomia`:

```yaml
arquetipo: frontend-migrado
modulos_ativos:
  - ui-componentes
  - migracao-gerador
```

- `arquetipo` MUST be a non-empty short slug describing the structural archetype.
- `modulos_ativos` MUST be a list of module slugs from Section 5.3. It MAY be empty. Duplicate or unknown slugs are errors.

`tipo: ficha` and `tipo: anexo` add no type-specific fields beyond the common fields.

### 3.3 Reference root and links

```yaml
relacionados:
  anatomia: ./anatomia.md
  fichas:
    - ../_plataformas/plataforma-exemplo.md
  anexos:
    - ./anexos/catalogo-exemplo.md
```

- Link values MUST be relative paths using forward slashes; absolute paths, home-relative paths (`~`), drive paths, UNC paths, URI schemes, NUL characters, and backslash separators are invalid (`LINK_INVALID`).
- Paths are resolved from the directory of the declaring file.
- A link that resolves outside the reference root is an error (`LINK_ESCAPES_ROOT`).
- A link that does not resolve to an existing file is an error (`LINK_NOT_FOUND`).
- Using forward slashes makes validation identical on Windows and POSIX systems.

---

## 4. Evidence and coverage

### 4.1 Evidence marks

- **`[codigo]`** — the claim was read directly in the cited source. Anchor it by **path + symbol/method/class**; a line number is only a supplement because it drifts. Do not cite a file only when a symbol exists that identifies the exact mechanism.
- **`[runtime]`** — the behavior is guaranteed by the language, framework, runtime, browser, database, or platform semantics rather than a single source location. State the mechanism and its scope.
- **`[a-confirmar]`** — a specific unresolved item that requires runtime execution, an inaccessible dependency/source, or a real open divergence. Mark the specific item, not the whole document.

Reserve `[a-confirmar]` for real technical uncertainty. Do not use it merely because an illustrative cell cites one family sample and another sample was not individually cited; scope the claim accurately (for example, "observed in X") and keep `[codigo]` when the mechanism is verified.

### 4.2 Coverage table

The canonical pre-sections of `anatomia` and `ficha` include a coverage table near the top; it is required by validation for documents over 100 lines and for `status: ativa` anatomies:

```markdown
## Estado de cobertura

| Seção | Estado | Base de evidência |
|---|---|---|
| 1. Princípio fundador | pronta | README, entry point, sampled services |
| 2. Estrutura de arquivos | pronta | manifest, source tree, build config |
| 4. Estado e fluxos | parcial | main flow read; runtime path `[a-confirmar]` |
```

- Each row starts with the section number (for modules, `M1.`, `M2.`, ...).
- `Estado` is `pronta` or `parcial` (English `ready` accepted).
- `Base de evidência` names the evidence base and any open `[a-confirmar]` item.
- Coverage MUST be honest: a section with open technical uncertainty is `parcial`.

---

## 5. Layer 1 — `anatomia.md`

### 5.1 Pre-sections

In order:

1. **Scope introduction** — two to four lines stating what the anatomy covers and which sibling artifact owns what it does not cover.
2. **Evidence legend** (`## Legenda de evidência`) — defines `[codigo]`, `[runtime]`, and `[a-confirmar]`. English `Evidence legend` is accepted.
3. **Section index** (`## Índice de seções`) — table `| Seção | Assunto | Quando ler |`.
4. **Coverage table** (`## Estado de cobertura`) — table `| Seção | Estado | Base de evidência |`.

These pre-sections are mandatory for documents over 100 lines; templates include them in every non-trivial anatomy.

### 5.2 Mandatory core — 8 sections

| # | Section | Must answer |
|---|---|---|
| 1 | **Princípio fundador** | Why the product/repository has this shape; its central mechanism; archetype and structural variants. |
| 2 | **Estrutura de arquivos, "Onde encontrar X" e "Arquivos ignoráveis"** | Compact file tree; a lookup table of question → file + symbol → evidence; files/directories that can be ignored for business logic and why. |
| 3 | **Unidades estruturais e composição** | Main units (services, modules, packages, screens, commands, tables), how they compose, and the relationships that matter. |
| 4 | **Estado, ciclo de vida e fluxos principais** | Where state lives, lifecycle/hooks, main end-to-end flows (query, save, error, navigation, etc.), and transitions. |
| 5 | **Fronteiras de APIs, dependências e fonte autoritativa** | Boundaries, public contracts, dependencies, and where the authoritative source lives (`.d.ts`, OpenAPI, schemas, DDL). Do not copy volatile catalogs; cite the source and how to inspect it. Compare profile variants here when applicable. |
| 6 | **Convenções, nomenclatura e código gerado vs manual** | Naming and structural conventions, generated vs hand-edited code, and translation rules that are easy to misread. |
| 7 | **Armadilhas conhecidas** | A table `| ID | Armadilha | Efeito e cuidado | Evidência |` with stable IDs `A1`..`An` (see Section 7). |
| 8 | **Limites e critério de parada** | Out-of-scope topics, known limitations, and when to stop inferring and ask the developer with the exact divergence. |

When a section depends on another document, link to it and state the responsibility split instead of repeating its content.

### 5.3 Optional modules

Activate only modules that add operational value beyond the core. Record active slugs in `modulos_ativos` and add their headings and coverage/index rows.

| Slug | Owns |
|---|---|
| `ui-componentes` | Components, templates, bindings, grids, layouts and screen regions, modals, option lists and lookups, and UI widget contracts. |
| `backend-contratos-dados` | Endpoints, request/response contracts, persistence mappings, transactions, and data conversion at backend boundaries. |
| `migracao-gerador` | Generator behavior, source→target mappings, generated artifacts, and migration parity nuances. |
| `biblioteca-sdk` | Public library/SDK surface, exports, versioning, consumers, and compatibility rules. |
| `cli-automacao` | Commands, flags, exit codes, scripts, and automation pipelines. |
| `monorepo` | Workspace/package graph, ownership, dependency direction, and build/task topology. |
| `banco-plsql` | Database objects, SQL/PL-SQL semantics, stored procedures/functions, and database-specific traps. |

Module headings use `## M1. Módulo <slug> — <título>`, `## M2. ...`; add `M1.` rows to the index and coverage table. A module MUST NOT duplicate rules already owned by a core section or another module; cross-reference the canonical home.

---

## 6. Layer 0, Layer 2, and Annex

### 6.1 `mapa.md` (Layer 0)

Required shape:

```markdown
# <Produto>: mapa

<one-sentence purpose; stack and key boundary>

## Quando se aplica
- **Aplicar**: ...
- **Não aplicar**: ...

## Onde as coisas ficam
| Arquivo / Alvo | O que contém |
|---|---|
| ... | ... |

## Invariantes críticos
- **<short name>**: <rule> (3–7 bullets, each pointing to detail instead of duplicating it)

## Referências sob demanda
| Arquivo | Quando abrir | O que responde |
|---|---|---|
| [`./anatomia.md`](./anatomia.md) | ... | ... |
```

- `fontes` in the mapa MUST stay compact (repo + ref). Do not inflate it with details that belong in `anatomia.md`.
- Include 3–7 critical invariants. Each invariant should be short; its full mechanism belongs in `anatomia.md` or a `ficha`.
- The "Referências sob demanda" table is the router: link `anatomia.md`, active `ficha`s, and `anexo`s with clear "when to open" triggers.
- Respect the hard budget: ≤ 5,120 bytes (no line cap). Do not pad the mapa to fill the budget (Section 2, "No padding").

### 6.2 `_plataformas/<nome>.md` (Layer 2 — `ficha`)

Create a `ficha` only when several repositories/products share platform contracts or semantics, with an N:M relationship. Do not create a per-repository ficha.

Required shape:

1. Frontmatter with `tipo: ficha`, `escopo: plataforma-transversal` (required for `tipo: ficha`), and links to the related maps/anatomies.
2. Purpose (`## Para que serve`) and evidence legend.
3. Index with `Quando ler` and coverage table when over 100 lines.
4. Numbered sections with stable IDs (for example `P0`, `S1`, `D1`–`D6`, `N1`, `V1`, `F1`), each containing rule + mechanism + source + practical consequence.
5. A section **`Observações fora do escopo de correção`** with stable IDs `O1`..`On` for platform observations that should not be silently mixed into point fixes.
6. A `Limites` section stating what the ficha does not cover and how to check the target environment.

### 6.3 `anexos/<nome>.md` (`anexo`)

Create an annex only for an extensive table/catalog that has no consultable authoritative source in the target (for example, a legacy generator mapping catalog). If an authoritative source exists (`.d.ts`, OpenAPI, schema, DDL, generated manifest), point to that source instead of copying it.

An annex has frontmatter with `tipo: anexo`, a clear purpose, the table(s), and provenance/evidence notes. It is not subject to the core 8-section structure or the >100-line index rule, but it must still follow frontmatter, links, hygiene, and ID uniqueness rules.

---

## 7. Stable IDs

- Pitfalls in an anatomy use `A1`, `A2`, ... `An` once each, defined in the anatomy's core Section 7 (normally as the first column of its table).
- Observations in a ficha use `O1`, `O2`, ... `On` once each, defined in the `Observações fora do escopo de correção` section (bold paragraph definitions such as `**O1. ...**`, headings, or table rows).
- The same ID prefix MUST NOT be defined twice within the same document. Cross-references elsewhere (`A1`–`A8`, `O1`–`O2`, index and coverage rows) are not definitions.
- The validator enforces uniqueness for the `A` and `O` definition prefixes. Other stable IDs in fichas (for example `P0`, `S1`, `D1`, `N1`, `V1`, `F1`) follow the same editorial uniqueness rule and should be checked during review.
- IDs are stable: never renumber existing IDs and never reuse a retired ID for a different item. Append new IDs at the end.

---

## 8. Status lifecycle and quality gate

| Status | Meaning |
|---|---|
| `rascunho` | Incomplete or unverified draft. Coverage may be `parcial`; a family package under the declared single-repository exception remains in this state. |
| `ativa` | Verified operational reference that passes the quality gate. |
| `desatualizada` | Known or suspected drift from the current source; reaudit required. |

For `escopo: familia-repositorios`:

- A **member repository** (sample) is one distinct version-control repository of the product family that the anatomy describes; only member repositories count toward the minimum family sample count. Several modules, packages, screens, or services inside the same repository count as **one** member, however many of them are sampled. When each screen or module lives in its own repository, each of those repositories is a separate member.
- In the anatomy's `fontes`, each member repository is its own `repo` entry. Do not group several repositories under one entry, and do not split one repository into several entries by module, version, or label: the validator counts distinct `repo` values.
- An **extra source** is a shared library, API, backend, or generator repository inspected to ground shared contracts and platform semantics; it is recorded in `fontes` as provenance but does not count as a member repository.

For any scope, a **host repository** is the version-control repository where the anatomy package is written and from which it is consumed (the repository that contains the reference root, when the reference root lives inside one); a reference root outside any version-control repository has no host repository. Hosting a package does not make a repository a source: by default a host repository MUST NOT be recorded in `fontes` and never counts toward the family minimum. The only exception is when the anatomy describes the host repository's own code; then the repository is classified by that real role, not by hosting. In `repositorio-unico`, it is simply the described repository (the common case of a package stored inside the repository it documents). In `familia-repositorios`, it is a member repository or an extra source and counts, or not, as such. Documents already present in the host repository (curated references, prior audits) are existing context, not provenance, and MUST be verified against the code.

**Quality gate for `status: ativa` on `tipo: anatomia`:**

1. The coverage table exists and sections **1, 2, 4, and 5** are `pronta` (`ready`).
2. When `escopo: familia-repositorios`, the `fontes` list names **at least 2 distinct member repositories** (samples). Shared library, API, backend, and generator repositories are extra sources and do not replace them; hosting the package alone does not make a repository a member. The validator mechanically enforces the structural floor of at least 2 distinct `repo` values in the anatomy's `fontes`; the member-versus-extra-versus-host distinction is an input-contract obligation of the skill.

Other statuses are not restricted by this gate. The skill writes a `familia-repositorios` package with only one member repository only when the user explicitly declares that the family has a single repository; that package MUST use `status: rascunho` (no new frontmatter field), MUST NOT claim the gate is satisfied, and offers a read-only static audit prompt for the remaining `[a-confirmar]` items. Without that declaration, creating a family package with fewer than 2 member repositories is refused with `INSUFFICIENT_SAMPLES`; an existing draft may still be reaudited but cannot be promoted until the gate is met.

Only reaudit may promote `rascunho` → `ativa`, and only after verifying the evidence and satisfying both gate conditions. A file with known drift must not remain `ativa` without re-verification. An `ativa` anatomy that no longer satisfies the current gate when reaudited (for example, a family package created under an earlier rule that accepted one sample plus a shared library, or whose samples are modules of a single repository) is demoted to `rascunho`, and the blockers are reported; a passing validator alone does not keep it `ativa`.

---

## 9. Editorial rules

1. **Single canonical home.** Each comparative table, catalog, or technical rule has one canonical place. Other sections reference it by link/section/ID; they do not repeat it.
2. **Anti-bloat.** No padding: sizes are ceilings, not targets, and every line must carry information an agent uses (Section 2). Keep `mapa.md` a router; keep `fontes` compact; do not copy volatile catalogs when an authoritative source exists in the target (`.d.ts`, OpenAPI, schemas, DDL, manifests). An annex is the exception only when no consultable source exists.
3. **Anti-over-hedging.** Do not mark `[a-confirmar]` merely because an illustrative cell did not cite every sample; reserve it for real uncertainty (unexecuted runtime, inaccessible dependency, open divergence).
4. **Scoped claims.** Say what was observed (sample names, versions, refs) and keep universal claims only when supported.
5. **Present tense, current state.** Describe how the product works now; do not include a change diary or task history.
6. **Zero leakage.** Never write local absolute paths (`C:/Users/...`, `C:\Users\...`, `C:/dev/...`, `/Users/...`, `/home/...`), temporary-folder UUIDs, or names of skills, workflows, or harnesses inside anatomy artifacts. Use repo-relative paths, repository names, commits, tags, and versions instead.
7. **Execution authorization.** Writing anatomy artifacts is a write action and requires explicit user authorization for the destination. Never edit production source code. Never commit or push.
8. **Language.** `SKILL.md` and this specification are in English. Generated anatomy artifacts default to **pt-BR** or the target project's dominant documentation language. Section labels in templates are pt-BR; the validator accepts the English equivalents listed in Section 2.
9. **Family package genericity.** In `escopo: familia-repositorios` packages, write member-dependent names as placeholders (for example `<membro>`, `<modulo>`, `src/<membro>/<artefato>.ts`). Real names appear only as scoped examples (for example, `observado em X` in pt-BR artifacts or `observed in X` in English artifacts); never turn one member's real name into a general rule.
10. **No member-only anatomy (v1).** The skill does not produce a `familia-repositorios` anatomy package for an isolated member repository of a family. To cover a screen or service from a family, declare `escopo: familia-repositorios` and supply at least 2 member repositories (or the explicit single-repository family declaration in Section 8); extra sources do not count toward that minimum. A `repositorio-unico` package is not re-scoped by family-like signals.

---

## 10. Validation contract (`validate_anatomy.py`)

Requirements: Python 3.11+, standard library only, read-only, no network. Run after every create or reaudit and before reporting completion.

```text
python3 validate_anatomy.py <package-dir> [--reference-root <dir>] [--json]
```

The validator scans Markdown files under `<package-dir>` and validates every artifact with Spec v1 frontmatter (plus expected `mapa.md`/`anatomia.md`/`_plataformas/`/`anexos/` files).

Exit codes:

- `0` — valid (warnings allowed);
- `1` — one or more validation errors, including per-file read failures reported as `READ_ERROR`;
- `2` — invalid invocation, missing package/reference directory, or top-level I/O failure.

### 10.1 Mandatory checks

| Area | Codes |
|---|---|
| Frontmatter presence and YAML parsing | `MISSING_FRONTMATTER`, `FRONTMATTER_UNCLOSED`, `YAML_PARSE_ERROR` |
| Input reading | `READ_ERROR` |
| Schema and required fields | `MISSING_FIELD`, `INVALID_FIELD` |
| Package and layer placement | `NO_ANATOMY_FILES`, `MISSING_MAPA`, `INVALID_FILE_LOCATION` |
| Layer budgets | `MAPA_OVER_BYTES`; warnings `ANATOMIA_OVER_LINES`, `ANATOMIA_OVER_BYTES` |
| Navigability (>100 lines) and coverage table | `NAV_INDEX_MISSING`, `NAV_COVERAGE_MISSING`, `DUPLICATE_COVERAGE_ROW` |
| Active quality gate | `GATE_COVERAGE_MISSING`, `GATE_SECTION_MISSING`, `GATE_SECTION_NOT_READY`, `GATE_FAMILY_SAMPLES` |
| Relative links in `relacionados` | `LINK_INVALID`, `LINK_NOT_FOUND`, `LINK_ESCAPES_ROOT` |
| Hygiene / zero leakage | `LEAK_ABSOLUTE_PATH`, `LEAK_WORKFLOW` |
| Stable IDs | `DUPLICATE_ID` |

`LEAK_WORKFLOW` detects the known workflow/harness leak markers: `skill diagnosticar`, `Regra para o Coder`, `O pipeline`, and `workspaces/`. `LEAK_ABSOLUTE_PATH` detects drive paths under `Users` or `dev`, and `/Users/` or `/home/`.

The human report lists each finding with severity, code, file, line (when available), and message, followed by `RESULT: VALID` or `RESULT: INVALID`. `--json` emits `valid`, `exit_code`, `summary`, per-file metrics, and the sorted `findings` list.

### 10.2 Fixtures and test runner

The skill ships with deterministic fixtures:

- `fixtures/valid/familia-complexa/` — a three-layer family package with two products sharing `_plataformas/` (`mapa`, `anatomia`, `ficha`, `anexo`);
- `fixtures/valid/repositorio-unico/` — a simple single-repository package (`mapa.md`, `anatomia.md`);
- `fixtures/warnings/` — valid oversized anatomias that must exit `0` with warnings;
- `fixtures/invalid/` — one-defect packages covering every mandatory rule and validator error code;
- `fixtures/run_tests.py` — end-to-end CLI runner, using only the standard library.

Run with a verified Python 3.11+ interpreter:

```text
python3 fixtures/run_tests.py
```

The runner checks valid, warning, and invalid cases, JSON output shape, exit codes, and an optional external package through `--external <path>` (with optional `--external-reference-root <dir>` for subpackages inside a larger reference root).

---

## 11. Lean templates

Placeholders use `<...>`. Remove placeholders and template comments from the generated package. The frontmatter examples use the supported YAML subset.

### 11.1 `mapa.md`

```markdown
---
schema_version: 1
tipo: mapa
id: <produto>-mapa
produto: <Produto>
escopo: repositorio-unico
status: rascunho
verificado_em: <YYYY-MM-DD>
aplicavel_quando:
  sinais_obrigatorios:
    - "<sinal verificável no repositório>"
  excluir_quando:
    - "<situação que exclui este produto>"
fontes:
  - repo: <repo>
    ref: "<commit/tag/versão>"
relacionados:
  anatomia: ./anatomia.md
---

# <Produto>: mapa

<uma frase de propósito; stack e fronteira principal>

## Quando se aplica

- **Aplicar**: <sinais>.
- **Não aplicar**: <exclusões>.

## Onde as coisas ficam

| Arquivo / Alvo | O que contém |
|---|---|
| `<caminho>` | <responsabilidade e símbolo/arquivo principal> |

## Invariantes críticos

- **<nome curto>**: <regra crítica; aponte para a anatomia em vez de detalhar>.

## Referências sob demanda

| Arquivo | Quando abrir | O que responde |
|---|---|---|
| [`./anatomia.md`](./anatomia.md) | <gatilho> | <assuntos, IDs e módulos> |
```

### 11.2 `anatomia.md`

Remove the `M1` row/section (and any other `M*`) when `modulos_ativos` is empty; add one `M*` row and section per active module.

````markdown
---
schema_version: 1
tipo: anatomia
id: <produto>-anatomia
produto: <Produto>
escopo: repositorio-unico
arquetipo: <arquetipo>
modulos_ativos: []
status: rascunho
verificado_em: <YYYY-MM-DD>
fontes:
  - repo: <repo>
    ref: "<commit/tag/versão>"
relacionados:
  mapa: ./mapa.md
---

# Anatomia de <Produto>

<Escopo em 2–4 linhas; divisão de responsabilidade com mapa/ficha/anexo.>

## Legenda de evidência

- **`[codigo]`**: verificado diretamente nas fontes em `fontes` (ancorado por caminho e símbolo/método).
- **`[runtime]`**: comportamento garantido pela linguagem, runtime, framework ou banco.
- **`[a-confirmar]`**: depende de execução, de fonte/dependência inacessível ou de divergência aberta.

## Índice de seções

| Seção | Assunto | Quando ler |
|---|---|---|
| 1 | Princípio fundador | Entender por que o produto tem esta forma |
| 2 | Estrutura de arquivos, "Onde encontrar X" e "Arquivos ignoráveis" | Localizar informação e saber o que pular |
| 3 | Unidades estruturais e composição | Investigar unidades e relações |
| 4 | Estado, ciclo de vida e fluxos principais | Entender estado e fluxos |
| 5 | Fronteiras de APIs, dependências e fonte autoritativa | Distinguir contratos e fontes autoritativas |
| 6 | Convenções, nomenclatura e código gerado vs manual | Interpretar nomes e geração |
| 7 | Armadilhas conhecidas (`A1`–`An`) | Evitar erros de leitura e transição |
| 8 | Limites e critério de parada | Saber quando parar de inferir |
| M1 | Módulo `<slug>` — `<título>` | <gatilho do módulo ativo> |

## Estado de cobertura

| Seção | Estado | Base de evidência |
|---|---|---|
| 1. Princípio fundador | parcial | <fontes> |
| 2. Estrutura de arquivos | parcial | <fontes> |
| 3. Unidades estruturais | parcial | <fontes> |
| 4. Estado e fluxos | parcial | <fontes> |
| 5. Fronteiras de APIs | parcial | <fontes> |
| 6. Convenções | parcial | <fontes> |
| 7. Armadilhas conhecidas | parcial | <fontes> |
| 8. Limites e critério de parada | pronta | delimitação de escopo |
| M1. Módulo `<slug>` | parcial | <fontes> |

## 1. Princípio fundador

<...> `[codigo]`

## 2. Estrutura de arquivos, "Onde encontrar X" e "Arquivos ignoráveis"

```text
<árvore compacta com [codigo]>
```

| O que você precisa verificar | Onde olhar (arquivo + símbolo) | Evidência e notas |
|---|---|---|
| <pergunta> | `<arquivo>` (`<símbolo>`) | `[codigo]` <nota> |

**Arquivos ignoráveis**: <caminhos e motivo>.

## 3. Unidades estruturais e composição

<...> `[codigo]`

## 4. Estado, ciclo de vida e fluxos principais

<...> `[codigo]` / `[runtime]`

## 5. Fronteiras de APIs, dependências e fonte autoritativa

<...> `[codigo]` <fonte autoritativa e como consultá-la>

## 6. Convenções, nomenclatura e código gerado vs manual

<...> `[codigo]`

## 7. Armadilhas conhecidas

| ID | Armadilha | Efeito e cuidado | Evidência |
|---|---|---|---|
| **A1** | <armadilha> | <efeito e cuidado> | `[codigo]` |

## 8. Limites deste documento e critério de parada

- **Fora do escopo**: <...>.
- **Critério de parada**: diante de divergência que o código não decide, pare e pergunte ao dev apontando a divergência e o dado faltante.

## M1. Módulo `<slug>` — `<título>`

<conteúdo do módulo; não duplicar regras já canônicas no núcleo>
````

### 11.3 `_plataformas/<nome>.md` (`ficha`)

```markdown
---
schema_version: 1
tipo: ficha
id: <plataforma>-ficha
produto: <Plataforma>
escopo: plataforma-transversal
status: rascunho
verificado_em: <YYYY-MM-DD>
fontes:
  - repo: <repo>
    ref: "<commit/tag/versão>"
relacionados:
  mapas:
    - ../<produto>/mapa.md
  anatomias:
    - ../<produto>/anatomia.md
---

# Ficha da plataforma (<nome>)

## Para que serve

<Escopo vertical compartilhado em relação N:M com os produtos.>

## Legenda de evidência

- **`[codigo]`**: verificado diretamente nas fontes em `fontes`.
- **`[runtime]`**: comportamento garantido pela linguagem, runtime, framework ou banco.
- **`[a-confirmar]`**: depende de confirmação ao vivo ou de fonte inacessível.

## Índice de seções

| Seção | Assunto | Quando ler |
|---|---|---|
| 0 | <assunto e IDs> | <gatilho> |
| 1 | Observações fora do escopo de correção (`O1`–`On`) | <gatilho> |
| 2 | Limites desta ficha | <gatilho> |

## Estado de cobertura

| Seção | Estado | Base de evidência |
|---|---|---|
| 0. <seção> | parcial | <fontes> |
| 1. Observações fora do escopo (`O1`–`On`) | parcial | <fontes> |
| 2. Limites | pronta | delimitação de escopo |

## 0. <Seção com IDs estáveis>

**<ID>. <Regra>`[codigo]`.** <mecanismo, fonte e consequência prática>.

## 1. Observações fora do escopo de correção

**O1. <Observação>`[a-confirmar]`.** <efeito e limite de escopo>.

## 2. Limites desta ficha

- <o que não cobre e como conferir no alvo>.
```

### 11.4 `anexos/<nome>.md` (`anexo`)

```markdown
---
schema_version: 1
tipo: anexo
id: <produto>-<assunto>-anexo
produto: <Produto>
escopo: familia-repositorios
status: rascunho
verificado_em: <YYYY-MM-DD>
fontes:
  - repo: <repo>
    ref: "<commit/tag/versão>"
relacionados:
  mapa: ../mapa.md
  anatomia: ../anatomia.md
---

# Anexo — <assunto>

<motivo do anexo: tabela extensa sem fonte autoritativa consultável no alvo; origem e data da conferência.>

| <coluna> | <coluna> | Evidência |
|---|---|---|
| <valor> | <valor> | `[codigo]` <origem> |
```

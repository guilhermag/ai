---
name: check-docs
description: Audit a pending git diff (staged changes, working tree, or a base..HEAD range) against the target repository's existing documentation, specs, SDD, ADRs, READMEs, and agent instructions, reporting contradicted, stale, missing, or out-of-parity documentation in a volatile read-only report without editing any file. Use before a commit or pull request to confirm that documentation still matches the change, and hand structural documentation updates to repository-cartographer.
---

# Check Docs

Use this skill before a commit or pull request to check whether a pending change left the target repository's documentation contradicted, stale, incomplete, or out of parity, without editing any file.

## Goal

Tell the user, with evidence, whether the existing documentation still matches a pending diff and, when it does not, list exactly which documents and sections need attention and why.

The conversation response itself is the report. This skill audits; it never writes.

## When to Use

Use this skill when one or more of the following are true:

- you are about to commit staged or working-tree changes and want to confirm that documentation still matches them;
- you are about to open or update a pull request and want to audit the branch diff against its base;
- a change touched contracts, CLI flags, endpoints, schemas, configuration or environment variables, flows, or non-obvious traps that the project documents;
- the project keeps bilingual or mirrored documentation, indexes, catalogs, or counts that must stay in parity.

## When Not to Use

Do not use this skill when:

- you want to write or consolidate documentation or living specs — use `repository-cartographer` with explicit user authorization;
- you want volatile orientation over an unfamiliar area at rest — use `codebase-briefing`;
- you want a risk audit of code at rest — use `codebase-risk-audit`;
- you are reviewing an implementation against an approved plan — use `review-task` or `diff-reviewer`;
- you are diagnosing a failure — use `debug-and-deduce` or `debug-task`.

## Role Separation

`check-docs` audits and reports. It never edits repository files, documentation, or source code.

`repository-cartographer` is the author and consolidator. It writes documentation updates or living-spec consolidation in a separate invocation, only when the user explicitly authorizes it.

A `DOCS_UPDATE_RECOMMENDED` report is advisory. It does not authorize any edit and does not invoke `repository-cartographer` or any other skill.

## Procedure

### Step 1 — Resolve the Diff Scope and the Audited Snapshot

Before any other Git command, find the content filter drivers that Git could run: `git --no-optional-locks config --get-regexp '^filter\..+\.(clean|process)$'`. Each output key `filter.<name>.clean` or `filter.<name>.process` names an active driver `<name>`; exit status 1 with no output means there is none. Build `<overrides>` as `-c core.fsmonitor=false` followed by `-c filter.<name>.clean= -c filter.<name>.process= -c filter.<name>.required=false` for every active driver. Without them, status and working-tree comparisons run a configured clean or process filter, or a filesystem monitor hook, on changed files, and those helpers can write files.

Run every later Git command in this skill exactly in the form `git --no-optional-locks <overrides> <command>`, so that inspection never takes optional locks, refreshes the index, or runs a configured helper. Pass `--no-ext-diff --no-textconv` to every diff, including `diff-files` and `diff-index`, and `--no-textconv` to every show. Compare against the working tree only with the plumbing commands `diff-files` and `diff-index`, because a porcelain diff that reads the working tree can rewrite the index even with `--no-optional-locks`. Use the porcelain diff only with `--cached` or between two commits. Use only locally available refs. Never fetch or pull.

Use only read-only Git commands. Never stage, stash, check out, reset, or commit.

Then run `git --no-optional-locks <overrides> status --short`. An audit consists of one or more layers. Each layer has exactly one diff and exactly one documentation snapshot:

| Layer | Diff | Documentation snapshot | List, search, and read documentation with |
|---|---|---|---|
| `STAGED` | `git --no-optional-locks <overrides> diff --no-ext-diff --no-textconv --cached` | the index | `git --no-optional-locks <overrides> ls-files`, `git --no-optional-locks <overrides> grep --cached`, `git --no-optional-locks <overrides> show --no-textconv :<path>` |
| `UNSTAGED` | `git --no-optional-locks <overrides> diff-files -p --no-ext-diff --no-textconv`, plus the untracked files listed by `git --no-optional-locks <overrides> ls-files --others --exclude-standard` | the working tree | the files on disk |
| `WORKING_TREE` | `git --no-optional-locks <overrides> diff-index -p --no-ext-diff --no-textconv HEAD`, plus the untracked files | the working tree | the files on disk |
| `RANGE` | `git --no-optional-locks <overrides> diff --no-ext-diff --no-textconv <base>...<sha>`, with `git --no-optional-locks <overrides> log --oneline <base>..<sha>` | the commit `<sha>` | `git --no-optional-locks <overrides> ls-tree -r --name-only <sha>`, `git --no-optional-locks <overrides> grep <pattern> <sha>`, `git --no-optional-locks <overrides> show --no-textconv <sha>:<path>` |

Select the layers as follows:

- when the user names staged changes, unstaged changes, or all uncommitted changes, audit only the `STAGED`, `UNSTAGED`, or `WORKING_TREE` layer;
- before a pull request, or when the user names a range, audit only the `RANGE` layer: resolve the head once with `git --no-optional-locks <overrides> rev-parse --verify HEAD` (or the head ref the user names) and use that fixed `<sha>` in every `RANGE` command; use the three-dot form `<base>...<sha>` (merge base to head, as the pull request shows it) unless the user asks for the exact two-dot range `<base>..<sha>`;
- otherwise (before a commit): audit the `STAGED` layer when staged changes exist, and audit the `UNSTAGED` layer as a separate pass when unstaged or untracked changes exist.

Bind every layer to its snapshot. In Steps 3 and 4, discover, list, search, and read documentation for a layer only through that layer's snapshot. A document added, changed, or deleted outside the snapshot does not exist for that layer, and it never clears a finding in that layer. When a `STAGED` gap is fixed only in the working tree, report it as a `STAGED` finding and note that the fix is unstaged. In a `RANGE` audit, ignore local staged, unstaged, and untracked changes, and mention any that touch documentation as outside the audited snapshot.

When at least one active driver exists, check the filtered paths of the `UNSTAGED` and `WORKING_TREE` layers. List the layer's changed tracked paths with `git --no-optional-locks <overrides> diff-files --name-only --no-ext-diff --no-textconv` (`UNSTAGED`) or `git --no-optional-locks <overrides> diff-index --name-only --no-ext-diff --no-textconv HEAD` (`WORKING_TREE`), and run `git --no-optional-locks <overrides> check-attr filter -- <path>...` on them. Every listed path whose `filter` value names an active driver is `NOT_AUDITED`: with its filter disabled, Git compares the raw working-tree file with the cleaned blob, so its patch is not evidence, and running the filter could write files. Never run the filter to audit it. Exclude its patch from Steps 2–4, list it in `Diff Scope` with its layer and driver, and never return `DOCS_UP_TO_DATE` while any path is `NOT_AUDITED`. Reading the file on disk as working-tree documentation remains allowed.

If every selected layer is empty, stop and return `NO_DIFF_TO_CHECK`. A layer with a `NOT_AUDITED` path is not empty: never return `NO_DIFF_TO_CHECK` while any path is `NOT_AUDITED`.

If the diff is too large, or spans too many unrelated areas, to audit honestly within context and the user gave no slice, stop and return `SCOPE_TOO_BROAD` with 2–5 concrete slices (paths, commits, or areas).

### Step 2 — Materiality Filter

Classify each changed area before reading documentation in depth.

Skip, and list as skipped, changes with no observable or documented impact, such as:

- private or internal refactors and renames that preserve contracts and boundaries;
- cosmetic, formatting, or comment-only tweaks;
- internal-only test changes;
- generated, vendored, or lock files, unless the project documents them.

Audit changes that touch, for example:

- public contracts, APIs, endpoints, schemas, or data formats;
- CLI commands, flags, options, or exit codes;
- configuration keys, environment variables, defaults, or setup and install steps;
- user, developer, or operator flows, states, or workflows;
- architecture decisions, boundaries, domain rules, or invariants;
- non-obvious traps, constraints, or verification anchors;
- the documentation files themselves (edited, renamed, added, or removed).

If nothing in the diff is material, return `DOCS_UP_TO_DATE`, or `DOCS_AUDIT_INCOMPLETE` when a path is `NOT_AUDITED`, and list what was skipped and why.

### Step 3 — Discover Existing Documentation

Locate the target project's own documentation model in each layer's snapshot before judging anything. Use only the snapshot commands from Step 1. Look for:

- `README` files at the root and in the changed areas;
- `docs/` and other documentation directories;
- specs, spec-driven development (SDD) artifacts, architecture decision records (ADRs), architecture or domain documents, and development-cycle records;
- API or schema references, such as OpenAPI or JSON Schema files, and CLI help or usage text that the project maintains as documentation;
- local agent instructions such as `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, or equivalents;
- contribution guides, changelogs, or release notes, when the project's own conventions require updating them with each change;
- bilingual, translated, or mirrored documentation and any stated parity rules, indexes, catalogs, counts, or cross-reference conventions;
- read-only documentation checks the project provides, such as link checkers, documentation linters, or verification scripts.

Read only the documents relevant to the material changes, plus the entry-point documents that index or summarize them. Do not read the whole documentation tree.

### Step 4 — Audit the Diff Against the Documentation

For each layer and each material change in it, compare the layer's diff with the relevant documents read from the same layer's snapshot. Tag every confirmed gap with its layer and classify it as:

- `CONTRADICTED` — a document states something the diff made false or stale;
- `MISSING_UPDATE` — the diff introduced or changed material behavior that the project's conventions expect to be documented, and no document reflects it;
- `PARITY_GAP` — a bilingual or mirrored counterpart, index, catalog, count, link, anchor, or cross-reference was not updated consistently with the change or with its counterpart.

Judge gaps by the project's own conventions. For example, an accepted ADR is normally superseded by a new record rather than edited.

Run a project documentation check, such as a link checker, documentation linter, or verification script, only when both of these conditions hold:

- the layer's snapshot is the working tree (`UNSTAGED` or `WORKING_TREE`), because project checks read the files on disk, not the index or a commit;
- the project's documentation, the command's own help, or its source shows that it only reads and writes no files, caches, reports, or generated output.

Otherwise do not run it, and list it under `Documentation Checks Run` as `SKIPPED` with the reason. Never run a fixer, formatter, or generator in write mode. Never use a check's result as evidence for a `STAGED` or `RANGE` layer.

### Step 5 — Report

Return the completion state and, for `DOCS_UPDATE_RECOMMENDED`, the actionable findings described in [Output](#output).

## Evidence Discipline

Every finding must cite:

- the layer (`STAGED`, `UNSTAGED`, `WORKING_TREE`, or `RANGE`);
- the diff evidence (changed file and hunk or line);
- the target document as read from the layer's snapshot (file and section, with a line when practical);
- the reason the document is now contradicted, incomplete, or out of parity.

Mark each finding as `VERIFIED` (read directly in the diff and the document) or `INFERRED` (deduced from naming, structure, or convention).

Do not report generic advice, style preferences, or documentation that was already missing before the change, unless the change makes the gap materially worse.

Treat the current source code and diff as authoritative over documentation when they conflict.

## Volatility & Zero-Mutation Rule

The conversation response itself is the report.

This skill is strictly read-only:

- never edit, create, rename, or delete repository files, documentation, or source code;
- never create directories or artifacts under `workspaces/`;
- never stage, commit, push, stash, or otherwise change Git state;
- never update the index, including the optional index refresh of a plain status command;
- never let Git run a configured clean or process filter or a filesystem monitor hook;
- never write caches, reports, or generated files, including through project checks.

Its completion states are volatile conversation outcomes. They are not formal handoff states of the Personal AI Toolkit contract.

## Output

Return **exactly one** primary completion state at the top:

- `DOCS_UP_TO_DATE` — the material changes are accurately reflected in the existing documentation, or nothing in the diff was material;
- `DOCS_UPDATE_RECOMMENDED` — one or more documentation gaps were confirmed; an actionable list follows;
- `DOCS_AUDIT_INCOMPLETE` — no documentation gap was confirmed, but one or more changed paths are `NOT_AUDITED` because inspecting them would run a configured Git helper; the audit is not clean, and the paths follow;
- `NO_DIFF_TO_CHECK` — the resolved diff scope is empty;
- `SCOPE_TOO_BROAD` — the diff is too large to audit honestly without a slice; 2–5 concrete slices follow.

Return `DOCS_UP_TO_DATE` or `NO_DIFF_TO_CHECK` only when no path is `NOT_AUDITED`. When gaps are confirmed and a path is also `NOT_AUDITED`, return `DOCS_UPDATE_RECOMMENDED` and state in `Diff Scope` that the audit is incomplete.

Typical output shape (include only sections that add value):

```text
<PRIMARY_STATE>

## Diff Scope
## Materiality
## Documentation Inspected
## Findings
## Documentation Checks Run
## Suggested Next Step
```

- `Diff Scope`: the layers audited, the exact Git commands, the active filter drivers, the fixed `<sha>` of a `RANGE` layer, the changed files per layer, and each `NOT_AUDITED` path with its layer and driver.
- `Materiality`: the material changes audited and the changes skipped, with a one-line reason each.
- `Documentation Inspected`: per layer, the documents read, the snapshot they were read from, and any parity rules found; list relevant documents left unread as `NOT_INSPECTED`.
- `Findings`: for `DOCS_UPDATE_RECOMMENDED`, a compact table `ID | Layer | Category | Target Doc & Section | Diff Evidence | Reason | Suggested Follow-Up`, with IDs `CD-001`, `CD-002`, ... and `VERIFIED` or `INFERRED` noted per finding.
- `Documentation Checks Run`: each project check with its layer and result, or `SKIPPED` with the reason.
- `Suggested Next Step`: for example, apply small local corrections in a separate authorized edit, or run `repository-cartographer` with explicit authorization for structural updates, new documents, or living-spec consolidation.

## Completion Boundary

`check-docs` reports and stops.

Never automatically invoke `repository-cartographer`, an executor, or any other skill. Present the report and the suggested next step, then stop.

## Guardrails

Do not:

- edit, create, rename, or delete any repository file, documentation, or source code;
- create `workspaces/` directories or task artifacts;
- stage, stash, commit, push, or otherwise change Git state;
- run a Git command without `--no-optional-locks` and `<overrides>` (except the filter-driver lookup that builds them), a diff without `--no-ext-diff --no-textconv`, a porcelain diff against the working tree, or any fetch or pull;
- run a configured clean or process filter or a filesystem monitor hook, or use the patch of a `NOT_AUDITED` path as evidence;
- return `DOCS_UP_TO_DATE` or `NO_DIFF_TO_CHECK` while any changed path is `NOT_AUDITED`;
- read, search, or list documentation outside the audited layer's snapshot, or let a fix outside that snapshot clear a finding;
- run a project documentation check whose non-mutation is not established, or use its result as evidence for a `STAGED` or `RANGE` layer;
- run documentation fixers, formatters, or generators in write mode;
- report findings without concrete diff and documentation evidence;
- report style preferences or pre-existing documentation gaps unrelated to the change as drift;
- present `INFERRED` gaps as `VERIFIED`;
- audit an unbounded diff instead of returning `SCOPE_TOO_BROAD`;
- invoke `repository-cartographer` or any other skill automatically;
- treat a `DOCS_UPDATE_RECOMMENDED` report as authorization to edit documentation.

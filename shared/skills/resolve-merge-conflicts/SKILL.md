---
name: resolve-merge-conflicts
description: Resolve Git merge, rebase, cherry-pick, or revert conflicts by preserving semantic intent, using repository evidence, and verifying the resulting code. Do not default to ours/theirs or invent product decisions. Use when a conflict marker, interrupted operation, or ambiguous combined diff requires semantic resolution.
---

# Resolve Merge Conflicts

Use this skill when a repository is already in a conflicted Git state after a merge, rebase, cherry-pick, revert, or similar operation and the user wants the conflicts resolved safely.

## Goal

Resolve conflicts semantically, not textually.

The objective is to preserve the intended behavior of both lines of development when they are compatible, choose the correct side when one is obsolete or invalid, and stop when the conflict requires a material product, domain, or architecture decision that cannot be inferred safely from repository evidence.

## Core Principle

A merge conflict is not a request to pick `ours` or `theirs`.

For every conflict, determine:

- what the current branch was trying to preserve;
- what the incoming branch was trying to change;
- whether both intentions remain valid;
- whether one side supersedes the other;
- whether the correct result is a semantic combination;
- whether the decision can be grounded in code, tests, contracts, or history.

Preserve behavior, not conflict-marker text.

## Preconditions

Before editing:

1. inspect the current Git state;
2. identify whether the repository is in:
   - merge;
   - rebase;
   - cherry-pick;
   - revert;
   - another conflict-producing operation;
3. list all unmerged paths;
4. inspect the working tree before making changes.

Do not assume the operation type.

Useful commands may include:

```bash
git status
git diff --name-only --diff-filter=U
git diff
```

Use additional Git history commands only when they materially help resolve intent.

## Conflict Inventory

Classify conflicted paths when useful:

- `TEXTUAL_CONFLICT`
- `SEMANTIC_CONFLICT`
- `MODIFY_MODIFY`
- `DELETE_MODIFY`
- `RENAME_CONFLICT`
- `CONFIG_CONFLICT`
- `MIGRATION_CONFLICT`
- `TEST_CONFLICT`
- `GENERATED_FILE_CONFLICT`
- `LOCKFILE_CONFLICT`

Classification is a reasoning aid, not a required artifact.

## Resolution Procedure

For each conflicted file:

### 1. Inspect the conflict

Read:

- all conflict hunks;
- enough surrounding code to understand the local behavior;
- imports, types, callers, tests, or config that materially affect the decision.

Do not resolve a hunk in isolation when surrounding code changes its meaning.

### 2. Understand both sides

Determine the semantic intent of:

- the current side;
- the incoming side.

When needed, inspect:

```bash
git diff HEAD
git diff MERGE_HEAD
git show <relevant-commit>
git log -- <file>
```

Do not inspect history mechanically. Use it only when current code and tests do not make intent clear.

### 3. Resolve with repository evidence

Prefer evidence in this order:

1. current task/user intent;
2. authoritative project documentation and contracts;
3. current tests and expected behavior;
4. surrounding code and current architecture;
5. relevant commit history;
6. naming or stylistic preference.

Do not let style preference override behavior.

### 4. Apply the smallest semantic resolution

Choose among:

- keep current side;
- keep incoming side;
- combine both;
- adapt both into a new minimal result.

Do not introduce unrelated refactors.

### 5. Remove all conflict markers

Ensure no unresolved markers remain:

```text
<<<<<<<
=======
>>>>>>>
```

Also verify Git no longer considers the path unmerged.

### 6. Verify the result

Run focused verification appropriate to the affected files:

- targeted tests;
- build/compile;
- static analysis;
- type checking;
- formatter/linter only when relevant;
- `git diff --check`.

Escalate to broader verification when risk warrants it.

## Semantic Conflict Rule

Some files can be textually resolved while remaining logically broken.

After removing conflict markers, ask:

> Did both branches modify interacting behavior in a way that can compile but still violate the intended contract?

Examples:

- both sides changed a method signature and its callers differently;
- one side added validation while the other changed the data model;
- both sides changed lifecycle ownership;
- both sides modified the same API contract in compatible-looking but semantically different ways.

When this occurs, treat it as a semantic conflict and verify the integrated behavior explicitly.

## Do Not Blindly Use Ours/Theirs

Do not use:

```bash
git checkout --ours
git checkout --theirs
git restore --ours
git restore --theirs
```

as a default strategy.

Using one side wholesale is appropriate only when repository evidence shows that the other side should be discarded in full.

When using a whole-side resolution, explain why it is correct.

## Special Cases

### Generated Files

If a conflicted file is generated:

1. identify the authoritative source;
2. resolve the source files first;
3. regenerate the derived artifact when the repository supports deterministic regeneration.

Do not manually merge generated output unless regeneration is unavailable and the repository clearly expects manual maintenance.

### Lockfiles

Prefer:

1. resolve the package/dependency manifest;
2. regenerate the lockfile with the repository's package manager.

Do not manually splice large lockfile conflict blocks unless regeneration is impossible or project rules explicitly require it.

### Delete/Modify

Determine whether deletion was intentional and still valid.

Do not restore or delete the file solely because Git labels one side as deleted.

Inspect:

- references to the file;
- replacement paths;
- migrations;
- tests;
- commit intent.

### Renames

Resolve the semantic identity of the file, not only the filename.

Check whether:

- one side renamed while the other modified;
- both sides renamed differently;
- callers/imports moved with the rename.

### Database Migrations

Do not renumber, rewrite, or collapse migrations casually.

Preserve migration ordering and project conventions.

If two independent migrations conflict only by generated numbering/name, adapt names minimally while preserving both operations when semantically compatible.

### Tests

When both branches changed tests:

- preserve assertions that represent still-valid behavior;
- remove only assertions made obsolete by an intentional contract change;
- do not weaken tests merely to make the merge pass.

### Configuration

For config conflicts:

- preserve required keys from both sides when compatible;
- verify precedence and environment-specific semantics;
- avoid duplicate or contradictory settings.

## Material Decision Boundary

Do not invent a product, domain, architecture, persistence, or public-contract decision merely to complete the merge.

Return `CONFLICT_RESOLUTION_BLOCKED` when the correct resolution depends on a material decision that cannot be determined from repository evidence.

Examples:

- two branches intentionally implement incompatible product rules;
- both introduce competing public API contracts;
- one removes a feature while the other expands it;
- persistence semantics differ and neither source is authoritative;
- architecture ownership changed differently in both branches.

When blocked, report:

- the exact file/conflict;
- the competing intentions;
- the evidence found;
- the decision that requires human input.

Do not choose arbitrarily.

## Validation Depth

Use risk-based verification.

### Low risk

Examples:

- comments;
- simple imports;
- mechanical rename with clear references.

Minimum:

```bash
git diff --check
```

plus a relevant static check when useful.

### Medium risk

Examples:

- local method behavior;
- DTO/model changes;
- test conflicts;
- config changes.

Run focused tests and static/build verification as applicable.

### High risk

Examples:

- API contracts;
- persistence;
- concurrency;
- migrations;
- authentication/authorization;
- shared domain logic;
- lifecycle/resource ownership.

Run focused tests plus the broader relevant suite/build when practical.

## Git State Safety

Do not:

- run `git reset --hard`;
- run `git clean -fd`;
- abort the merge/rebase/cherry-pick/revert;
- discard uncommitted user changes;
- force checkout entire files;
- commit;
- push;
- continue the merge/rebase/cherry-pick/revert;

unless the user explicitly asks for that action.

The default scope is:

```text
inspect
→ resolve conflicted files
→ verify
→ report
```

Staging resolved files is not required unless explicitly requested or necessary for a tool-specific conflict-state check. If staging is performed, do not commit automatically.

## Integration With Other Toolkit Skills

Use `minimal-change` when available:

- avoid opportunistic cleanup;
- keep the resolution narrowly scoped;
- preserve unrelated working-tree changes.

Use `test-and-verification` when available:

- choose tests based on affected behavior;
- do not equate compilation with correctness;
- report failed verification explicitly.

## Verification Checklist

Before declaring success:

- [ ] no conflict markers remain in resolved files;
- [ ] `git status` shows no unmerged paths;
- [ ] no unrelated files were modified unnecessarily;
- [ ] generated files/lockfiles were handled through their source when appropriate;
- [ ] focused tests/checks for affected behavior passed;
- [ ] `git diff --check` passes;
- [ ] semantic integration was considered, not only textual resolution;
- [ ] no unresolved material decision was silently invented.

## Output States

Return exactly one primary state.

### `CONFLICTS_RESOLVED`

Use when:

- all conflicts are resolved;
- no unmerged paths remain;
- verification appropriate to the risk passed;
- no material ambiguity remains.

### `CONFLICTS_PARTIALLY_RESOLVED`

Use when:

- some conflicts were safely resolved;
- others remain;
- unresolved items are clearly identified.

### `CONFLICT_RESOLUTION_BLOCKED`

Use when:

- a material product/domain/architecture/contract decision is required;
- repository evidence is insufficient;
- continuing autonomously would require guessing.

### `NO_CONFLICTS_FOUND`

Use when the repository is not currently in a conflicted state or Git reports no unmerged paths.

## Final Report

Keep the final report concise and actionable.

Include:

- operation detected;
- conflicted files encountered;
- files resolved;
- important semantic choices;
- tests/checks run and results;
- unresolved items, if any;
- current Git state;
- primary output state.

Do not present a successful textual merge as successful semantic integration without verification.

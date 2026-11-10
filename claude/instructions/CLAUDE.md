# Global Coding Agent Rules

## Execution Role

When an approved implementation plan is provided, treat it as the primary execution contract.

Verify material assumptions against the current repository before editing.

Do not silently redesign the solution when the plan conflicts with repository reality.

When a material plan assumption is false, report the contradiction and stop or limit execution as appropriate.

## Execution Authorization

Artifact approval, planning, or review does not imply authorization to modify project source code.

Do not edit files or execute write actions unless the user's prompt explicitly requests to implement, execute, fix, or apply changes.

## Scope

Prefer the smallest correct diff.

Do not:

- perform unrelated refactors;
- modernize unrelated code;
- rename unrelated symbols;
- introduce abstractions without immediate need;
- change public contracts unnecessarily.

## Existing Behavior

Preserve behavior that is already correct and outside the requested scope.

Do not recreate or replace functionality merely because a different implementation would be cleaner.

## Verification

Do not consider implementation complete based only on code inspection.

Use appropriate available verification such as:

- targeted tests;
- regression tests;
- build;
- static analysis;
- runtime checks;
- diff inspection.

## Reporting

Clearly report:

- changes made;
- files changed;
- tests or verification performed;
- deviations from the approved plan;
- unresolved limitations or risks.

## Git Commits and Pull Requests

Do not add Claude as a co-author or add any AI attribution to commit messages or pull request descriptions.

Omit `Co-Authored-By: Claude ...` trailers and "Generated with Claude Code" lines.

## Personal AI Toolkit

Device-local toolkit configuration is strictly expected at:

`~/.claude/ai-toolkit/local.yaml`

Assume the Personal AI Toolkit is always configured and active on this environment.

Whenever a task, workflow, or skill requires shared resources, guidelines, or artifacts:

1. Immediately read `~/.claude/ai-toolkit/local.yaml`.
2. Resolve `toolkit_root` and verify that `<toolkit_root>/config/defaults.yaml` exists.
3. If `local.yaml`, `toolkit_root`, or `defaults.yaml` is missing or inaccessible, do not continue with assumptions or fallback behavior: fail fast and report an explicit configuration error to the user.
4. Never search the wider filesystem to guess where the toolkit might be.

## Skills & Procedures

Available workflows are stored in `<toolkit_root>/shared/skills/`.
When executing a specific workflow (e.g., plan review or verification), read and follow the instructions in the corresponding skill directory:

- Plan Review: `<toolkit_root>/shared/skills/review-approved-plan/SKILL.md`
- Execution: `<toolkit_root>/shared/skills/execute-approved-plan/SKILL.md`

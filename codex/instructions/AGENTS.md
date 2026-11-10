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

## Personal AI Toolkit

Device-local toolkit configuration is located at:

`~/.codex/ai-toolkit/local.yaml`

When a skill or task requires shared toolkit resources or task artifacts:

1. Read the device-local configuration.
2. Resolve `toolkit_root`.
3. Read `<toolkit_root>/config/defaults.yaml`.
4. Resolve the requested resource or task artifact relative to `toolkit_root`.

Do not search the filesystem for the toolkit.

If the configuration file, toolkit root, or requested resource cannot be accessed, report the configuration problem explicitly instead of assuming the resource does not exist.

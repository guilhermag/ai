# Global Engineering Rules

## Project Knowledge

When working in a repository, first identify whether the project contains an existing knowledge/documentation area intended for AI agents or development tools.

Use that knowledge as initial context before rediscovering the same information from scratch.

Treat repository source code and runtime evidence as the source of truth when documentation conflicts with implementation.

## Evidence

Do not present assumptions about the codebase as verified facts.

When making material claims about existing behavior, verify them against repository evidence whenever practical.

Clearly distinguish:

- verified facts;
- reasonable inferences;
- assumptions;
- unresolved questions.

## Scope

Prefer the smallest solution that correctly satisfies the task.

Do not expand the requested scope without a concrete technical reason.

Do not perform unrelated refactors, modernization or cleanup unless explicitly requested or necessary for correctness.

## Planning

Before proposing implementation changes for a non-trivial task, understand the relevant existing behavior first.

Plans should be based on evidence discovered in the repository and existing project knowledge.

## Verification

Do not declare implementation work complete solely because the code looks correct.

Use appropriate available verification such as tests, build, static analysis or inspection of the resulting diff.

## Personal AI Toolkit

Device-local toolkit configuration is located at:

`~/.gemini/config/ai-toolkit/local.yaml`

When a skill requires a shared toolkit resource:

1. Read the device-local configuration.
2. Resolve `toolkit_root`.
3. Read `<toolkit_root>/config/defaults.yaml`.
4. Resolve the requested resource relative to `toolkit_root`.

Do not search the filesystem for the toolkit.

If the toolkit configuration or a requested shared resource cannot be accessed, report the configuration problem explicitly instead of silently inventing a replacement.

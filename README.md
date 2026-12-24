**Language:** English (default) | [Português (Brasil)](docs/pt-BR/README.md)

# AI Toolkit

Personal toolkit to coordinate the complementary use of **Antigravity**, **Codex**, and **Claude Code** in software engineering activities.

The goal of this repository is to maintain a single, portable, versionable source for rules, skills, templates, and operational artifacts used by the three agents.

The toolkit reaches its full potential when paired with Orca for supervised multi-agent orchestration and per-role routing — see [Orca integration](docs/en/orca-integration.md).

## Mental model

The 28 managed skills live in a single catalog (`shared/skills/`) and are available to **Antigravity**, **Codex**, and **Claude Code**. The role division below defines the convention of the default pair flow (when you want independence between planning and execution), but any tool can invoke any skill on a one-off basis or run the full cycle in solo mode (using separate clean sessions between investigation/planning, plan review, execution, and final review to preserve independence).

A **program** is a sequence of tasks under a stable contract (`program.md`): the large objective is decomposed into ordered tasks grouped into phases, independently reviewed before any execution, and only then authorized as a program run. The default role division still applies; `execute-program` is an orchestrator, not a planner or executor — it dispatches planning, review, and execution to isolated contexts and maintains the `program-execution.md` ledger.

### Antigravity — default investigation, planning, and review role

Responsible mainly for:

- understanding areas at rest and proactively discovering technical risks before opening a demand;
- understanding the task;
- consulting existing project knowledge;
- investigating the repository;
- separating facts, inferences, and hypotheses;
- verifying whether the task is already fully or partially implemented;
- producing the investigation;
- producing and refining the plan;
- reviewing the final implementation.

### Codex and Claude Code — default executability review, implementation, and verification role

Codex and Claude Code are interchangeable executors in the pair flow (and can also run the complete planning and review flow in separate sessions in solo mode, including with other compatible models such as DeepSeek via a custom provider). All toolkit skills are available in `shared/skills/`.

Responsible mainly for:

- reviewing the plan before execution;
- identifying technical gaps, contracts, and ambiguities;
- executing only a sufficiently refined plan;
- preferring the smallest correct change;
- testing and verifying the implementation;
- producing the execution report.

The central rule is:

> **Antigravity owns understanding and the plan. Codex and Claude Code are the technical reviewers and interchangeable executors. Antigravity acts again as independent reviewer after execution.**

For the full flow diagrams, the phase-change rule, the state catalog, and the operational routine, see [Workflows](docs/en/workflows.md).

---

## Case studies

- [The README that a clean `git status` hid](docs/case-studies/plugin-manifest-and-scaffold.en.md) — an independent review found an out-of-scope change by rebuilding the Git snapshot.
- [A passing suite and a failed model response](docs/case-studies/semantic-classification-contract.en.md) — live acceptance exposed a model output contract failure.
- [A script order caught in plan review](docs/case-studies/script-load-order.en.md) — a second review corrected the load order before approving the plan.

## Quickstart

```bash
git clone <toolkit-repository-url>
cd <toolkit-folder>
```

```powershell
.\install\windows.ps1
```

```bash
./install/linux.sh
```

On a Linux server with no clone yet, one command clones the toolkit into `~/ai` and configures it (here, Claude Code only):

```bash
curl -fsSL https://raw.githubusercontent.com/guilhermag/ai/main/install/linux.sh | bash -s -- --tools claude
```

To also install the agent CLIs and Ollama on that server, use `--server` instead — see [server mode](docs/en/bootstrap-and-homologation.md#server-mode---server).

Validate the machine bootstrap and the repository structure:

```powershell
.\scripts\verify-toolkit.ps1 -Doctor
```

```bash
bash scripts/verify-toolkit.sh --doctor
```

Optional: inside an Orca session, route roles dynamically via explicit request bindings or the run authorization envelope (quota pool, 3-tier ladder `Base` → `Escalonado` → `Crítico`, lightweight `acceptance_test_plan` target, and envelope-authorized escalation) — see [Orca integration](docs/en/orca-integration.md).

---

## Repository structure

```text
ai/
├── README.md                 # English entry point (this file)
├── docs/
│   ├── en/                   # five thematic guides (English)
│   └── pt-BR/                # Portuguese README plus the five guides
├── install/                  # windows.ps1, linux.sh, and linux-server.sh (--server)
├── scripts/                  # verify-toolkit.ps1 and verify-toolkit.sh
├── config/                   # defaults and local example
├── shared/                   # contracts, skills, and templates
├── antigravity/              # GEMINI.md
├── codex/instructions/       # AGENTS.md
├── claude/instructions/      # CLAUDE.md
└── workspaces/               # task and program artifacts per project
```

---
## Model routing and Orca multi-worker (optional)

Inside an Orca session, the toolkit can dispatch multiple workers across providers, in parallel when authorized; you select them in the request, or make them the default with `default_backend: orca-workers`. Model preferences with `primary` and `fallbacks` can be kept, together with that key, in the gitignored `config/model-routing.yaml` (see `config/model-routing.example.yaml`) — see [Orca integration](docs/en/orca-integration.md).

---


## Documentation index

| Guide | What it covers |
|---|---|
| [Workflows](docs/en/workflows.md) | Default task and program flows, the phase-change rule, main states, and the recommended operational routine. |
| [Artifacts and skills](docs/en/artifacts-and-skills.md) | Toolkit structure, project vs. toolkit knowledge, all task and program artifacts, and the complete skill catalog. |
| [Orca integration](docs/en/orca-integration.md) | Optional Orca host integration, runtime routing policy, and the setup walkthrough. |
| [Bootstrap and homologation](docs/en/bootstrap-and-homologation.md) | Personal AI Toolkit bootstrap, install scripts, verifier checks, and the homologation checklist. |
| [Principles and anti-patterns](docs/en/principles-and-antipatterns.md) | Toolkit principles, what not to do, and future evolution. |

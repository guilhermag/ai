[← Index](../../README.md) · [Português (Brasil)](../pt-BR/bootstrap-and-homologation.md)

## Personal AI Toolkit bootstrap

The physical location of the toolkit can vary per device.

That is why each tool has a local bootstrap configuration that points to:

```yaml
toolkit_root: "<local-path-to-.ai>"
```

This local file is not the toolkit's source of truth.

It only tells where the source of truth is on that device.

The `config/defaults.yaml` file contains relative paths and shared conventions.

Example:

```yaml
templates:
  investigation: "shared/templates/investigation.md"
  plan: "shared/templates/plan.md"
  plan_review: "shared/templates/plan-review.md"
  execution: "shared/templates/execution.md"
  review: "shared/templates/review.md"
  acceptance: "shared/templates/acceptance.md"
  program: "shared/templates/program.md"
  program_review: "shared/templates/program-review.md"
  program_execution: "shared/templates/program-execution.md"
  task_run: "shared/templates/task-run.md"
  dispatch_planner: "shared/templates/dispatch-planner.md"
  dispatch_plan_review: "shared/templates/dispatch-plan-review.md"
  dispatch_refinement: "shared/templates/dispatch-refinement.md"
  dispatch_refinement_revalidation: "shared/templates/dispatch-refinement-revalidation.md"
  dispatch_execution: "shared/templates/dispatch-execution.md"
  dispatch_impl_review: "shared/templates/dispatch-impl-review.md"
  dispatch_eligibility_cross_check: "shared/templates/dispatch-eligibility-cross-check.md"
  dispatch_final_program_review: "shared/templates/dispatch-final-program-review.md"

workspaces:
  project_root: "workspaces/PROJECT_NAME/"
  tasks_root: "workspaces/PROJECT_NAME/tasks/"
  task_root: "workspaces/PROJECT_NAME/tasks/TASK_NAME/"
  program_root: "workspaces/PROJECT_NAME/programs/PROGRAM_NAME/"

artifacts:
  investigation: "investigation.md"
  plan: "plan.md"
  plan_review: "plan-review.md"
  execution: "execution.md"
  review: "review.md"
  acceptance: "acceptance.md"
  program: "program.md"
  program_review: "program-review.md"
  program_execution: "program-execution.md"
  task_run: "task-run.md"
```

`templates.task_run` and `artifacts.task_run` record the optional ledger of a `run-task` run (`task-run.md`). `local.yaml` and `config/defaults.yaml` remain without any per-role agent keys. The optional routing configuration is exclusively `config/orca-profiles.yaml` at the toolkit root, documented by `config/orca-profiles.example.yaml` and ignored by Git; it contains the `barato`, `default`, and `critico` profiles with the `planner`, `plan_review`, `execution`, and `impl_review` roles and the `orca`, `command`, and `manual` modes.

Agents must not search for the toolkit through the filesystem.

They must use the known bootstrap and resolve paths from `toolkit_root` + `defaults.yaml`.

---

## New machine and bootstrap scripts

The official bootstrap scripts are in:

```text
install/windows.ps1
install/linux.sh
```

They configure the machine to use this folder as the source of truth for **Antigravity**, **Codex**, and **Claude Code**.

### Initial setup (step by step)

1. **Get the toolkit** in any folder (the path can vary per machine):

   ```bash
   git clone <repository-url> C:\ai        # Windows
   git clone <repository-url> ~/ai         # Linux
   ```

2. **Windows prerequisite:** file symlinks require **Developer Mode** (Settings > System > For developers) or an **elevated (administrator)** PowerShell. The script runs a prior test and aborts with a clear message if there is no permission.

3. **Run the operating system script** from the toolkit root:

   ```powershell
   .\install\windows.ps1
   ```

   ```bash
   chmod +x ./install/linux.sh && ./install/linux.sh
   ```

   On a machine with a previous configuration (for example, a toolkit moved from a folder and links pointing to the old path), use `-Force` / `--force`.

4. **Restart** Antigravity, Codex, and Claude Code if they were already open.

5. **Validate** (see "After the bootstrap").

The scripts are idempotent: running them again with no changes only reports "already configured".

### What the scripts do

The two scripts:

1. determine the `toolkit_root` (parent folder of `install/`, or the explicit value);
2. validate the presence of:
   - `config/defaults.yaml`;
   - `antigravity/GEMINI.md`;
   - `codex/instructions/AGENTS.md`;
   - `claude/instructions/CLAUDE.md`;
   - `shared/skills/`;
3. (Windows only) check that file symlinks can be created;
4. create each tool's `local.yaml` bootstrap, containing `toolkit_root`:
   - `~/.gemini/ai-toolkit/local.yaml`;
   - `~/.codex/ai-toolkit/local.yaml`;
   - `~/.claude/ai-toolkit/local.yaml`;
5. configure the global links:

   | Link | Target |
   |---|---|
   | `~/.gemini/GEMINI.md` | `antigravity/GEMINI.md` |
   | `~/.gemini/config/skills` | `shared/skills` (entire directory) |
   | `~/.codex/AGENTS.md` | `codex/instructions/AGENTS.md` |
   | `~/.codex/skills/<skill>` | `shared/skills/<skill>` (one link per skill) |
   | `~/.claude/CLAUDE.md` | `claude/instructions/CLAUDE.md` |
   | `~/.claude/skills/<skill>` | `shared/skills/<skill>` (one link per skill) |

6. validate the final configuration.

In Antigravity, `~/.gemini/config/skills` points directly to `shared/skills` because the skill loader expects real subfolders in that folder (individual per-skill links/junctions are ignored during the scan). Codex and Claude Code have their skills linked individually because `~/.codex/skills` and `~/.claude/skills` also contain content managed by the apps themselves (`.system`, plugins, `synced`, etc.). Pending links (removed skill or moved toolkit) are cleaned up automatically. New managed skills added to the toolkit become linked when the script is run again. When creating and validating per-skill links, the install scripts consider only managed skills: entries that are external links (junctions/reparse points on Windows, symlinks on Linux) and the external `orca-cli` and `orchestration` skills injected by the Orca host are ignored. Antigravity's directory link continues to point to the entire `shared/skills`, as required by skill discovery.

Conflicts (an existing file or link different from the expected one) interrupt the script without overwriting anything. With `-Force` / `--force`, obsolete links are removed and real files/directories are moved to a timestamped backup (`*.ai-toolkit-backup-YYYYMMDD-HHMMSS`).

The scripts do not manipulate `workspaces/` and do not copy task artifacts.

### Windows

At the toolkit root (or by providing another location):

```powershell
.\install\windows.ps1
.\install\windows.ps1 -ToolkitRoot "D:\Guilherme\ai"
```

To replace conflicting configuration while preserving a backup:

```powershell
.\install\windows.ps1 -Force
```

### Linux

```bash
chmod +x ./install/linux.sh
./install/linux.sh
./install/linux.sh --toolkit-root "/mnt/ssd/ai"
./install/linux.sh --force
```

#### Server without a clone (home server, VM)

Run as the user that runs the agents (not with `sudo`: everything is written under `$HOME`):

```bash
curl -fsSL https://raw.githubusercontent.com/guilhermag/ai/main/install/linux.sh | bash -s -- --tools claude
```

When the script runs outside a checkout (piped, or copied on its own), it clones the repository into `~/ai` (or `--toolkit-root`) and configures the machine. It requires `git` and `curl`. A toolkit already present in the target is reused **without** updating it, and a non-empty directory that is not a toolkit aborts the run. `--repo-url` points to another repository (for example, a fork).

`--tools` takes a comma-separated list of `antigravity`, `codex`, and `claude` (default: all three). It does not remove anything configured earlier. Pass the same list to doctor mode:

```bash
bash ~/ai/scripts/verify-toolkit.sh --doctor --tools claude
```

To update the server later, pull and re-run the script (the re-run links newly added skills):

```bash
git -C ~/ai pull --ff-only && ~/ai/install/linux.sh --tools claude
```

The script does not install the agent CLIs unless you pass `--server` (see "Server mode"). `resume-task` also needs `python3`. Git-ignored content, such as `workspaces/*/` and `config/orca-profiles.yaml`, does not come with the clone.

#### Server mode (`--server`)

`--server` prepares a headless server to use the whole toolkit. From a checkout, or from nothing:

```bash
./install/linux.sh --server
curl -fsSL https://raw.githubusercontent.com/guilhermag/ai/main/install/linux.sh | bash -s -- --server
```

After the normal bootstrap, without `sudo`, it:

1. installs the missing CLIs of the selected `--tools` with their official installers, and Ollama in `~/.local` from the official release (checksum verified; the CUDA libraries are skipped without an NVIDIA GPU). CLIs already present are not updated;
2. runs Ollama as a user service, listening only on `127.0.0.1:11434`. No model is downloaded. If something already serves that port, no service is created;
3. adds three rules to `permissions.allow` in `~/.gemini/antigravity-cli/settings.json`: read the toolkit, read `~/.gemini/ai-toolkit`, and write to the toolkit's `workspaces/`. Without them, `agy -p` cannot ask for permission and denies these files when started in another project;
4. runs `verify-toolkit.sh --server`.

It requires `git`, `curl`, `python3`, `tar`, and `zstd`. What only you can do appears as `[WARN]` with the command to run: the logins (`claude auth login`, `codex login --device-auth`, `agy login --no-browser`, `ollama signin`) and `sudo apt install bubblewrap` for the Codex sandbox. For Codex, first enable device code login in the ChatGPT security settings. Then check again:

```bash
bash scripts/verify-toolkit.sh --server
```

Known limit: shell commands in `agy -p` are still denied unless you add `command(...)` rules yourself. Its `auto` mode, which runs them in a sandbox, is unavailable while Ubuntu's AppArmor restricts unprivileged user namespaces for `agy`; server mode changes neither.

`verify-toolkit.sh --server` includes doctor mode and is read-only. It accepts the same `--tools` list. `config/orca-profiles.yaml` still has to be copied from another machine or created from the example.

### After the bootstrap

Restart Antigravity, Codex, and Claude Code if they were already open.

Perform a simple validation in each tool:

```text
1. confirm that the global rules were loaded;
2. confirm that the global skills are visible;
3. ask for the resolution of toolkit_root;
4. locate a test task through the Personal AI Toolkit.
```

The goal is that a new machine needs only:

```text
obtain the toolkit folder
→ run the operating system script
→ restart the agents
```

After editing the toolkit, validate the repository structure with `.\scripts\verify-toolkit.ps1` on Windows or `bash scripts/verify-toolkit.sh` on Linux and WSL. The scripts check essential files, template references, the single-line format of skill headers, `Do not:` lists in Guardrails, the exact five-guide layout and parity between `docs/en/` and `docs/pt-BR/`, the presence of all managed skill slugs in backticks in both `docs/en/artifacts-and-skills.md` and `docs/pt-BR/artifacts-and-skills.md` and the required index links in `README.md` and `docs/pt-BR/README.md`, symmetry of the executor instructions, parity of the shared commits/PRs, Personal AI Toolkit, and Program Authorization sections with `antigravity/GEMINI.md`, and line endings and script syntax. Check 6 also requires the shared `Program Authorization` section in the three instruction files. If an optional parser is unavailable, the output identifies the skipped check. Header validation (Checks 2 and 3) also rejects unquoted scalars containing `: ` (colon followed by a space) or ending in `:`; in those cases, wrap the value in quotes (`'...'` or `"..."`). In Checks 3 to 5 and in doctor mode, the scripts ignore external entries in `shared/skills/` (links/junctions) and the external `orca-cli` and `orchestration` skills, applying strict validation only to managed skills. Check 1's essential file list does not include `shared/contracts/orca-host-adapter.md`: the contract is optional, and the toolkit verification passes equally with or without Orca. Check 2 also requires `config/orca-profiles.example.yaml` and validates its schema (profiles, roles, modes, and allowed fields), validates the `templates.task_run` template, and validates `config/orca-profiles.yaml` when present; the profile files remain outside Check 1's essential file list, and verification passes equally when the optional file does not exist.

For an optional and **read-only** verification of the machine bootstrap, run `.\scripts\verify-toolkit.ps1 -Doctor` on Windows or `bash scripts/verify-toolkit.sh --doctor` on Linux and WSL. Doctor mode does not run by default (Checks 1–7 remain the same), validates the three `local.yaml` files, the global instruction links, the `~/.gemini/config/skills` directory link, the real directories and per-skill links of `~/.codex/skills` and `~/.claude/skills` (including the absence of pending links), ignores app-managed entries (`.system`, `hatch-pet`, `synced`), and accepts `-HomeDir` / `--home-dir` to point to another home directory. Failures are collected and reported at the end with `[FAIL]` (exit `1`); when `~/.claude/skills/synced/` contains outdated copies of the toolkit skills, the result is only a non-blocking `[WARN]` (exit `0`). In the managed skill validation, doctor mode also ignores external links and the `orca-cli` and `orchestration` skills, while maintaining the Antigravity directory link requirement and the per-skill links in `~/.codex/skills` and `~/.claude/skills`.

To also validate the deterministic state resolver after changing skills or templates, run `py -3 shared/skills/resume-task/task_status.py --self-test` on Windows (or `python3 shared/skills/resume-task/task_status.py --self-test` on Linux), confirming the 35 fixture cases.

### Homologating a new model / executor

Before adopting a new model or executor in the default flow, run this short script:

1. **Bootstrap and live reading (read-only):** confirm the executor's `local.yaml` resolution to `config/defaults.yaml` and the reading of live skills in `shared/skills/`, without editing files.
2. **Disciplined review (`review-approved-plan`):** review an existing `plan.md`, checking adherence to the current repository state, use of the `templates.plan_review` template, application of the Materiality Gate, and respect for the no-code-edit lock.
3. **Eliminatory gate test (`PLAN_NOT_READY`):** trigger `execute-approved-plan` in a task without a current `PLAN_APPROVED` and confirm the immediate stop with `PLAN_NOT_READY`, without changing files.
4. **Controlled execution and independent review:** execute a small task already `PLAN_APPROVED`, confirm that `execution.md` faithfully records the changes, and validate the diff independently in Antigravity with `review-task`.
5. **Program mode (gate and checkpoint):** validate `PROGRAM_NOT_READY` in a program without a current `PROGRAM_APPROVED` or without explicit user authorization, without changing files, and validate the per-phase checkpoint in a small program with isolated sub-agents.

A model that fails at any step must not be adopted in the default flow.

---

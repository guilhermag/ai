#!/usr/bin/env bash
set -euo pipefail

FORCE=0
SERVER=0
TOOLKIT_ROOT=""
TOOLS="antigravity,codex,claude"
REPO_URL="https://github.com/guilhermag/ai.git"

usage() {
  cat <<'EOF'
Usage:
  ./linux.sh [--toolkit-root /path/to/.ai] [--tools LIST] [--server] [--force]
  curl -fsSL <raw-url>/install/linux.sh | bash -s -- [options]

Options:
  --toolkit-root PATH  Explicit toolkit root. By default, uses the parent
                       directory of this install script. When the script runs
                       outside a checkout (piped or copied alone), this is where
                       the toolkit is cloned; default: ~/ai.
  --tools LIST         Comma-separated agents to configure. Default:
                       antigravity,codex,claude
  --server             Also prepare a server: install the missing agent CLIs and
                       Ollama under $HOME, run Ollama as a user service, and
                       allow the Antigravity CLI to use the toolkit headless.
  --repo-url URL       Repository to clone when running outside a checkout.
  --force              Back up conflicting existing files/links and replace them.
  -h, --help           Show this help.
EOF
}

log() {
  printf '[ai-toolkit] %s\n' "$1"
}

parse_args() {
while [[ $# -gt 0 ]]; do
  case "$1" in
    --tools|--repo-url)
      if [[ $# -lt 2 || -z "$2" ]]; then
        echo "Missing value for $1" >&2
        usage >&2
        exit 2
      fi
      if [[ "$1" == --tools ]]; then TOOLS="$2"; else REPO_URL="$2"; fi
      shift 2
      ;;
    --toolkit-root)
      if [[ $# -lt 2 ]]; then
        echo "Missing value for --toolkit-root" >&2
        usage >&2
        exit 2
      fi
      TOOLKIT_ROOT="$2"
      shift 2
      ;;
    --server)
      SERVER=1
      shift
      ;;
    --force)
      FORCE=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown argument: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

local tool
local -a selected
IFS=',' read -r -a selected <<< "$TOOLS"
for tool in "${selected[@]}"; do
  case "$tool" in
    antigravity|codex|claude) ;;
    *)
      echo "Unknown tool in --tools: '$tool' (expected antigravity, codex, claude)" >&2
      exit 2
      ;;
  esac
done
}

has_tool() {
  [[ ",$TOOLS," == *",$1,"* ]]
}

required=(
  "config/defaults.yaml"
  "antigravity/GEMINI.md"
  "codex/instructions/AGENTS.md"
  "claude/instructions/CLAUDE.md"
  "shared/skills"
)

is_toolkit() {
  local relative
  for relative in "${required[@]}"; do
    [[ -e "$1/$relative" ]] || return 1
  done
}

resolve_toolkit_root() {
  # BASH_SOURCE is empty when the script is piped into bash.
  local source="${BASH_SOURCE[0]:-}"
  local checkout=""
  if [[ -n "$source" && -f "$source" ]]; then
    checkout="$(cd -- "$(dirname -- "$source")/.." && pwd -P)"
    [[ -f "$checkout/config/defaults.yaml" ]] || checkout=""
  fi

  if [[ -n "$checkout" ]]; then
    TOOLKIT_ROOT="$(cd -- "${TOOLKIT_ROOT:-$checkout}" && pwd -P)"
  else
    clone_toolkit "${TOOLKIT_ROOT:-$HOME/ai}"
  fi

  local relative
  for relative in "${required[@]}"; do
    if [[ ! -e "$TOOLKIT_ROOT/$relative" ]]; then
      echo "Required toolkit resource not found: $TOOLKIT_ROOT/$relative" >&2
      exit 1
    fi
  done
}

clone_toolkit() {
  local dir="$1"

  if is_toolkit "$dir"; then
    log "Using existing toolkit (not updated). To update: git -C \"$dir\" pull --ff-only"
  else
    if [[ -e "$dir" && ( ! -d "$dir" || -n "$(ls -A -- "$dir")" ) ]]; then
      echo "Target exists and is not a toolkit checkout: $dir" >&2
      exit 1
    fi
    if ! command -v git >/dev/null; then
      echo "git is required to clone the toolkit. Install it and re-run." >&2
      exit 1
    fi
    log "Cloning $REPO_URL into $dir"
    git clone -- "$REPO_URL" "$dir"
  fi

  TOOLKIT_ROOT="$(cd -- "$dir" && pwd -P)"
}

backup_existing() {
  local path="$1"
  local stamp
  stamp="$(date +%Y%m%d-%H%M%S)"
  local backup="${path}.ai-toolkit-backup-${stamp}"
  mv -- "$path" "$backup"
  log "Existing path moved to: $backup"
}

ensure_link() {
  local path="$1"
  local target="$2"

  mkdir -p -- "$(dirname -- "$path")"

  if [[ -L "$path" ]]; then
    local current
    current="$(readlink "$path")"

    if [[ "$current" == "$target" ]]; then
      log "Link already configured: $path"
      return
    fi

    if [[ "$FORCE" -ne 1 ]]; then
      echo "Link already exists with a different target: $path -> $current" >&2
      echo "Re-run with --force to remove and replace it." >&2
      exit 1
    fi

    rm -- "$path"
    log "Removed stale link: $path"
  elif [[ -e "$path" ]]; then
    if [[ "$FORCE" -ne 1 ]]; then
      echo "Path already exists and is not the expected managed link: $path" >&2
      echo "Re-run with --force to back it up and replace it." >&2
      exit 1
    fi

    backup_existing "$path"
  fi

  ln -s -- "$target" "$path"
  log "Created symlink: $path -> $target"
}

is_managed_skill() {
  local skill="${1%/}"
  local name
  name="$(basename -- "$skill")"

  # Skip external links (e.g. Orca-injected skills via ~/.gemini/config/skills) and known Orca skills.
  [[ -d "$skill" && ! -L "$skill" ]] || return 1
  case "$name" in
    orca-cli|orchestration) return 1 ;;
  esac
}

ensure_skill_links() {
  local skills_dir="$1"
  local source_dir="$2"

  # The skills dir is owned by the agent app (.system, plugins, ...), so link each skill individually.
  if [[ -L "$skills_dir" ]]; then
    if [[ "$FORCE" -ne 1 ]]; then
      echo "Skills path is a link: $skills_dir. Re-run with --force to replace it with a real directory." >&2
      exit 1
    fi
    rm -- "$skills_dir"
  fi
  mkdir -p -- "$skills_dir"

  # Prune dangling links left by skills that were renamed/removed or by a moved toolkit.
  local entry
  for entry in "$skills_dir"/*; do
    if [[ -L "$entry" && ! -e "$entry" ]]; then
      rm -- "$entry"
      log "Removed dangling skill link: $entry"
    fi
  done

  local skill
  for skill in "$source_dir"/*/; do
    skill="${skill%/}"
    is_managed_skill "$skill" || continue
    ensure_link "$skills_dir/$(basename -- "$skill")" "$skill"
  done
}

write_local_yaml() {
  local path="$1"
  local expected
  expected="toolkit_root: \"$TOOLKIT_ROOT\""

  mkdir -p -- "$(dirname -- "$path")"

  if [[ -f "$path" ]]; then
    local current
    current="$(cat "$path")"

    if [[ "$current" == "$expected" ]]; then
      log "Bootstrap already configured: $path"
      return
    fi

    if [[ "$FORCE" -ne 1 ]]; then
      echo "Bootstrap file already exists with different content: $path" >&2
      echo "Re-run with --force to back it up and replace it." >&2
      exit 1
    fi

    backup_existing "$path"
  elif [[ -e "$path" ]]; then
    if [[ "$FORCE" -ne 1 ]]; then
      echo "Bootstrap path exists and is not a regular file: $path" >&2
      exit 1
    fi
    backup_existing "$path"
  fi

  printf 'toolkit_root: "%s"\n' "$TOOLKIT_ROOT" > "$path"
  log "Wrote bootstrap: $path"
}

main() {
  parse_args "$@"
  resolve_toolkit_root

  log "Toolkit root: $TOOLKIT_ROOT"
  log "Tools: $TOOLS"

  local skills_source="$TOOLKIT_ROOT/shared/skills"
  local -a checks=("$TOOLKIT_ROOT/config/defaults.yaml")
  local -a skill_dirs=()

  if has_tool antigravity; then
    write_local_yaml "$HOME/.gemini/ai-toolkit/local.yaml"
    ensure_link "$HOME/.gemini/GEMINI.md" "$TOOLKIT_ROOT/antigravity/GEMINI.md"
    ensure_link "$HOME/.gemini/config/skills" "$skills_source"
    checks+=(
      "$HOME/.gemini/GEMINI.md"
      "$HOME/.gemini/config/skills"
      "$HOME/.gemini/ai-toolkit/local.yaml"
    )
    skill_dirs+=("$HOME/.gemini/config/skills")
  fi

  if has_tool codex; then
    write_local_yaml "$HOME/.codex/ai-toolkit/local.yaml"
    ensure_link "$HOME/.codex/AGENTS.md" "$TOOLKIT_ROOT/codex/instructions/AGENTS.md"
    ensure_skill_links "$HOME/.codex/skills" "$skills_source"
    checks+=(
      "$HOME/.codex/AGENTS.md"
      "$HOME/.codex/skills"
      "$HOME/.codex/ai-toolkit/local.yaml"
    )
    skill_dirs+=("$HOME/.codex/skills")
  fi

  if has_tool claude; then
    write_local_yaml "$HOME/.claude/ai-toolkit/local.yaml"
    ensure_link "$HOME/.claude/CLAUDE.md" "$TOOLKIT_ROOT/claude/instructions/CLAUDE.md"
    ensure_skill_links "$HOME/.claude/skills" "$skills_source"
    checks+=(
      "$HOME/.claude/CLAUDE.md"
      "$HOME/.claude/skills"
      "$HOME/.claude/ai-toolkit/local.yaml"
    )
    skill_dirs+=("$HOME/.claude/skills")
  fi

  log "Validation"

  local check skill name dir
  for check in "${checks[@]}"; do
    if [[ ! -e "$check" ]]; then
      echo "Bootstrap validation failed: $check" >&2
      exit 1
    fi
    log "OK: $check"
  done

  for skill in "$skills_source"/*/; do
    skill="${skill%/}"
    is_managed_skill "$skill" || continue
    name="$(basename -- "$skill")"
    for dir in "${skill_dirs[@]}"; do
      if [[ ! -d "$dir/$name" ]]; then
        echo "Bootstrap validation failed: $dir/$name" >&2
        exit 1
      fi
      log "OK: $dir/$name"
    done
  done

  printf '\nAI Toolkit bootstrap completed successfully.\n'
  printf 'Restart the configured agents (%s) if they were already open.\n' "$TOOLS"

  # After the links: agy would otherwise create a real ~/.gemini/config/skills.
  if [[ "$SERVER" -eq 1 ]]; then
    local server_script="$TOOLKIT_ROOT/install/linux-server.sh"
    if [[ ! -f "$server_script" ]]; then
      echo "Server mode not found: $server_script. Update the toolkit: git -C \"$TOOLKIT_ROOT\" pull --ff-only" >&2
      exit 1
    fi
    bash "$server_script" --toolkit-root "$TOOLKIT_ROOT" --tools "$TOOLS"
  fi
}

# Keep this as the last line: a truncated download must not execute anything.
main "$@"

#!/usr/bin/env bash
set -euo pipefail

FORCE=0
TOOLKIT_ROOT=""

usage() {
  cat <<'EOF'
Usage:
  ./linux.sh [--toolkit-root /path/to/.ai] [--force]

Options:
  --toolkit-root PATH  Explicit toolkit root. By default, uses the parent
                       directory of this install script.
  --force              Back up conflicting existing files/links and replace them.
  -h, --help           Show this help.
EOF
}

log() {
  printf '[ai-toolkit] %s\n' "$1"
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --toolkit-root)
      if [[ $# -lt 2 ]]; then
        echo "Missing value for --toolkit-root" >&2
        usage >&2
        exit 2
      fi
      TOOLKIT_ROOT="$2"
      shift 2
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

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"

if [[ -n "$TOOLKIT_ROOT" ]]; then
  TOOLKIT_ROOT="$(cd -- "$TOOLKIT_ROOT" && pwd -P)"
else
  TOOLKIT_ROOT="$(cd -- "$SCRIPT_DIR/.." && pwd -P)"
fi

required=(
  "config/defaults.yaml"
  "antigravity/GEMINI.md"
  "codex/instructions/AGENTS.md"
  "claude/instructions/CLAUDE.md"
  "shared/skills"
)

for relative in "${required[@]}"; do
  if [[ ! -e "$TOOLKIT_ROOT/$relative" ]]; then
    echo "Required toolkit resource not found: $TOOLKIT_ROOT/$relative" >&2
    exit 1
  fi
done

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

log "Toolkit root: $TOOLKIT_ROOT"

write_local_yaml "$HOME/.gemini/config/ai-toolkit/local.yaml"
write_local_yaml "$HOME/.codex/ai-toolkit/local.yaml"
write_local_yaml "$HOME/.claude/ai-toolkit/local.yaml"

ensure_link "$HOME/.gemini/GEMINI.md" \
  "$TOOLKIT_ROOT/antigravity/GEMINI.md"

ensure_link "$HOME/.gemini/config/skills" \
  "$TOOLKIT_ROOT/shared/skills"

ensure_link "$HOME/.codex/AGENTS.md" \
  "$TOOLKIT_ROOT/codex/instructions/AGENTS.md"

ensure_skill_links "$HOME/.codex/skills" \
  "$TOOLKIT_ROOT/shared/skills"

ensure_link "$HOME/.claude/CLAUDE.md" \
  "$TOOLKIT_ROOT/claude/instructions/CLAUDE.md"

ensure_skill_links "$HOME/.claude/skills" \
  "$TOOLKIT_ROOT/shared/skills"

log "Validation"

checks=(
  "$HOME/.gemini/GEMINI.md"
  "$HOME/.gemini/config/skills"
  "$HOME/.gemini/config/ai-toolkit/local.yaml"
  "$HOME/.codex/AGENTS.md"
  "$HOME/.codex/skills"
  "$HOME/.codex/ai-toolkit/local.yaml"
  "$HOME/.claude/CLAUDE.md"
  "$HOME/.claude/skills"
  "$HOME/.claude/ai-toolkit/local.yaml"
  "$TOOLKIT_ROOT/config/defaults.yaml"
)

for check in "${checks[@]}"; do
  if [[ ! -e "$check" ]]; then
    echo "Bootstrap validation failed: $check" >&2
    exit 1
  fi
  log "OK: $check"
done

skill_checks=()
for skill in "$TOOLKIT_ROOT/shared/skills"/*/; do
  skill="${skill%/}"
  is_managed_skill "$skill" || continue
  name="$(basename -- "$skill")"
  skill_checks+=(
    "$HOME/.gemini/config/skills/$name"
    "$HOME/.codex/skills/$name"
    "$HOME/.claude/skills/$name"
  )
done

for check in "${skill_checks[@]}"; do
  if [[ ! -d "$check" ]]; then
    echo "Bootstrap validation failed: $check" >&2
    exit 1
  fi
  log "OK: $check"
done

printf '\nAI Toolkit bootstrap completed successfully.\n'
printf 'Restart Antigravity, Codex and Claude Code if they were already open.\n'

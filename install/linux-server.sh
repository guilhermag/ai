#!/usr/bin/env bash
# Server mode of install/linux.sh (--server). Runs after the toolkit bootstrap:
# installs the missing agent CLIs and Ollama under $HOME (no sudo), runs Ollama
# as a user service, and lets the Antigravity CLI use the toolkit headless.
set -euo pipefail

TOOLKIT_ROOT=""
TOOLS="antigravity,codex,claude"
OLLAMA_URL="https://github.com/ollama/ollama/releases/latest/download"
OLLAMA_API="http://127.0.0.1:11434/api/version"
BIN_DIR="$HOME/.local/bin"
WORK_DIR=""

log() { printf '[ai-toolkit] %s\n' "$1"; }
die() { printf '[ai-toolkit] %s\n' "$1" >&2; exit 1; }

while [[ $# -gt 0 ]]; do
  [[ $# -ge 2 && -n "$2" ]] || die "Missing value for $1"
  case "$1" in
    --toolkit-root) TOOLKIT_ROOT="$2" ;;
    --tools) TOOLS="$2" ;;
    *) die "Unknown argument: $1" ;;
  esac
  shift 2
done

has_tool() { [[ ",$TOOLS," == *",$1,"* ]]; }

check_prerequisites() {
  [[ -f "$TOOLKIT_ROOT/config/defaults.yaml" ]] || die "Not a toolkit root: '$TOOLKIT_ROOT'"
  [[ "$EUID" -ne 0 ]] || die "Run server mode as the user that runs the agents, not as root."

  local command missing=()
  for command in curl python3 tar zstd sha256sum; do
    command -v "$command" >/dev/null || missing+=("$command")
  done
  [[ "${#missing[@]}" -eq 0 ]] || die "Missing commands: ${missing[*]}. Install them and re-run."
}

# Download first, run after: a truncated download must not execute anything.
install_cli() {
  local command="$1" url="$2" shell="$3"
  if command -v "$command" >/dev/null; then
    log "CLI already installed: $command"
    return
  fi
  log "Installing $command from $url"
  curl -fsSL -o "$WORK_DIR/$command.sh" "$url"
  CODEX_NON_INTERACTIVE=1 "$shell" "$WORK_DIR/$command.sh" </dev/null
  command -v "$command" >/dev/null || die "$command is still not on PATH after its installer"
}

install_ollama() {
  if command -v ollama >/dev/null; then
    log "CLI already installed: ollama"
    return
  fi

  local arch archive
  case "$(uname -m)" in
    x86_64) arch=amd64 ;;
    aarch64) arch=arm64 ;;
    *) die "Unsupported architecture for Ollama: $(uname -m)" ;;
  esac
  archive="ollama-linux-$arch.tar.zst"

  log "Downloading $archive (large file)"
  curl -fsSL -o "$WORK_DIR/sha256sum.txt" "$OLLAMA_URL/sha256sum.txt"
  curl -fsSL -o "$WORK_DIR/$archive" "$OLLAMA_URL/$archive"
  (cd -- "$WORK_DIR" && grep -F "/$archive" sha256sum.txt | sha256sum -c -) || die "Checksum mismatch: $archive"

  # The CUDA libraries are most of the size and useless without an NVIDIA GPU.
  local -a exclude=()
  [[ -e /proc/driver/nvidia/version ]] || exclude=(--exclude='*cuda_*')
  mkdir -p -- "$HOME/.local"
  tar --zstd -xf "$WORK_DIR/$archive" -C "$HOME/.local" "${exclude[@]}"
  rm -- "$WORK_DIR/$archive"
  command -v ollama >/dev/null || die "ollama is still not on PATH after extraction"
}

setup_ollama_service() {
  local unit="$HOME/.config/systemd/user/ollama.service"
  export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"

  if [[ -e "$unit" ]]; then
    log "Ollama service already configured: $unit"
  elif curl -fsS -m 5 "$OLLAMA_API" >/dev/null 2>&1; then
    log "Ollama is already served by something else on 127.0.0.1:11434; no service created"
    return
  else
    mkdir -p -- "$(dirname -- "$unit")"
    cat > "$unit" <<UNIT
[Unit]
Description=Ollama (user service)

[Service]
ExecStart="$(command -v ollama)" serve
Environment=OLLAMA_HOST=127.0.0.1:11434
Restart=on-failure
RestartSec=5

[Install]
WantedBy=default.target
UNIT
    log "Wrote service: $unit"
  fi

  systemctl --user daemon-reload || die "systemctl --user is unavailable. Log in directly as $USER (not through su) and re-run."
  systemctl --user enable --now ollama.service

  # Without linger, the service stops when the last session closes. May need sudo;
  # the final verification reports it.
  loginctl --no-ask-password enable-linger 2>/dev/null || true

  local _
  for _ in {1..20}; do
    curl -fsS -m 2 "$OLLAMA_API" >/dev/null 2>&1 && return
    sleep 0.5
  done
  die "Ollama did not answer. See: journalctl --user -u ollama"
}

# Headless `agy -p` cannot ask for permission, so anything outside the current
# project is denied unless allowed here. Keep the rules limited to the toolkit.
allow_antigravity() {
  python3 - "$HOME/.gemini/antigravity-cli/settings.json" \
    "read_file($TOOLKIT_ROOT)" \
    "read_file($HOME/.gemini/ai-toolkit)" \
    "write_file($TOOLKIT_ROOT/workspaces)" <<'PY'
import json, os, sys

path, rules = sys.argv[1], sys.argv[2:]
settings = {}
if os.path.exists(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    try:
        settings = json.loads(text) if text.strip() else {}
        allow = settings.setdefault("permissions", {}).setdefault("allow", [])
        if not isinstance(allow, list):
            raise ValueError("permissions.allow is not a list")
    except (ValueError, AttributeError) as error:
        sys.exit(f"[ai-toolkit] Cannot edit {path}: {error}")
allow = settings.setdefault("permissions", {}).setdefault("allow", [])
missing = [rule for rule in rules if rule not in allow]
if not missing:
    print(f"[ai-toolkit] Antigravity permissions already configured: {path}")
    sys.exit()
allow.extend(missing)
os.makedirs(os.path.dirname(path), exist_ok=True)
target = os.path.realpath(path)
with open(os.open(target + ".tmp", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf-8") as f:
    json.dump(settings, f, indent=2, ensure_ascii=False)
    f.write("\n")
os.replace(target + ".tmp", target)
for rule in missing:
    print(f"[ai-toolkit] Allowed in Antigravity: {rule}")
PY
}

main() {
  check_prerequisites
  export PATH="$BIN_DIR:$PATH"

  # Not /tmp: it is often a small tmpfs.
  local cache="${XDG_CACHE_HOME:-$HOME/.cache}"
  mkdir -p -- "$cache"
  WORK_DIR="$(mktemp -d "$cache/ai-toolkit.XXXXXX")"
  trap 'rm -rf -- "$WORK_DIR"' EXIT

  if has_tool claude; then install_cli claude https://claude.ai/install.sh bash; fi
  if has_tool codex; then install_cli codex https://chatgpt.com/codex/install.sh sh; fi
  if has_tool antigravity; then
    install_cli agy https://antigravity.google/cli/install.sh bash
    allow_antigravity
  fi
  install_ollama
  setup_ollama_service

  log "Server verification ([WARN] lines are steps left for you)"
  bash "$TOOLKIT_ROOT/scripts/verify-toolkit.sh" --server --tools "$TOOLS"
}

main

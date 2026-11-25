#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C

check=1
fail() { printf '[CHECK %s] [FAIL] %s\n' "$check" "$*" >&2; exit 1; }
ok() { printf '[CHECK %s] [OK] %s\n' "$check" "$*"; }

case $# in
  0) root="$(dirname -- "${BASH_SOURCE[0]}")/.." ;;
  2) [[ "$1" == --toolkit-root && -n "$2" ]] || fail 'Usage: verify-toolkit.sh [--toolkit-root PATH]'; root="$2" ;;
  *) fail 'Usage: verify-toolkit.sh [--toolkit-root PATH]' ;;
esac
cd -- "$root" || fail "Cannot open toolkit root: $root"
root="$(pwd -P)"

for file in config/defaults.yaml shared/contracts/antigravity-codex-handoff.md \
  antigravity/GEMINI.md codex/instructions/AGENTS.md claude/instructions/CLAUDE.md README.md .gitattributes; do
  [[ -f "$file" ]] || fail "Missing file: $file"
done
ok 'Essential files'

# Read only the toolkit's supported single-line scalar mappings.
read_mapping() {
  awk -v mode="$1" -v slug="$2" '
    function invalid(message) { print FILENAME ":" FNR ": " message > "/dev/stderr"; failed=1; exit 1 }
    function trim(s) { sub(/^[[:space:]]+/, "", s); sub(/[[:space:]]+$/, "", s); return s }
    { sub(/\r$/, "") }
    mode == "skill" && FNR == 1 {
      if ($0 != "---") invalid("missing frontmatter opener")
      next
    }
    mode == "skill" && $0 == "---" { closed=1; exit }
    mode == "templates" && /^templates:[[:space:]]*$/ {
      if (started) invalid("duplicate templates section")
      started=1; next
    }
    mode == "templates" && !started { next }
    /^[[:space:]]*(#|$)/ { next }
    mode == "templates" && /^[^[:space:]]/ { exit }
    {
      if (mode == "templates") {
        if ($0 !~ /^  [a-zA-Z0-9_]+:/) invalid("invalid template entry")
      } else if ($0 !~ /^[a-zA-Z0-9_-]+:/) invalid("invalid frontmatter entry")
      colon=index($0, ":")
      key=trim(substr($0, 1, colon-1))
      if (key in seen) invalid("duplicate key: " key)
      seen[key]=1; count++
      value=trim(substr($0, colon+1))
      first=substr(value,1,1); last=substr(value,length(value),1)
      if (first == "\"" || first == sprintf("%c",39)) {
        if (length(value)<2 || first != last) invalid("unbalanced scalar quotes")
        value=substr(value,2,length(value)-2)
      } else if (last == "\"" || last == sprintf("%c",39) ||
                 value ~ /^([|>\[\{\]&*!]|-[[:space:]])/) invalid("unsupported scalar")
      if (mode == "templates") {
        if (trim(value) == "") invalid("empty template path")
        print value
      } else {
        if (key == "name" && value != slug) invalid("name must match directory " slug)
        if (key == "description" && trim(value) == "") invalid("empty description")
      }
    }
    END {
      if (failed) exit 1
      if (mode == "templates" && !count) invalid("missing or empty templates section")
      if (mode == "skill" && (!closed || !("name" in seen) || !("description" in seen))) invalid("incomplete frontmatter")
    }
  ' "$3"
}

check=2
paths="$(read_mapping templates '' config/defaults.yaml)" || fail 'Invalid templates mapping'
while IFS= read -r path; do
  [[ "$path" != /* && "$path" != *\\* && "$path" != *:* ]] || fail "Expected repository-relative template path: $path"
  normalized="$(realpath -ms -- "$path")" || fail "Cannot normalize template: $path"
  resolved="$(realpath -e -- "$normalized")" || fail "Cannot resolve template: $path"
  [[ "$normalized" == "${root%/}/"* && "$resolved" == "$normalized" && -f "$resolved" ]] ||
    fail "Expected a regular template file inside the toolkit, without links: $path"
done <<< "$paths"
ok 'Template files'

check=3
shopt -s nullglob dotglob
skills=()
for directory in antigravity/skills shared/skills; do
  count=0
  for skill in "$directory"/*/; do
    [[ -d "$skill" ]] || continue
    skill="${skill%/}"
    file="$skill/SKILL.md"
    [[ -f "$file" ]] || fail "Missing file: $file"
    read_mapping skill "${skill##*/}" "$file" || fail "Invalid frontmatter: $file"
    skills+=("$skill")
    count=$((count + 1))
  done
  ((count > 0)) || fail "No skills found in $directory"
done
ok "Frontmatter (${#skills[@]} skills)"

check=4
for skill in "${skills[@]}"; do
  awk '
    { sub(/\r$/, "") }
    /^##[[:space:]]/ { guard=($0 ~ /^## Guardrails[[:space:]]*$/); list=0; next }
    !guard { next }
    /^[[:space:]]*Do not:[[:space:]]*$/ { list=1; next }
    !list || /^[[:space:]]*$/ { next }
    /^-[[:space:]]+/ {
      if (tolower($0) ~ /^-[[:space:]]+(do not|always)[[:space:]]/) exit 1
      next
    }
    /^[[:space:]]+/ { next }
    { list=0 }
  ' "$skill/SKILL.md" || fail "Inverted Guardrails bullet: $skill/SKILL.md"
done
ok 'Guardrails'

check=5
for skill in "${skills[@]}"; do
  grep -Fq -- "$(printf '\140%s\140' "${skill##*/}")" README.md || fail "Missing README slug: ${skill##*/}"
done
ok 'README skill slugs'

check=6
# Preserve trailing newlines through command substitution.
codex="$(sed -e 's/\r$//' -e 's|\.codex/ai-toolkit/local\.yaml|<LOCAL_YAML>|g' codex/instructions/AGENTS.md && printf .)" || fail 'Cannot read AGENTS.md'
claude="$(sed -e 's/\r$//' -e 's|\.claude/ai-toolkit/local\.yaml|<LOCAL_YAML>|g' claude/instructions/CLAUDE.md && printf .)" || fail 'Cannot read CLAUDE.md'
[[ "$codex" == "$claude" ]] || fail 'AGENTS.md and CLAUDE.md differ beyond the local.yaml path'
read_shared_section() {
  sed -e 's/\r$//' -e "s|$2|<LOCAL_YAML>|g" "$1" |
    awk -v heading="## $3" '
      /^## / { active=($0 == heading); if (active) count++ }
      active { print }
      END {
        if (count != 1) {
          print "Expected exactly one section: " heading > "/dev/stderr"
          exit 1
        }
      }
    '
}
for heading in 'Git Commits and Pull Requests' 'Personal AI Toolkit'; do
  codex_section="$(read_shared_section codex/instructions/AGENTS.md '\.codex/ai-toolkit/local\.yaml' "$heading")" || fail "Cannot extract '$heading' from AGENTS.md"
  claude_section="$(read_shared_section claude/instructions/CLAUDE.md '\.claude/ai-toolkit/local\.yaml' "$heading")" || fail "Cannot extract '$heading' from CLAUDE.md"
  gemini_section="$(read_shared_section antigravity/GEMINI.md '\.gemini/config/ai-toolkit/local\.yaml' "$heading")" || fail "Cannot extract '$heading' from GEMINI.md"
  [[ "$codex_section" == "$claude_section" && "$codex_section" == "$gemini_section" ]] ||
    fail "Shared section '$heading' differs between GEMINI.md, AGENTS.md and CLAUDE.md"
done
ok 'Executor symmetry and shared Antigravity sections'

check=7
grep -Eq $'^\\*\\.sh text eol=lf\r?$' .gitattributes || fail 'Missing *.sh text eol=lf rule'
shopt -s globstar
for file in install/**/*.sh scripts/**/*.sh; do
  [[ -f "$file" ]] || continue
  if grep -q $'\r' "$file"; then fail "CR byte in $file"; fi
  bash -n < "$file" || fail "Bash syntax: $file"
done
parser=''
if command -v pwsh >/dev/null; then
  parser=pwsh
elif command -v powershell.exe >/dev/null; then
  parser=powershell.exe
fi
if [[ -n "$parser" ]]; then
  printf '[CHECK 7] PowerShell parser: %s (stdin)\n' "$parser"
  for file in install/**/*.ps1 scripts/**/*.ps1; do
    [[ -f "$file" ]] || continue
    "$parser" -NoProfile -NonInteractive -Command '
      [Console]::InputEncoding = [System.Text.Encoding]::UTF8
      $tokens = $errors = $null
      [void][System.Management.Automation.Language.Parser]::ParseInput([Console]::In.ReadToEnd(), [ref]$tokens, [ref]$errors)
      if ($errors.Count) { $errors | ForEach-Object { [Console]::Error.WriteLine($_.Message) }; exit 1 }
      exit 0
    ' < "$file" || fail "PowerShell syntax: $file"
  done
else
  printf '[CHECK 7] [SKIP] PowerShell parser unavailable\n'
fi
ok 'Script line endings and available syntax checks'

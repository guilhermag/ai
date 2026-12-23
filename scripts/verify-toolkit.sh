#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C

check=1
fail() { printf '[CHECK %s] [FAIL] %s\n' "$check" "$*" >&2; exit 1; }
ok() { printf '[CHECK %s] [OK] %s\n' "$check" "$*"; }

root=''
doctor=0
server=0
tools='antigravity,codex,claude'
home_dir="${HOME:-}"
orig_pwd="$(pwd -P)"
while [[ $# -gt 0 ]]; do
  case "$1" in
    --toolkit-root)
      [[ $# -ge 2 && -n "$2" ]] || fail 'Usage: verify-toolkit.sh [--toolkit-root PATH] [--doctor] [--server] [--home-dir PATH] [--tools LIST]'
      root="$2"; shift 2 ;;
    --doctor)
      doctor=1; shift ;;
    --server)
      doctor=1; server=1; shift ;;
    --home-dir)
      [[ $# -ge 2 && -n "$2" ]] || fail 'Usage: verify-toolkit.sh [--toolkit-root PATH] [--doctor] [--server] [--home-dir PATH] [--tools LIST]'
      home_dir="$2"; shift 2 ;;
    --tools)
      [[ $# -ge 2 && ",$2," =~ ^,((antigravity|codex|claude),)+$ ]] || fail '--tools expects a comma-separated list of: antigravity, codex, claude'
      tools="$2"; shift 2 ;;
    *)
      fail 'Usage: verify-toolkit.sh [--toolkit-root PATH] [--doctor] [--server] [--home-dir PATH] [--tools LIST]' ;;
  esac
done
[[ -n "$root" ]] || root="$(dirname -- "${BASH_SOURCE[0]}")/.."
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
                 value ~ /^([|>\[\{\]&*!]|-[[:space:]])/) {
        invalid("unsupported scalar")
      } else if (value ~ /:[[:space:]]|:$/) {
        invalid("unquoted colon in scalar (wrap value in quotes)")
      }
      if (mode == "templates") {
        if (trim(value) == "") invalid("empty template path")
        print value
      } else {
        if (key == "name" && value != slug) invalid("name must match directory " slug)
        if (key == "description" && trim(value) == "") invalid("empty description")
        if (mode == "local" && key == "toolkit_root") {
          if (trim(value) == "") invalid("empty toolkit_root")
          print value
        }
      }
    }
    END {
      if (failed) exit 1
      if (mode == "templates" && !count) invalid("missing or empty templates section")
      if (mode == "skill" && (!closed || !("name" in seen) || !("description" in seen))) invalid("incomplete frontmatter")
      if (mode == "local" && !("toolkit_root" in seen)) invalid("missing toolkit_root")
    }
  ' "$3"
}

# Validate the constrained nested YAML used by config/orca-profiles*.yaml.
validate_orca_profiles() {
  local file="$1" complete="$2"
  awk -v complete="$complete" -v label="$file" '
    function invalid(message) { print label ":" FNR ": " message > "/dev/stderr"; failed=1; exit 1 }
    function trim(s) { sub(/^[[:space:]]+/, "", s); sub(/[[:space:]]+$/, "", s); return s }
    function scalar(value, key,   first, last) {
      first = substr(value, 1, 1)
      last = substr(value, length(value), 1)
      if (first == "\"" || first == sprintf("%c", 39)) {
        if (length(value) < 2 || first != last) invalid("unbalanced scalar quotes: " key)
        value = substr(value, 2, length(value) - 2)
      } else if (last == "\"" || last == sprintf("%c", 39) || value ~ /^([|>\[\{\]&*!]|-[[:space:]])/) {
        invalid("unsupported scalar: " key)
      } else if (value ~ /:[[:space:]]|:$/) {
        invalid("unquoted colon in scalar (wrap value in quotes): " key)
      }
      if (length(value) == 0) invalid("empty scalar: " key)
      return value
    }
    { sub(/\r$/, "") }
    /^[[:space:]]*(#|$)/ { next }
    {
      if (index($0, "\t") > 0) invalid("tab indentation is not allowed")
      indent = 0
      if (match($0, /^ */) > 0) indent = RLENGTH
      content = substr($0, indent + 1)
      colon = index(content, ":")
      if (colon < 2) invalid("missing key or : separator")
      key = trim(substr(content, 1, colon - 1))
      value = trim(substr(content, colon + 1))
      if (key !~ /^[A-Za-z0-9_-]+$/) invalid("invalid key: " key)
      if (indent == 0) {
        if (key != "profiles" || value != "") invalid("expected profiles: at the top level")
        if (section) invalid("duplicate profiles section")
        section = 1
      } else if (indent == 2) {
        if (!section) invalid("profile outside the profiles section")
        if (value != "") invalid("profile " key " must not have a scalar value")
        if (complete == 1 && key !~ /^(barato|default|critico)$/) invalid("unknown profile: " key)
        if (key in seenp) invalid("duplicate profile: " key)
        seenp[key] = 1
        pcount[key] = 0
        nprofiles++
        curp = key
        curr = ""
      } else if (indent == 4) {
        if (curp == "") invalid("role outside a profile")
        if (value != "") invalid("role " key " must not have a scalar value")
        if (key !~ /^(planner|plan_review|execution|impl_review)$/) invalid("unknown role: " key)
        rk = curp SUBSEP key
        if (rk in seenr) invalid("duplicate role: " key)
        seenr[rk] = 1
        rcount[rk] = 0
        pcount[curp]++
        curr = key
      } else if (indent == 6) {
        if (curr == "") invalid("field outside a role")
        if (key !~ /^(mode|agent|model|effort|command)$/) invalid("unknown field: " key)
        fk = curp SUBSEP curr SUBSEP key
        if (fk in fval) invalid("duplicate field: " key)
        fval[fk] = scalar(value, key)
        rcount[curp SUBSEP curr]++
      } else {
        invalid("invalid indentation")
      }
    }
    END {
      if (failed) exit 1
      if (!section) invalid("missing profiles section")
      if (nprofiles == 0) invalid("missing or empty profiles")
      for (p in seenp) {
        if (pcount[p] == 0) invalid("profile " p " has no roles")
      }
      for (rk in seenr) {
        split(rk, parts, SUBSEP)
        prof = parts[1]
        role = parts[2]
        where = "profile " prof ", role " role
        if (rcount[rk] == 0) invalid(where ": no fields")
        mkey = rk SUBSEP "mode"
        if (!(mkey in fval)) invalid(where ": missing mode")
        mode = fval[mkey]
        if (mode != "orca" && mode != "command" && mode != "manual") invalid(where ": unsupported mode: " mode)
        if (mode == "orca") {
          if (!((rk SUBSEP "agent") in fval)) invalid(where ": mode orca requires agent")
          if ((rk SUBSEP "command") in fval) invalid(where ": mode orca forbids command")
          if (((rk SUBSEP "effort") in fval) && !((rk SUBSEP "model") in fval)) invalid(where ": effort requires model")
        } else if (mode == "command") {
          if (!((rk SUBSEP "command") in fval)) invalid(where ": mode command requires command")
          if (((rk SUBSEP "agent") in fval) || ((rk SUBSEP "model") in fval) || ((rk SUBSEP "effort") in fval)) invalid(where ": mode command forbids agent, model, or effort")
        } else {
          if (((rk SUBSEP "agent") in fval) || ((rk SUBSEP "model") in fval) || ((rk SUBSEP "effort") in fval) || ((rk SUBSEP "command") in fval)) invalid(where ": mode manual forbids agent, model, effort, or command")
        }
      }
      if (complete == 1) {
        split("barato default critico", reqp, " ")
        for (i = 1; i <= 3; i++) if (!(reqp[i] in seenp)) invalid("missing required profile: " reqp[i])
        split("planner plan_review execution impl_review", reqr, " ")
        for (i = 1; i <= 3; i++) {
          for (j = 1; j <= 4; j++) {
            if (!((reqp[i] SUBSEP reqr[j]) in seenr)) invalid("profile " reqp[i] " is missing required role: " reqr[j])
          }
        }
      }
    }
  ' "$file"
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

[[ -f config/orca-profiles.example.yaml ]] || fail 'Missing file: config/orca-profiles.example.yaml'
validate_orca_profiles config/orca-profiles.example.yaml 1 || fail 'Invalid config/orca-profiles.example.yaml'
if [[ -f config/orca-profiles.yaml ]]; then
  validate_orca_profiles config/orca-profiles.yaml 0 || fail 'Invalid config/orca-profiles.yaml'
fi
ok 'Orca profile schema'

is_managed_skill() {
  local skill="${1%/}"
  local name
  name="$(basename -- "$skill")"

  # Skip external links (e.g., Orca-injected skills via ~/.gemini/config/skills) and known Orca skills.
  [[ -d "$skill" && ! -L "$skill" ]] || return 1
  case "$name" in
    orca-cli|orchestration) return 1 ;;
  esac
}

check=3
shopt -s nullglob dotglob
skills=()
for directory in shared/skills; do
  count=0
  for skill in "$directory"/*/; do
    [[ -d "$skill" ]] || continue
    skill="${skill%/}"
    is_managed_skill "$skill" || continue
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
guides='workflows.md artifacts-and-skills.md orca-integration.md bootstrap-and-homologation.md principles-and-antipatterns.md'
[[ -d docs/en ]] || fail 'Missing directory: docs/en'
[[ -d docs/pt-BR ]] || fail 'Missing directory: docs/pt-BR'
[[ -f docs/pt-BR/README.md ]] || fail 'Missing file: docs/pt-BR/README.md'
for guide in $guides; do
  [[ -f "docs/en/$guide" ]] || fail "Missing file: docs/en/$guide"
  [[ -f "docs/pt-BR/$guide" ]] || fail "Missing file: docs/pt-BR/$guide"
done
for entry in docs/en/* docs/pt-BR/*; do
  if [[ -d "$entry" ]]; then fail "Unexpected directory: $entry"; fi
  name="${entry##*/}"
  case "$entry" in
    docs/pt-BR/README.md) continue ;;
  esac
  matched=0
  for guide in $guides; do
    if [[ "$name" == "$guide" ]]; then matched=1; break; fi
  done
  ((matched == 1)) || fail "Unexpected file: $entry"
done
for skill in "${skills[@]}"; do
  slug="$(printf '\140%s\140' "${skill##*/}")"
  grep -Fq -- "$slug" docs/en/artifacts-and-skills.md || fail "Missing docs/en slug: ${skill##*/}"
  grep -Fq -- "$slug" docs/pt-BR/artifacts-and-skills.md || fail "Missing docs/pt-BR slug: ${skill##*/}"
done
grep -Fq -- '(docs/pt-BR/README.md)' README.md || fail 'README.md is missing the docs/pt-BR/README.md link'
grep -Fq -- '(../../README.md)' docs/pt-BR/README.md || fail 'docs/pt-BR/README.md is missing the ../../README.md link'
for guide in $guides; do
  grep -Fq -- "(docs/en/$guide)" README.md || fail "README.md is missing the docs/en/$guide link"
  if ! grep -Fq -- "(./$guide)" docs/pt-BR/README.md && ! grep -Fq -- "($guide)" docs/pt-BR/README.md; then
    fail "docs/pt-BR/README.md is missing the $guide link"
  fi
done
ok 'Docs structure, parity, and skill slugs'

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
for heading in 'Git Commits and Pull Requests' 'Personal AI Toolkit' 'Program Authorization'; do
  codex_section="$(read_shared_section codex/instructions/AGENTS.md '\.codex/ai-toolkit/local\.yaml' "$heading")" || fail "Cannot extract '$heading' from AGENTS.md"
  claude_section="$(read_shared_section claude/instructions/CLAUDE.md '\.claude/ai-toolkit/local\.yaml' "$heading")" || fail "Cannot extract '$heading' from CLAUDE.md"
  gemini_section="$(read_shared_section antigravity/GEMINI.md '\.gemini/ai-toolkit/local\.yaml' "$heading")" || fail "Cannot extract '$heading' from GEMINI.md"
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

if ((doctor)); then
  check=8
  doctor_failed=0
  doctor_warnings=0
  doctor_fail() { printf '[CHECK 8] [FAIL] %s\n' "$*" >&2; doctor_failed=$((doctor_failed + 1)); }
  doctor_warn() { printf '[CHECK 8] [WARN] %s\n' "$*"; doctor_warnings=$((doctor_warnings + 1)); }

  if [[ -z "$home_dir" ]]; then fail "Home directory not found: $home_dir"; fi
  if [[ "$home_dir" != /* ]]; then home_dir="$orig_pwd/$home_dir"; fi
  [[ -d "$home_dir" ]] || fail "Home directory not found: $home_dir"
  home_dir="$(cd -- "$home_dir" && pwd -P)" || fail "Home directory not found: $home_dir"

  managed_skills=()
  for skill_dir in "$root/shared/skills"/*/; do
    [[ -d "$skill_dir" ]] || continue
    is_managed_skill "$skill_dir" || continue
    managed_skills+=("$(basename -- "${skill_dir%/}")")
  done

  has_tool() { [[ ",$tools," == *",$1,"* ]]; }

  # 8A - bootstrap local.yaml files
  local_yamls=()
  if has_tool antigravity; then local_yamls+=("$home_dir/.gemini/ai-toolkit/local.yaml"); fi
  if has_tool codex; then local_yamls+=("$home_dir/.codex/ai-toolkit/local.yaml"); fi
  if has_tool claude; then local_yamls+=("$home_dir/.claude/ai-toolkit/local.yaml"); fi
  for ly in "${local_yamls[@]}"; do
    if [[ -L "$ly" || ! -f "$ly" ]]; then
      doctor_fail "Bootstrap path is not a regular file: $ly"
      continue
    fi
    if ! configured="$(read_mapping local '' "$ly")"; then
      doctor_fail "Invalid bootstrap mapping: $ly"
      continue
    fi
    if [[ -z "$configured" ]]; then
      doctor_fail "Missing toolkit_root in bootstrap: $ly"
      continue
    fi
    if [[ "$configured" != /* ]]; then
      doctor_fail "toolkit_root is not an absolute path in bootstrap: $ly"
      continue
    fi
    if ! resolved_root="$(realpath -e -- "$configured" 2>/dev/null)"; then
      doctor_fail "toolkit_root does not exist: $configured ($ly)"
      continue
    fi
    [[ "$resolved_root" == "$root" ]] || doctor_fail "toolkit_root mismatch in bootstrap: $ly ($resolved_root != $root)"
  done

  # 8B - global instruction links
  check_instruction_link() {
    local path="$1" expected="$2" resolved expected_resolved
    if [[ ! -L "$path" ]]; then doctor_fail "Instruction file is not a link: $path"; return 0; fi
    if [[ ! -f "$path" ]]; then doctor_fail "Dangling instruction link: $path"; return 0; fi
    resolved="$(realpath -e -- "$path" 2>/dev/null)" || { doctor_fail "Dangling instruction link: $path"; return 0; }
    expected_resolved="$(realpath -e -- "$expected" 2>/dev/null)" || { doctor_fail "Missing toolkit instruction file: $expected"; return 0; }
    [[ "$resolved" == "$expected_resolved" ]] || doctor_fail "Instruction link target mismatch: $path -> $resolved"
    return 0
  }
  if has_tool antigravity; then check_instruction_link "$home_dir/.gemini/GEMINI.md" "$root/antigravity/GEMINI.md"; fi
  if has_tool codex; then check_instruction_link "$home_dir/.codex/AGENTS.md" "$root/codex/instructions/AGENTS.md"; fi
  if has_tool claude; then check_instruction_link "$home_dir/.claude/CLAUDE.md" "$root/claude/instructions/CLAUDE.md"; fi

  # 8C - Antigravity directory-level skills link
  if has_tool antigravity; then
    gemini_skills="$home_dir/.gemini/config/skills"
    if [[ ! -e "$gemini_skills" && ! -L "$gemini_skills" ]]; then
      doctor_fail "Missing Antigravity skills link: $gemini_skills"
    elif [[ ! -L "$gemini_skills" ]]; then
      doctor_fail "Antigravity skills path must be a directory-level link, not a real directory: $gemini_skills (per-skill links break Antigravity skill discovery; re-run the install script with --force)"
    elif [[ ! -d "$gemini_skills" ]]; then
      doctor_fail "Dangling Antigravity skills link: $gemini_skills"
    else
      resolved_gemini="$(realpath -e -- "$gemini_skills" 2>/dev/null)" || resolved_gemini=''
      expected_gemini="$(realpath -e -- "$root/shared/skills" 2>/dev/null)" || expected_gemini=''
      if [[ -z "$resolved_gemini" || "$resolved_gemini" != "$expected_gemini" ]]; then
        doctor_fail "Antigravity skills link target mismatch: $gemini_skills -> ${resolved_gemini:-<unresolved>}"
      fi
    fi
  fi

  # 8D - Codex/Claude real skills directories, per-skill links and dangling links
  check_skills_dir() {
    local skills_dir="$1" entry name managed skill link resolved expected_resolved
    if [[ ! -d "$skills_dir" || -L "$skills_dir" ]]; then
      doctor_fail "Skills path is not a real directory: $skills_dir"
      return 0
    fi
    for skill in "${managed_skills[@]}"; do
      link="$skills_dir/$skill"
      if [[ ! -L "$link" ]]; then
        if [[ -e "$link" ]]; then doctor_fail "Skill path is not a link: $link"; else doctor_fail "Missing skill link: $link"; fi
        continue
      fi
      if [[ ! -d "$link" ]]; then
        doctor_fail "Dangling skill link: $link (re-run install script to prune)"
        continue
      fi
      resolved="$(realpath -e -- "$link" 2>/dev/null)" || resolved=''
      expected_resolved="$(realpath -e -- "$root/shared/skills/$skill" 2>/dev/null)" || expected_resolved=''
      if [[ -z "$resolved" || "$resolved" != "$expected_resolved" ]]; then
        doctor_fail "Skill link target mismatch: $link -> ${resolved:-<unresolved>}"
      fi
    done
    for entry in "$skills_dir"/*; do
      [[ -L "$entry" ]] || continue
      name="$(basename -- "$entry")"
      managed=0
      for skill in "${managed_skills[@]}"; do
        if [[ "$name" == "$skill" ]]; then managed=1; break; fi
      done
      if ((managed == 1)); then continue; fi
      [[ -e "$entry" ]] || doctor_fail "Dangling skill link: $entry (re-run install script to prune)"
    done
    return 0
  }
  if has_tool codex; then check_skills_dir "$home_dir/.codex/skills"; fi
  if has_tool claude; then check_skills_dir "$home_dir/.claude/skills"; fi

  # 8E - stale Claude Desktop synced/ copies (warning only)
  synced_dir="$home_dir/.claude/skills/synced"
  if has_tool claude && [[ -d "$synced_dir" && ! -L "$synced_dir" ]]; then
    for skill in "${managed_skills[@]}"; do
      source_file="$root/shared/skills/$skill/SKILL.md"
      [[ -f "$source_file" ]] || continue
      candidates=()
      if [[ -d "$synced_dir/$skill" && ! -L "$synced_dir/$skill" ]]; then
        candidates+=("$synced_dir/$skill/SKILL.md")
      fi
      for bucket in "$synced_dir"/*/; do
        [[ -d "$bucket" ]] || continue
        bucket="${bucket%/}"
        [[ -L "$bucket" ]] && continue
        if [[ -d "$bucket/$skill" && ! -L "$bucket/$skill" ]]; then
          candidates+=("$bucket/$skill/SKILL.md")
        fi
      done
      if (( ${#candidates[@]} == 0 )); then continue; fi
      for candidate in "${candidates[@]}"; do
        [[ -f "$candidate" && ! -L "$candidate" ]] || continue
        normalized_source="$(sed 's/\r$//' "$source_file" && printf .)" || continue
        normalized_candidate="$(sed 's/\r$//' "$candidate" && printf .)" || continue
        [[ "$normalized_source" == "$normalized_candidate" ]] ||
          doctor_warn "Stale Claude synced copy differs from toolkit source: $candidate (source: shared/skills/$skill/SKILL.md)"
      done
    done
  fi

  if ((doctor_failed > 0)); then
    fail "Host doctor found ${doctor_failed} issue(s)"
  elif ((doctor_warnings > 0)); then
    ok "Host bootstrap and links (${doctor_warnings} warning(s))"
  else
    ok 'Host bootstrap and links'
  fi
fi

# Server mode: agent CLIs, logins, Codex sandbox, Antigravity rules, and Ollama.
# [WARN] marks what only the user can do (logins, sudo); [FAIL], a broken setup.
if ((server)); then
  check=9
  doctor_failed=0
  doctor_warnings=0
  server_fail() { printf '[CHECK 9] [FAIL] %s\n' "$*" >&2; doctor_failed=$((doctor_failed + 1)); }
  server_warn() { printf '[CHECK 9] [WARN] %s\n' "$*"; doctor_warnings=$((doctor_warnings + 1)); }
  export PATH="$home_dir/.local/bin:$PATH"

  # name, login hint, and the command that exits 0 when signed in
  check_cli() {
    local name="$1" hint="$2"; shift 2
    if ! command -v "$name" >/dev/null; then server_fail "CLI not found: $name (re-run install/linux.sh --server)"; return 0; fi
    timeout 30 "$@" </dev/null >/dev/null 2>&1 || server_warn "$name is not signed in. Run: $hint"
  }

  if has_tool claude; then check_cli claude 'claude auth login' claude auth status; fi

  if has_tool codex; then
    check_cli codex 'codex login --device-auth' codex login status
    if command -v codex >/dev/null && ! timeout 30 codex sandbox -- true </dev/null >/dev/null 2>&1; then
      server_warn 'Codex sandbox is blocked. Run: sudo apt install bubblewrap (then test: codex sandbox -- true)'
    fi
  fi

  if has_tool antigravity; then
    check_cli agy 'agy login --no-browser' agy login --status
    agy_settings="$home_dir/.gemini/antigravity-cli/settings.json"
    for rule in "read_file($root)" "read_file($home_dir/.gemini/ai-toolkit)" "write_file($root/workspaces)"; do
      python3 -c 'import json, sys; sys.exit(sys.argv[2] not in json.load(open(sys.argv[1]))["permissions"]["allow"])' \
        "$agy_settings" "$rule" 2>/dev/null ||
        server_fail "Missing Antigravity rule: $rule in $agy_settings (re-run install/linux.sh --server)"
    done
  fi

  if ! command -v ollama >/dev/null; then
    server_fail 'CLI not found: ollama (re-run install/linux.sh --server)'
  elif ! curl -fsS -m 5 http://127.0.0.1:11434/api/version >/dev/null 2>&1; then
    server_fail 'Ollama is not answering on 127.0.0.1:11434 (see: systemctl --user status ollama)'
  else
    curl -fsS -m 15 -X POST http://127.0.0.1:11434/api/me >/dev/null 2>&1 ||
      server_warn 'ollama is not signed in (needed for cloud models). Run: ollama signin'
    if [[ -f "$home_dir/.config/systemd/user/ollama.service" && ! -e "/var/lib/systemd/linger/$(id -un)" ]]; then
      server_warn "Ollama stops when you log out. Run: sudo loginctl enable-linger $(id -un)"
    fi
  fi

  if ((doctor_failed > 0)); then
    fail "Server check found ${doctor_failed} issue(s)"
  fi
  ok "Server CLIs and services (${doctor_warnings} warning(s))"
fi
exit 0

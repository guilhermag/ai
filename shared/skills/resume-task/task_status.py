#!/usr/bin/env python3
"""Resolve the lifecycle state of a Personal AI Toolkit task from its artifacts.

Read-only. Standard library only. Compatible with Python 3.8+.
"""

import argparse
import json
import re
import sys
import tempfile
from datetime import datetime
from pathlib import Path

SCHEMA_VERSION = 1

DEFAULT_ARTIFACTS = {
    "investigation": "investigation.md",
    "plan": "plan.md",
    "plan_review": "plan-review.md",
    "execution": "execution.md",
    "review": "review.md",
    "acceptance": "acceptance.md",
}

CONTRACT_STATES = [
    "READY_FOR_PLAN_REVIEW",
    "ALREADY_SATISFIED",
    "NEEDS_MORE_INVESTIGATION",
    "PLAN_APPROVED",
    "PLAN_REFINEMENT_REQUIRED",
    "REVIEW_SCOPE_CHANGED",
    "PLAN_REFINED",
    "PLAN_UNCHANGED",
    "IMPLEMENTED",
    "IMPLEMENTATION_INCOMPLETE",
    "PLAN_BLOCKED",
    "PLAN_NOT_READY",
    "APPROVED",
    "CHANGES_REQUIRED",
    "READY_FOR_MANUAL_ACCEPTANCE",
    "MANUAL_ACCEPTANCE_NOT_NEEDED",
    "NOT_READY_FOR_MANUAL_ACCEPTANCE",
    "MANUAL_VALIDATION_RECOMMENDED",
    "MANUAL_VALIDATION_NOT_NEEDED",
    "ACCEPTANCE_NOT_READY",
]

VERDICT_STATES = [
    "PLAN_APPROVED",
    "PLAN_REFINEMENT_REQUIRED",
    "REVIEW_SCOPE_CHANGED",
    "PLAN_REFINED",
    "PLAN_UNCHANGED",
    "NEEDS_MORE_INVESTIGATION",
]

EXECUTION_STATES = [
    "IMPLEMENTED",
    "IMPLEMENTATION_INCOMPLETE",
    "PLAN_BLOCKED",
    "PLAN_NOT_READY",
]

REVIEW_STATES = ["APPROVED", "CHANGES_REQUIRED"]

READINESS_STATES = [
    "READY_FOR_MANUAL_ACCEPTANCE",
    "MANUAL_ACCEPTANCE_NOT_NEEDED",
    "NOT_READY_FOR_MANUAL_ACCEPTANCE",
]

ACCEPTANCE_STATES = [
    "MANUAL_VALIDATION_RECOMMENDED",
    "MANUAL_VALIDATION_NOT_NEEDED",
    "ACCEPTANCE_NOT_READY",
]

INVESTIGATION_STATES = [
    "NOT_IMPLEMENTED",
    "PARTIALLY_IMPLEMENTED",
    "ALREADY_IMPLEMENTED",
    "IMPLEMENTED_DIFFERENTLY",
    "UNDETERMINED",
]

PREPARATION_STATES = [
    "READY_FOR_PLAN_REVIEW",
    "ALREADY_SATISFIED",
    "NEEDS_MORE_INVESTIGATION",
]

STATE_BEARING_MARKERS = [
    "verdict",
    "refinement state",
    "convergence status",
    "refinement closure",
]

CYCLE_RE = re.compile(
    r"Ciclo|Cycle|Refinement|Revalidation|Scope Change|Closure", re.IGNORECASE
)
CYCLE_SECTION_RE = re.compile(
    r"(?:Ciclo|Cycle)\s*\d+|Refinement|Revalidation", re.IGNORECASE
)
RE_REVIEW_RE = re.compile(r"Re-review|Revis[aã]o|Ciclo|Cycle", re.IGNORECASE)
NEGATION_RE = re.compile(r"\b(not|n[aã]o|never)\b", re.IGNORECASE)
REVIEW_MODE_STATES = ["INITIAL_REVIEW", "REFINEMENT_REVALIDATION", "REVIEW_SCOPE_CHANGED"]


class ConfigError(Exception):
    pass


# ---------------------------------------------------------------------------
# Paths and configuration
# ---------------------------------------------------------------------------


def is_toolkit_root(path):
    try:
        return (path / "config" / "defaults.yaml").is_file() and (
            path / "shared" / "skills"
        ).is_dir()
    except OSError:
        return False


def discover_toolkit_root(explicit=None):
    if explicit:
        root = Path(explicit).expanduser()
        try:
            root = root.resolve()
        except OSError:
            root = root.absolute()
        if not is_toolkit_root(root):
            raise ConfigError(
                "toolkit root not found or incomplete: %s" % root
            )
        return root

    here = Path(__file__)
    starts = []
    try:
        starts.append(here.resolve())
    except OSError:
        starts.append(here.absolute())
    starts.append(here.absolute())

    seen = set()
    for start in starts:
        for candidate in [start] + list(start.parents):
            key = str(candidate)
            if key in seen:
                continue
            seen.add(key)
            if is_toolkit_root(candidate):
                return candidate

    raise ConfigError(
        "toolkit root not found from the script location; use --toolkit-root"
    )


def parse_defaults(path):
    sections = {"templates": {}, "workspaces": {}, "artifacts": {}}
    current = None
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.rstrip()
        if not line.strip():
            continue
        if line.lstrip().startswith("#"):
            continue
        header = re.match(r"^([A-Za-z0-9_]+):\s*$", line)
        if header:
            key = header.group(1)
            current = key if key in sections else None
            continue
        if current is None:
            continue
        entry = re.match(r"^\s+([A-Za-z0-9_-]+):\s*(.*)$", line)
        if not entry:
            raise ConfigError("unsupported config entry: %s" % line.strip())
        key, value = entry.group(1), entry.group(2).strip()
        if value.startswith('"') and value.endswith('"') and len(value) >= 2:
            value = value[1:-1]
        elif value.startswith("'") and value.endswith("'") and len(value) >= 2:
            value = value[1:-1]
        elif value.startswith(("[", "{", "|", ">", "&", "*", "!")) or value.startswith("- "):
            raise ConfigError("unsupported config scalar for %s" % key)
        elif ":" in value:
            raise ConfigError("unquoted colon in config scalar for %s" % key)
        if key in sections[current]:
            raise ConfigError("duplicate config key: %s" % key)
        sections[current][key] = value

    if not sections["workspaces"]:
        raise ConfigError("missing or empty workspaces section")
    if not sections["artifacts"]:
        raise ConfigError("missing or empty artifacts section")
    return sections


def validate_slug(value, label, allow_underscore=False):
    pattern = r"[a-z0-9][a-z0-9_-]*" if allow_underscore else r"[a-z0-9][a-z0-9-]*"
    if not isinstance(value, str) or not re.fullmatch(pattern, value):
        raise ConfigError(
            "invalid %s slug (expected ^%s$): %r" % (label, pattern, value)
        )
    return value


def within(path, root):
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except (OSError, ValueError):
        return False


def artifact_names(config):
    names = dict(DEFAULT_ARTIFACTS)
    for key, value in config.get("artifacts", {}).items():
        if key in names and value:
            names[key] = value
    return names


def config_task_dir(toolkit_root, config, workspace, task):
    pattern = config.get("workspaces", {}).get("task_root")
    if not pattern:
        tasks_root = config.get("workspaces", {}).get("tasks_root", "")
        pattern = tasks_root.rstrip("/") + "/TASK_NAME/"
    pattern = pattern.replace("PROJECT_NAME", workspace).replace("TASK_NAME", task)
    path = Path(pattern)
    if not path.is_absolute():
        path = toolkit_root / path
    return path


def workspaces_root_from(args, toolkit_root):
    if args.workspaces_root:
        path = Path(args.workspaces_root).expanduser()
        if not path.is_absolute():
            path = Path.cwd() / path
        return path.resolve()
    return (toolkit_root / "workspaces").resolve()


# ---------------------------------------------------------------------------
# Artifact reading
# ---------------------------------------------------------------------------


def read_text(path):
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def iso_mtime(path):
    try:
        return datetime.fromtimestamp(path.stat().st_mtime).isoformat(timespec="seconds")
    except OSError:
        return None


def read_artifacts(task_dir, names):
    result = {}
    for key, filename in names.items():
        path = task_dir / filename
        present = path.is_file()
        result[key] = {
            "path": path,
            "filename": filename,
            "present": present,
            "text": read_text(path) if present else None,
            "modified": iso_mtime(path) if present else None,
        }
    return result


def empty_artifacts(names):
    return {
        key: {
            "path": None,
            "filename": filename,
            "present": False,
            "text": None,
            "modified": None,
        }
        for key, filename in names.items()
    }


# ---------------------------------------------------------------------------
# Markdown state parsing
# ---------------------------------------------------------------------------


def normalize_line(line):
    value = line.strip()
    value = value.replace("#", "").replace("*", "").replace("`", "")
    value = re.sub(r"\s+", "", value)
    if value.endswith("."):
        value = value[:-1]
    return value


def token_at_start(value, tokens):
    for token in tokens:
        if value.startswith(token):
            return token
    return None


def split_sections(text):
    lines = text.splitlines()
    headings = []
    for index, line in enumerate(lines):
        match = re.match(r"^(#{1,3})\s+(.*)$", line)
        if match:
            headings.append((index, len(match.group(1)), match.group(2)))
    sections = []
    for position, (index, level, title) in enumerate(headings):
        end = headings[position + 1][0] if position + 1 < len(headings) else len(lines)
        sections.append(
            {
                "index": index,
                "line": index + 1,
                "level": level,
                "title": title,
                "end": end,
                "body": lines[index + 1 : end],
            }
        )
    return sections


def section_subtree_end(sections, position):
    level = sections[position]["level"]
    for later in sections[position + 1 :]:
        if later["level"] <= level:
            return later["index"]
    return sections[position]["end"] if sections else 0


def is_state_bearing(title):
    lower = title.lower()
    return any(marker in lower for marker in STATE_BEARING_MARKERS)


def is_convergence_section(title):
    lower = title.lower()
    return "convergence status" in lower or "refinement closure" in lower


def first_paragraph(body):
    paragraph = []
    started = False
    for line in body:
        if not line.strip():
            if started:
                break
            continue
        started = True
        paragraph.append(line)
    return paragraph


def first_token_in_paragraph(paragraph, tokens, allowed=None):
    text = " ".join(paragraph)
    for match in re.finditer(
        r"(" + "|".join(re.escape(token) for token in tokens) + r")", text
    ):
        token = match.group(1)
        if allowed is not None and token not in allowed:
            continue
        sentence_start = max(text.rfind(".", 0, match.start()), text.rfind(";", 0, match.start())) + 1
        if NEGATION_RE.search(text[sentence_start : match.start()]):
            continue
        return token
    return None


def state_tokens_in_section(section, tokens):
    """Return [(line_number, token)] for recognized state tokens in a section."""
    title = section["title"]
    body = section["body"]
    result = []

    heading_token = token_at_start(normalize_line(title), tokens)
    if heading_token:
        result.append((section["line"], heading_token))

    if not is_state_bearing(title):
        for offset, line in enumerate(body):
            normalized = normalize_line(line)
            if normalized in tokens:
                result.append((section["line"] + 1 + offset, normalized))
        return result

    convergence = is_convergence_section(title)
    line_tokens = []
    for offset, line in enumerate(body):
        normalized = normalize_line(line)
        if not normalized:
            continue
        if normalized in tokens:
            line_tokens.append((section["line"] + 1 + offset, normalized))
            continue
        token = token_at_start(normalized, tokens)
        if not token:
            continue
        if convergence and token not in ("PLAN_REFINED", "PLAN_UNCHANGED"):
            # In Convergence Status / Refinement Closure, other verdicts must be
            # alone on the line or a heading, not trailing prose.
            continue
        line_tokens.append((section["line"] + 1 + offset, token))

    result.extend(line_tokens)
    if line_tokens:
        return result

    paragraph = first_paragraph(body)
    allowed = {"PLAN_REFINED", "PLAN_UNCHANGED"} if convergence else None
    token = first_token_in_paragraph(paragraph, tokens, allowed)
    if token:
        for offset, line in enumerate(body):
            if token in line:
                result.append((section["line"] + 1 + offset, token))
                break
    return result


def collect_state_tokens(text, tokens):
    sections = split_sections(text)
    collected = []
    for section in sections:
        collected.extend(state_tokens_in_section(section, tokens))
    collected.sort(key=lambda item: item[0])
    return sections, collected


def section_has_token_in_subtree(sections, position, tokens):
    start = sections[position]["line"]
    end = section_subtree_end(sections, position)
    for line_number, _token in tokens:
        if start <= line_number <= end:
            return True
    return False


def last_token(tokens):
    if not tokens:
        return None, None
    line_number, token = tokens[-1]
    return token, line_number


def find_section_by_title(sections, marker, last=True):
    matches = [s for s in sections if marker in s["title"].lower()]
    if not matches:
        return None
    return matches[-1] if last else matches[0]


def first_non_empty_body_line(section):
    for line in section["body"]:
        if line.strip():
            return line
    return None


def section_token_or_paragraph(section, tokens, allowed=None):
    line = first_non_empty_body_line(section)
    if line is not None:
        normalized = normalize_line(line)
        if normalized in tokens:
            return normalized, section["line"] + section["body"].index(line) + 1
        token = token_at_start(normalized, tokens)
        if token and (allowed is None or token in allowed):
            return token, section["line"] + section["body"].index(line) + 1
    paragraph = first_paragraph(section["body"])
    token = first_token_in_paragraph(paragraph, tokens, allowed)
    if token:
        for offset, line in enumerate(section["body"]):
            if token in line:
                return token, section["line"] + 1 + offset
    return None, None


def resolve_latest_cycle(sections):
    values = []
    for section in sections:
        title = section["title"]
        for match in re.finditer(r"(?:Ciclo|Cycle)\s*(\d+)", title, re.IGNORECASE):
            values.append(int(match.group(1)))
        match = re.search(r"Verdict\s*\(\s*Ciclo\s*(\d+)\s*\)", title, re.IGNORECASE)
        if match:
            values.append(int(match.group(1)))
        if "review cycle" in title.lower():
            line = first_non_empty_body_line(section)
            if line:
                match = re.match(r"\s*(\d+)", line)
                if match:
                    values.append(int(match.group(1)))
                else:
                    match = re.search(r"(?:Ciclo|Cycle)\s*(\d+)", line, re.IGNORECASE)
                    if match:
                        values.append(int(match.group(1)))
    return max(values) if values else 1


def subtree_sections(sections, position):
    end = section_subtree_end(sections, position)
    return [section for section in sections[position:] if section["index"] < end]


def find_latest_cycle_section(sections):
    latest = None
    for position, section in enumerate(sections):
        if section["level"] > 2:
            continue
        if CYCLE_SECTION_RE.search(section["title"]):
            latest = position
    return latest


def extract_review_mode_in_subtree(sections, position):
    subtree = subtree_sections(sections, position)

    for section in reversed(
        [item for item in subtree if "review mode" in item["title"].lower()]
    ):
        mode, _line = section_token_or_paragraph(section, REVIEW_MODE_STATES)
        if mode:
            return mode

    for section in subtree:
        for line in [section["title"]] + section["body"]:
            if not re.search(r"review\s*mode\s*:", line, re.IGNORECASE):
                continue
            match = re.search(
                "|".join(re.escape(mode) for mode in REVIEW_MODE_STATES), line
            )
            if not match:
                continue
            sentence_start = (
                max(line.rfind(".", 0, match.start()), line.rfind(";", 0, match.start()))
                + 1
            )
            if not NEGATION_RE.search(line[sentence_start : match.start()]):
                return match.group(0)
    return None


def resolve_review_mode(sections, latest_cycle):
    position = find_latest_cycle_section(sections)
    if position is not None:
        mode = extract_review_mode_in_subtree(sections, position)
        if mode:
            return mode
        return "INITIAL_REVIEW" if latest_cycle == 1 else "REFINEMENT_REVALIDATION"

    section = find_section_by_title(sections, "review mode", last=True)
    if section is not None:
        mode, _line = section_token_or_paragraph(section, REVIEW_MODE_STATES)
        if mode:
            return mode
    return "INITIAL_REVIEW" if latest_cycle == 1 else "REFINEMENT_REVALIDATION"


def resolve_plan_review(text):
    sections, tokens = collect_state_tokens(text, VERDICT_STATES)
    verdict, line = last_token(tokens)
    pending = False

    if tokens:
        last_line = line
        later_cycle = None
        for position, section in enumerate(sections):
            if section["line"] > last_line and CYCLE_RE.search(section["title"]):
                later_cycle = position
        if later_cycle is not None and not section_has_token_in_subtree(
            sections, later_cycle, tokens
        ):
            pending = True
    else:
        for position, section in enumerate(sections):
            if CYCLE_RE.search(section["title"]):
                pending = True

    latest_cycle = resolve_latest_cycle(sections)
    review_mode = resolve_review_mode(sections, latest_cycle)
    return {
        "verdict": verdict,
        "line": line,
        "pending": pending,
        "latest_cycle": latest_cycle,
        "review_mode": review_mode,
    }


def resolve_refinement_state(text):
    sections, tokens = collect_state_tokens(text, ["PLAN_REFINED", "PLAN_UNCHANGED"])
    verdict, line = last_token(tokens)
    return {"verdict": verdict, "line": line}


def resolve_execution(text):
    sections = split_sections(text)
    section = find_section_by_title(sections, "execution state", last=True)
    if section is None:
        return {"state": "NO_STATE", "line": None}
    line = first_non_empty_body_line(section)
    if line is None:
        return {"state": "NO_STATE", "line": None}
    normalized = normalize_line(line)
    if normalized in EXECUTION_STATES:
        return {"state": normalized, "line": section["line"] + section["body"].index(line) + 1}
    token = token_at_start(normalized, EXECUTION_STATES)
    if token:
        return {"state": token, "line": section["line"] + section["body"].index(line) + 1}
    return {"state": "NO_STATE", "line": None}


def resolve_review(text):
    sections, tokens = collect_state_tokens(text, REVIEW_STATES)
    verdict, line = last_token(tokens)
    pending = False

    if tokens:
        last_line = line
        later_review = None
        for position, section in enumerate(sections):
            if section["line"] > last_line and RE_REVIEW_RE.search(section["title"]):
                later_review = position
        if later_review is not None and not section_has_token_in_subtree(
            sections, later_review, tokens
        ):
            pending = True
    else:
        for section in sections:
            if RE_REVIEW_RE.search(section["title"]):
                pending = True

    return {"verdict": verdict, "line": line, "pending": pending}


def resolve_manual_acceptance(text):
    sections = split_sections(text)
    section = find_section_by_title(sections, "manual acceptance readiness", last=True)
    if section is None:
        return {"state": None, "line": None}
    line = first_non_empty_body_line(section)
    if line is not None:
        normalized = normalize_line(line)
        if normalized in READINESS_STATES:
            return {
                "state": normalized,
                "line": section["line"] + section["body"].index(line) + 1,
            }
        token = token_at_start(normalized, READINESS_STATES)
        if token:
            return {
                "state": token,
                "line": section["line"] + section["body"].index(line) + 1,
            }
        # Preserve an unrecognized readiness token so the lifecycle fallback can
        # report TASK_STATE_AMBIGUOUS instead of silently treating it as absent.
        unknown = re.match(r"^([A-Z][A-Z0-9_]+)$", normalized)
        if unknown:
            return {
                "state": unknown.group(1),
                "line": section["line"] + section["body"].index(line) + 1,
            }
    paragraph = first_paragraph(section["body"])
    token = first_token_in_paragraph(paragraph, READINESS_STATES)
    if token:
        for offset, line in enumerate(section["body"]):
            if token in line:
                return {"state": token, "line": section["line"] + 1 + offset}
    return {"state": None, "line": None}


def resolve_acceptance(text):
    sections = split_sections(text)
    for marker in ("validation decision", "verdict", "status"):
        section = find_section_by_title(sections, marker, last=True)
        if section is None:
            continue
        token, line = section_token_or_paragraph(section, ACCEPTANCE_STATES)
        if token:
            return {"state": token, "line": line}

    for line_number, line in enumerate(text.splitlines()[:40], start=1):
        normalized = normalize_line(line)
        token = token_at_start(normalized, ACCEPTANCE_STATES)
        if token:
            return {"state": token, "line": line_number}
    return {"state": "UNKNOWN", "line": None}


def resolve_investigation(text):
    sections = split_sections(text)
    section = find_section_by_title(sections, "implementation status", last=True)
    status = None
    line = None
    if section is not None:
        status, line = section_token_or_paragraph(section, INVESTIGATION_STATES)
        if status is None:
            for offset, candidate in enumerate(section["body"]):
                normalized = normalize_line(candidate)
                if normalized in INVESTIGATION_STATES:
                    status = normalized
                    line = section["line"] + 1 + offset
                    break

    preparation = None
    preparation_line = None
    for line_number, candidate in enumerate(text.splitlines(), start=1):
        normalized = normalize_line(candidate)
        if normalized in PREPARATION_STATES:
            preparation = normalized
            preparation_line = line_number
    return {
        "status": status,
        "line": line,
        "preparation": preparation,
        "preparation_line": preparation_line,
    }


# ---------------------------------------------------------------------------
# Lifecycle resolution
# ---------------------------------------------------------------------------


def add_underlying(states, token):
    if token and token in CONTRACT_STATES and token not in states:
        states.append(token)


def format_evidence(filename, line):
    if not filename or not line:
        return None
    return "%s:%d" % (filename, line)


def build_prompt(result):
    task = result["task"]
    workspace = result["workspace"]
    state = result["state"]
    next_skill = result["next_skill"]
    execution_mode = result["execution_mode"]
    authorization_required = result["authorization_required"]

    if state in ("TASK_NOT_FOUND", "TASK_AMBIGUOUS_WORKSPACE", "CONFIG_ERROR"):
        return (
            "Nao foi possivel resolver a task `%s` no workspace `%s` (%s). "
            "Verifique o nome da task, o workspace e a configuracao do toolkit; "
            "nao invente um estado."
            % (task, workspace or "-", state)
        )

    if state in ("TASK_STATE_AMBIGUOUS", "REVIEW_READINESS_CONFLICT"):
        reason = result.get("ambiguous_reason") or "ha uma contradicao nos artefatos."
        return (
            "A task `%s` do workspace `%s` esta em estado `%s`: %s "
            "Nao adivinhe o proximo passo. Revise os artefatos e confirme a direcao "
            "antes de continuar."
            % (task, workspace or "-", state, reason)
        )

    if next_skill == "execute-approved-plan":
        phrase = (
            "Autorizo explicitamente a implementação desta task."
            if execution_mode == "INITIAL_IMPLEMENTATION"
            else "Autorizo explicitamente a correção desta task."
        )
        return (
            "Continue a task `%s` do workspace `%s`.\n"
            "Estado atual: `%s`.\n"
            "Proxima skill: `execute-approved-plan` (%s).\n"
            "Esta etapa exige autorizacao explicita do usuario. Use a frase exata:\n"
            "\"%s\"\n"
            "Nao execute sem essa confirmacao no pedido atual."
            % (task, workspace or "-", state, execution_mode, phrase)
        )

    if next_skill == "execute-program":
        return (
            "Continue o programa `%s` do workspace `%s`.\n"
            "Estado atual: `%s`.\n"
            "Proxima skill: `execute-program`.\n"
            "A execucao exige autorizacao explicita do usuario e o envelope "
            "registrado em `program.md`. Nao execute sem essa confirmacao."
            % (task, workspace or "-", state)
        )

    if next_skill:
        return (
            "Continue a task `%s` do workspace `%s`.\n"
            "Estado atual: `%s`.\n"
            "Proxima skill: `%s`.\n"
            "Use os artefatos da task como contrato. Nao implemente nem altere "
            "codigo-fonte nesta etapa."
            % (task, workspace or "-", state, next_skill)
        )

    if state == "AWAITING_MANUAL_ACCEPTANCE":
        return (
            "A task `%s` do workspace `%s` esta em `AWAITING_MANUAL_ACCEPTANCE`.\n"
            "Nao ha proxima skill automatica; a validacao manual descrita em "
            "`acceptance.md` esta pendente."
            % (task, workspace or "-")
        )

    if state == "ALREADY_SATISFIED":
        return (
            "A task `%s` do workspace `%s` ja esta satisfeita. Nao ha proxima skill; "
            "nao crie trabalho artificial." % (task, workspace or "-")
        )

    return (
        "A task `%s` do workspace `%s` esta em `%s`. Nao ha proxima skill automatica."
        % (task, workspace or "-", state)
    )


def make_result(inputs, state, next_skill=None, authorization_required=False,
                execution_mode=None, ambiguous_reason=None, exit_code=0,
                extra_warnings=None):
    artifacts = inputs["artifacts"]
    names = inputs["names"]
    warnings = list(inputs.get("warnings", []))
    if extra_warnings:
        for warning in extra_warnings:
            if warning not in warnings:
                warnings.append(warning)

    plan_review_text = artifacts["plan_review"]["text"]
    execution_text = artifacts["execution"]["text"]
    review_text = artifacts["review"]["text"]
    acceptance_text = artifacts["acceptance"]["text"]
    investigation_text = artifacts["investigation"]["text"]

    plan_present = artifacts["plan"]["present"]
    plan_review_present = artifacts["plan_review"]["present"]
    execution_present = artifacts["execution"]["present"]
    review_present = artifacts["review"]["present"]
    acceptance_present = artifacts["acceptance"]["present"]

    if plan_review_text is not None:
        plan_review = resolve_plan_review(plan_review_text)
    else:
        plan_review = {
            "verdict": None,
            "line": None,
            "pending": False,
            "latest_cycle": 1,
            "review_mode": "INITIAL_REVIEW",
        }
    if execution_text is not None:
        execution = resolve_execution(execution_text)
    else:
        execution = {"state": None, "line": None}
    if review_text is not None:
        review = resolve_review(review_text)
        readiness = resolve_manual_acceptance(review_text)
    else:
        review = {"verdict": None, "line": None, "pending": False}
        readiness = {"state": None, "line": None}
    if acceptance_text is not None:
        acceptance = resolve_acceptance(acceptance_text)
    else:
        acceptance = {"state": None, "line": None}
    investigation = resolve_investigation(investigation_text) if investigation_text is not None else {
        "status": None,
        "line": None,
        "preparation": None,
        "preparation_line": None,
    }

    underlying_states = []
    add_underlying(underlying_states, plan_review["verdict"])
    add_underlying(underlying_states, execution["state"])
    add_underlying(underlying_states, review["verdict"])
    add_underlying(underlying_states, readiness["state"])
    add_underlying(underlying_states, acceptance["state"])
    add_underlying(underlying_states, investigation["status"])

    evidence = []
    plan_review_evidence = format_evidence(names["plan_review"], plan_review["line"])
    execution_evidence = format_evidence(names["execution"], execution["line"])
    review_verdict_evidence = format_evidence(names["review"], review["line"])
    readiness_evidence = format_evidence(names["review"], readiness["line"])
    acceptance_evidence = format_evidence(names["acceptance"], acceptance["line"])
    for item in (
        plan_review_evidence,
        execution_evidence,
        review_verdict_evidence,
        readiness_evidence,
        acceptance_evidence,
    ):
        if item and item not in evidence:
            evidence.append(item)

    result = {
        "schema_version": SCHEMA_VERSION,
        "task": inputs["task"],
        "workspace": inputs.get("workspace"),
        "task_dir": str(inputs["task_dir"]) if inputs.get("task_dir") else None,
        "artifacts": {
            key: {
                "present": artifacts[key]["present"],
                "modified": artifacts[key]["modified"],
            }
            for key in DEFAULT_ARTIFACTS
        },
        "plan_review": {
            "verdict": plan_review["verdict"],
            "latest_cycle": plan_review["latest_cycle"],
            "review_mode": plan_review["review_mode"],
            "pending": plan_review["pending"],
            "evidence": plan_review_evidence,
        },
        "execution": {
            "state": execution["state"],
            "evidence": execution_evidence,
        },
        "review": {
            "verdict": review["verdict"],
            "manual_acceptance": readiness["state"],
            "verdict_evidence": review_verdict_evidence,
            "manual_acceptance_evidence": readiness_evidence,
        },
        "acceptance": {
            "present": acceptance_present,
            "state": acceptance["state"],
        },
        "state": state,
        "underlying_states": underlying_states,
        "next_skill": next_skill,
        "execution_mode": execution_mode,
        "authorization_required": authorization_required,
        "authorization_reason": (
            "Execution requires an explicit user request."
            if authorization_required and next_skill == "execute-approved-plan"
            else (
                "Program execution requires explicit user authorization and a recorded envelope."
                if authorization_required and next_skill == "execute-program"
                else None
            )
        ),
        "prompt": "",
        "evidence": evidence,
        "warnings": warnings,
        "ambiguous_reason": ambiguous_reason,
    }
    result["prompt"] = build_prompt(result)
    result["_exit_code"] = exit_code

    # Keep these local variables referenced for clarity and future use.
    _ = (plan_present, plan_review_present, execution_present, review_present)
    return result


def resolve_legacy(inputs):
    artifacts = inputs["artifacts"]
    execution = resolve_execution(artifacts["execution"]["text"])
    review = resolve_review(artifacts["review"]["text"]) if artifacts["review"]["present"] else {
        "verdict": None,
        "line": None,
        "pending": False,
    }
    readiness = (
        resolve_manual_acceptance(artifacts["review"]["text"])
        if artifacts["review"]["present"]
        else {"state": None, "line": None}
    )
    acceptance = (
        resolve_acceptance(artifacts["acceptance"]["text"])
        if artifacts["acceptance"]["present"]
        else {"state": None, "line": None}
    )
    warning = "legacy_task_missing_plan_or_plan_review"

    if execution["state"] == "IMPLEMENTATION_INCOMPLETE":
        return make_result(
            inputs,
            "IMPLEMENTATION_INCOMPLETE",
            "execute-approved-plan",
            True,
            "REVIEW_CORRECTION",
            extra_warnings=[warning],
        )
    if execution["state"] == "PLAN_NOT_READY":
        return make_result(
            inputs,
            "EXECUTION_BLOCKED_BY_PLAN",
            "review-approved-plan",
            extra_warnings=[warning],
        )
    if execution["state"] == "PLAN_BLOCKED":
        return make_result(
            inputs, "PLAN_BLOCKED", "prepare-task", extra_warnings=[warning]
        )
    if review["verdict"] == "CHANGES_REQUIRED":
        return make_result(
            inputs,
            "CHANGES_REQUIRED",
            "execute-approved-plan",
            True,
            "REVIEW_CORRECTION",
            extra_warnings=[warning],
        )
    if review["verdict"] == "APPROVED":
        if acceptance["state"] == "MANUAL_VALIDATION_RECOMMENDED":
            return make_result(
                inputs,
                "AWAITING_MANUAL_ACCEPTANCE",
                extra_warnings=[warning],
            )
        if acceptance["state"] == "MANUAL_VALIDATION_NOT_NEEDED":
            return make_result(inputs, "DONE", extra_warnings=[warning])
        if acceptance["state"] == "ACCEPTANCE_NOT_READY":
            return make_result(
                inputs, "ACCEPTANCE_NOT_READY", "review-task",
                extra_warnings=[warning],
            )
        if artifacts["acceptance"]["present"] and acceptance["state"] not in (None,):
            return make_result(
                inputs,
                "TASK_STATE_AMBIGUOUS",
                "review-task",
                ambiguous_reason="unrecognized acceptance state in a legacy task",
                exit_code=3,
                extra_warnings=[warning],
            )
        if readiness["state"] == "MANUAL_ACCEPTANCE_NOT_NEEDED":
            return make_result(inputs, "DONE", extra_warnings=[warning])
        if readiness["state"] == "NOT_READY_FOR_MANUAL_ACCEPTANCE":
            return make_result(
                inputs,
                "REVIEW_READINESS_CONFLICT",
                "review-task",
                ambiguous_reason="APPROVED with NOT_READY_FOR_MANUAL_ACCEPTANCE",
                exit_code=3,
                extra_warnings=[warning],
            )
        if readiness["state"] in (None, "READY_FOR_MANUAL_ACCEPTANCE"):
            return make_result(
                inputs,
                "READY_FOR_ACCEPTANCE",
                "acceptance-test-plan",
                extra_warnings=[warning],
            )
        return make_result(
            inputs,
            "TASK_STATE_AMBIGUOUS",
            "review-task",
            ambiguous_reason="unrecognized manual acceptance readiness in a legacy task",
            exit_code=3,
            extra_warnings=[warning],
        )
    if review["verdict"] is None or review["pending"]:
        return make_result(
            inputs, "LEGACY_TASK", "review-task", extra_warnings=[warning]
        )
    return make_result(
        inputs,
        "TASK_STATE_AMBIGUOUS",
        "review-task",
        ambiguous_reason="unrecognized review verdict in a legacy task",
        exit_code=3,
        extra_warnings=[warning],
    )


def resolve_lifecycle(inputs):
    artifacts = inputs["artifacts"]
    names = inputs["names"]
    inputs = dict(inputs)
    inputs["names"] = names
    inputs.setdefault("warnings", [])

    if inputs.get("location_error") == "TASK_AMBIGUOUS_WORKSPACE":
        matches = inputs.get("matches", [])
        return make_result(
            inputs,
            "TASK_AMBIGUOUS_WORKSPACE",
            None,
            ambiguous_reason=(
                "task slug matches more than one workspace: "
                + ", ".join(str(match) for match in matches)
            ),
            exit_code=2,
        )
    if inputs.get("location_error") == "TASK_NOT_FOUND":
        return make_result(inputs, "TASK_NOT_FOUND", None, exit_code=2)

    if inputs.get("program"):
        return make_result(
            inputs,
            "PROGRAM_DELEGATED",
            "execute-program",
            True,
            extra_warnings=["program_state_not_resolved"],
        )

    plan_present = artifacts["plan"]["present"]
    plan_review_present = artifacts["plan_review"]["present"]
    execution_present = artifacts["execution"]["present"]
    review_present = artifacts["review"]["present"]
    acceptance_present = artifacts["acceptance"]["present"]
    any_artifact = any(artifacts[key]["present"] for key in DEFAULT_ARTIFACTS)

    if not any_artifact:
        return make_result(inputs, "NOT_STARTED", "prepare-task")

    if execution_present and (not plan_present or not plan_review_present):
        return resolve_legacy(inputs)

    investigation = (
        resolve_investigation(artifacts["investigation"]["text"])
        if artifacts["investigation"]["present"]
        else {"status": None, "preparation": None}
    )
    plan_review = (
        resolve_plan_review(artifacts["plan_review"]["text"])
        if plan_review_present
        else {
            "verdict": None,
            "line": None,
            "pending": False,
            "latest_cycle": 1,
            "review_mode": "INITIAL_REVIEW",
        }
    )
    execution = (
        resolve_execution(artifacts["execution"]["text"])
        if execution_present
        else {"state": None, "line": None}
    )
    review = resolve_review(artifacts["review"]["text"]) if review_present else {
        "verdict": None,
        "line": None,
        "pending": False,
    }
    readiness = (
        resolve_manual_acceptance(artifacts["review"]["text"])
        if review_present
        else {"state": None, "line": None}
    )
    acceptance = (
        resolve_acceptance(artifacts["acceptance"]["text"])
        if acceptance_present
        else {"state": None, "line": None}
    )

    if not plan_present:
        if investigation["status"] == "ALREADY_IMPLEMENTED" or investigation[
            "preparation"
        ] == "ALREADY_SATISFIED":
            return make_result(inputs, "ALREADY_SATISFIED")
        if investigation["status"] == "UNDETERMINED":
            return make_result(
                inputs, "NEEDS_MORE_INVESTIGATION", "investigate-task"
            )
        return make_result(inputs, "PREPARATION_INCOMPLETE", "prepare-task")

    if not plan_review_present and not execution_present:
        return make_result(
            inputs, "READY_FOR_PLAN_REVIEW", "review-approved-plan"
        )

    if plan_review_present and plan_review["pending"]:
        return make_result(
            inputs, "PLAN_REVIEW_INCOMPLETE", "review-approved-plan"
        )

    verdict = plan_review["verdict"]
    if verdict == "PLAN_REFINEMENT_REQUIRED":
        return make_result(
            inputs, "PLAN_REFINEMENT_REQUIRED", "refine-plan"
        )
    if verdict in ("PLAN_REFINED", "PLAN_UNCHANGED"):
        return make_result(
            inputs, "PLAN_REVALIDATION_REQUIRED", "review-approved-plan"
        )
    if verdict == "REVIEW_SCOPE_CHANGED":
        return make_result(
            inputs, "PLAN_REVIEW_SCOPE_CHANGED", "review-approved-plan"
        )
    if verdict == "NEEDS_MORE_INVESTIGATION":
        return make_result(
            inputs, "NEEDS_MORE_INVESTIGATION", "investigate-task"
        )
    if verdict != "PLAN_APPROVED":
        return make_result(
            inputs,
            "TASK_STATE_AMBIGUOUS",
            "review-approved-plan",
            ambiguous_reason="plan review has no recognized verdict",
            exit_code=3,
        )

    if not execution_present:
        if review_present or acceptance_present:
            return make_result(
                inputs,
                "TASK_STATE_AMBIGUOUS",
                "review-task",
                ambiguous_reason=(
                    "PLAN_APPROVED without an execution report but with review/acceptance artifacts"
                ),
                exit_code=3,
            )
        return make_result(
            inputs,
            "READY_TO_EXECUTE",
            "execute-approved-plan",
            True,
            "INITIAL_IMPLEMENTATION",
        )

    if execution["state"] == "PLAN_NOT_READY":
        return make_result(
            inputs, "EXECUTION_BLOCKED_BY_PLAN", "review-approved-plan"
        )
    if execution["state"] == "PLAN_BLOCKED":
        return make_result(inputs, "PLAN_BLOCKED", "prepare-task")
    if execution["state"] == "IMPLEMENTATION_INCOMPLETE":
        return make_result(
            inputs,
            "IMPLEMENTATION_INCOMPLETE",
            "execute-approved-plan",
            True,
            "REVIEW_CORRECTION",
        )
    if execution["state"] != "IMPLEMENTED":
        return make_result(
            inputs,
            "TASK_STATE_AMBIGUOUS",
            "review-task",
            ambiguous_reason="execution report has no recognized state",
            exit_code=3,
        )

    if not review_present:
        return make_result(
            inputs, "READY_FOR_FINAL_REVIEW", "review-task"
        )
    if review["pending"]:
        return make_result(
            inputs, "FINAL_REVIEW_INCOMPLETE", "review-task"
        )
    if review["verdict"] == "CHANGES_REQUIRED":
        return make_result(
            inputs,
            "CHANGES_REQUIRED",
            "execute-approved-plan",
            True,
            "REVIEW_CORRECTION",
        )
    if review["verdict"] != "APPROVED":
        return make_result(
            inputs,
            "TASK_STATE_AMBIGUOUS",
            "review-task",
            ambiguous_reason="implementation review has no recognized verdict",
            exit_code=3,
        )

    if acceptance_present:
        if acceptance["state"] == "MANUAL_VALIDATION_RECOMMENDED":
            return make_result(inputs, "AWAITING_MANUAL_ACCEPTANCE")
        if acceptance["state"] == "MANUAL_VALIDATION_NOT_NEEDED":
            return make_result(inputs, "DONE")
        if acceptance["state"] == "ACCEPTANCE_NOT_READY":
            return make_result(
                inputs, "ACCEPTANCE_NOT_READY", "review-task"
            )
        return make_result(
            inputs,
            "TASK_STATE_AMBIGUOUS",
            "review-task",
            ambiguous_reason="acceptance plan has no recognized decision",
            exit_code=3,
        )

    if readiness["state"] == "MANUAL_ACCEPTANCE_NOT_NEEDED":
        return make_result(inputs, "DONE")
    if readiness["state"] == "NOT_READY_FOR_MANUAL_ACCEPTANCE":
        return make_result(
            inputs,
            "REVIEW_READINESS_CONFLICT",
            "review-task",
            ambiguous_reason="APPROVED with NOT_READY_FOR_MANUAL_ACCEPTANCE",
            exit_code=3,
        )
    if readiness["state"] in (None, "READY_FOR_MANUAL_ACCEPTANCE"):
        return make_result(
            inputs,
            "READY_FOR_ACCEPTANCE",
            "acceptance-test-plan",
            extra_warnings=(
                ["manual_acceptance_readiness_unknown"]
                if readiness["state"] is None
                else []
            ),
        )

    return make_result(
        inputs,
        "TASK_STATE_AMBIGUOUS",
        "review-task",
        ambiguous_reason="unrecognized manual acceptance readiness",
        exit_code=3,
    )


# ---------------------------------------------------------------------------
# Location resolution
# ---------------------------------------------------------------------------


def resolve_location(task, workspace, workspaces_root, toolkit_root, config, names):
    warnings = []
    if workspace:
        validate_slug(workspace, "workspace", allow_underscore=True)
        task_dir = config_task_dir(toolkit_root, config, workspace, task)
        if not task_dir.is_dir():
            alternate = workspaces_root / workspace / "tasks" / task
            if alternate.is_dir():
                task_dir = alternate
        if not (within(task_dir, toolkit_root) or within(task_dir, workspaces_root)):
            task_dir = None
        program_dir = workspaces_root / workspace / "programs" / task
        program_present = (program_dir / "program.md").is_file()
        if task_dir is not None and task_dir.is_dir():
            if program_present:
                warnings.append("task_and_program_same_slug")
            return {
                "task": task,
                "workspace": workspace,
                "task_dir": task_dir,
                "program": False,
                "warnings": warnings,
            }
        if program_present:
            return {
                "task": task,
                "workspace": workspace,
                "task_dir": None,
                "program": True,
                "warnings": ["program_state_not_resolved"],
            }
        return {
            "task": task,
            "workspace": workspace,
            "task_dir": None,
            "program": False,
            "location_error": "TASK_NOT_FOUND",
            "warnings": warnings,
        }

    matches = []
    if workspaces_root.is_dir():
        for candidate in sorted(workspaces_root.iterdir()):
            if not candidate.is_dir():
                continue
            task_dir = candidate / "tasks" / task
            if task_dir.is_dir():
                matches.append(task_dir)
    if len(matches) > 1:
        return {
            "task": task,
            "workspace": None,
            "task_dir": None,
            "program": False,
            "location_error": "TASK_AMBIGUOUS_WORKSPACE",
            "matches": matches,
            "warnings": [],
        }
    if len(matches) == 1:
        task_dir = matches[0]
        resolved_workspace = task_dir.parent.parent.name
        program_dir = workspaces_root / resolved_workspace / "programs" / task
        if (program_dir / "program.md").is_file():
            warnings.append("task_and_program_same_slug")
        return {
            "task": task,
            "workspace": resolved_workspace,
            "task_dir": task_dir,
            "program": False,
            "warnings": warnings,
        }

    programs = []
    if workspaces_root.is_dir():
        for candidate in sorted(workspaces_root.iterdir()):
            if not candidate.is_dir():
                continue
            program_dir = candidate / "programs" / task
            if (program_dir / "program.md").is_file():
                programs.append(program_dir)
    if len(programs) > 1:
        return {
            "task": task,
            "workspace": None,
            "task_dir": None,
            "program": False,
            "location_error": "TASK_AMBIGUOUS_WORKSPACE",
            "matches": programs,
            "warnings": [],
        }
    if len(programs) == 1:
        return {
            "task": task,
            "workspace": programs[0].parent.parent.name,
            "task_dir": None,
            "program": True,
            "warnings": ["program_state_not_resolved"],
        }
    return {
        "task": task,
        "workspace": None,
        "task_dir": None,
        "program": False,
        "location_error": "TASK_NOT_FOUND",
        "warnings": [],
    }


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------


def json_public(result):
    return {key: value for key, value in result.items() if not key.startswith("_")}


def print_json(result):
    sys.stdout.write(json.dumps(json_public(result), ensure_ascii=False, indent=2))
    sys.stdout.write("\n")


def print_human(result):
    print("TASK: %s" % result["task"])
    print("WORKSPACE: %s" % (result["workspace"] or "-"))
    print("STATE: %s" % result["state"])
    print("NEXT: %s" % (result["next_skill"] or "-"))
    print("AUTHORIZE: %s" % ("yes" if result["authorization_required"] else "no"))
    print("EVIDENCE:")
    if result["evidence"]:
        for item in result["evidence"]:
            print("  - %s" % item)
    else:
        print("  -")
    print("WARNINGS:")
    if result["warnings"]:
        for item in result["warnings"]:
            print("  - %s" % item)
    else:
        print("  -")
    print("PROMPT:")
    print(result["prompt"])


def emit(result, args):
    if args.json:
        print_json(result)
    elif args.prompt:
        sys.stdout.write(result["prompt"])
        sys.stdout.write("\n")
    else:
        print_human(result)
    return result.get("_exit_code", 0)


# ---------------------------------------------------------------------------
# Self-test
# ---------------------------------------------------------------------------


SPECIAL_CASES = (
    "task-not-found",
    "workspace-ambiguous",
    "config-error",
    "program-delegated",
    "program-without-workspace",
)


def load_case_artifacts(case_dir):
    names = dict(DEFAULT_ARTIFACTS)
    return read_artifacts(case_dir, names)


def case_inputs(case_dir, name, names):
    return {
        "task": name,
        "workspace": "self-test",
        "task_dir": case_dir,
        "artifacts": load_case_artifacts(case_dir),
        "names": names,
        "program": False,
        "warnings": [],
    }


def check_expected(result, expected):
    failures = []
    if "state" in expected and result["state"] != expected["state"]:
        failures.append("state %r != %r" % (result["state"], expected["state"]))
    if "next_skill" in expected and result["next_skill"] != expected["next_skill"]:
        failures.append(
            "next_skill %r != %r" % (result["next_skill"], expected["next_skill"])
        )
    if "authorization_required" in expected and result[
        "authorization_required"
    ] != expected["authorization_required"]:
        failures.append(
            "authorization_required %r != %r"
            % (result["authorization_required"], expected["authorization_required"])
        )
    if "execution_mode" in expected and result["execution_mode"] != expected[
        "execution_mode"
    ]:
        failures.append(
            "execution_mode %r != %r"
            % (result["execution_mode"], expected["execution_mode"])
        )
    if "latest_cycle" in expected and result["plan_review"].get(
        "latest_cycle"
    ) != expected["latest_cycle"]:
        failures.append(
            "latest_cycle %r != %r"
            % (result["plan_review"].get("latest_cycle"), expected["latest_cycle"])
        )
    if "review_mode" in expected and result["plan_review"].get(
        "review_mode"
    ) != expected["review_mode"]:
        failures.append(
            "review_mode %r != %r"
            % (result["plan_review"].get("review_mode"), expected["review_mode"])
        )
    if "exit_code" in expected and result.get("_exit_code") != expected["exit_code"]:
        failures.append(
            "exit_code %r != %r" % (result.get("_exit_code"), expected["exit_code"])
        )
    for warning in expected.get("warning_contains", []):
        if warning not in result["warnings"]:
            failures.append("missing warning %r" % warning)
    for text in expected.get("prompt_contains", []):
        if text not in result["prompt"]:
            failures.append("prompt missing %r" % text)
    for text in expected.get("verdict_evidence_contains", []):
        value = result["review"].get("verdict_evidence") or ""
        if text not in value:
            failures.append("verdict evidence %r missing %r" % (value, text))
    for text in expected.get("manual_evidence_contains", []):
        value = result["review"].get("manual_acceptance_evidence") or ""
        if text not in value:
            failures.append("manual evidence %r missing %r" % (value, text))
    return failures


def run_self_test():
    skill_dir = Path(__file__).resolve().parent
    cases_dir = skill_dir / "fixtures" / "cases"
    expected_dir = skill_dir / "fixtures" / "expected"

    if not cases_dir.is_dir() or not expected_dir.is_dir():
        print("SELF-TEST FAIL: fixtures not found under %s" % skill_dir)
        return 1

    names = dict(DEFAULT_ARTIFACTS)
    failures = 0
    case_dirs = sorted([p for p in cases_dir.iterdir() if p.is_dir()])
    if not case_dirs:
        print("SELF-TEST FAIL: no fixture cases")
        return 1

    for case_dir in case_dirs:
        name = case_dir.name
        expected_path = expected_dir / (name + ".json")
        if not expected_path.is_file():
            print("SELF-TEST FAIL %s: missing expected file" % name)
            failures += 1
            continue
        expected = json.loads(expected_path.read_text(encoding="utf-8"))

        if name == "task-not-found":
            with tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                location = resolve_location(name, None, root, root, {"workspaces": {}}, names)
                inputs = {
                    "task": name,
                    "workspace": None,
                    "task_dir": None,
                    "artifacts": empty_artifacts(names),
                    "names": names,
                    "program": False,
                    "location_error": location.get("location_error"),
                    "warnings": location.get("warnings", []),
                }
                result = resolve_lifecycle(inputs)
        elif name == "workspace-ambiguous":
            with tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                for workspace_name in ("alpha", "beta"):
                    (root / workspace_name / "tasks" / name).mkdir(parents=True)
                location = resolve_location(name, None, root, root, {"workspaces": {}}, names)
                inputs = {
                    "task": name,
                    "workspace": None,
                    "task_dir": None,
                    "artifacts": empty_artifacts(names),
                    "names": names,
                    "program": False,
                    "location_error": location.get("location_error"),
                    "matches": location.get("matches", []),
                    "warnings": location.get("warnings", []),
                }
                result = resolve_lifecycle(inputs)
        elif name == "config-error":
            with tempfile.TemporaryDirectory() as temp:
                bad = Path(temp) / "defaults.yaml"
                bad.write_text(
                    'workspaces:\n  task_root: bad: value\nartifacts:\n  plan: "plan.md"\n',
                    encoding="utf-8",
                )
                try:
                    parse_defaults(bad)
                except ConfigError:
                    result = {
                        "schema_version": SCHEMA_VERSION,
                        "task": name,
                        "workspace": None,
                        "state": "CONFIG_ERROR",
                        "next_skill": None,
                        "execution_mode": None,
                        "authorization_required": False,
                        "prompt": "",
                        "warnings": [],
                        "review": {},
                        "_exit_code": 2,
                    }
                else:
                    result = {
                        "schema_version": SCHEMA_VERSION,
                        "task": name,
                        "workspace": None,
                        "state": "UNEXPECTED",
                        "next_skill": None,
                        "execution_mode": None,
                        "authorization_required": False,
                        "prompt": "",
                        "warnings": [],
                        "review": {},
                        "_exit_code": 0,
                    }
        elif name == "program-delegated":
            inputs = case_inputs(case_dir, name, names)
            inputs["program"] = True
            inputs["warnings"] = ["program_state_not_resolved"]
            result = resolve_lifecycle(inputs)
        elif name == "program-without-workspace":
            with tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                program_dir = root / "gamma" / "programs" / name
                program_dir.mkdir(parents=True)
                (program_dir / "program.md").write_text("# Program\n", encoding="utf-8")
                location = resolve_location(name, None, root, root, {"workspaces": {}}, names)
                inputs = {
                    "task": name,
                    "workspace": location.get("workspace"),
                    "task_dir": None,
                    "artifacts": empty_artifacts(names),
                    "names": names,
                    "program": location.get("program", False),
                    "warnings": location.get("warnings", []),
                }
                result = resolve_lifecycle(inputs)
        else:
            inputs = case_inputs(case_dir, name, names)
            result = resolve_lifecycle(inputs)

        problems = check_expected(result, expected)
        if problems:
            failures += 1
            print("SELF-TEST FAIL %s: %s" % (name, "; ".join(problems)))
        else:
            print("SELF-TEST PASS %s" % name)

    if failures:
        print("SELF-TEST FAILED (%d case(s))" % failures)
        return 1
    print("SELF-TEST PASSED (%d cases)" % len(case_dirs))
    return 0


# ---------------------------------------------------------------------------
# Audit
# ---------------------------------------------------------------------------


def run_audit(workspaces_root, toolkit_root, config, names):
    if not workspaces_root.is_dir():
        sys.stderr.write("workspaces root not found: %s\n" % workspaces_root)
        return 2
    rows = []
    for workspace_dir in sorted(workspaces_root.iterdir()):
        if not workspace_dir.is_dir():
            continue
        tasks_dir = workspace_dir / "tasks"
        if not tasks_dir.is_dir():
            continue
        for task_dir in sorted(tasks_dir.iterdir()):
            if not task_dir.is_dir():
                continue
            workspace = workspace_dir.name
            task = task_dir.name
            try:
                validate_slug(workspace, "workspace", allow_underscore=True)
                validate_slug(task, "task")
            except ConfigError:
                rows.append("%s/%s\tINVALID_SLUG\t-" % (workspace, task))
                continue
            artifacts = read_artifacts(task_dir, names)
            inputs = {
                "task": task,
                "workspace": workspace,
                "task_dir": task_dir,
                "artifacts": artifacts,
                "names": names,
                "program": False,
                "warnings": [],
            }
            result = resolve_lifecycle(inputs)
            rows.append(
                "%s/%s\t%s\t%s"
                % (workspace, task, result["state"], result["next_skill"] or "-")
            )
    for row in rows:
        print(row)
    return 0


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def parse_args(argv):
    parser = argparse.ArgumentParser(
        description="Resolve the lifecycle state of a toolkit task from its artifacts."
    )
    parser.add_argument("--task")
    parser.add_argument("--workspace")
    parser.add_argument("--workspaces-root")
    parser.add_argument("--toolkit-root")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--prompt", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--audit", action="store_true")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv if argv is not None else sys.argv[1:])

    if args.json and args.prompt:
        sys.stderr.write("--json and --prompt are mutually exclusive\n")
        return 2
    if args.self_test and args.audit:
        sys.stderr.write("--self-test and --audit are mutually exclusive\n")
        return 2
    if args.task and (args.self_test or args.audit):
        sys.stderr.write("--task cannot be combined with --self-test or --audit\n")
        return 2

    if args.self_test:
        return run_self_test()

    try:
        toolkit_root = discover_toolkit_root(args.toolkit_root)
        config = parse_defaults(toolkit_root / "config" / "defaults.yaml")
    except ConfigError as error:
        sys.stderr.write("CONFIG_ERROR: %s\n" % error)
        return 2

    names = artifact_names(config)

    if args.audit:
        try:
            workspaces_root = workspaces_root_from(args, toolkit_root)
        except ConfigError as error:
            sys.stderr.write("CONFIG_ERROR: %s\n" % error)
            return 2
        return run_audit(workspaces_root, toolkit_root, config, names)

    if not args.task:
        sys.stderr.write("--task is required unless --self-test or --audit is used\n")
        return 2

    try:
        validate_slug(args.task, "task")
        workspaces_root = workspaces_root_from(args, toolkit_root)
        location = resolve_location(
            args.task,
            args.workspace,
            workspaces_root,
            toolkit_root,
            config,
            names,
        )
    except ConfigError as error:
        sys.stderr.write("CONFIG_ERROR: %s\n" % error)
        return 2

    if location.get("location_error"):
        inputs = {
            "task": args.task,
            "workspace": location.get("workspace"),
            "task_dir": None,
            "artifacts": empty_artifacts(names),
            "names": names,
            "program": False,
            "location_error": location.get("location_error"),
            "matches": location.get("matches", []),
            "warnings": location.get("warnings", []),
        }
        result = resolve_lifecycle(inputs)
        return emit(result, args)

    task_dir = location["task_dir"]
    if task_dir is not None:
        artifacts = read_artifacts(task_dir, names)
    else:
        artifacts = empty_artifacts(names)

    inputs = {
        "task": args.task,
        "workspace": location.get("workspace"),
        "task_dir": task_dir,
        "artifacts": artifacts,
        "names": names,
        "program": location.get("program", False),
        "warnings": location.get("warnings", []),
    }
    result = resolve_lifecycle(inputs)
    return emit(result, args)


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, OSError):
        pass
    sys.exit(main())

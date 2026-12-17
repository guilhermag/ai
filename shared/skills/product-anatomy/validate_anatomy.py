#!/usr/bin/env python3
"""Validate product anatomy packages against Anatomy Spec v1.

This validator is self-contained: it uses only the Python standard library,
does not read toolkit configuration, and does not modify any file.

Usage:
    validate_anatomy.py <package-dir> [--reference-root <dir>] [--json]

Exit codes:
    0  package is valid (warnings may be present)
    1  package has one or more validation errors (including per-file READ_ERROR)
    2  invalid invocation, missing package/reference path, or top-level I/O error
"""

from __future__ import annotations

import argparse
import datetime as _datetime
import json
import re
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 1

MAPA_MAX_LINES = 65
MAPA_MAX_BYTES = 5120
ANATOMIA_WARN_LINES = 300
ANATOMIA_WARN_BYTES = 30 * 1024
NAVIGATION_LINE_THRESHOLD = 100
MAX_FLOW_DEPTH = 64

VALID_TIPOS = ("mapa", "anatomia", "ficha", "anexo")
VALID_ESCOPOS = ("repositorio-unico", "familia-repositorios", "plataforma-transversal")
VALID_STATUS = ("rascunho", "ativa", "desatualizada")
VALID_MODULES = (
    "ui-componentes",
    "backend-contratos-dados",
    "migracao-gerador",
    "biblioteca-sdk",
    "cli-automacao",
    "monorepo",
    "banco-plsql",
)
REQUIRED_COMMON_KEYS = (
    "schema_version",
    "tipo",
    "id",
    "produto",
    "escopo",
    "status",
    "verificado_em",
    "fontes",
    "relacionados",
)
GATE_SECTIONS = (1, 2, 4, 5)

WHEN_READ_HEADERS = {"quando ler", "when to read", "when to open"}
SECTION_HEADERS = {"secao", "section"}
STATE_HEADERS = {"estado", "status", "state"}
READY_STATES = {"pronta", "ready"}

ABSOLUTE_PATH_RE = re.compile(
    r"(?i)(?<![A-Za-z0-9._~-])(?:"
    r"[A-Za-z]:[\\/]+(?:Users|dev)(?:[\\/]+|(?![A-Za-z0-9._-]))"
    r"|/(?:Users|home)(?:/|(?![A-Za-z0-9._-]))"
    r")"
)
WORKFLOW_LEAK_PATTERNS = (
    ("skill diagnosticar", re.compile(r"skill\s+diagnosticar", re.IGNORECASE)),
    ("Regra para o Coder", re.compile(r"regra\s+para\s+o\s+coder", re.IGNORECASE)),
    ("O pipeline", re.compile(r"(?<![A-Za-z0-9])O pipeline(?![A-Za-z0-9])")),
    ("workspaces/", re.compile(r"workspaces[/\\]", re.IGNORECASE)),
)

ID_DEFINITION_PATTERNS = (
    re.compile(r"^\s{0,3}#{1,6}\s+(?:\*\*|__)?([AO]\d+)(?:\*\*|__)?(?=\s|[.:)\-–—]|$)"),
    re.compile(r"^\s{0,3}(?:\*\*|__)([AO]\d+)[.:)—–-]"),
    re.compile(r"^\s{0,3}(?:\*\*|__)([AO]\d+)(?:\*\*|__)(?=\s|[.:)]|$)"),
    re.compile(r"^\s*[-*]\s+(?:\*\*|__)([AO]\d+)(?:\*\*|__)?(?=\s|[.:)—–-]|$)"),
)


class YamlSubsetError(ValueError):
    """Raised when frontmatter is outside the supported YAML subset."""

    def __init__(self, message: str, line: int | None = None) -> None:
        super().__init__(message)
        self.line = line


@dataclass(frozen=True)
class Finding:
    severity: str
    code: str
    file: str
    message: str
    line: int | None = None

    def as_dict(self) -> dict[str, Any]:
        return {
            "severity": self.severity,
            "code": self.code,
            "file": self.file,
            "line": self.line,
            "message": self.message,
        }


@dataclass(frozen=True)
class FileMetrics:
    path: str
    tipo: str | None
    status: str | None
    lines: int
    bytes: int

    def as_dict(self) -> dict[str, Any]:
        return {
            "path": self.path,
            "tipo": self.tipo,
            "status": self.status,
            "lines": self.lines,
            "bytes": self.bytes,
        }


@dataclass
class Candidate:
    path: Path
    rel: str
    layout_rel: str
    text: str
    lines: list[str]
    frontmatter: dict[str, Any]
    closing_index: int
    raw_size: int

    @property
    def body_lines(self) -> list[str]:
        return self.lines[self.closing_index + 1 :]

    @property
    def body_start_line(self) -> int:
        return self.closing_index + 2

    @property
    def line_count(self) -> int:
        return len(self.lines)

    @property
    def byte_count(self) -> int:
        return self.raw_size


@dataclass(frozen=True)
class MarkdownTable:
    line: int
    header: list[str]
    rows: list[tuple[int, list[str]]]


@dataclass(frozen=True)
class YamlLine:
    number: int
    indent: int
    content: str


class Report:
    def __init__(self, package_root: Path, reference_root: Path) -> None:
        self.package_root = package_root
        self.reference_root = reference_root
        self.findings: list[Finding] = []
        self.files: list[FileMetrics] = []

    def error(
        self, code: str, file: str, message: str, line: int | None = None
    ) -> None:
        self.findings.append(Finding("error", code, file, message, line))

    def warning(
        self, code: str, file: str, message: str, line: int | None = None
    ) -> None:
        self.findings.append(Finding("warning", code, file, message, line))

    def add_file(self, path: Path, text: str, raw: bytes, fm: dict[str, Any] | None) -> None:
        tipo = fm.get("tipo") if fm else None
        status = fm.get("status") if fm else None
        self.files.append(
            FileMetrics(
                path=path,
                tipo=tipo if isinstance(tipo, str) else None,
                status=status if isinstance(status, str) else None,
                lines=len(text.splitlines()),
                bytes=len(raw),
            )
        )

    def as_dict(self) -> dict[str, Any]:
        findings = sorted(
            self.findings,
            key=lambda item: (item.file, item.line or 0, item.code, item.message),
        )
        files = sorted(self.files, key=lambda item: item.path)
        errors = sum(1 for item in findings if item.severity == "error")
        warnings = sum(1 for item in findings if item.severity == "warning")
        valid = errors == 0
        return {
            "schema_version": SCHEMA_VERSION,
            "valid": valid,
            "exit_code": 0 if valid else 1,
            "package_root": str(self.package_root),
            "reference_root": str(self.reference_root),
            "summary": {
                "files": len(files),
                "errors": errors,
                "warnings": warnings,
            },
            "files": [item.as_dict() for item in files],
            "findings": [item.as_dict() for item in findings],
        }


# ---------------------------------------------------------------------------
# Minimal YAML subset parser (stdlib only)
# ---------------------------------------------------------------------------


def _is_sequence_item(content: str) -> bool:
    return content == "-" or content.startswith("- ")


def _prepare_yaml_lines(fm_lines: list[str], first_line_no: int) -> list[YamlLine]:
    prepared: list[YamlLine] = []
    for offset, raw in enumerate(fm_lines):
        lineno = first_line_no + offset
        raw = raw.rstrip("\r\n")
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        leading = raw[: len(raw) - len(raw.lstrip(" \t"))]
        if "\t" in leading:
            raise YamlSubsetError("tab indentation is not allowed", lineno)
        indent = len(raw) - len(raw.lstrip(" "))
        content = raw[indent:]
        prepared.append(YamlLine(lineno, indent, content))
    return prepared


_UNSUPPORTED_SCALAR_PREFIXES = ("&", "*", "!", "|", ">")


def _ensure_no_surrogates(value: str, line: int) -> str:
    if any(0xD800 <= ord(ch) <= 0xDFFF for ch in value):
        raise YamlSubsetError("unpaired surrogate in quoted scalar", line)
    return value


def _parse_scalar(text: str, line: int) -> Any:
    text = text.strip()
    if not text:
        return None
    if text.startswith('"'):
        if len(text) < 2 or not text.endswith('"'):
            raise YamlSubsetError("unterminated double-quoted scalar", line)
        try:
            value = json.loads(text)
        except json.JSONDecodeError as exc:
            raise YamlSubsetError(
                "invalid double-quoted scalar: %s" % exc.msg, line
            ) from exc
        if not isinstance(value, str):
            raise YamlSubsetError("double-quoted scalar must decode to a string", line)
        return _ensure_no_surrogates(value, line)
    if text.startswith("'"):
        if len(text) < 2 or not text.endswith("'"):
            raise YamlSubsetError("unterminated single-quoted scalar", line)
        return _ensure_no_surrogates(text[1:-1].replace("''", "'"), line)
    if text.startswith(_UNSUPPORTED_SCALAR_PREFIXES):
        raise YamlSubsetError(
            "unsupported YAML anchors, aliases, tags, or block scalars", line
        )
    if re.search(r"(?:^|\s)#", text):
        raise YamlSubsetError(
            "inline comments are not supported; move the comment to its own line",
            line,
        )
    lowered = text.lower()
    if lowered in ("null", "~"):
        return None
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    if re.fullmatch(r"[+-]?\d+", text):
        try:
            return int(text)
        except ValueError as exc:
            raise YamlSubsetError("integer scalar is too large", line) from exc
    if re.fullmatch(r"[+-]?(?:\d+\.\d*|\.\d+)", text):
        try:
            return float(text)
        except ValueError as exc:
            raise YamlSubsetError("invalid numeric scalar", line) from exc
    return text


class _FlowParser:
    """Parse one-line YAML flow collections and quoted scalars."""

    def __init__(self, text: str, line: int) -> None:
        self.text = text
        self.line = line
        self.pos = 0
        self.depth = 0

    def parse(self) -> Any:
        value = self._value()
        self._skip_ws()
        if self.pos != len(self.text):
            raise YamlSubsetError(
                "unexpected trailing characters in flow value", self.line
            )
        return value

    def _skip_ws(self) -> None:
        while self.pos < len(self.text) and self.text[self.pos] in " \t":
            self.pos += 1

    def _peek(self) -> str | None:
        if self.pos >= len(self.text):
            return None
        return self.text[self.pos]

    def _quoted_double(self) -> str:
        start = self.pos
        self.pos += 1
        escaped = False
        while self.pos < len(self.text):
            ch = self.text[self.pos]
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                self.pos += 1
                token = self.text[start : self.pos]
                try:
                    value = json.loads(token)
                except json.JSONDecodeError as exc:
                    raise YamlSubsetError(
                        "invalid double-quoted scalar: %s" % exc.msg, self.line
                    ) from exc
                if not isinstance(value, str):
                    raise YamlSubsetError(
                        "double-quoted scalar must decode to a string", self.line
                    )
                return _ensure_no_surrogates(value, self.line)
            self.pos += 1
        raise YamlSubsetError("unterminated double-quoted scalar", self.line)

    def _quoted_single(self) -> str:
        self.pos += 1
        parts: list[str] = []
        while self.pos < len(self.text):
            ch = self.text[self.pos]
            if ch == "'":
                if self.pos + 1 < len(self.text) and self.text[self.pos + 1] == "'":
                    parts.append("'")
                    self.pos += 2
                    continue
                self.pos += 1
                return _ensure_no_surrogates("".join(parts), self.line)
            parts.append(ch)
            self.pos += 1
        raise YamlSubsetError("unterminated single-quoted scalar", self.line)

    def _bare(self) -> Any:
        start = self.pos
        while self.pos < len(self.text) and self.text[self.pos] not in ",]}":
            self.pos += 1
        raw = self.text[start : self.pos].strip()
        if not raw:
            raise YamlSubsetError("empty value in flow collection", self.line)
        return _parse_scalar(raw, self.line)

    def _value(self) -> Any:
        self._skip_ws()
        ch = self._peek()
        if ch is None:
            raise YamlSubsetError("unexpected end of flow value", self.line)
        if ch in "[{":
            if self.depth >= MAX_FLOW_DEPTH:
                raise YamlSubsetError(
                    "flow collection nesting exceeds %d levels" % MAX_FLOW_DEPTH,
                    self.line,
                )
            self.depth += 1
            try:
                if ch == "[":
                    return self._list()
                return self._map()
            finally:
                self.depth -= 1
        if ch == '"':
            return self._quoted_double()
        if ch == "'":
            return self._quoted_single()
        return self._bare()

    def _key(self) -> str:
        self._skip_ws()
        ch = self._peek()
        if ch is None:
            raise YamlSubsetError("missing key in flow mapping", self.line)
        if ch == '"':
            return self._quoted_double()
        if ch == "'":
            return self._quoted_single()
        start = self.pos
        while self.pos < len(self.text) and self.text[self.pos] not in ":,}":
            self.pos += 1
        key = self.text[start : self.pos].strip()
        if not key:
            raise YamlSubsetError("empty key in flow mapping", self.line)
        return key

    def _list(self) -> list[Any]:
        self.pos += 1
        items: list[Any] = []
        self._skip_ws()
        if self._peek() == "]":
            self.pos += 1
            return items
        while True:
            items.append(self._value())
            self._skip_ws()
            ch = self._peek()
            if ch == ",":
                self.pos += 1
                self._skip_ws()
                if self._peek() == "]":
                    self.pos += 1
                    return items
                continue
            if ch == "]":
                self.pos += 1
                return items
            raise YamlSubsetError("expected ',' or ']' in flow sequence", self.line)

    def _map(self) -> dict[str, Any]:
        self.pos += 1
        result: dict[str, Any] = {}
        self._skip_ws()
        if self._peek() == "}":
            self.pos += 1
            return result
        while True:
            key = self._key()
            self._skip_ws()
            if self._peek() != ":":
                raise YamlSubsetError(
                    "expected ':' after key in flow mapping", self.line
                )
            self.pos += 1
            value = self._value()
            if key in result:
                raise YamlSubsetError(
                    "duplicate key '%s' in flow mapping" % key, self.line
                )
            result[key] = value
            self._skip_ws()
            ch = self._peek()
            if ch == ",":
                self.pos += 1
                self._skip_ws()
                if self._peek() == "}":
                    self.pos += 1
                    return result
                continue
            if ch == "}":
                self.pos += 1
                return result
            raise YamlSubsetError("expected ',' or '}' in flow mapping", self.line)


_KEY_VALUE_RE = re.compile(r"^([A-Za-z0-9_-]+):(?:[ \t]+(.*)|[ \t]*)$")


def _split_key_value(content: str, line: int) -> tuple[str, str]:
    match = _KEY_VALUE_RE.match(content)
    if not match:
        raise YamlSubsetError("expected a 'key: value' mapping entry", line)
    key = match.group(1)
    raw = (match.group(2) or "").strip()
    return key, raw


def _looks_like_mapping_entry(content: str) -> bool:
    return bool(re.match(r"^[A-Za-z0-9_-]+:(?:[ \t]|$)", content))


class _MiniYamlParser:
    def __init__(self, lines: list[YamlLine]) -> None:
        self.lines = lines
        self.pos = 0

    def parse(self) -> dict[str, Any]:
        if not self.lines:
            return {}
        first = self.lines[0]
        if first.indent != 0:
            raise YamlSubsetError(
                "frontmatter must start at column 0", first.number
            )
        value = self._parse_block(0)
        if self.pos != len(self.lines):
            extra = self.lines[self.pos]
            raise YamlSubsetError("unexpected content after frontmatter block", extra.number)
        if not isinstance(value, dict):
            raise YamlSubsetError("frontmatter root must be a mapping", first.number)
        return value

    def _parse_block(self, indent: int) -> Any:
        first = self.lines[self.pos]
        if first.indent != indent:
            raise YamlSubsetError("unexpected indentation", first.number)
        if _is_sequence_item(first.content):
            return self._parse_sequence(indent)
        return self._parse_mapping(indent)

    def _parse_value(self, raw: str, parent_indent: int, line: int) -> Any:
        if raw == "":
            if self.pos < len(self.lines):
                nxt = self.lines[self.pos]
                if nxt.indent > parent_indent:
                    return self._parse_block(nxt.indent)
                if nxt.indent == parent_indent and _is_sequence_item(nxt.content):
                    return self._parse_sequence(parent_indent)
            return None
        if raw.startswith("[") or raw.startswith("{"):
            return _FlowParser(raw, line).parse()
        return _parse_scalar(raw, line)

    def _parse_mapping_entry(
        self, mapping: dict[str, Any], content: str, indent: int, line: int
    ) -> None:
        key, raw = _split_key_value(content, line)
        if key in mapping:
            raise YamlSubsetError("duplicate key '%s'" % key, line)
        mapping[key] = self._parse_value(raw, indent, line)

    def _parse_mapping(self, indent: int) -> dict[str, Any]:
        mapping: dict[str, Any] = {}
        while self.pos < len(self.lines):
            current = self.lines[self.pos]
            if current.indent < indent:
                break
            if current.indent > indent:
                raise YamlSubsetError("unexpected indentation", current.number)
            if _is_sequence_item(current.content):
                break
            self.pos += 1
            self._parse_mapping_entry(mapping, current.content, indent, current.number)
        return mapping

    def _parse_sequence(self, indent: int) -> list[Any]:
        items: list[Any] = []
        while self.pos < len(self.lines):
            current = self.lines[self.pos]
            if current.indent < indent:
                break
            if current.indent > indent:
                raise YamlSubsetError("unexpected indentation", current.number)
            if not _is_sequence_item(current.content):
                break
            after_dash = current.content[1:]
            if after_dash.strip() == "":
                self.pos += 1
                if self.pos < len(self.lines) and self.lines[self.pos].indent > indent:
                    items.append(self._parse_block(self.lines[self.pos].indent))
                else:
                    items.append(None)
                continue

            after_l = after_dash.lstrip(" ")
            spaces = len(after_dash) - len(after_l)
            content_indent = indent + 1 + spaces
            self.pos += 1

            if after_l.startswith(("[", "{", '"', "'")):
                items.append(self._parse_value(after_l, content_indent, current.number))
                continue

            if _looks_like_mapping_entry(after_l):
                item: dict[str, Any] = {}
                self._parse_mapping_entry(
                    item, after_l, content_indent, current.number
                )
                while self.pos < len(self.lines):
                    nxt = self.lines[self.pos]
                    if nxt.indent < content_indent:
                        break
                    if nxt.indent > content_indent:
                        raise YamlSubsetError(
                            "unexpected indentation in sequence mapping", nxt.number
                        )
                    if _is_sequence_item(nxt.content):
                        break
                    self.pos += 1
                    self._parse_mapping_entry(
                        item, nxt.content, content_indent, nxt.number
                    )
                items.append(item)
                continue

            items.append(_parse_scalar(after_l, current.number))
        return items


def parse_frontmatter(fm_lines: list[str], first_line_no: int = 2) -> dict[str, Any]:
    prepared = _prepare_yaml_lines(fm_lines, first_line_no)
    if not prepared:
        return {}
    try:
        return _MiniYamlParser(prepared).parse()
    except RecursionError as exc:
        raise YamlSubsetError("frontmatter nesting is too deep", first_line_no) from exc


# ---------------------------------------------------------------------------
# Markdown helpers
# ---------------------------------------------------------------------------


def _split_table_row(line: str) -> list[str] | None:
    stripped = line.strip()
    if "|" not in stripped:
        return None
    body = stripped
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|"):
        body = body[:-1]
    cells: list[str] = []
    buffer: list[str] = []
    escaped = False
    for ch in body:
        if escaped:
            buffer.append(ch)
            escaped = False
        elif ch == "\\":
            escaped = True
            buffer.append(ch)
        elif ch == "|":
            cells.append("".join(buffer).strip())
            buffer = []
        else:
            buffer.append(ch)
    cells.append("".join(buffer).strip())
    return cells


def _is_separator_row(cells: list[str]) -> bool:
    return bool(cells) and all(
        re.fullmatch(r":?-{3,}:?", cell.strip()) for cell in cells
    )


def _fenced_line_mask(lines: list[str]) -> list[bool]:
    """Mark lines that belong to a fenced code block (including fence lines)."""
    mask: list[bool] = []
    fence_char: str | None = None
    fence_len = 0
    for line in lines:
        leading_spaces = len(line) - len(line.lstrip(" "))
        stripped = line[leading_spaces:]
        match = (
            re.match(r"^(`{3,}|~{3,})(.*)$", stripped)
            if leading_spaces <= 3
            else None
        )
        if match:
            marker = match.group(1)
            rest = match.group(2)
            if fence_char is None:
                fence_char = marker[0]
                fence_len = len(marker)
                mask.append(True)
                continue
            if (
                marker[0] == fence_char
                and len(marker) >= fence_len
                and rest.strip() == ""
            ):
                fence_char = None
                fence_len = 0
                mask.append(True)
                continue
        mask.append(fence_char is not None)
    return mask


def _iter_tables(body_lines: list[str], body_start_line: int) -> list[MarkdownTable]:
    tables: list[MarkdownTable] = []
    fenced = _fenced_line_mask(body_lines)
    i = 0
    while i + 1 < len(body_lines):
        if fenced[i] or fenced[i + 1]:
            i += 1
            continue
        header = _split_table_row(body_lines[i])
        separator = _split_table_row(body_lines[i + 1])
        if (
            header is not None
            and separator is not None
            and len(header) == len(separator)
            and _is_separator_row(separator)
        ):
            rows: list[tuple[int, list[str]]] = []
            j = i + 2
            while j < len(body_lines):
                if fenced[j] or not body_lines[j].strip():
                    break
                cells = _split_table_row(body_lines[j])
                if cells is None:
                    break
                rows.append((body_start_line + j, cells))
                j += 1
            tables.append(
                MarkdownTable(
                    line=body_start_line + i,
                    header=header,
                    rows=rows,
                )
            )
            i = j
        else:
            i += 1
    return tables


def _clean_cell(cell: str) -> str:
    value = cell.strip()
    value = re.sub(r"`([^`]*)`", r"\1", value)
    value = value.replace("**", "").replace("__", "")
    value = value.replace("*", "")
    return value.strip()


def _norm_label(cell: str) -> str:
    value = _clean_cell(cell)
    value = unicodedata.normalize("NFKD", value)
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    value = value.lower()
    value = re.sub(r"\s+", " ", value)
    return value.strip(" .:")


def _is_coverage_table(table: MarkdownTable) -> bool:
    headers = [_norm_label(cell) for cell in table.header]
    return any(h in SECTION_HEADERS for h in headers) and any(
        h in STATE_HEADERS for h in headers
    )


def _has_when_read_column(table: MarkdownTable) -> bool:
    return any(_norm_label(cell) in WHEN_READ_HEADERS for cell in table.header)


def _parse_coverage_rows(
    tables: list[MarkdownTable],
) -> tuple[dict[int, tuple[str, int]], int | None, list[tuple[int, int, int]]]:
    coverage: dict[int, tuple[str, int]] = {}
    first_table_line: int | None = None
    duplicates: list[tuple[int, int, int]] = []
    for table in tables:
        if not _is_coverage_table(table):
            continue
        if first_table_line is None:
            first_table_line = table.line
        headers = [_norm_label(cell) for cell in table.header]
        section_idx = next(
            (idx for idx, value in enumerate(headers) if value in SECTION_HEADERS), 0
        )
        state_idx = next(
            (idx for idx, value in enumerate(headers) if value in STATE_HEADERS), 1
        )
        for line_no, cells in table.rows:
            if section_idx >= len(cells) or state_idx >= len(cells):
                continue
            section_cell = _norm_label(cells[section_idx])
            match = re.match(r"^(?:secao\s+)?(\d+)(?=(?:\s|$)|[.):](?!\d))", section_cell)
            if not match:
                continue
            section_no = int(match.group(1))
            state = _norm_label(cells[state_idx])
            if section_no in coverage:
                previous_state, previous_line = coverage[section_no]
                duplicates.append((section_no, previous_line, line_no))
                if previous_state in READY_STATES and state not in READY_STATES:
                    coverage[section_no] = (state, line_no)
                continue
            coverage[section_no] = (state, line_no)
    return coverage, first_table_line, duplicates


# ---------------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------------


def _is_nonempty_str(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _is_scalar_ref(value: Any) -> bool:
    if isinstance(value, bool):
        return False
    if isinstance(value, (str, int, float)):
        return bool(str(value).strip())
    return False


def _is_expected_anatomy_path(rel: Path) -> bool:
    if rel.name in ("mapa.md", "anatomia.md"):
        return True
    return any(part in ("_plataformas", "anexos") for part in rel.parts[:-1])


def _relative_display(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def _validate_common_fields(candidate: Candidate, report: Report) -> tuple[str | None, str | None, str | None, list[str]]:
    fm = candidate.frontmatter
    rel = candidate.rel

    for key in REQUIRED_COMMON_KEYS:
        if key not in fm:
            report.error("MISSING_FIELD", rel, "missing required frontmatter key '%s'" % key)

    schema_version = fm.get("schema_version")
    if "schema_version" in fm:
        is_one = (
            (isinstance(schema_version, int) and not isinstance(schema_version, bool) and schema_version == 1)
            or (isinstance(schema_version, str) and schema_version.strip() == "1")
        )
        if not is_one:
            report.error(
                "INVALID_FIELD",
                rel,
                "schema_version must be 1",
            )

    tipo_value = fm.get("tipo")
    tipo: str | None = None
    if "tipo" in fm:
        if isinstance(tipo_value, str) and tipo_value in VALID_TIPOS:
            tipo = tipo_value
        else:
            report.error(
                "INVALID_FIELD",
                rel,
                "tipo must be one of: %s" % ", ".join(VALID_TIPOS),
            )

    if "id" in fm and not _is_nonempty_str(fm.get("id")):
        report.error("INVALID_FIELD", rel, "id must be a non-empty string")
    if "produto" in fm and not _is_nonempty_str(fm.get("produto")):
        report.error("INVALID_FIELD", rel, "produto must be a non-empty string")

    escopo_value = fm.get("escopo")
    escopo: str | None = None
    if "escopo" in fm:
        if isinstance(escopo_value, str) and escopo_value in VALID_ESCOPOS:
            escopo = escopo_value
        else:
            report.error(
                "INVALID_FIELD",
                rel,
                "escopo must be one of: %s" % ", ".join(VALID_ESCOPOS),
            )

    status_value = fm.get("status")
    status: str | None = None
    if "status" in fm:
        if isinstance(status_value, str) and status_value in VALID_STATUS:
            status = status_value
        else:
            report.error(
                "INVALID_FIELD",
                rel,
                "status must be one of: %s" % ", ".join(VALID_STATUS),
            )

    if "verificado_em" in fm:
        date_value = fm.get("verificado_em")
        if not isinstance(date_value, str) or not re.fullmatch(
            r"\d{4}-\d{2}-\d{2}", date_value.strip()
        ):
            report.error(
                "INVALID_FIELD",
                rel,
                "verificado_em must use YYYY-MM-DD",
            )
        else:
            try:
                _datetime.date.fromisoformat(date_value.strip())
            except ValueError:
                report.error(
                    "INVALID_FIELD",
                    rel,
                    "verificado_em is not a valid calendar date",
                )

    repos: list[str] = []
    if "fontes" in fm:
        fontes = fm.get("fontes")
        if not isinstance(fontes, list) or not fontes:
            report.error(
                "INVALID_FIELD",
                rel,
                "fontes must be a non-empty list of {repo, ref} mappings",
            )
        else:
            for index, item in enumerate(fontes):
                if not isinstance(item, dict):
                    report.error(
                        "INVALID_FIELD",
                        rel,
                        "fontes[%d] must be a {repo, ref} mapping" % index,
                    )
                    continue
                repo = item.get("repo")
                ref = item.get("ref")
                if not _is_nonempty_str(repo):
                    report.error(
                        "INVALID_FIELD",
                        rel,
                        "fontes[%d].repo must be a non-empty string" % index,
                    )
                else:
                    repos.append(repo.strip())
                if not _is_scalar_ref(ref):
                    report.error(
                        "INVALID_FIELD",
                        rel,
                        "fontes[%d].ref must be a non-empty repo ref, commit, tag, or version"
                        % index,
                    )

    if "relacionados" in fm and not isinstance(fm.get("relacionados"), dict):
        report.error("INVALID_FIELD", rel, "relacionados must be a mapping of relative links")

    if tipo == "mapa":
        if "aplicavel_quando" not in fm:
            report.error(
                "MISSING_FIELD",
                rel,
                "missing required frontmatter key 'aplicavel_quando'",
            )
        else:
            applicable = fm.get("aplicavel_quando")
            if not isinstance(applicable, dict):
                report.error(
                    "INVALID_FIELD",
                    rel,
                    "aplicavel_quando must be a mapping with sinais_obrigatorios and excluir_quando",
                )
            else:
                for key in ("sinais_obrigatorios", "excluir_quando"):
                    if key not in applicable:
                        report.error(
                            "MISSING_FIELD",
                            rel,
                            "missing required frontmatter key 'aplicavel_quando.%s'" % key,
                        )
                        continue
                    value = applicable.get(key)
                    if not isinstance(value, list) or not all(
                        _is_nonempty_str(item) for item in value
                    ):
                        report.error(
                            "INVALID_FIELD",
                            rel,
                            "aplicavel_quando.%s must be a list of non-empty strings" % key,
                        )
                    elif key == "sinais_obrigatorios" and not value:
                        report.error(
                            "INVALID_FIELD",
                            rel,
                            "aplicavel_quando.sinais_obrigatorios must not be empty",
                        )

    if tipo == "anatomia":
        for key in ("arquetipo", "modulos_ativos"):
            if key not in fm:
                report.error(
                    "MISSING_FIELD",
                    rel,
                    "missing required frontmatter key '%s'" % key,
                )
        if "arquetipo" in fm and not _is_nonempty_str(fm.get("arquetipo")):
            report.error("INVALID_FIELD", rel, "arquetipo must be a non-empty string")
        if "modulos_ativos" in fm:
            modules = fm.get("modulos_ativos")
            if not isinstance(modules, list) or not all(
                isinstance(item, str) for item in modules
            ):
                report.error(
                    "INVALID_FIELD",
                    rel,
                    "modulos_ativos must be a list of module slugs",
                )
            else:
                seen_modules: set[str] = set()
                for module in modules:
                    if module not in VALID_MODULES:
                        report.error(
                            "INVALID_FIELD",
                            rel,
                            "unknown module '%s' in modulos_ativos (allowed: %s)"
                            % (module, ", ".join(VALID_MODULES)),
                        )
                    elif module in seen_modules:
                        report.error(
                            "INVALID_FIELD",
                            rel,
                            "duplicate module '%s' in modulos_ativos" % module,
                        )
                    seen_modules.add(module)

    if tipo == "ficha" and escopo is not None and escopo != "plataforma-transversal":
        report.error(
            "INVALID_FIELD",
            rel,
            "tipo: ficha requires escopo: plataforma-transversal",
        )

    return tipo, status, escopo, repos


def _validate_layout(candidate: Candidate, tipo: str, report: Report) -> None:
    rel_path = Path(candidate.layout_rel)
    parent_name = rel_path.parent.name
    if tipo == "mapa" and rel_path.name != "mapa.md":
        report.error(
            "INVALID_FILE_LOCATION",
            candidate.rel,
            "tipo: mapa must use the file name mapa.md",
        )
    elif tipo == "anatomia" and rel_path.name != "anatomia.md":
        report.error(
            "INVALID_FILE_LOCATION",
            candidate.rel,
            "tipo: anatomia must use the file name anatomia.md",
        )
    elif tipo == "ficha" and parent_name != "_plataformas":
        report.error(
            "INVALID_FILE_LOCATION",
            candidate.rel,
            "tipo: ficha must live directly under _plataformas/",
        )
    elif tipo == "anexo" and parent_name != "anexos":
        report.error(
            "INVALID_FILE_LOCATION",
            candidate.rel,
            "tipo: anexo must live directly under anexos/",
        )


def _validate_budget(candidate: Candidate, tipo: str, report: Report) -> None:
    lines = candidate.line_count
    size = candidate.byte_count
    if tipo == "mapa":
        if lines > MAPA_MAX_LINES:
            report.error(
                "MAPA_OVER_LINES",
                candidate.rel,
                "mapa.md has %d lines; hard limit is %d"
                % (lines, MAPA_MAX_LINES),
            )
        if size > MAPA_MAX_BYTES:
            report.error(
                "MAPA_OVER_BYTES",
                candidate.rel,
                "mapa.md has %d bytes; hard limit is %d"
                % (size, MAPA_MAX_BYTES),
            )
    elif tipo == "anatomia":
        if lines > ANATOMIA_WARN_LINES:
            report.warning(
                "ANATOMIA_OVER_LINES",
                candidate.rel,
                "anatomia.md has %d lines; target maximum is %d"
                % (lines, ANATOMIA_WARN_LINES),
            )
        if size > ANATOMIA_WARN_BYTES:
            report.warning(
                "ANATOMIA_OVER_BYTES",
                candidate.rel,
                "anatomia.md has %d bytes; warning threshold is %d bytes (30 KB)"
                % (size, ANATOMIA_WARN_BYTES),
            )


def _validate_navigation_and_gate(
    candidate: Candidate,
    tipo: str,
    status: str | None,
    escopo: str | None,
    repos: list[str],
    report: Report,
) -> None:
    if tipo not in ("anatomia", "ficha"):
        return

    tables = _iter_tables(candidate.body_lines, candidate.body_start_line)
    index_tables = [table for table in tables if _has_when_read_column(table)]
    coverage_tables = [table for table in tables if _is_coverage_table(table)]
    coverage: dict[int, tuple[str, int]] = {}
    first_table_line: int | None = None
    if coverage_tables:
        coverage, first_table_line, duplicates = _parse_coverage_rows(coverage_tables)
        for section_no, first_line, duplicate_line in duplicates:
            report.error(
                "DUPLICATE_COVERAGE_ROW",
                candidate.rel,
                "duplicate coverage row for section %d (first at line %d)"
                % (section_no, first_line),
                duplicate_line,
            )

    if tipo in ("anatomia", "ficha") and candidate.line_count > NAVIGATION_LINE_THRESHOLD:
        if not index_tables:
            report.error(
                "NAV_INDEX_MISSING",
                candidate.rel,
                "documents over %d lines require an index table with a 'Quando ler' column"
                % NAVIGATION_LINE_THRESHOLD,
            )
        if not coverage_tables:
            report.error(
                "NAV_COVERAGE_MISSING",
                candidate.rel,
                "documents over %d lines require a coverage table with Seção and Estado columns"
                % NAVIGATION_LINE_THRESHOLD,
            )

    if tipo != "anatomia" or status != "ativa":
        return

    if not coverage_tables:
        report.error(
            "GATE_COVERAGE_MISSING",
            candidate.rel,
            "status: ativa requires a coverage table with Seção and Estado columns",
        )
    else:
        for section in GATE_SECTIONS:
            if section not in coverage:
                report.error(
                    "GATE_SECTION_MISSING",
                    candidate.rel,
                    "status: ativa requires section %d in the coverage table" % section,
                    first_table_line,
                )
                continue
            state, row_line = coverage[section]
            if state not in READY_STATES:
                report.error(
                    "GATE_SECTION_NOT_READY",
                    candidate.rel,
                    "status: ativa requires section %d to be 'pronta' (found '%s')"
                    % (section, state or "empty"),
                    row_line,
                )

    if escopo == "familia-repositorios":
        distinct_repos = {repo.strip() for repo in repos if repo.strip()}
        if len(distinct_repos) < 2:
            report.error(
                "GATE_FAMILY_SAMPLES",
                candidate.rel,
                "status: ativa with escopo familia-repositorios requires at least 2 distinct repos in fontes (two samples or a sample plus a shared library)",
            )


def _is_absolute_or_uri(link: str) -> bool:
    if link.startswith(("/", "\\", "~")):
        return True
    if re.match(r"^[A-Za-z]:[\\/]", link):
        return True
    if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", link):
        return True
    return False


def _validate_related_links(
    candidate: Candidate, root: Path, report: Report
) -> None:
    relacionados = candidate.frontmatter.get("relacionados")
    if not isinstance(relacionados, dict):
        return

    root_resolved = root.resolve()

    def walk(value: Any, label: str) -> None:
        if isinstance(value, dict):
            for key, child in value.items():
                walk(child, "%s.%s" % (label, key))
            return
        if isinstance(value, list):
            for index, child in enumerate(value):
                walk(child, "%s[%d]" % (label, index))
            return
        if not isinstance(value, str):
            report.error(
                "INVALID_FIELD",
                candidate.rel,
                "relacionados%s must contain relative link strings" % label,
            )
            return

        link = value.strip()
        if not link:
            report.error(
                "LINK_INVALID",
                candidate.rel,
                "relacionados%s contains an empty link" % label,
            )
            return
        if "\x00" in link:
            report.error(
                "LINK_INVALID",
                candidate.rel,
                "relacionados%s contains a NUL character" % label,
            )
            return
        if "\\" in link:
            report.error(
                "LINK_INVALID",
                candidate.rel,
                "relacionados%s must use forward slashes in relative paths: %r"
                % (label, link),
            )
            return
        if _is_absolute_or_uri(link):
            report.error(
                "LINK_INVALID",
                candidate.rel,
                "relacionados%s must be a relative path, found %r" % (label, link),
            )
            return
        try:
            target_path = (candidate.path.parent / link).resolve()
        except (OSError, ValueError, RuntimeError) as exc:
            report.error(
                "LINK_INVALID",
                candidate.rel,
                "relacionados%s cannot be resolved: %s" % (label, exc),
            )
            return
        if not target_path.is_relative_to(root_resolved):
            report.error(
                "LINK_ESCAPES_ROOT",
                candidate.rel,
                "relacionados%s escapes the reference root: %s" % (label, link),
            )
            return
        try:
            is_file = target_path.is_file()
        except (OSError, ValueError, RuntimeError):
            is_file = False
        if not is_file:
            report.error(
                "LINK_NOT_FOUND",
                candidate.rel,
                "relacionados%s points to a missing file: %s" % (label, link),
            )

    walk(relacionados, "")


def _validate_hygiene(candidate: Candidate, report: Report) -> None:
    for lineno, line in enumerate(candidate.lines, start=1):
        for _match in ABSOLUTE_PATH_RE.finditer(line):
            report.error(
                "LEAK_ABSOLUTE_PATH",
                candidate.rel,
                "local absolute path leak detected (drive/Users, drive/dev, /Users/, or /home/)",
                lineno,
            )
        for label, pattern in WORKFLOW_LEAK_PATTERNS:
            for _match in pattern.finditer(line):
                report.error(
                    "LEAK_WORKFLOW",
                    candidate.rel,
                    "known workflow or harness leak detected: %s" % label,
                    lineno,
                )


def _is_id_definition_section(tipo: str | None, section: str) -> bool:
    if tipo == "anatomia":
        return bool(re.match(r"^(?:secao\s+)?7(?:[.):\s\-–—]|$)", section)) or any(
            keyword in section
            for keyword in ("armadilhas conhecidas", "known pitfalls", "known traps")
        )
    if tipo == "ficha":
        return any(
            keyword in section
            for keyword in (
                "observacoes fora do escopo",
                "out of scope observations",
                "observations outside the scope",
            )
        )
    return False


def _collect_defined_ids(
    candidate: Candidate, tipo: str | None = None
) -> list[tuple[str, int]]:
    """Collect stable ID definitions, preferring the canonical definition section.

    Tables elsewhere in a document may cross-reference A/O IDs. For anatomy
    files, definitions live in core Section 7 (pitfalls); for fichas, O IDs
    live in the out-of-scope observations section. If no scoped definition is
    found, fall back to a document-wide scan so unusual but valid layouts still
    report duplicates.
    """
    all_defs: list[tuple[str, int, str]] = []
    fenced = _fenced_line_mask(candidate.body_lines)
    body_offset = candidate.closing_index + 1
    table_rows: dict[int, list[str]] = {}
    for table in _iter_tables(candidate.body_lines, candidate.body_start_line):
        for line_no, cells in table.rows:
            table_rows[line_no] = cells
    current_section = ""
    for body_index, line in enumerate(candidate.body_lines):
        lineno = body_offset + body_index + 1
        if fenced[body_index]:
            continue
        heading = re.match(r"^\s{0,2}(#{1,2})\s+(.*)$", line)
        if heading:
            current_section = _norm_label(heading.group(2))

        found_id: str | None = None
        cells = table_rows.get(lineno)
        if cells is not None:
            first = re.sub(r"[.:);\s]+$", "", _clean_cell(cells[0]))
            if re.fullmatch(r"[AO]\d+", first):
                found_id = first
        if found_id is None:
            for pattern in ID_DEFINITION_PATTERNS:
                match = pattern.match(line)
                if match:
                    found_id = match.group(1)
                    break
        if found_id is not None:
            all_defs.append((found_id, lineno, current_section))

    scoped = [
        (stable_id, lineno)
        for stable_id, lineno, section in all_defs
        if _is_id_definition_section(tipo, section)
    ]
    if scoped:
        return scoped
    return [(stable_id, lineno) for stable_id, lineno, _section in all_defs]


def _validate_ids(candidate: Candidate, tipo: str | None, report: Report) -> None:
    seen: dict[str, int] = {}
    for stable_id, lineno in _collect_defined_ids(candidate, tipo):
        if stable_id in seen:
            report.error(
                "DUPLICATE_ID",
                candidate.rel,
                "duplicate stable ID '%s' (first defined at line %d)"
                % (stable_id, seen[stable_id]),
                lineno,
            )
        else:
            seen[stable_id] = lineno


# ---------------------------------------------------------------------------
# Package validation
# ---------------------------------------------------------------------------


def _iter_markdown_files(target: Path) -> list[tuple[Path, Path]]:
    files: list[tuple[Path, Path]] = []
    for path in target.rglob("*.md"):
        if not path.is_file():
            continue
        rel = path.relative_to(target)
        if any(part.startswith(".") for part in rel.parts):
            continue
        files.append((path, rel))
    files.sort(key=lambda item: item[1].as_posix().lower())
    return files


def _load_candidates(
    target: Path, root: Path, report: Report
) -> list[Candidate]:
    candidates: list[Candidate] = []
    for path, rel_path in _iter_markdown_files(target):
        rel = _relative_display(path, target)
        layout_rel = _relative_display(path, root)
        expected = _is_expected_anatomy_path(Path(layout_rel))
        try:
            raw = path.read_bytes()
        except OSError as exc:
            report.files.append(
                FileMetrics(path=rel, tipo=None, status=None, lines=0, bytes=0)
            )
            report.error("READ_ERROR", rel, "cannot read file: %s" % exc)
            continue
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            report.error("READ_ERROR", rel, "file is not valid UTF-8: %s" % exc)
            report.add_file(rel, "", raw, None)
            continue
        lines = text.splitlines()

        if not lines or lines[0].strip() != "---":
            if expected:
                report.add_file(rel, text, raw, None)
                report.error(
                    "MISSING_FRONTMATTER",
                    rel,
                    "expected YAML frontmatter delimited by '---'",
                )
            continue

        closing_index: int | None = None
        for index in range(1, len(lines)):
            if lines[index].strip() == "---":
                closing_index = index
                break
        if closing_index is None:
            report.add_file(rel, text, raw, None)
            report.error(
                "FRONTMATTER_UNCLOSED",
                rel,
                "frontmatter opening '---' has no closing '---'",
                1,
            )
            continue

        try:
            fm = parse_frontmatter(lines[1:closing_index], 2)
        except YamlSubsetError as exc:
            report.add_file(rel, text, raw, None)
            report.error(
                "YAML_PARSE_ERROR",
                rel,
                "cannot parse frontmatter: %s" % exc,
                exc.line,
            )
            continue

        if "tipo" not in fm and not expected:
            continue

        report.add_file(rel, text, raw, fm)
        candidate = Candidate(
            path=path,
            rel=rel,
            layout_rel=layout_rel,
            text=text,
            lines=lines,
            frontmatter=fm,
            closing_index=closing_index,
            raw_size=len(raw),
        )
        candidates.append(candidate)
    return candidates


def validate_package(target: Path, reference_root: Path | None = None) -> dict[str, Any]:
    target = target.resolve()
    root = (reference_root or target).resolve()
    report = Report(target, root)

    candidates = _load_candidates(target, root, report)

    if not candidates:
        if not report.findings:
            report.error(
                "NO_ANATOMY_FILES",
                ".",
                "no anatomy artifacts with Spec v1 frontmatter were found",
            )
    elif not any(candidate.frontmatter.get("tipo") == "mapa" for candidate in candidates):
        report.error(
            "MISSING_MAPA",
            ".",
            "package must contain at least one artifact with tipo: mapa",
        )

    for candidate in candidates:
        tipo, status, escopo, repos = _validate_common_fields(candidate, report)
        if tipo is not None:
            _validate_layout(candidate, tipo, report)
            _validate_budget(candidate, tipo, report)
            _validate_navigation_and_gate(
                candidate, tipo, status, escopo, repos, report
            )
        _validate_related_links(candidate, root, report)
        _validate_hygiene(candidate, report)
        _validate_ids(candidate, tipo, report)

    return report.as_dict()


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------


def _format_human(report: dict[str, Any]) -> str:
    summary = report["summary"]
    lines = [
        "Package: %s" % report["package_root"],
        "Reference root: %s" % report["reference_root"],
        "Files: %d | Errors: %d | Warnings: %d"
        % (summary["files"], summary["errors"], summary["warnings"]),
    ]
    for finding in report["findings"]:
        location = finding["file"]
        if finding.get("line") is not None:
            location = "%s:%d" % (location, finding["line"])
        lines.append(
            "[%s] %s %s - %s"
            % (finding["severity"].upper(), finding["code"], location, finding["message"])
        )
    lines.append("RESULT: %s" % ("VALID" if report["valid"] else "INVALID"))
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate a product anatomy package against Anatomy Spec v1."
    )
    parser.add_argument(
        "package",
        nargs="?",
        help="Directory containing the anatomy package (mapa.md, anatomia.md, optional ficha/anexo).",
    )
    parser.add_argument(
        "--reference-root",
        help="Reference root used to resolve relacionados links. Defaults to the package directory.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit a machine-readable JSON report.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    if sys.version_info < (3, 11):
        sys.stderr.write("validate_anatomy.py requires Python 3.11 or newer\n")
        return 2

    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.package:
        parser.print_usage(sys.stderr)
        sys.stderr.write("validate_anatomy.py: error: a package directory is required\n")
        return 2

    target = Path(args.package).expanduser()
    if not target.exists() or not target.is_dir():
        sys.stderr.write("Package directory not found: %s\n" % target)
        return 2

    root = Path(args.reference_root).expanduser() if args.reference_root else target
    if not root.exists() or not root.is_dir():
        sys.stderr.write("Reference root not found: %s\n" % root)
        return 2

    target_resolved = target.resolve()
    root_resolved = root.resolve()
    if not target_resolved.is_relative_to(root_resolved):
        sys.stderr.write(
            "Package directory must be inside the reference root: %s is outside %s\n"
            % (target_resolved, root_resolved)
        )
        return 2

    try:
        report = validate_package(target_resolved, root_resolved)
    except OSError as exc:
        sys.stderr.write("I/O error while validating package: %s\n" % exc)
        return 2

    if args.json:
        sys.stdout.write(json.dumps(report, ensure_ascii=True, indent=2))
        sys.stdout.write("\n")
    else:
        sys.stdout.write(_format_human(report))
        sys.stdout.write("\n")
    return int(report["exit_code"])


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="backslashreplace")
            except (AttributeError, OSError):
                pass
    raise SystemExit(main())

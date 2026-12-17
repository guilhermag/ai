#!/usr/bin/env python3
"""End-to-end tests for validate_anatomy.py and the bundled Spec v1 fixtures.

Standard library only. Run with a verified Python 3.11+ interpreter:

    python3 fixtures/run_tests.py
    python3 fixtures/run_tests.py --external <path-to-anatomy-package>
    python3 fixtures/run_tests.py --external <subpackage> --external-reference-root <root>
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

FIXTURES_DIR = Path(__file__).resolve().parent
SKILL_DIR = FIXTURES_DIR.parent
VALIDATOR = SKILL_DIR / "validate_anatomy.py"

VALID_CASES = {
    "valid/familia-complexa": (
        "_plataformas/plataforma-exemplo.md",
        "produto-exemplo/anatomia.md",
        "produto-exemplo/anexos/mapeamentos-gerador.md",
        "produto-exemplo/mapa.md",
        "produto-secundario/anatomia.md",
        "produto-secundario/mapa.md",
    ),
    "valid/repositorio-unico": (
        "anatomia.md",
        "mapa.md",
    ),
    # Regression: mapa.md has no line cap; only the byte budget applies.
    "valid/mapa-longo": (
        "anatomia.md",
        "mapa.md",
    ),
}

WARNING_CASES = (
    ("warnings/anatomia-over-lines", {"ANATOMIA_OVER_LINES": 1}),
    ("warnings/anatomia-over-bytes", {"ANATOMIA_OVER_BYTES": 1}),
)

INVALID_CASES = (
    ("invalid/missing-frontmatter", {"MISSING_FRONTMATTER": 1}),
    ("invalid/frontmatter-unclosed", {"FRONTMATTER_UNCLOSED": 1}),
    ("invalid/malformed-yaml", {"YAML_PARSE_ERROR": 1}),
    ("invalid/yaml-anchor", {"YAML_PARSE_ERROR": 1}),
    ("invalid/yaml-inline-comment", {"YAML_PARSE_ERROR": 1}),
    ("invalid/missing-mapa-field", {"MISSING_FIELD": 1}),
    ("invalid/missing-anatomia-field", {"MISSING_FIELD": 1}),
    ("invalid/unknown-module", {"INVALID_FIELD": 1}),
    ("invalid/mapa-over-bytes", {"MAPA_OVER_BYTES": 1}),
    ("invalid/nav-anatomia-missing-index", {"NAV_INDEX_MISSING": 1}),
    ("invalid/nav-ficha-missing-coverage", {"NAV_COVERAGE_MISSING": 1}),
    ("invalid/duplicate-coverage-row", {"DUPLICATE_COVERAGE_ROW": 1}),
    ("invalid/gate-coverage-missing", {"GATE_COVERAGE_MISSING": 1}),
    ("invalid/gate-section-missing", {"GATE_SECTION_MISSING": 1}),
    ("invalid/gate-section-not-ready", {"GATE_SECTION_NOT_READY": 1}),
    ("invalid/gate-family-samples", {"GATE_FAMILY_SAMPLES": 1}),
    ("invalid/link-missing", {"LINK_NOT_FOUND": 1}),
    ("invalid/link-escape", {"LINK_ESCAPES_ROOT": 1}),
    ("invalid/link-invalid", {"LINK_INVALID": 1}),
    ("invalid/missing-mapa", {"MISSING_MAPA": 1}),
    ("invalid/no-anatomy-files", {"NO_ANATOMY_FILES": 1}),
    ("invalid/read-error", {"READ_ERROR": 1}),
    ("invalid/layout-ficha", {"INVALID_FILE_LOCATION": 1}),
    ("invalid/layout-anexo", {"INVALID_FILE_LOCATION": 1}),
    ("invalid/ficha-escopo", {"INVALID_FIELD": 1}),
    ("invalid/leak-absolute-paths", {"LEAK_ABSOLUTE_PATH": 5}),
    ("invalid/leak-workflow", {"LEAK_WORKFLOW": 4}),
    ("invalid/duplicate-ids-anatomia", {"DUPLICATE_ID": 1}),
    ("invalid/duplicate-ids-ficha", {"DUPLICATE_ID": 1}),
)


class CheckFailure(Exception):
    pass


def run_validator(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(VALIDATOR), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def parse_json_stdout(proc: subprocess.CompletedProcess[str]) -> dict[str, Any]:
    if not proc.stdout.strip():
        raise CheckFailure("validator produced no JSON output (stderr: %s)" % proc.stderr.strip())
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise CheckFailure("invalid JSON output: %s" % exc) from exc
    if not isinstance(data, dict):
        raise CheckFailure("JSON output root is not an object")
    return data


def code_counts(data: dict[str, Any]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for finding in data.get("findings", []):
        code = finding.get("code")
        if not isinstance(code, str):
            raise CheckFailure("finding without string code: %r" % (finding,))
        counts[code] = counts.get(code, 0) + 1
    return counts


def assert_json_shape(
    data: dict[str, Any], expected_exit: int, expected_valid: bool
) -> None:
    required = {
        "schema_version",
        "valid",
        "exit_code",
        "package_root",
        "reference_root",
        "summary",
        "files",
        "findings",
    }
    missing = required - set(data)
    if missing:
        raise CheckFailure("JSON missing keys: %s" % ", ".join(sorted(missing)))
    if data["schema_version"] != 1:
        raise CheckFailure("unexpected schema_version: %r" % data["schema_version"])
    if data["valid"] is not expected_valid:
        raise CheckFailure("valid=%r, expected %r" % (data["valid"], expected_valid))
    if data["exit_code"] != expected_exit:
        raise CheckFailure("JSON exit_code=%r, expected %r" % (data["exit_code"], expected_exit))
    summary = data["summary"]
    findings = data["findings"]
    files = data["files"]
    if not isinstance(files, list) or summary["files"] != len(files):
        raise CheckFailure("summary.files does not match files metrics")
    for item in files:
        for key in ("path", "tipo", "status", "lines", "bytes"):
            if key not in item:
                raise CheckFailure("file metrics missing key %s: %r" % (key, item))
        if not isinstance(item["path"], str) or not item["path"]:
            raise CheckFailure("file metrics with invalid path: %r" % (item,))
        if not isinstance(item["lines"], int) or not isinstance(item["bytes"], int):
            raise CheckFailure("file metrics with non-integer counts: %r" % (item,))
    if summary["errors"] != sum(1 for f in findings if f.get("severity") == "error"):
        raise CheckFailure("summary.errors does not match findings")
    if summary["warnings"] != sum(1 for f in findings if f.get("severity") == "warning"):
        raise CheckFailure("summary.warnings does not match findings")
    for finding in findings:
        for key in ("severity", "code", "file", "line", "message"):
            if key not in finding:
                raise CheckFailure("finding missing key %s: %r" % (key, finding))
        file_value = finding["file"]
        if not isinstance(file_value, str) or not file_value:
            raise CheckFailure("finding with invalid file: %r" % (finding,))
        if file_value.startswith(("/", "\\")) or (
            len(file_value) > 1 and file_value[1] == ":"
        ):
            raise CheckFailure("finding file should be package-relative: %r" % file_value)


def check_case(
    rel_path: str,
    expected_codes: dict[str, int],
    kind: str,
    expected_files: tuple[str, ...] | None = None,
) -> None:
    case_dir = FIXTURES_DIR / rel_path
    if not case_dir.is_dir():
        raise CheckFailure("fixture directory missing: %s" % rel_path)
    proc = run_validator([str(case_dir), "--json"])
    data = parse_json_stdout(proc)
    if kind == "valid":
        assert_json_shape(data, 0, True)
        if proc.returncode != 0:
            raise CheckFailure("process exit=%d, expected 0" % proc.returncode)
        if data["findings"]:
            raise CheckFailure("valid fixture produced findings: %r" % data["findings"])
        if expected_files is not None:
            actual = tuple(sorted(item["path"] for item in data["files"]))
            if actual != tuple(sorted(expected_files)):
                raise CheckFailure("files=%r, expected %r" % (actual, sorted(expected_files)))
    elif kind == "warning":
        assert_json_shape(data, 0, True)
        if proc.returncode != 0:
            raise CheckFailure("process exit=%d, expected 0" % proc.returncode)
        if any(f.get("severity") != "warning" for f in data["findings"]):
            raise CheckFailure("non-warning finding in warning fixture: %r" % data["findings"])
        counts = code_counts(data)
        if counts != expected_codes:
            raise CheckFailure("codes=%r, expected %r" % (counts, expected_codes))
    elif kind == "invalid":
        assert_json_shape(data, 1, False)
        if proc.returncode != 1:
            raise CheckFailure("process exit=%d, expected 1" % proc.returncode)
        if any(f.get("severity") != "error" for f in data["findings"]):
            raise CheckFailure("non-error finding in invalid fixture: %r" % data["findings"])
        counts = code_counts(data)
        if counts != expected_codes:
            raise CheckFailure("codes=%r, expected %r" % (counts, expected_codes))
    else:
        raise CheckFailure("unknown case kind: %s" % kind)


def check_long_mapa_fixture() -> None:
    mapa = FIXTURES_DIR / "valid" / "mapa-longo" / "mapa.md"
    raw = mapa.read_bytes()
    lines = len(raw.decode("utf-8").splitlines())
    if lines <= 65:
        raise CheckFailure("mapa-longo must exceed the former 65-line cap, has %d lines" % lines)
    if len(raw) > 5120:
        raise CheckFailure("mapa-longo must stay within the 5120-byte budget, has %d bytes" % len(raw))


def check_fixture_completeness() -> None:
    expected = {
        "valid": {Path(rel).name for rel in VALID_CASES},
        "warnings": {Path(rel).name for rel, _ in WARNING_CASES},
        "invalid": {Path(rel).name for rel, _ in INVALID_CASES},
    }
    for group, names in expected.items():
        directory = FIXTURES_DIR / group
        found = {item.name for item in directory.iterdir() if item.is_dir()}
        if found != names:
            raise CheckFailure(
                "fixture inventory mismatch for %s: found=%s expected=%s"
                % (group, sorted(found), sorted(names))
            )


def check_human_output() -> None:
    case_dir = FIXTURES_DIR / "valid" / "repositorio-unico"
    proc = run_validator([str(case_dir)])
    if proc.returncode != 0:
        raise CheckFailure("human output run exited %d" % proc.returncode)
    if "RESULT: VALID" not in proc.stdout:
        raise CheckFailure("human output missing RESULT: VALID")
    if "Package:" not in proc.stdout:
        raise CheckFailure("human output missing Package line")

    invalid_dir = FIXTURES_DIR / "invalid" / "gate-section-not-ready"
    proc = run_validator([str(invalid_dir)])
    if proc.returncode != 1:
        raise CheckFailure("invalid human output run exited %d, expected 1" % proc.returncode)
    if "RESULT: INVALID" not in proc.stdout:
        raise CheckFailure("invalid human output missing RESULT: INVALID")
    if "GATE_SECTION_NOT_READY" not in proc.stdout:
        raise CheckFailure("invalid human output missing finding code")


def check_reference_root_option() -> None:
    root = FIXTURES_DIR / "valid" / "familia-complexa"
    target = root / "produto-exemplo"
    proc = run_validator([str(target), "--reference-root", str(root), "--json"])
    data = parse_json_stdout(proc)
    assert_json_shape(data, 0, True)
    if proc.returncode != 0 or data["findings"]:
        raise CheckFailure("--reference-root validation failed: %r" % data["findings"])
    actual_paths = {item["path"] for item in data["files"]}
    expected_paths = {
        "anatomia.md",
        "anexos/mapeamentos-gerador.md",
        "mapa.md",
    }
    if actual_paths != expected_paths:
        raise CheckFailure(
            "--reference-root reported paths=%r, expected package-relative %r"
            % (sorted(actual_paths), sorted(expected_paths))
        )


def check_cli_errors() -> None:
    missing = FIXTURES_DIR / "does-not-exist"
    proc = run_validator([str(missing), "--json"])
    if proc.returncode != 2:
        raise CheckFailure("missing package should exit 2, got %d" % proc.returncode)

    ancestor_root = FIXTURES_DIR / "valid"
    target = FIXTURES_DIR / "valid" / "repositorio-unico"
    proc = run_validator([str(target), "--reference-root", str(ancestor_root), "--json"])
    # target is inside valid/, so this must be accepted, not an error.
    if proc.returncode not in (0,):
        raise CheckFailure("valid target with ancestor reference root exited %d" % proc.returncode)

    outside_target = FIXTURES_DIR / "invalid" / "missing-mapa"
    proc = run_validator([str(outside_target), "--reference-root", str(ancestor_root), "--json"])
    if proc.returncode != 2:
        raise CheckFailure("target outside reference root should exit 2, got %d" % proc.returncode)

    proc = run_validator([])
    if proc.returncode != 2:
        raise CheckFailure("missing argument should exit 2, got %d" % proc.returncode)


def check_external(path: Path, reference_root: Path | None = None) -> None:
    if not path.is_dir():
        raise CheckFailure("external package directory not found: %s" % path)
    args = [str(path), "--json"]
    if reference_root is not None:
        if not reference_root.is_dir():
            raise CheckFailure("external reference root not found: %s" % reference_root)
        args.extend(["--reference-root", str(reference_root)])
    proc = run_validator(args)
    data = parse_json_stdout(proc)
    assert_json_shape(data, 0, True)
    if proc.returncode != 0:
        raise CheckFailure(
            "external package invalid (exit=%d): %r"
            % (proc.returncode, data.get("findings", []))
        )
    print(
        "PASS external %s (files=%d, warnings=%d)"
        % (path, data["summary"]["files"], data["summary"]["warnings"])
    )


def main(argv: list[str] | None = None) -> int:
    if sys.version_info < (3, 11):
        sys.stderr.write("run_tests.py requires Python 3.11 or newer\n")
        return 2
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--external",
        type=Path,
        help="Optional external anatomy package that must validate with exit code 0.",
    )
    parser.add_argument(
        "--external-reference-root",
        type=Path,
        help="Optional reference root passed with --external for subpackages whose links use ../_plataformas/.",
    )
    args = parser.parse_args(argv)

    if not VALIDATOR.is_file():
        sys.stderr.write("Validator not found: %s\n" % VALIDATOR)
        return 2

    failures: list[str] = []
    tests = 0

    def run_check(name: str, function) -> None:
        nonlocal tests
        tests += 1
        try:
            function()
        except CheckFailure as exc:
            failures.append("%s: %s" % (name, exc))
            print("FAIL %s - %s" % (name, exc))
        except Exception as exc:  # pragma: no cover - defensive test harness
            failures.append("%s: unexpected %s: %s" % (name, type(exc).__name__, exc))
            print("FAIL %s - unexpected %s: %s" % (name, type(exc).__name__, exc))
        else:
            print("PASS %s" % name)

    for rel_path, expected_files in VALID_CASES.items():
        run_check(
            rel_path,
            lambda rel_path=rel_path, expected_files=expected_files: check_case(
                rel_path, {}, "valid", expected_files
            ),
        )
    for rel_path, expected in WARNING_CASES:
        run_check(
            rel_path,
            lambda rel_path=rel_path, expected=expected: check_case(
                rel_path, expected, "warning"
            ),
        )
    for rel_path, expected in INVALID_CASES:
        run_check(
            rel_path,
            lambda rel_path=rel_path, expected=expected: check_case(
                rel_path, expected, "invalid"
            ),
        )

    run_check("long mapa fixture shape", check_long_mapa_fixture)
    run_check("fixture inventory", check_fixture_completeness)
    run_check("human output", check_human_output)
    run_check("--reference-root option", check_reference_root_option)
    run_check("CLI errors", check_cli_errors)

    if args.external:
        run_check(
            "external package",
            lambda: check_external(args.external, args.external_reference_root),
        )

    if failures:
        print("FAILED (%d/%d checks)" % (len(failures), tests))
        return 1
    print("PASSED (%d checks)" % tests)
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8")
            except (AttributeError, OSError):
                pass
    raise SystemExit(main())

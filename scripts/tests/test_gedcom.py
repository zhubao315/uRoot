"""GEDCOM export and validation tests for 7.0.18 and 5.5.1."""
from __future__ import annotations

import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from huaren.gedcom import (  # noqa: E402
    SUPPORTED_5,
    SUPPORTED_7,
    completeness_report,
    export_gedcom,
    validate_gedcom,
)

ROOT = SCRIPTS.parent
DEMO = ROOT / "fixtures" / "demo-vault"


def _export(version: str) -> tuple[str, dict, dict]:
    text, rep = export_gedcom(DEMO, version)
    check = validate_gedcom(text, version)
    comp = completeness_report(DEMO, version=version)
    return text, rep, check, comp


def test_gedcom_7_0_18_header_and_schema() -> None:
    text, rep, check, _ = _export("7.0.18")
    assert check.ok, check.errors
    assert "VERS 7.0.18" in text
    assert "SCHMA" in text
    assert "_HRPL" in text
    assert "_HRRL" in text
    assert "_HRPT" in text


def test_gedcom_5_5_1_header_and_no_schma() -> None:
    text, rep, check, _ = _export("5.5.1")
    assert check.ok, check.errors
    assert "VERS 5.5.1" in text
    assert "CHAR UTF-8" in text
    assert "SCHMA" not in text
    assert "\r\n" in text


def test_default_export_excludes_living_and_unknown() -> None:
    text, rep, check, comp = _export("7.0.18")
    assert "P000011" not in text
    assert "P000020" not in text
    assert "P000021" not in text
    counts = comp["counts"]
    assert counts["people_total"] == 21
    assert counts["people_exported"] == 18
    excluded = comp["living_or_unknown_excluded"]
    assert set(excluded) == {"P000011", "P000020", "P000021"}


def test_non_biological_relations_are_pedi_other() -> None:
    text, _, _, _ = _export("7.0.18")
    assert "PEDI OTHER" in text
    assert "_HRRL jisi" in text
    assert "PEDI BIRTH" in text


def test_chinese_primary_name_and_raw_name_lines() -> None:
    text, _, _, _ = _export("7.0.18")
    assert "1 NAME /陈/永福" in text
    assert "1 NAME 陳永福" in text
    assert "2 TYPE BIRTH" in text


def test_include_living_changes_export() -> None:
    text, rep = export_gedcom(DEMO, "7.0.18", include_living=True)
    assert "P000011" in text
    assert "P000020" in text
    assert "P000021" in text

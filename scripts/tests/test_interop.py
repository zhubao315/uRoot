"""Tests for GEDCOM interoperability & round-trip fidelity (0.0.3)."""
from __future__ import annotations

import sys
from pathlib import Path as _Path
SCRIPTS = _Path(__file__).resolve().parents[1]
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from uRoot.gedcom import SUPPORTED_5, SUPPORTED_7, export_gedcom
from uRoot.research.interop import (
    interop_matrix,
    roundtrip_fidelity,
    serialize_lines,
    version_header_check,
)
from uRoot.constants import ROOT
from uRoot.vault import load_vault

FIXTURE = _Path(__file__).resolve().parent / "contract-fixture.ged"


def test_contract_fixture_roundtrip_fidelity():
    text = FIXTURE.read_text(encoding="utf-8")
    rep = roundtrip_fidelity(text, version=SUPPORTED_7)
    assert rep["ok"], rep["deltas"]
    assert rep["dimensions"]["record_counts"] is True
    assert rep["dimensions"]["parse_clean"] is True


def test_custom_tags_and_dates_preserved():
    text = (
        "0 HEAD\n"
        "1 GEDC\n"
        "2 VERS 7.0.18\n"
        "1 SCHMA\n"
        "0 @P1@ INDI\n"
        "1 NAME /Test/ Person\n"
        "1 BIRT\n"
        "2 DATE ABT 1900\n"
        "2 PLAC Somewhere\n"
        "2 _CUSTOMTAG preserved-value\n"
        "1 _HRPL family-link\n"
        "0 TRLR\n"
    )
    rep = roundtrip_fidelity(text, version=SUPPORTED_7)
    assert rep["ok"], rep["deltas"]
    assert "_CUSTOMTAG" in rep["before"]["custom_tags"]
    assert "_HRPL" in rep["before"]["custom_tags"]
    assert "ABT" in rep["before"]["date_qualifiers"]


def test_non_biological_pedi_and_citations_preserved():
    text = (
        "0 HEAD\n1 GEDC\n2 VERS 7.0.18\n1 SCHMA\n"
        "0 @P1@ INDI\n1 NAME /A/ B\n"
        "0 @P2@ INDI\n1 NAME /C/ D\n"
        "0 @F1@ FAM\n1 HUSB @P1@\n1 CHIL @P2@\n"
        "2 PEDI OTHER\n2 _HRRL 嗣子\n"
        "2 SOUR @S1@\n3 PAGE p.12\n"
        "0 @S1@ SOUR\n1 TITL Archive Book\n"
        "0 TRLR\n"
    )
    rep = roundtrip_fidelity(text, version=SUPPORTED_7)
    assert rep["ok"], rep["deltas"]
    assert "OTHER" in rep["before"]["pedi_values"]
    assert "P.12" in rep["before"]["citations"]


def test_55_vs_7_header_check():
    v7 = "0 HEAD\n1 GEDC\n2 VERS 7.0.18\n1 SCHMA\n0 TRLR\n"
    v5 = "0 HEAD\n1 GEDC\n2 VERS 5.5.1\n1 CHAR UTF-8\n0 TRLR\n"
    assert version_header_check(v7, SUPPORTED_7)["ok"] is True
    assert version_header_check(v5, SUPPORTED_5)["ok"] is True
    assert version_header_check(v7, SUPPORTED_5)["ok"] is False
    assert version_header_check(v5, SUPPORTED_7)["ok"] is False


def test_exported_vault_roundtrip():
    vault = load_vault(ROOT / "fixtures" / "demo-vault")
    text, report = export_gedcom(vault, version=SUPPORTED_7)
    assert report.ok
    rep = roundtrip_fidelity(text, version=SUPPORTED_7)
    assert rep["ok"], rep["deltas"]


def test_interop_matrix_honest_statuses():
    m = interop_matrix()
    assert len(m) >= 5
    statuses = {row["status"] for row in m}
    assert "implemented" in statuses
    assert "planned" in statuses  # Gramps XML must not be overstated

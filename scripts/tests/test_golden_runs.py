"""Deterministic replay tests for golden-runs and v1.1 data-table additions."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from uRoot.dates import era_to_gregorian  # noqa: E402
from uRoot.dates import normalize_date  # noqa: E402
from uRoot.names import compare_names, romanization_hints  # noqa: E402
from uRoot.places import resolve_place  # noqa: E402

ROOT = SCRIPTS.parent
GOLDEN_DIR = ROOT / "fixtures" / "golden-runs"

# Replay scope: pure deterministic functions without external backends or
# absolute-path stats. GEDCOM/OCR/vault goldens are excluded here because GEDCOM
# goldens assert export packaging, OCR needs a backend, and vault stats carry
# the absolute vault path of the generating machine.
REPLAY_FILES = [
    "golden-calendar-ganzhi.json",
    "golden-calendar-republic.json",
    "golden-calendar-japanese-era.json",
    "golden-name-match-romanized-exact.json",
    "golden-name-match-weak.json",
    "golden-name-match-hakka-surname-hint.json",
    "golden-place-resolve-alias.json",
    "golden-place-resolve-substring.json",
    "golden-place-resolve-split.json",
]


@pytest.mark.parametrize("name", REPLAY_FILES)
def test_golden_run_replays(name: str) -> None:
    data = json.loads((GOLDEN_DIR / name).read_text(encoding="utf-8"))
    assert data.get("synthetic") is True, f"{name}: golden must carry synthetic marker"
    if name.startswith("golden-calendar-"):
        got = normalize_date(data["input"])
        assert got == data["result"]
    elif name.startswith("golden-name-match-"):
        inp = data["input"]
        got = compare_names(inp["a"], inp["b"])
        exp = {k: v for k, v in data.items() if k not in ("case", "synthetic")}
        assert got == exp
        assert got["auto_merge_allowed"] is False
        assert got["can_merge_people"] is False
    elif name.startswith("golden-place-resolve-"):
        query = data.get("input", {}).get("query") or data["result"]["query"]
        got = resolve_place(query)
        assert got == data["result"]
        assert got["requires_verification"] is True
    else:  # pragma: no cover - guards list maintenance
        raise AssertionError(f"unhandled golden type: {name}")


def test_ming_qing_eras_keep_lunar_note() -> None:
    conv = era_to_gregorian("光緒", 24)
    assert conv["gregorian_year"] == 1898
    assert conv["calendar_kind"] == "lunar"
    assert "农历" in conv["note"]


def test_gregorian_regnal_eras_conversion_and_note() -> None:
    assert era_to_gregorian("明治", 35)["gregorian_year"] == 1902
    assert era_to_gregorian("大正", 11)["gregorian_year"] == 1922
    assert era_to_gregorian("昭和", 10)["gregorian_year"] == 1935
    assert era_to_gregorian("康德", 2)["gregorian_year"] == 1935
    conv = era_to_gregorian("明治", 35)
    assert conv["calendar_kind"] == "gregorian"
    assert "公历改元" in conv["note"]
    assert era_to_gregorian("大正", 15)["within_recorded_reign"] is True
    assert era_to_gregorian("大正", 16)["within_recorded_reign"] is False


def test_ming_missing_eras_added() -> None:
    assert era_to_gregorian("嘉靖", 1)["gregorian_year"] == 1522
    assert era_to_gregorian("嘉靖", 45)["gregorian_year"] == 1566
    assert era_to_gregorian("崇德", 8)["gregorian_year"] == 1643


def test_new_surname_hints_keep_candidates_only() -> None:
    assert any(h["text"] == "Tsang" for h in romanization_hints("曾"))
    assert any(h["text"] == "Poon" for h in romanization_hints("潘"))
    out = compare_names("Poon Chi Keung", "潘志強")
    assert out["can_merge_people"] is False
    assert out["auto_merge_allowed"] is False


def test_new_historical_province_splits() -> None:
    out = resolve_place("热河省")
    assert out["requires_verification"] is True
    assert any(m["certainty"] == "split" for m in out["matches"])
    mapped = [city for mt in out["matches"] for city in mt["modern_mapping"]]
    assert any("承德" in city for city in mapped)

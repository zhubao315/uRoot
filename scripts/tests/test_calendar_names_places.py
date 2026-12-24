"""Calendar, name matching and place resolution tests."""
from __future__ import annotations

import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from huaren.dates import era_to_gregorian, normalize_date, republic_to_gregorian  # noqa: E402
from huaren.names import compare_names, compare_person_names  # noqa: E402
from huaren.places import resolve_place  # noqa: E402
from huaren.vault import load_vault  # noqa: E402

ROOT = SCRIPTS.parent


def test_era_to_gregorian_qing() -> None:
    out = era_to_gregorian("光绪", 24)
    assert out["gregorian_year"] == 1898
    assert out["within_recorded_reign"] is True


def test_republic_conversion() -> None:
    assert republic_to_gregorian(9) == 1920


def test_normalize_date_keeps_raw() -> None:
    out = normalize_date({"raw": "民國九年"})
    assert out["gregorian"]["year"] == 1920
    assert out["warnings"] == []


def test_compare_names_romanized_exact_is_candidate_only() -> None:
    out = compare_names("Tan Kim Bok", "Tan Kim Bok")
    assert out["verdict"] == "moderate_candidate"
    assert out["auto_merge_allowed"] is False
    assert out["can_merge_people"] is False


def test_compare_names_romanized_vs_han_is_weak_candidate() -> None:
    out = compare_names("Tan Kim Bok", "陳金木")
    assert out["verdict"] == "weak_candidate"
    assert out["romanization_only"] is True
    assert out["auto_merge_allowed"] is False


def test_compare_person_names_never_allows_merge() -> None:
    v = load_vault(ROOT / "fixtures" / "demo-vault")
    ents = {e.id: e for e in v.entities.values()}
    pa = ents["P000009"].meta
    pb = ents["P000010"].meta
    out = compare_person_names(pa, pb)
    assert out["can_merge_people"] is False
    assert out["best_match"]["auto_merge_allowed"] is False


def test_resolve_place_substring_is_cautionary() -> None:
    out = resolve_place("福建同安县")
    assert out["matches"] == []
    assert len(out["substring_matches"]) >= 1
    assert out["requires_verification"] is True
    assert "子串" in out["warning"]

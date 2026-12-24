"""Vault validation tests for the huaren-roots demo and minimal fixtures."""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from huaren.vault import load_vault, validate_vault  # noqa: E402

ROOT = SCRIPTS.parent


def test_demo_vault_is_valid() -> None:
    res = validate_vault(ROOT / "fixtures" / "demo-vault")
    assert res.ok, res.errors
    counts = res.stats.get("counts", {})
    assert counts.get("person") == 21
    assert counts.get("family") == 7
    assert counts.get("source") == 8


def test_demo_vault_covers_all_entity_types() -> None:
    v = load_vault(ROOT / "fixtures" / "demo-vault")
    types = {e.entity_type for e in v.entities.values()}
    expected = {
        "person", "family", "clan", "surname", "jiapu", "place", "source",
        "document", "transcription", "migration", "event", "archive_request",
        "interview", "hypothesis",
    }
    assert types == expected


def test_minimal_vault_is_valid() -> None:
    res = validate_vault(ROOT / "fixtures" / "minimal-vault")
    assert res.ok, res.errors


def test_invalid_id_is_rejected(tmp_path: Path) -> None:
    target = tmp_path / "vault"
    shutil.copytree(ROOT / "fixtures" / "minimal-vault", target)
    person = target / "people" / "P000001-test-person.md"
    text = person.read_text(encoding="utf-8")
    bad = text.replace("id: P000001", "id: P1", 1)
    assert bad != text
    person.write_text(bad, encoding="utf-8")
    res = validate_vault(target)
    assert not res.ok
    assert any("P1" in e for e in res.errors)


def test_family_reciprocity_is_checked() -> None:
    v = load_vault(ROOT / "fixtures" / "minimal-vault")
    fams = [e for e in v.entities.values() if e.entity_type == "family"]
    persons = {e.id for e in v.entities.values() if e.entity_type == "person"}
    for fam in fams:
        for entry in fam.meta.get("partners", []) + fam.meta.get("children", []):
            pid = entry.get("person_id")
            if pid is not None:
                assert pid in persons, f"unknown person reference {pid}"

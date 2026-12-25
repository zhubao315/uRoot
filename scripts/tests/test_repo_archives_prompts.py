"""Repository, archive and prompt validator tests."""
from __future__ import annotations

import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from uRoot.archives import validate_archives  # noqa: E402
from uRoot.prompts import validate_prompts  # noqa: E402
from uRoot.repo import validate_repo  # noqa: E402

ROOT = SCRIPTS.parent


def test_archives_validator_passes() -> None:
    res = validate_archives(ROOT)
    assert res.ok, res.errors
    s = res.stats
    assert s["preserved_guides"] == 24
    assert s["new_guides"] == 21
    assert s["total_guides"] == 45


def test_prompts_validator_passes() -> None:
    res = validate_prompts(ROOT)
    assert res.ok, res.errors
    s = res.stats
    assert s["numbered_prompts"] == 21
    assert s["review_cards"] == 21
    assert len(s["user_templates"]) == 4


def test_repo_validator_passes() -> None:
    res = validate_repo(ROOT)
    assert res.ok, res.errors + res.warnings


def test_preserved_archives_sha256_mismatch(tmp_path) -> None:
    import shutil

    from uRoot.archives import PRESERVED_ARCHIVES

    shutil.copytree(ROOT / "archives", tmp_path / "archives")
    target = tmp_path / PRESERVED_ARCHIVES[0]
    target.write_text(target.read_text(encoding="utf-8") + "\n<!-- tampered -->\n", encoding="utf-8")

    res = validate_archives(tmp_path)
    assert not res.ok
    assert any("sha256 mismatch" in e and PRESERVED_ARCHIVES[0] in e for e in res.errors), res.errors

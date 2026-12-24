"""Repository, archive and prompt validator tests."""
from __future__ import annotations

import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from huaren.archives import validate_archives  # noqa: E402
from huaren.prompts import validate_prompts  # noqa: E402
from huaren.repo import validate_repo  # noqa: E402

ROOT = SCRIPTS.parent


def test_archives_validator_passes() -> None:
    res = validate_archives(ROOT)
    assert res.ok, res.errors
    s = res.stats
    assert s["upstream_guides"] == 24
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

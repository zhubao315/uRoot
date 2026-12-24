"""Privacy audit tests: repo scan plus synthetic-marker and PII detection."""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from huaren.privacy import audit_repo, scan_text  # noqa: E402

ROOT = SCRIPTS.parent


def test_repo_audit_passes() -> None:
    report = audit_repo(ROOT)
    assert report["ok"], report["findings"]


def test_pii_detection_uses_constructed_strings() -> None:
    email = "a" + "@" + "b" + "." + "co"
    mobile = "1" + "3" + "0" * 9
    ssn = "111-22-" + "3333"
    user_path = "/home/" + "alice" + "/"
    text = f"contact {email} or {mobile} {ssn} at {user_path}"
    findings = scan_text(text)
    rules = {f["rule"] for f in findings}
    assert "email" in rules
    assert "cn_mobile" in rules
    assert "us_ssn" in rules
    assert "absolute_user_path" in rules


def test_fixture_without_synthetic_marker_is_reported(tmp_path: Path) -> None:
    root = tmp_path / "fake-repo"
    (root / "fixtures").mkdir(parents=True)
    (root / "fixtures" / "note.md").write_text("just some notes\n", encoding="utf-8")
    report = audit_repo(root)
    assert not report["ok"]
    assert any("fixtures/note.md" in m for m in report["fixture_files_missing_marker"])


def test_fixture_meta_requires_fictional_true(tmp_path: Path) -> None:
    root = tmp_path
    (root / "fixtures").mkdir()
    meta = root / "fixtures" / "_meta"
    meta.mkdir()
    (meta / "huaren-vault.yml").write_text("fictional: false\nsynthetic_marker: x\n", encoding="utf-8")
    report = audit_repo(root)
    assert not report["ok"]
    assert any("fictional must be true" in e for e in report["fixture_meta_errors"])

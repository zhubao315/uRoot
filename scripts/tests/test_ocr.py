"""OCR pipeline tests using the synthetic mock fixture."""
from __future__ import annotations

import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from huaren.ocr import run_ocr  # noqa: E402

ROOT = SCRIPTS.parent


def test_ocr_mock_pipeline_produces_lead_drafts(tmp_path: Path) -> None:
    out = tmp_path / "ocr"
    manifest = run_ocr(
        ROOT / "fixtures" / "ocr" / "sample_pages.json",
        out,
        backend="mock",
        document_id="DOC0001",
        start_id="TRN0001",
        threshold=0.8,
        date="2026-12-24",
        synthetic=True,
    )
    assert isinstance(manifest, dict)
    data = Path(out / "manifest.json")
    import json

    payload = json.loads(data.read_text(encoding="utf-8"))
    assert payload["schema"] == "huaren-ocr-manifest/1"
    assert payload["synthetic"] is True
    assert len(payload["pages"]) == 2
    low = payload["pages"][0]["low_confidence_tokens"]
    assert len(low) == 1
    assert any("[?]" in t["text"] for t in low)
    draft = (out / "transcriptions" / "TRN0001-page-0001.md").read_text(encoding="utf-8")
    assert "status: lead" in draft
    assert "evidence_tier: speculative" in draft
    assert "reviewed_by: null" in draft
    assert "ocr_generated: true" in draft
    assert "uncertainty_markers:" in draft


def test_ocr_draft_marked_text_contains_question_marks(tmp_path: Path) -> None:
    out = tmp_path / "ocr2"
    run_ocr(
        ROOT / "fixtures" / "ocr" / "sample_pages.json",
        out,
        backend="mock",
        document_id="DOC0001",
        start_id="TRN0001",
        threshold=0.8,
        synthetic=True,
    )
    marked = (out / "marked" / "page-0001.txt").read_text(encoding="utf-8")
    assert "[?]" in marked

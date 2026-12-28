"""Tests for evidence & archive-image ledger (0.0.3)."""
from __future__ import annotations

import sys
from pathlib import Path as _Path
SCRIPTS = _Path(__file__).resolve().parents[1]
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import pytest
from PIL import Image

from uRoot.research.evidence_ledger import (
    VERIFICATION_STATES,
    historical_place_timeline,
    ledger_search,
    negative_search_record,
    register_evidence_image,
    set_verification,
    verify_ledger_image,
)


@pytest.fixture()
def sample_png(tmp_path):
    p = tmp_path / "archive-page-49.png"
    Image.new("RGB", (40, 30), color=(240, 240, 240)).save(p)
    return p


def test_register_evidence_image_binds_sha256(sample_png):
    rec = register_evidence_image(
        sample_png,
        source_id="SRC0071",
        page_locator="p106 (印刷页49)",
        bbox_normalized=(0.1, 0.2, 0.8, 0.6),
        transcription="大淀头村朱百万大院",
        ocr_method="pymupdf-ocr",
        verification="human_reviewed",
    )
    assert rec["record_type"] == "evidence_image"
    assert rec["image_bound"] is True
    assert len(rec["artifact"]["sha256"]) == 64
    assert rec["bbox_normalized"] == [0.1, 0.2, 0.8, 0.6]
    assert verify_ledger_image(rec, sample_png) is True


def test_sha256_mismatch_refuses_binding(sample_png):
    with pytest.raises(ValueError, match="sha256 mismatch"):
        register_evidence_image(sample_png, source_id="SRC0071", expected_sha256="0" * 64)


@pytest.mark.parametrize("bbox", [
    (-0.1, 0.2, 0.8, 0.6),
    (0.1, 0.2, 1.2, 0.6),
    (0.5, 0.2, 0.3, 0.6),
    (0.1, 0.2, 0.8),
])
def test_invalid_bbox_rejected(sample_png, bbox):
    with pytest.raises(ValueError):
        register_evidence_image(sample_png, source_id="SRC0071", bbox_normalized=bbox)


def test_verification_state_transition(sample_png):
    rec = register_evidence_image(sample_png, source_id="SRC0071")
    assert rec["verification"] == "unverified"
    upd = set_verification(rec, "verified", reviewer_note="原件逐字核对")
    assert upd["verification"] == "verified"
    assert upd["reviewer_note"] == "原件逐字核对"
    assert rec["verification"] == "unverified"  # original untouched
    with pytest.raises(ValueError):
        set_verification(rec, "bogus")


def test_negative_search_marks_absence_not_disproof():
    rec = negative_search_record(
        query="朱侍杰", repository="安新县档案馆", scope="人物卷/碑记",
        searched_at="2026-12-28", result="not_found",
    )
    assert rec["record_type"] == "negative_search"
    assert rec["absence_is_not_disproof"] is True
    assert rec["result"] == "not_found"


def test_historical_place_timeline_sorted():
    rec = historical_place_timeline("大淀头", [
        {"year": "1996", "name": "端村镇大淀头村"},
        {"year": "1832", "name": "易阳社大淀头", "jurisdiction": "安州"},
        {"year": "1403", "name": "大淀头", "jurisdiction": "明永乐建村"},
    ])
    assert [e["year"] for e in rec["timeline"]] == ["1403", "1832", "1996"]


def test_ledger_search_han_aware():
    recs = [
        negative_search_record(query="朱侍杰", repository="安新县档案馆", scope="人物卷", searched_at="2026-12-28"),
        negative_search_record(query="朱天民", repository="徐水区档案馆", scope="户籍", searched_at="2026-12-28"),
    ]
    hits = ledger_search(recs, "朱侍杰")
    assert len(hits) == 1
    assert hits[0]["source_id"] == 0


def test_verification_states_constant():
    assert "human_reviewed" in VERIFICATION_STATES

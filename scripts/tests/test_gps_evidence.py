"""Tests for GPS Evidence Engine and source independence (0.0.1)."""
from __future__ import annotations

import sys
from pathlib import Path as _Path
SCRIPTS = _Path(__file__).resolve().parents[1]
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import hashlib

import pytest

from uRoot.research.constants import GPS_STATUSES, ORIGINALITY_TYPES
from uRoot.research.evidence import (
    SourceValidationError,
    audit_evidence,
    build_independence_map,
    evaluate_claim,
    evaluate_relationship,
    normalize_source,
)


def _sha(tag: str) -> str:
    return hashlib.sha256(tag.encode()).hexdigest()


def _pair_sources():
    return [
        {"source_id": "S1", "artifact_id": "A1", "originality": "original", "information_type": "primary", "independence_group": "G1", "locator": "卷一叶1", "verification_status": "verified", "citation": "族谱原件", "sha256": _sha("1")},
        {"source_id": "S2", "artifact_id": "A2", "originality": "image-of-original", "information_type": "primary", "independence_group": "G2", "locator": "碑阴第2行", "verification_status": "verified", "citation": "碑刻影像", "sha256": _sha("2")},
    ]


def _good_claim():
    return {
        "claim_id": "C1", "subject_id": "P1", "predicate": "生年", "value": 1842,
        "source_ids": ["S1", "S2"],
        "citations": [{"source_id": "S1", "locator": "卷一叶1", "quotation": "壬寅生"}, {"source_id": "S2", "locator": "碑阴第2行", "citation": "壬寅生"}],
        "analysis_note": "两种独立原始载体互证，纪年换算一致且世系位置合理。",
        "search_coverage": {"status": "reasonably_exhaustive", "repositories_searched": [{"name": "甲馆", "scope": "族谱目录"}, {"name": "乙库", "scope": "碑刻拓片"}]},
    }


def test_source_contract_12_fields_and_defaults():
    s = normalize_source({"source_id": "S9"})
    for k in ("artifact_id", "source_id", "originality", "information_type", "directness", "informant", "independence_group", "locator", "repository", "sha256", "transcription_status", "verification_status"):
        assert k in s
    assert s["verification_status"] == "unverified"
    with pytest.raises(SourceValidationError):
        normalize_source({"artifact_id": "A-no-sid"})
    assert len(GPS_STATUSES) == 5 and "index" in ORIGINALITY_TYPES


def test_independence_group_and_derived_chain_and_hash():
    srcs = [
        {"source_id": "O", "artifact_id": "A1", "originality": "original", "independence_group": "ROOT-A", "sha256": _sha("o")},
        {"source_id": "P", "artifact_id": "A2", "originality": "image-of-original", "independence_group": "ROOT-A", "derived_from": ["O"], "sha256": _sha("p")},
        {"source_id": "T", "artifact_id": "A3", "originality": "transcript", "independence_group": "OTHER-LABEL", "derived_from": ["P"], "sha256": _sha("t")},
        {"source_id": "DUP", "artifact_id": "A4", "originality": "original", "independence_group": "ANOTHER", "sha256": _sha("o")},
        {"source_id": "IND", "artifact_id": "B1", "originality": "original", "independence_group": "ROOT-B", "sha256": _sha("b")},
    ]
    im = build_independence_map(srcs)
    # O,P,T all chained to O; DUP shares sha256 with O -> one group of 4.
    assert im["group_count"] == 2
    sizes = sorted(len(g) for g in im["groups"])
    assert sizes == [1, 4]


def test_independence_cycle_detected_and_collapsed():
    srcs = [
        {"source_id": "X", "artifact_id": "AX", "derived_from": ["Y"]},
        {"source_id": "Y", "artifact_id": "AY", "derived_from": ["X"]},
    ]
    im = build_independence_map(srcs)
    assert len(im["cycles"]) == 1
    assert im["group_count"] == 1


def test_full_gps_proven_and_requested_status_ignored():
    c = _good_claim()
    c["requested_status"] = "disproven"  # caller cannot downgrade or upgrade arbitrarily
    r = evaluate_claim(c, _pair_sources())
    assert r["status"] == "proven"
    assert r["requested_status_ignored"] is True
    assert all(el["passed"] for el in r["gps_elements"].values())


@pytest.mark.parametrize("mutate", [
    lambda c: c.update({"search_coverage": {"status": "limited"}}),
    lambda c: c["citations"][0].update({"locator": None}) or c["citations"].pop(0) or c.update({"citations": [{"source_id": "S2", "locator": "x"}]}),
    lambda c: c.update({"analysis_note": "短"}),
    lambda c: c.update({"conflicts": [{"conflict_id": "CF1", "disposition": "open"}]}),
])
def test_any_missing_gps_element_blocks_proven(mutate):
    srcs = _pair_sources()
    c = _good_claim()
    if not c["citations"][0].get("locator"):
        srcs[0]["locator"] = None
        srcs[1]["locator"] = "有定位"
    mutate(c)
    if c.get("analysis_note") == "短" or not c.get("search_coverage", {}).get("repositories_searched") or c.get("conflicts"):
        pass
    r = evaluate_claim(c, srcs)
    assert r["status"] != "proven"


def test_unverified_source_and_unknown_source_block_proven():
    srcs = _pair_sources()
    srcs[1]["verification_status"] = "unverified"
    assert evaluate_claim(_good_claim(), srcs)["status"] != "proven"
    c = _good_claim()
    c["source_ids"] = ["S1", "S-INVENTED"]
    r = evaluate_claim(c, srcs)
    assert r["status"] != "proven"
    assert r["gps_elements"]["complete_citations"]["passed"] is False


def test_index_only_never_proven():
    srcs = _pair_sources()
    for s in srcs:
        s["originality"] = "index"
    r = evaluate_claim(_good_claim(), srcs)
    assert r["index_only"] is True
    assert r["status"] in ("possible", "unresolved")


def test_disproven_requires_affirmative_counter_evidence():
    blank_dis = dict(_good_claim(), conflict_disposition="disproved", disproven_only_from_missing_records=True, disproven_basis="仅因未查到记录")
    r1 = evaluate_claim(blank_dis, _pair_sources())
    assert r1["status"] != "disproven"
    real_dis = dict(_good_claim(), disproven_by=["S3"], value="反证明确值")
    srcs = _pair_sources() + [{"source_id": "S3", "artifact_id": "A3", "originality": "original", "independence_group": "G3", "locator": "x1", "verification_status": "verified", "citation": "反证原件", "sha256": _sha("3")}]
    r2 = evaluate_claim(real_dis, srcs)
    assert r2["status"] == "disproven"


def test_relationship_rated_separately_and_non_bio_kept():
    rel = {
        "relationship_id": "R1", "from_person": "P1", "to_person": "P2", "relation_type": "jisi",
        "predicate": "承嗣", "value": "P2", "source_ids": ["S1", "S2"],
        "citations": [{"source_id": "S1", "locator": "叶1", "citation": "立嗣"}, {"source_id": "S2", "locator": "碑3", "citation": "嗣"}],
        "analysis_note": "两处独立文献均载明立嗣入继关系，非亲生子女。",
        "search_coverage": {"status": "reasonably_exhaustive", "repositories_searched": [{"name": "馆甲", "scope": "谱"}]},
    }
    r = evaluate_relationship(rel, _pair_sources())
    assert r["kind"] == "relationship"
    assert r["relation_type"] == "jisi"
    assert r["non_biological"] is True
    assert r["status"] == "proven"  # Proven AS jisi relationship, never as biological

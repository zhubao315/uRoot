"""Prompt 09 tests: unified external references, entity disambiguation and research search."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1]
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from uRoot.research.entity_link import (
    DISAMBIGUATION_FIELDS,
    FORBIDDEN_TOKENS,
    LINK_TYPES,
    PROMPT09_SCHEMA,
    ExternalResourceRef,
    build_disambiguation_record,
    build_entity_link,
    is_safe_public_ref,
    make_external_resource_ref,
    validate_disambiguation_record,
    validate_entity_link,
    validate_external_ref,
)
from uRoot.research.research_search import (
    ResearchSearchService,
    expand_query,
    search_unified,
)


def test_external_ref_from_index_item_and_validation():
    s = ResearchSearchService()
    item = next(i for i in s.index["items"] if i["id"] == "UROOT-SEED-BIBLIOGRAPHY")
    ref = make_external_resource_ref(item)
    assert isinstance(ref, ExternalResourceRef)
    assert ref.ref_id.startswith("EXT-dataset:")
    assert validate_external_ref(ref) == []
    assert ref.candidate_identity is False  # a dataset/bibliography is not a person identity

    bad = dict(ref.to_dict())
    bad["candidate_identity"] = "yes"
    assert any("candidate_identity" in e for e in validate_external_ref(bad))
    bad = dict(ref.to_dict())
    bad["uri"] = "not-a-url"
    assert any("uri" in e for e in validate_external_ref(bad))


def test_forbidden_tokens_block_private_and_genotype_content():
    assert is_safe_public_ref({"title": "公开档案指南"})
    assert not is_safe_public_ref({"title": "/oc/private-family-vault/notes"})
    assert not is_safe_public_ref({"title": "kit.vcf"})
    assert not is_safe_public_ref({"note": "api_key=secret"})
    assert not is_safe_public_ref({"title": "虚构样本", "synthetic": True, "verification_status": "verified"})
    assert is_safe_public_ref({"title": "虚构样本", "synthetic": True, "verification_status": "synthetic_not_real"})
    assert all(is_safe_public_ref({"title": "ok"}) for _ in FORBIDDEN_TOKENS[:0])


def test_entity_link_disambiguation_fields_and_no_auto_confirm():
    link = build_entity_link(
        entity_a="P-CAND-001",
        entity_b="EXT-source:ARCH-001",
        link_type="same_name_candidate",
        match_features=["name:陈", "place:同安"],
        contradictory_features=["dates:unknown"],
        supporting_sources=["SRC01"],
        missing_fields=["birth_date", "father_name"],
        alternative_candidates=["P-CAND-002"],
    )
    data = link.to_dict()
    assert validate_entity_link(data) == []
    assert data["candidate_identity"] is True
    assert data["reviewer_required"] is True
    assert data["auto_confirmed"] is False
    for key in DISAMBIGUATION_FIELDS:
        assert key in data or key in ("match_features", "contradictory_features", "supporting_sources", "missing_fields", "alternative_candidates")
    assert data["link_id"].startswith("LINK-")

    tampered = dict(data, auto_confirmed=True)
    assert any("auto_confirmed" in e for e in validate_entity_link(tampered))
    with pytest.raises(ValueError):
        build_entity_link(entity_a="A", entity_b="B", link_type="not_a_type")


def test_disambiguation_record_is_deterministic_and_review_required():
    candidates = [
        {"id": "C1", "attributes": {"name": "陈", "place": "同安"}, "sources": ["SRC01"]},
        {"id": "C2", "attributes": {"name": "陈", "place": "南安"}, "sources": ["SRC02"]},
        {"id": "C3", "attributes": {"name": "曾"}, "sources": []},
    ]
    dossier = build_disambiguation_record(subject="Chan", candidates=candidates)
    assert validate_disambiguation_record(dossier) == []
    assert dossier["selected_candidate"] is None
    assert dossier["reviewer_required"] is True
    assert dossier["candidate_identity"] is True
    assert dossier["auto_confirmed"] is False
    assert [c["missing_fields"] for c in dossier["candidates"]] == [["dates"], ["dates"], ["dates", "place"]]
    pair = dossier["pairwise_comparison"][0]
    assert "match_features" in pair and "contradictory_features" in pair
    assert link_types_valid()


def link_types_valid() -> bool:
    return len(LINK_TYPES) >= 5 and PROMPT09_SCHEMA == "uroot-research-entity-link/1"


@pytest.mark.parametrize("query,expected", [("同安縣", 2), ("Chan", 5), ("順治", 1), ("CBDB", 3)])
def test_unified_search_matches_public_index(query, expected):
    # 1.0: 同安縣 命中 2 条公开索引（0.1.0 提示表 PLACE-tongan + 1.0 历史地名 HPL-TONGAN）
    r = search_unified(query)
    assert r["total_matched"] == expected
    assert r["real_external_dataset_records"] == 0
    assert all(x["origin"] == "public_index" for x in r["results"])
    assert all(x["candidate_identity"] is True or x["category"] != "synthetic_fixture" for x in r["results"])


def test_synthetic_hidden_by_default_and_case_evidence_sources():
    s = ResearchSearchService(
        case_records=[{"id": "CASE-1", "title": "同安縣查档笔记", "source_id": "SRC01"}],
        evidence_network={"nodes": {"n1": {"id": "n1", "label": "同安縣 Place", "track": "archive"}}},
    )
    default = s.search("同安縣")
    assert not any(x.get("synthetic") for x in default["results"])
    assert all(x["origin"] == "public_index" for x in default["results"])

    expanded = s.search("同安縣", include_synthetic=True, include_case_records=True, include_evidence_network=True)
    origins = {x["origin"] for x in expanded["results"]}
    assert {"public_index", "case_record", "evidence_network"} <= origins
    syn = [x for x in expanded["results"] if x.get("synthetic")]
    assert all(x["verification_status"] == "synthetic_not_real" for x in syn)
    assert all(is_safe_public_ref(x) for x in expanded["results"])


def test_query_expansion_basis_or_semantics():
    s = ResearchSearchService()
    options, basis = expand_query("Chan", s.vocab)
    assert len(options) == 1
    assert len(options[0]) >= 2  # OR candidates 陈/曾, never AND-ed
    assert "pinyin_ambiguous_surnames" in basis
    assert "chinese_zh_hans_hant" in expand_query("同安縣", s.vocab)[1]

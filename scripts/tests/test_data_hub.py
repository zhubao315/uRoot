"""Tests for uRoot Open Research Data Hub (0.0.8-0.1.0, Prompt 01-08)."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1]
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from uRoot.data_hub import catalog as C
from uRoot.data_hub import cli as HUB_CLI
from uRoot.data_hub import document_pipeline as DP
from uRoot.data_hub import literature as LIT
from uRoot.data_hub import registry as REG
from uRoot.data_hub.constants import (
    DATA_HUB_VERSION,
    DISCOVERY_QUERIES,
    EVIDENCE_FRAGMENT_FIELDS,
    LICENSE_TIERS,
    LITERATURE_TOPICS,
    PROVENANCE_CHAIN,
)
from uRoot.dna import analysis as DNA_ANALYSIS
from uRoot.dna import constants as DNA_CONST
from uRoot.frontmatter import load_yaml

ROOT = SCRIPTS.parent
SYN_MARKERS = ("虚构", "fictional", "synthetic", "SYNTHETIC")


def test_registry_and_license_tiers():
    assert DATA_HUB_VERSION == "1.0.0"
    assert set(LICENSE_TIERS.keys()) == set("ABCDEFGHI")
    reg = REG.load_registry(ROOT)
    assert reg["ok"], reg["errors"]
    assert reg["stats"]["source_count"] >= 25
    assert reg["stats"]["dataset_count"] >= 5
    assert reg["stats"]["public_dataset_count"] >= 2
    assert REG.verify_checksums(ROOT)["ok"]


def test_classify_operations_never_escalates_rights():
    ops = REG.classify_operations(
        "open_metadata_only",
        explicit_allowed=["bulk_mirror", "digital_object_redistribution", "public_record_query_api"],
    )
    assert ops["status_class"] == "Open Metadata Only"
    assert "bulk_mirror" in ops["forbidden_operations"]
    assert "bulk_mirror" not in ops["allowed_operations"]
    assert ops["public_directory_allowed"] is True
    prohibited = REG.classify_operations("prohibited")
    assert prohibited["allowed_operations"] == []
    assert prohibited["public_directory_allowed"] is False


def test_public_directory_guard_rejects_unregistered_file(tmp_path):
    (tmp_path / "data" / "registry").mkdir(parents=True)
    (tmp_path / "data" / "catalog").mkdir(parents=True)
    (tmp_path / "data" / "public").mkdir(parents=True)
    (tmp_path / "data" / "registry" / "sources.yml").write_text(
        "schema: uRoot-source-registry/1\nsources:\n"
        "  - source_id: SRC1\n    source_name: N\n    institution: I\n"
        "    official_url: https://example.invalid\n    license: CC0\n"
        "    reuse_class: open_redistributable\n    last_checked: '2026-12-29'\n",
        encoding="utf-8",
    )
    (tmp_path / "data" / "catalog" / "datasets.yml").write_text(
        "schema: uRoot-dataset-catalog/1\ndatasets: []\n", encoding="utf-8"
    )
    (tmp_path / "data" / "public" / "orphan.json").write_text("{}\n", encoding="utf-8")
    rep = REG.load_registry(tmp_path)
    assert not rep["ok"]
    assert any("without dataset manifest" in e for e in rep["errors"])


def test_data_hub_cli_offline_guards():
    assert HUB_CLI.main_registry_validate([]) == 0
    assert HUB_CLI.main_data_audit([]) == 0
    assert HUB_CLI.main_data_update([]) == 0
    assert HUB_CLI.main_data_fetch(["--source-id", "SHL-OPEN-DATA", "--query", "家谱"]) == 0
    assert HUB_CLI.main_data_fetch(["--source-id", "CBDB"]) == 0
    assert HUB_CLI.main_data_fetch(["--source-id", "NOT-EXIST"]) == 1
    # Explicit network opt-in is blocked with honest status instead of fake data.
    assert HUB_CLI.main_data_fetch(["--source-id", "SHL-OPEN-DATA", "--allow-network"]) == 2


def test_catalog_models_enforce_semantic_boundaries():
    j = C.jiapu_catalog_record(
        jiapu_id="J1", title="测试谱", surname="陈", source_id="S1", dataset_id="D1",
        source_url="https://example.invalid/j", repository="测试馆藏机构", citation="test", synthetic=True,
    )
    assert j.normalized["lineage_auto_completed"] is False
    assert j.to_dict()["synthetic"] is True

    p = C.person_authority_record(
        person_id="P1", name_zh="测试历史人物", source_id="S1", dataset_id="D1",
        source_url="https://example.invalid/p", synthetic=True,
    )
    assert p.normalized["candidate_identity"] is True
    assert p.normalized["auto_written_to_formal_genealogy"] is False
    assert p.normalized["distinct_from_user_ancestor_records"] is True

    m = C.migration_event_record(
        migration_id="M1", person_label="测试迁徙者", origin_place_raw="原籍",
        destination_place_raw="目的地", source_id="S1", dataset_id="D1",
        source_url="https://example.invalid/m", map_line_basis="research_hypothesis", synthetic=True,
    )
    assert m.raw["origin_place_raw"] == "原籍"
    assert m.normalized["map_line_drawn_without_source"] is False

    q = C.qiaopi_record(
        qiaopi_id="Q1", sender="寄件人", sending_location="侨居地",
        receiving_location="家乡", date="日期", remittance_amount="金额",
        currency="币种", source_id="S1", dataset_id="D1",
        source_url="https://example.invalid/q", synthetic=True,
    )
    assert q.normalized["recipient_kinship_inferred"] is False
    assert q.normalized["original_amount_and_date_preserved"] is True

    lit = C.literature_record(
        literature_id="L1", title="Paper", source_id="S1", dataset_id="D1",
        doi="10.1000/test", abstract="x", abstract_rights="not_reproduced", synthetic=True,
    )
    assert lit.normalized["population_result_applied_to_modern_family"] is False

    a = C.ancient_dna_sample_reference(
        sample_id="A1", dataset_id="D1", source_id="S1",
        original_study_doi="10.1000/study", archaeological_site="site",
        region="region", dating_raw="dating", data_license="CC0", synthetic=True,
    )
    assert a.normalized["population_level_only"] is True
    assert a.normalized["inferred_modern_surname_or_clan_ancestry"] is False

    g = C.gazetteer_entry(
        place_id="G1", original_place="原文地名", historical_place="历史地名",
        modern_place="现代地名", time_range="清代", admin_level="县",
        mapping_method="renamed", source_id="S1", dataset_id="D1",
        source_url="https://example.invalid/g", synthetic=True,
    )
    assert g.normalized["original_overwritten"] is False


def test_catalog_rejects_invented_or_incomplete_records():
    with pytest.raises(ValueError):
        C.jiapu_catalog_record(jiapu_id="J", title="谱", surname="陈", source_id="S", dataset_id="D")
    with pytest.raises(ValueError):
        C.literature_record(literature_id="L", title="Paper", source_id="S", dataset_id="D")
    with pytest.raises(ValueError):
        C.ancient_dna_sample_reference(
            sample_id="A", dataset_id="D", source_id="S", original_study_doi="",
            archaeological_site="s", region="r", dating_raw="d", data_license="CC0",
        )


def test_provenance_chain_and_records_digest():
    chain = C.provenance_chain(source_id="S", dataset_id="D", record_id="R",
                               document_id="DOC", page_id="P", evidence_id="E", claim_id="C")
    assert tuple(chain["chain"]) == PROVENANCE_CHAIN
    assert chain["claim_is_candidate_only"] is True
    assert chain["auto_confirmed_relationship"] is False
    d1 = C.records_digest([{"a": 1, "b": 2}])
    d2 = C.records_digest([{"b": 2, "a": 1}])
    assert d1 == d2 and len(d1) == 64


def test_evidence_fragment_all_16_fields():
    sha = hashlib.sha256(b"synthetic fictional uRoot artifact 0.0.8").hexdigest()
    frag = C.evidence_fragment(
        fragment_id="E1", source_id="S1", document_id="DOC1", artifact_sha256=sha,
        page_id="DOC1-p1", original_text="原文", transcription_text="转录", rights_status="restricted",
    )
    for field in EVIDENCE_FRAGMENT_FIELDS:
        assert field in frag
    assert frag["ai_confirmed_relationship"] is False
    assert frag["original_text_preserved"] is True
    with pytest.raises(ValueError):
        C.evidence_fragment(
            fragment_id="E2", source_id="S1", document_id="DOC1", artifact_sha256="bad",
            page_id="p", original_text="x", transcription_text="x", rights_status="r",
        )
    with pytest.raises(ValueError):
        C.evidence_fragment(
            fragment_id="E3", source_id="S1", document_id="DOC1", artifact_sha256=sha,
            page_id="p", original_text="x", transcription_text="x", rights_status="r",
            review_status="reviewed",
        )


def test_literature_dedupe_plan_export_and_integrity():
    rows = [
        {"literature_id": "A", "title": "T1", "doi": "https://doi.org/10.1000/X", "publication_date": "2021", "citation": "c1"},
        {"literature_id": "B", "title": "T1", "doi": "10.1000/x", "publication_date": "2021", "citation": "c2"},
        {"literature_id": "C", "title": "T2", "pmid": "12345", "citation": "c3"},
        {"literature_id": "D", "title": "T2", "pmid": "12345", "citation": "c4"},
    ]
    rep = LIT.dedupe_literature(rows)
    assert rep["unique_count"] == 2 and rep["duplicate_count"] == 2
    assert LIT.normalize_doi("DOI: 10.1000/X") == "10.1000/x"
    assert LIT.classify_quality_level({"publication_types": ["review"]}) == "Review"
    assert len(LIT.DISCOVERY_QUERIES) == 16
    assert len(LIT.LITERATURE_TOPICS) == 14
    plan = LIT.build_query_plan(limit=5)
    assert plan["ok"] and plan["ci_default_fetch"] is False
    assert all(r["status"] == "planned_offline_no_network" for r in plan["requests"])
    md = LIT.export_obsidian_markdown(rows[0])
    assert md.startswith("---") and "id: A" in md and "doi: 10.1000/x" in md
    assert "population_result_applied_to_modern_family: false" in md
    assert LIT.check_citation_integrity(rows)["ok"] is True
    cov = LIT.topic_coverage([{"normalized": {"topic_ids": ["T01", "T02"]}}])
    assert cov["covered"] == 2 and cov["total"] == 14


def test_document_pipeline_and_planned_models():
    sha = hashlib.sha256(b"synthetic fictional page").hexdigest()
    rep = DP.run_document_pipeline(
        source_id="S1", dataset_id="D1", document_id="DOC1", artifact_sha256=sha,
        document_type_hint="陈氏族谱",
        pages=[{"original_text": "光緒二十三年【陳某】嗣子", "transcription_text": "光緒二十三年【陳某】嗣子", "page_number": 1}],
        rights_status="restricted", ocr_model="planned_not_connected",
    )
    assert rep["ok"] and rep["document_type"] == "jiapu"
    assert rep["ocr_model"] == "planned_not_connected"
    assert rep["models_connected"] == []
    assert len(rep["planned_models"]) >= 3
    assert rep["auto_confirmed_relationships"] == 0
    assert rep["human_review_required"] is True
    frag = rep["fragments"][0]
    assert frag["chinese_specialties"]["detected"]["traditional_chronology"] is True
    assert frag["candidate_entities"]["era_year_candidates"] == ["光緒二十三年"]
    assert frag["candidate_entities"]["relationships_confirmed"] == 0
    claim = DP.build_candidate_claim(
        claim_id="H1", fragment=frag, hypothesis_text="候选研究命题", source_id="S1", dataset_id="D1"
    )
    assert claim["status"] == "unresolved"
    assert claim["auto_confirmed"] is False
    assert claim["provenance"]["evidence"] == frag["fragment_id"]
    ev = DP.ocr_evaluation_metrics()
    assert ev["status"] == "planned" and ev["scores"] == {}


def test_shared_cm_version_and_cluster_interpretation_corrected():
    assert DNA_CONST.RELATIONSHIP_REFERENCE_VERSION == "uroot-internal-screening-envelope-v1"
    assert DNA_CONST.RELATIONSHIP_REFERENCE_PROVENANCE["latest_public_article"] == "v4.0"
    assert DNA_CONST.RELATIONSHIP_REFERENCE_PROVENANCE["probabilities_available"] is False
    assert DNA_CONST.CLUSTER_INTERPRETATION_LABEL == "共享匹配关系群组"
    out = DNA_ANALYSIS.relationship_ranges(100)
    assert out["unique"] is False
    assert out["reference"]["version"] == "uroot-internal-screening-envelope-v1"
    assert out["reference"]["provenance"]["probabilities_available"] is False


def test_public_and_derived_data_honesty():
    seeds = json.loads((ROOT / "data/public/literature-seeds.json").read_text(encoding="utf-8"))
    assert seeds["license"] == "CC0"
    assert len(seeds["records"]) == 6
    assert all(r["abstract_rights"] == "not_reproduced" for r in seeds["records"])
    cm = json.loads((ROOT / "data/derived/shared-cm-reference.json").read_text(encoding="utf-8"))
    assert cm["reference_version"] == "uroot-internal-screening-envelope-v1"
    assert cm["methodology"]["unique_relationship"] is False
    places = load_yaml(ROOT / "data/derived/normalized-places.yml")
    assert all(m["verification_status"] == "needs_verification" for m in places["mappings"])
    aadr = json.loads((ROOT / "data/derived/aadr-sample-reference-catalog.json").read_text(encoding="utf-8"))
    assert aadr["status"] == "planned_index_only" and aadr["sample_records"] == []
    assert aadr["binding_rules"]["population_level_only"] is True
    assert aadr["binding_rules"]["inferred_modern_surname_or_clan_ancestry"] is False
    graph = json.loads((ROOT / "data/derived/shared-cm-citation-graph.json").read_text(encoding="utf-8"))
    assert graph["corrected_from"] == "isogg-shared-cm-screening-2024"
    assert any(n["id"] == "SHARED-CM-PROJECT-V4" for n in graph["nodes"])


def test_synthetic_fixtures_all_marked_and_structure_valid():
    base = ROOT / "data" / "fixtures" / "synthetic"
    files = sorted(base.rglob("*"))
    jsons = [p for p in files if p.is_file() and p.suffix == ".json"]
    assert len(jsons) >= 6
    for p in files:
        if not p.is_file():
            continue
        text = p.read_text(encoding="utf-8")
        assert any(m in text for m in SYN_MARKERS), p
    for p in jsons:
        obj = json.loads(p.read_text(encoding="utf-8"))
        assert obj["synthetic"] is True and obj["fictional"] is True
        assert obj["records"]


def test_schemas_and_audit_are_valid():
    for p in sorted((ROOT / "schema" / "data-hub").glob("*.json")):
        obj = json.loads(p.read_text(encoding="utf-8"))
        assert obj.get("type") == "object"
    rep = REG.audit_data_hub(ROOT)
    assert rep["ok"] and rep["ci_default_fetch"] is False


def test_topic_indexes_are_registered_and_bounded():
    idx = json.loads((ROOT / "data/catalog/topics/index.json").read_text(encoding="utf-8"))
    topics = idx["topics"]
    assert idx["status"] == "planned_index_only"
    assert len([t for t in topics if t["topic_group"] == "chinese-genealogy"]) == 6
    assert len([t for t in topics if t["topic_group"] == "migration"]) == 8
    reg = load_yaml(ROOT / "data/registry/sources.yml")
    known_sources = {s["source_id"] for s in reg["sources"]}
    for t in topics:
        assert (ROOT / t["path"]).is_file()
        assert t["status"] == "planned_index_only"
        assert t["red_lines"], t["topic_id"]
        assert set(t["source_ids"]) <= known_sources, t["topic_id"]
    ci = (ROOT / ".github/workflows/validate.yml").read_text(encoding="utf-8")
    assert "scripts/data-registry-validate" in ci
    assert "scripts/data-audit" in ci


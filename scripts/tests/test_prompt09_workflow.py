"""Prompt 09 tests: public evidence track extension and 17-step workflow."""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1]
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from uRoot.research.case import create_case
from uRoot.research.entity_link import build_entity_link
from uRoot.research.research_search import ResearchSearchService
from uRoot.research.unified_evidence_network import (
    WORKFLOW17_IDS,
    build_17_step_plan,
    describe_workflow17,
    extend_with_public_track,
)


def test_public_track_adds_safe_nodes_and_candidate_links():
    base = {"nodes": {"person:P1": {"id": "person:P1", "type": "Person", "label": "虚构测试", "track": "genealogical"}}, "edges": []}
    link = build_entity_link(
        entity_a="person:P1",
        entity_b="EXT-source:ARCH-001",
        link_type="source_mention",
        supporting_sources=["SRC01"],
        contradictory_features=["dates:unknown"],
    )
    net = extend_with_public_track(base, links=[link])
    pub = net["public_track"]
    assert pub["candidate_identity"] is True
    assert pub["reviewer_required"] is True
    assert pub["auto_confirmed"] is False
    assert pub["public_nodes_added"] == 317  # 323 - 6 synthetic
    assert pub["candidate_links_added"] == 1
    assert all(n["track"] == "public" for n in net["nodes"].values() if n["id"].startswith("public:"))
    edge = net["edges"][0]
    assert edge["status"] == "candidate" and edge["line_style"] == "dashed"
    assert edge["meta"]["reviewer_required"] is True


def test_public_track_rejects_invalid_link():
    with pytest.raises(ValueError):
        extend_with_public_track({"nodes": {}, "edges": []}, links=[{"link_id": "X", "entity_a": "A", "entity_b": "B", "link_type": "bad", "candidate_identity": True, "reviewer_required": True, "auto_confirmed": False}])


def test_public_track_can_include_synthetic_when_requested():
    net = extend_with_public_track({"nodes": {}, "edges": []}, include_synthetic=True)
    assert net["public_track"]["public_nodes_added"] == 323
    syn = [n for n in net["nodes"].values() if n["meta"].get("synthetic")]
    assert len(syn) == 6
    assert all(n["meta"]["verification_status"] == "synthetic_not_real" for n in syn)


def test_workflow17_dag_and_backbone():
    desc = describe_workflow17()
    assert desc["step_ids"] == list(WORKFLOW17_IDS) == [f"T{i:02d}" for i in range(1, 18)]
    assert len(desc["backbone"]) == 8 and len(desc["cross_module"]) == 9
    with tempfile.TemporaryDirectory() as td:
        cdir = create_case(Path(td) / "case", "CASE-P09", "跨模块虚构研究", objective="验证 17 步")
        tasks = build_17_step_plan(cdir, objective="验证 17 步")
        assert [t["task_id"] for t in tasks] == list(WORKFLOW17_IDS)
        by_id = {t["task_id"]: t for t in tasks}
        assert all(dep in by_id for t in tasks for dep in t["depends_on"])
        assert all(t["auto_confirmed"] is False for t in tasks if "auto_confirmed" in t)


def test_unified_search_service_can_feed_public_track():
    service = ResearchSearchService()
    hits = service.search("同安縣")
    assert hits["total_matched"] == 2  # PLACE-tongan (hint_table) + HPL-TONGAN (Prompt 07 historical_place)
    assert {r["id"] for r in hits["results"]} == {"PLACE-tongan", "HPL-TONGAN"}
    link = build_entity_link(
        entity_a=hits["results"][0]["id"],
        entity_b=hits["external_refs"][0]["ref_id"],
        link_type="historical_place_candidate",
        supporting_sources=["SRC01"],
    )
    net = extend_with_public_track({"nodes": {}, "edges": []}, links=[link])
    assert net["public_track"]["candidate_links_added"] == 1

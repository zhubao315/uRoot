"""Prompt 06 tests: Y-DNA tree population-genetics reference (1.0).

Verifies the 16 YTreeNode + 16 YTreeBranch reference backbone, the two new
public-entity schemas, and the hard scientific/privacy boundaries:
caveat "群体遗传≠个人家系", no personal DNA results, no family-lineage claims,
defining markers deferred to ISOGG external link.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

SCRIPTS = Path(__file__).resolve().parents[1]
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from uRoot.data_hub.site_index import build_site_index

ROOT = SCRIPTS.parent
YTREE_DIR = ROOT / "data" / "ancestry" / "ytree"


def _load(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def test_first_batch_has_16_nodes_and_16_branches():
    nodes = sorted(YTREE_DIR.glob("YT-*.yml"))
    assert len(nodes) == 16
    bundle = _load(YTREE_DIR / "ytree.branches.yml")
    assert len(bundle["branches"]) == 16
    index = _load(ROOT / "data" / "ancestry" / "ytree-index.yml")
    assert index["total_nodes"] == 16
    assert index["total_branches"] == 16
    assert index["caveat"] == "群体遗传≠个人家系"
    assert index["external_reference"] == "https://isogg.org/tree/"
    assert len({row["node_id"] for row in index["nodes"]}) == 16


def test_nodes_are_population_level_with_caveat_and_no_personal_dna():
    required = [
        "entity_id", "node_id", "haplogroup", "parent_id", "name", "source_refs",
        "evidence_level", "caveat", "rights_status", "verification_status",
        "candidate_identity", "lineage_auto_completed", "created_at", "updated_at",
    ]
    node_ids = set()
    for path in sorted(YTREE_DIR.glob("YT-*.yml")):
        n = _load(path)
        for field in required:
            assert field in n, f"{path.name}: missing {field}"
        assert n["entity_id"] == n["node_id"]
        assert n["node_id"].startswith("YT-")
        node_ids.add(n["node_id"])
        assert n["caveat"] == "群体遗传≠个人家系"
        assert n["candidate_identity"] is False
        assert n["lineage_auto_completed"] is False
        assert n["rights_status"] == "metadata_only"
        assert n["verification_status"] in {"unverified", "desk_checked", "reviewed"}
        assert n["evidence_level"] in {"strong_signal", "moderate_signal", "speculative"}
        assert "ISOGG-Y-DNA" in n["source_refs"]
        joined = "".join(n["concept_boundaries"])
        assert "同姓≠同宗" in joined
        assert "同宗说法≠已证血缘" in joined
        assert "史实确凿≠世系已证" in joined
        # no personal DNA / genotype / family-lineage result fields
        blob = json.dumps(n, ensure_ascii=False)
        for forbidden in ("profile_id", "genotype", "vcf", "snp_call", "terminal_snp", "confidence", "provider"):
            assert forbidden not in blob, f"{path.name}: forbidden personal-DNA field {forbidden}"
    # all non-null parent_id resolves to an existing node
    for path in sorted(YTREE_DIR.glob("YT-*.yml")):
        n = _load(path)
        if n["parent_id"] is not None:
            assert n["parent_id"] in node_ids, f"{path.name}: dangling parent {n['parent_id']}"


def test_branches_defer_markers_to_isogg_and_have_valid_descendants():
    bundle = _load(YTREE_DIR / "ytree.branches.yml")
    node_ids = {p.stem for p in YTREE_DIR.glob("YT-*.yml")}
    for b in bundle["branches"]:
        for field in ("entity_id", "branch_id", "node_id", "descendant_nodes",
                      "defining_markers_note", "source_refs", "caveat",
                      "rights_status", "verification_status", "candidate_identity",
                      "lineage_auto_completed", "created_at", "updated_at"):
            assert field in b, f"{b.get('branch_id')}: missing {field}"
        assert b["branch_id"].startswith("YTB-")
        assert b["node_id"] in node_ids
        assert b["caveat"] == "群体遗传≠个人家系"
        assert b["candidate_identity"] is False
        assert b["lineage_auto_completed"] is False
        assert "ISOGG" in b["defining_markers_note"] and "禁止镜像" in b["defining_markers_note"]
        assert all(d in node_ids for d in b["descendant_nodes"]), b["branch_id"]
        assert "ISOGG-Y-DNA" in b["source_refs"]


def test_ytree_category_is_indexed_in_site_index():
    index, stats = build_site_index(ROOT)
    cats = stats["counts"]["indexed_by_category"]
    assert "ytree" in index["categories"]
    assert cats["ytree"] == 16
    assert stats["counts"]["ytree_nodes"] == 16
    assert stats["counts"]["ytree_branches"] == 16
    assert stats["counts"]["indexed_items"] == 315
    assert stats["counts"]["real_external_dataset_records"] == 0
    ytree_items = [i for i in index["items"] if i["category"] == "ytree"]
    assert len(ytree_items) == 16
    for item in ytree_items:
        assert item["candidate_identity"] is False
        assert item["synthetic"] is False
        assert item["authorization_status"] == "metadata_only"
        assert item["search_terms"]


def test_ytree_schemas_declare_required_fields_and_boundaries():
    node_schema = json.loads((ROOT / "schema/ancestry/y-tree-node.schema.json").read_text(encoding="utf-8"))
    branch_schema = json.loads((ROOT / "schema/ancestry/y-tree-branch.schema.json").read_text(encoding="utf-8"))
    for schema in (node_schema, branch_schema):
        assert "$schema" in schema and "$id" in schema
        assert schema["$schema"].endswith("json-schema.org/draft/2020-12/schema")
        for field in ("entity_id", "source_refs", "rights_status", "verification_status",
                      "candidate_identity", "lineage_auto_completed", "created_at", "updated_at"):
            assert field in schema["required"], field
        assert schema["properties"]["caveat"] == {"const": "群体遗传≠个人家系"}
        assert schema["properties"]["candidate_identity"] == {"const": False}
        assert schema["properties"]["lineage_auto_completed"] == {"const": False}
    # does not touch existing DNA layer schemas or surname/clan back-refs
    haplo = json.loads((ROOT / "schema/dna/haplogroup.schema.json").read_text(encoding="utf-8"))
    assert "caveat" not in haplo["required"]

"""Prompt 12 tests: data quality, safety and production acceptance gate (1.0).

Verifies deterministic recomputation, honesty boundaries and per-type guards:
- docs/data/quality-gate.json matches generator output and --check is idempotent
- 13 ancestry schemas are draft 2020-12 / 1.0
- 117 public entities across 10 types, unique entity_id, three conceptual boundaries
- per-type safety guards (no personal DNA, no genealogy images, no ship/port/coords,
  no sensitive collection, no living persons, no fabricated prices)
- cross-reference integrity across surname/clan/jiapu anchors
- honest statistics (indexed_items=323, real_external_dataset_records=0) and 14 CI validators
- 08_ACCEPTANCE_MATRIX.md updated from 0.1.0 baseline to 1.0 actual status
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

SCRIPTS = Path(__file__).resolve().parents[1]
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from uRoot.data_hub.quality_gate import (
    BOUNDARY_PREFIXES,
    CI_STEPS,
    EXPECTED_ENTITY_COUNT,
    EXPECTED_SCHEMA_COUNT,
    EXPECTED_TYPE_COUNTS,
    FORBIDDEN_PUBLIC_KEYS,
    ROOT,
    TYPE_CAVEATS,
    build_quality_gate,
    check_quality_gate,
)

MATRIX = ROOT / "docs/roadmap/1.0-ancestry-platform/08_ACCEPTANCE_MATRIX.md"


def _entities() -> list[dict]:
    out = []
    for path in sorted(ROOT.glob("data/ancestry/*/*.yml")):
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        if isinstance(doc, dict) and "entity_type" in doc:
            out.append(doc)
    return out


def test_quality_gate_report_matches_generator_and_is_idempotent():
    assert check_quality_gate(ROOT) == []
    expected = build_quality_gate()
    on_disk = json.loads((ROOT / "docs/data/quality-gate.json").read_text(encoding="utf-8"))
    assert on_disk == expected
    assert expected["schema"] == "uRoot/quality-gate/1.0"
    assert expected["status"] == "PASS"
    assert expected["errors"] == []
    for name in ("schemas", "entities", "honesty_and_ci"):
        assert expected["sections"][name]["status"] == "PASS", name
        assert expected["sections"][name]["errors"] == [], name


def test_ancestry_schemas_are_draft_2020_12_and_1_0():
    section = build_quality_gate()["sections"]["schemas"]
    assert section["count"] == EXPECTED_SCHEMA_COUNT == 13
    assert len(section["files"]) == len(set(section["files"])) == 13
    for name in section["files"]:
        doc = json.loads((ROOT / "schema/ancestry" / name).read_text(encoding="utf-8"))
        assert doc["$schema"] == "https://json-schema.org/draft/2020-12/schema", name
        assert "(1.0)" in doc["title"], name
        assert doc.get("required"), name
    # Existing non-ancestry schemas are untouched: 18 pre-1.0 schema files still present
    # (17 under schema/<domain>/ plus the top-level frontmatter schema).
    pre_1_0 = [
        p for p in ROOT.glob("schema/**/*.schema.json")
        if "ancestry" not in p.parts
    ]
    assert len(pre_1_0) == 18


def test_entity_inventory_matches_real_data_and_unique_ids():
    section = build_quality_gate()["sections"]["entities"]
    assert section["entity_count"] == EXPECTED_ENTITY_COUNT == 117
    assert section["type_counts"] == EXPECTED_TYPE_COUNTS
    assert sum(EXPECTED_TYPE_COUNTS.values()) == 117
    entities = _entities()
    assert len(entities) == 117
    ids = [d["entity_id"] for d in entities]
    assert len(ids) == len(set(ids))
    for doc in entities:
        assert doc.get("lineage_auto_completed") is False, doc["entity_id"]
        assert doc.get("verification_status") == "desk_checked", doc["entity_id"]
        assert doc.get("rights_status"), doc["entity_id"]


def test_three_conceptual_boundaries_present_where_required():
    section = build_quality_gate()["sections"]["entities"]
    entities = _entities()
    # Types whose schema declares concept_boundaries as a required field (91 entities total).
    required_boundary_types = {
        "SurnameProfile", "ClanRecord", "JiapuCatalog", "JiapuEdition",
        "MigrationEvent", "HistoricalPlace", "ServiceOffering", "ConsultationStage",
    }
    checked = [d for d in entities if d["entity_type"] in required_boundary_types]
    assert len(checked) == section["boundary_checks"] == 91
    for doc in checked:
        boundaries = doc.get("concept_boundaries") or []
        assert len(boundaries) == 3, doc["entity_id"]
        for prefix in BOUNDARY_PREFIXES:
            assert any(str(b).startswith(prefix) for b in boundaries), (doc["entity_id"], prefix)
    assert list(BOUNDARY_PREFIXES) == ["同姓≠同宗", "同宗说法≠已证血缘", "史实确凿≠世系已证"]


def test_per_type_safety_guards_hold_on_real_data():
    entities = _entities()
    by_type: dict[str, list[dict]] = {}
    for doc in entities:
        by_type.setdefault(doc["entity_type"], []).append(doc)

    for etype, caveat in TYPE_CAVEATS.items():
        assert by_type[etype], etype
        for doc in by_type[etype]:
            assert doc.get("caveat") == caveat, doc["entity_id"]

    # Y-DNA tree: population genetics metadata only, no personal DNA, no mirrored markers.
    for doc in by_type["YTreeNode"]:
        assert doc.get("rights_status") == "metadata_only"
        assert doc.get("candidate_identity") is False
        assert "defining_markers" not in doc

    # Migration: direction-only, never fabricated ship / port / companions.
    for doc in by_type["MigrationEvent"]:
        assert doc.get("direction_only") is True
        assert doc.get("destination_confirmed") is False
        assert doc.get("ship_name") is None
        assert doc.get("port_of_departure") is None
        assert not doc.get("travel_companions")

    # Historical places: no fabricated coordinates.
    for doc in by_type["HistoricalPlace"]:
        assert doc.get("coordinates") is None
        assert doc.get("requires_verification") is True

    # Genealogy: catalog-level only, no published page images or digitized URLs.
    for doc in by_type["JiapuCatalog"]:
        assert doc.get("catalog_ref") == "待核"
        assert doc.get("living_person_excluded") is True
    for doc in by_type["JiapuEdition"]:
        assert doc.get("image_publication_allowed") is False
    for doc in by_type["JiapuVolume"]:
        assert doc.get("digitized_url") is None

    # Clans: hall / prefecture are cultural labels, living persons excluded.
    for doc in by_type["ClanRecord"]:
        assert doc.get("hall_name_is_cultural_label") is True
        assert doc.get("prefecture_is_cultural_label") is True
        assert doc.get("living_person_excluded") is True

    # Services: no over-promise, no sensitive collection, default private.
    for etype in ("ServiceOffering", "ConsultationStage"):
        for doc in by_type[etype]:
            assert doc.get("promise_boundary") == "不保证找到祖先"
            assert doc.get("no_sensitive_collection") is True
            assert doc.get("submission_privacy") == "default_private_explicit_opt_in_for_public"

    # No forbidden PII / personal DNA / rating keys anywhere in public entity docs.
    def walk(node):
        if isinstance(node, dict):
            for key, val in node.items():
                assert key not in FORBIDDEN_PUBLIC_KEYS, key
                walk(val)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    for doc in entities:
        walk(doc)


def test_cross_reference_integrity_across_public_entities():
    entities = _entities()
    surname_ids = {d["surname_id"] for d in entities if d["entity_type"] == "SurnameProfile"}
    clan_ids = {d["clan_id"] for d in entities if d["entity_type"] == "ClanRecord"}
    catalog_ids = {d["catalog_id"] for d in entities if d["entity_type"] == "JiapuCatalog"}
    edition_ids = {d["edition_id"] for d in entities if d["entity_type"] == "JiapuEdition"}
    assert len(surname_ids) == 20
    assert len(clan_ids) == 10
    assert len(catalog_ids) == 10
    assert len(edition_ids) == 10
    for doc in entities:
        if doc.get("surname_id") is not None:
            assert doc["surname_id"] in surname_ids, doc["entity_id"]
        if doc.get("clan_id") is not None:
            assert doc["clan_id"] in clan_ids, doc["entity_id"]
        if doc["entity_type"] == "JiapuEdition":
            assert doc["catalog_id"] in catalog_ids, doc["entity_id"]
        if doc["entity_type"] == "JiapuVolume":
            assert doc["edition_id"] in edition_ids, doc["entity_id"]
    section = build_quality_gate()["sections"]["entities"]
    assert section["reference_checks"] == 117
    assert section["guard_checks"] == 117


def test_honest_statistics_and_ci_chain_complete():
    gate = build_quality_gate()
    honesty = gate["sections"]["honesty_and_ci"]
    assert honesty["indexed_items"] == 323
    assert honesty["real_external_dataset_records"] == 0
    assert honesty["ci_validators"] == 14
    assert list(CI_STEPS) == honesty["ci_steps"]
    assert CI_STEPS[-1] == "quality-gate --check"
    wf = (ROOT / ".github/workflows/validate.yml").read_text(encoding="utf-8")
    for step in CI_STEPS:
        assert f"scripts/{step}" in wf, step
    # NOT VERIFIED items are stated explicitly and never claimed as PASS.
    assert len(gate["not_verified"]) == 4
    assert any("性能" in item for item in gate["not_verified"])
    assert any("搜索引擎" in item for item in gate["not_verified"])
    assert "不代表真实在线接入" in " ".join(gate["honesty_notes"])


def test_acceptance_matrix_reflects_1_0_actual_status():
    text = MATRIX.read_text(encoding="utf-8")
    assert "items=323" in text
    assert "real_external_dataset_records=0" in text
    assert "quality-gate --check" in text
    assert "14 项 CI" in text or "14 项" in text
    # Prompt 01–12 rows must all be resolved (no target-state placeholders left in group rows).
    section = text.split("## 2. 全量验收矩阵", 1)[1].split("## 3.", 1)[0]
    rows = [line for line in section.splitlines() if line.startswith("| 0") or line.startswith("| 1")]
    assert len(rows) == 15, len(rows)
    for row in rows:
        assert "待实现" not in row, row
        assert "| PASS" in row or "NOT IMPLEMENTED" in row, row
    # Group 12 must be closed as PASS once this group is delivered.
    group12 = [line for line in rows if line.startswith("| 12 |")]
    assert len(group12) == 1
    assert "| PASS |" in group12[0]
    assert "19_PROMPT12_RELEASE_ACCEPTANCE.md" in group12[0]
    # Group 02 real ingestion is honestly marked NOT IMPLEMENTED with 0 records.
    group02 = [line for line in rows if "真实记录接入" in line]
    assert len(group02) == 1 and "NOT IMPLEMENTED" in group02[0]
    # No residual 0.1.0 baseline numbers.
    assert "items=226" not in text
    assert "163 passed" not in text

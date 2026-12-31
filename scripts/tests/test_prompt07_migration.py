"""Prompt 07 tests: migration & historical places content center (1.0).

Verifies the 10 MigrationEvent + 23 HistoricalPlace reference entities and the two
new public-entity schemas, plus the hard honesty boundaries:
- caveat "迁徙方向≠已证到达地" / "历史地名≠唯一现代区划"
- no invented ship names, ports, dates, routes, companions, causes or coordinates
- 1:1 derivation from existing claims / historical-places hint table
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
MIG_DIR = ROOT / "data/ancestry/migration"
PLACE_DIR = ROOT / "data/ancestry/places"


def _load(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def test_first_batch_has_10_migration_events_and_23_historical_places():
    migs = sorted(MIG_DIR.glob("MIG-*.yml"))
    places = sorted(PLACE_DIR.glob("HPL-*.yml"))
    assert len(migs) == 10
    assert len(places) == 23
    mig_index = _load(ROOT / "data/ancestry/migration-index.yml")
    place_index = _load(ROOT / "data/ancestry/places-index.yml")
    assert mig_index["total_events"] == 10
    assert mig_index["caveat"] == "迁徙方向≠已证到达地"
    assert place_index["total_places"] == 23
    assert place_index["caveat"] == "历史地名≠唯一现代区划"
    assert len({r["event_id"] for r in mig_index["events"]}) == 10
    assert len({r["place_id"] for r in place_index["places"]}) == 23


def test_migration_events_are_direction_only_with_no_invented_details():
    claim_ids = set()
    for path in sorted((ROOT / "data/ancestry/claims").glob("SURN-*.yml")):
        for c in _load(path).get("claims", []):
            if c.get("claim_type") == "migration":
                claim_ids.add(c["claim_id"])
    required = [
        "entity_id", "event_id", "era", "from_place", "to_place", "cause_note",
        "sources", "evidence_level", "caveat", "rights_status", "verification_status",
        "candidate_identity", "lineage_auto_completed", "living_person_excluded",
        "concept_boundaries", "created_at", "updated_at",
    ]
    for path in sorted(MIG_DIR.glob("MIG-*.yml")):
        e = _load(path)
        for field in required:
            assert field in e, f"{path.name}: missing {field}"
        assert e["entity_id"] == e["event_id"] and e["event_id"].startswith("MIG-")
        assert e["caveat"] == "迁徙方向≠已证到达地"
        assert e["direction_only"] is True
        assert e["destination_confirmed"] is False
        assert e["migration_type"] == "unknown"
        assert e["date_precision"] == "imprecise"
        assert e["candidate_identity"] is False
        assert e["lineage_auto_completed"] is False
        assert e["living_person_excluded"] is True
        assert e["ship_name"] is None
        assert e["port_of_departure"] is None
        assert e["travel_companions"] == []
        assert e["claim_ref"] in claim_ids, f"{path.name}: claim_ref not grounded"
        assert f"data/ancestry/claims/{e['surname_id']}.yml" in e["sources"]
        joined = "".join(e["concept_boundaries"])
        assert "同姓≠同宗" in joined
        assert "同宗说法≠已证血缘" in joined
        assert "史实确凿≠世系已证" in joined


def test_historical_places_are_1_to_1_derived_with_null_coordinates():
    hint = _load(ROOT / "data/places/historical-places.yml")
    by_key = {p["key"]: p for p in hint["places"]}
    assert len(by_key) == 23
    for path in sorted(PLACE_DIR.glob("HPL-*.yml")):
        p = _load(path)
        assert p["entity_id"] == p["place_id"] and p["place_id"].startswith("HPL-")
        assert p["caveat"] == "历史地名≠唯一现代区划"
        assert p["coordinates"] is None
        assert p["requires_verification"] is True
        assert p["candidate_identity"] is False
        assert p["lineage_auto_completed"] is False
        assert p["living_person_excluded"] is True
        assert p["source_refs"] == ["data/places/historical-places.yml"]
        src = by_key[p["source_key"]]
        assert p["historical_name"] == src["historical_name"]
        assert p["modern_names"] == [str(x) for x in src["modern_mapping"]]
        assert p["historical_names"] == [str(x) for x in src["aliases"]]
        assert p["certainty"] == src["certainty"]
        assert p["mapping_type"] == src["mapping_type"]
        joined = "".join(p["concept_boundaries"])
        assert "同姓≠同宗" in joined
        assert "同宗说法≠已证血缘" in joined
        assert "史实确凿≠世系已证" in joined


def test_prompt07_categories_are_indexed_in_site_index():
    index, stats = build_site_index(ROOT)
    cats = stats["counts"]["indexed_by_category"]
    assert "migration_event" in index["categories"]
    assert "historical_place" in index["categories"]
    assert cats["migration_event"] == 10
    assert cats["historical_place"] == 23
    assert stats["counts"]["migration_events"] == 10
    assert stats["counts"]["historical_places"] == 23
    assert stats["counts"]["indexed_items"] == 323
    assert stats["counts"]["real_external_dataset_records"] == 0
    for cat in ("migration_event", "historical_place"):
        for item in [i for i in index["items"] if i["category"] == cat]:
            assert item["candidate_identity"] is False
            assert item["synthetic"] is False
            assert item["search_terms"]


def test_prompt07_schemas_declare_required_fields_and_boundaries():
    mig = json.loads((ROOT / "schema/ancestry/migration-event.schema.json").read_text(encoding="utf-8"))
    place = json.loads((ROOT / "schema/ancestry/historical-place.schema.json").read_text(encoding="utf-8"))
    for schema, caveat in ((mig, "迁徙方向≠已证到达地"), (place, "历史地名≠唯一现代区划")):
        assert "$schema" in schema and "$id" in schema
        assert schema["$schema"].endswith("json-schema.org/draft/2020-12/schema")
        for field in ("entity_id", "rights_status", "verification_status", "candidate_identity",
                      "lineage_auto_completed", "living_person_excluded", "concept_boundaries",
                      "created_at", "updated_at"):
            assert field in schema["required"], field
        assert schema["properties"]["caveat"] == {"const": caveat}
        assert schema["properties"]["candidate_identity"] == {"const": False}
        assert schema["properties"]["lineage_auto_completed"] == {"const": False}
        assert schema["properties"]["living_person_excluded"] == {"const": True}
    assert mig["properties"]["ship_name"] == {"const": None, "description": "禁止编造船名"}
    assert mig["properties"]["port_of_departure"] == {"const": None, "description": "禁止编造出发港"}
    assert place["properties"]["coordinates"] == {"const": None, "description": "禁止编造坐标；经纬度须查权威地图与档案原件"}


def test_prompt07_static_page_and_navigation_exist():
    page = (ROOT / "docs/migration.html").read_text(encoding="utf-8")
    assert "迁徙方向 ≠ 已证到达地" in page
    assert "历史地名 ≠ 唯一现代区划" in page
    assert "同姓 ≠ 同宗" in page
    assert "同宗说法≠已证血缘" in page
    assert "史实确凿≠世系已证" in page
    assert "migration.html" in (ROOT / "docs/index.html").read_text(encoding="utf-8")
    assert "/migration.html" in (ROOT / "docs/sitemap.xml").read_text(encoding="utf-8")
    assert "migration_event: '迁徙脉络'" in (ROOT / "docs/library.js").read_text(encoding="utf-8")

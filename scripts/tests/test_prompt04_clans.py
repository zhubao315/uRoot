"""Prompt 04 tests: Clan / branch / hall-name / prefecture / zibei cultural labels (1.0).

Verifies the 10 ClanRecord + 10 ClanBranch public-data assets, the two new
public-entity schemas, and the hard privacy/concept boundaries (no living persons,
cultural labels are not blood-lineage facts).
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
CLAN_DIR = ROOT / "data" / "ancestry" / "clans"
SURNAME_DIR = ROOT / "data" / "ancestry" / "surnames"


def _load(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def test_first_batch_has_10_clans_and_10_branches():
    records = [p for p in sorted(CLAN_DIR.glob("*.yml")) if not p.name.endswith(".branches.yml")]
    branch_files = sorted(CLAN_DIR.glob("*.branches.yml"))
    assert len(records) == 10, "首批 10 个宗族文化标签条目"
    assert len(branch_files) == 10
    index = _load(ROOT / "data" / "ancestry" / "clans-index.yml")
    assert index["total_clan_records"] == 10
    assert index["total_clan_branches"] == 10
    ids = {row["clan_id"] for row in index["clans"]}
    assert len(ids) == 10


def test_clan_records_link_to_existing_surnames_and_are_cultural_labels():
    required = [
        "entity_id", "clan_id", "surname_id", "clan_name", "hall_name", "prefecture",
        "zibei", "main_branch", "region", "sources", "rights_status",
        "verification_status", "living_person_excluded", "lineage_auto_completed",
        "concept_boundaries", "created_at", "updated_at",
    ]
    for path in sorted(CLAN_DIR.glob("*.yml")):
        if path.name.endswith(".branches.yml"):
            continue
        c = _load(path)
        for field in required:
            assert field in c, f"{path.name}: missing {field}"
        assert c["entity_id"] == c["clan_id"]
        assert c["clan_id"].startswith("CLAN-")
        # anchors onto a real Prompt 03 surname profile
        assert (SURNAME_DIR / f"{c['surname_id']}.yml").exists(), c["surname_id"]
        assert c["living_person_excluded"] is True
        assert c["lineage_auto_completed"] is False
        assert c["hall_name_is_cultural_label"] is True
        assert c["prefecture_is_cultural_label"] is True
        assert c["verification_status"] in {"unverified", "desk_checked", "reviewed"}
        assert c["rights_status"] == "public_derived_reference"
        joined = "".join(c["concept_boundaries"])
        assert "同姓≠同宗" in joined
        assert "同宗说法≠已证血缘" in joined
        assert "史实确凿≠世系已证" in joined
        # no living-person name field/list
        blob = json.dumps(c, ensure_ascii=False)
        assert "living" not in blob.replace("living_person_excluded", "")
        # branches referenced exist
        for bid in c["branches"]:
            assert bid.startswith(c["clan_id"] + "-B")


def test_clan_branches_have_caveat_and_unproven_ancestor_note():
    total = 0
    for path in sorted(CLAN_DIR.glob("*.branches.yml")):
        bundle = _load(path)
        assert bundle["clan_id"].startswith("CLAN-")
        assert bundle["branches"], path.name
        for b in bundle["branches"]:
            total += 1
            for field in ("entity_id", "branch_id", "clan_id", "branch_name",
                          "ancestor_note", "region", "zibei_sequence", "sources",
                          "rights_status", "verification_status", "caveat",
                          "lineage_auto_completed", "created_at", "updated_at"):
                assert field in b, f"{path.name}: missing {field}"
            assert b["entity_id"] == b["branch_id"]
            assert b["branch_id"].startswith(b["clan_id"] + "-B")
            assert b["caveat"] == "同姓≠同宗"
            assert b["lineage_auto_completed"] is False
            assert "待考" in b["ancestor_note"], "no invented ancestor / lineage"
            assert b["sources"]
    assert total == 10


def test_clan_category_is_indexed_in_site_index():
    index, stats = build_site_index(ROOT)
    cats = stats["counts"]["indexed_by_category"]
    assert "clan" in index["categories"]
    assert cats["clan"] == 10
    assert stats["counts"]["clan_records"] == 10
    assert stats["counts"]["clan_branches"] == 10
    assert stats["counts"]["indexed_items"] == 266
    clan_items = [i for i in index["items"] if i["category"] == "clan"]
    assert len(clan_items) == 10
    for item in clan_items:
        assert item["candidate_identity"] is False
        assert item["synthetic"] is False
        assert item["verification_status"] == "desk_checked"
        assert item["authorization_status"] == "public_derived_reference"
        assert item["search_terms"]


def test_clan_schemas_declare_required_fields_and_boundaries():
    record_schema = json.loads((ROOT / "schema/ancestry/clan-record.schema.json").read_text(encoding="utf-8"))
    branch_schema = json.loads((ROOT / "schema/ancestry/clan-branch.schema.json").read_text(encoding="utf-8"))
    for schema in (record_schema, branch_schema):
        assert "$schema" in schema and "$id" in schema
        assert schema["$schema"].endswith("json-schema.org/draft/2020-12/schema")
        for field in ("entity_id", "rights_status", "verification_status", "created_at", "updated_at"):
            assert field in schema["required"], field
    assert record_schema["properties"]["living_person_excluded"] == {"const": True}
    assert record_schema["properties"]["lineage_auto_completed"] == {"const": False}
    assert branch_schema["properties"]["caveat"] == {"const": "同姓≠同宗"}
    assert branch_schema["properties"]["lineage_auto_completed"] == {"const": False}
    # Prompt 03 boundary: SurnameProfile must NOT gain a clan back-reference
    profile_schema = json.loads((ROOT / "schema/ancestry/surname-profile.schema.json").read_text(encoding="utf-8"))
    assert "clan_id" not in profile_schema["properties"]

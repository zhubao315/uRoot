"""Prompt 03 tests: Chinese Surname Encyclopedia (1.0).

Verifies the 20 SurnameProfile + 60 SurnameOriginClaim data assets, the two
new public-entity schemas, and the hard privacy/concept boundaries.
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

SCRIPTS = Path(__file__).resolve().parents[1]
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from uRoot.data_hub.site_index import build_site_index

ROOT = SCRIPTS.parent
SURNAME_DIR = ROOT / "data" / "ancestry" / "surnames"
CLAIM_DIR = ROOT / "data" / "ancestry" / "claims"


def _load(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def test_first_batch_has_20_surnames_and_60_claims():
    profiles = sorted(SURNAME_DIR.glob("*.yml"))
    claims_files = sorted(CLAIM_DIR.glob("*.yml"))
    assert len(profiles) == 20, "首批 20 个姓氏"
    assert len(claims_files) == 20
    index = _load(ROOT / "data" / "ancestry" / "surnames-index.yml")
    assert index["total_profiles"] == 20
    assert index["total_claims"] == 60
    assert len(index["surnames"]) == 20
    ids = {row["surname_id"] for row in index["surnames"]}
    assert len(ids) == 20, "surname_id 不得重复（含许 Xu3 / 徐 Xu2 区分）"


def test_surname_profiles_follow_profile_schema_and_boundaries():
    required = [
        "entity_id", "surname_id", "character", "pinyin", "romanizations", "regions",
        "origin_claims", "population_note", "sources", "rights_status",
        "verification_status", "candidate_identity", "lineage_auto_completed",
        "concept_boundaries", "created_at", "updated_at",
    ]
    for path in sorted(SURNAME_DIR.glob("*.yml")):
        p = _load(path)
        for field in required:
            assert field in p, f"{path.name}: missing {field}"
        assert p["entity_id"] == p["surname_id"]
        assert p["surname_id"].startswith("SURN-")
        assert p["candidate_identity"] is False
        assert p["lineage_auto_completed"] is False
        assert p["verification_status"] in {"unverified", "desk_checked", "reviewed"}
        assert p["rights_status"] == "public_derived_reference"
        # three concept boundaries are mandatory on every profile
        joined = "".join(p["concept_boundaries"])
        assert "同姓≠同宗" in joined
        assert "同宗说法≠已证血缘" in joined
        assert "史实确凿≠世系已证" in joined
        assert len(p["concept_boundaries"]) >= 3
        # no clan_id foreign key by design (同姓≠同宗)
        assert "clan_id" not in p
        # every profile links to real claim files that exist
        for cid in p["origin_claims"]:
            assert cid.startswith("CLAIM-")
        assert (CLAIM_DIR / f"{p['surname_id']}.yml").exists()


def test_origin_claims_carry_mandatory_caveat_and_bounded_evidence():
    allowed_types = {"origin", "migration", "genealogy_school"}
    allowed_levels = {"strong_signal", "moderate_signal", "speculative"}
    total = 0
    for path in sorted(CLAIM_DIR.glob("*.yml")):
        bundle = _load(path)
        assert bundle["surname_id"].startswith("SURN-")
        found = bundle["claims"]
        assert found, path.name
        for claim in found:
            total += 1
            for field in ("entity_id", "claim_id", "surname_id", "claim_type", "statement",
                          "era", "place", "source_refs", "evidence_level", "caveat",
                          "rights_status", "verification_status", "created_at", "updated_at"):
                assert field in claim, f"{path.name}: {claim.get('claim_id')} missing {field}"
            assert claim["claim_type"] in allowed_types
            assert claim["evidence_level"] in allowed_levels
            # 强制 caveat
            assert claim["caveat"] == "同姓≠同宗"
            assert claim["lineage_auto_completed"] is False
            assert claim["source_refs"], "source_refs 必填"
            assert claim["verification_status"] in {"unverified", "desk_checked", "reviewed"}
            # no person / living-person / lineage claims in public surname data
            assert "living" not in claim
    assert total == 60


def test_surname_category_is_indexed_in_site_index():
    index, stats = build_site_index(ROOT)
    cats = stats["counts"]["indexed_by_category"]
    assert "surname" in index["categories"]
    assert cats["surname"] == 20
    assert stats["counts"]["surname_profiles"] == 20
    assert stats["counts"]["surname_origin_claims"] == 60
    surname_items = [i for i in index["items"] if i["category"] == "surname"]
    assert len(surname_items) == 20
    for item in surname_items:
        assert item["candidate_identity"] is False
        assert item["synthetic"] is False
        assert item["verification_status"] == "desk_checked"
        assert item["authorization_status"] == "public_derived_reference"
        assert item["search_terms"]


def test_schemas_declare_required_public_entity_fields():
    import json

    profile_schema = json.loads((ROOT / "schema/ancestry/surname-profile.schema.json").read_text(encoding="utf-8"))
    claim_schema = json.loads((ROOT / "schema/ancestry/surname-origin-claim.schema.json").read_text(encoding="utf-8"))
    for schema in (profile_schema, claim_schema):
        assert "$schema" in schema and "$id" in schema
        assert schema["$schema"].endswith("json-schema.org/draft/2020-12/schema")
        for field in ("entity_id", "rights_status", "verification_status", "created_at", "updated_at"):
            assert field in schema["required"], field
    # Profile uses sources[] per 03_DATA_MODEL_EXTENSION §2.1; claim uses source_refs[]
    assert "sources" in profile_schema["required"]
    assert "source_refs" in claim_schema["required"]
    assert "clan_id" not in profile_schema["properties"]
    assert profile_schema["properties"]["candidate_identity"] == {"const": False}
    assert claim_schema["properties"]["caveat"] == {"const": "同姓≠同宗"}
    assert set(claim_schema["properties"]["evidence_level"]["enum"]) == {
        "strong_signal", "moderate_signal", "speculative"
    }
    assert "clan_id" not in claim_schema["properties"]

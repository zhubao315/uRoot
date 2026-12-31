"""Prompt 05 tests: jiapu catalog / edition / volume (1.0).

Verifies the 10 JiapuCatalog + 10 JiapuEdition + 10 JiapuVolume catalog-level assets,
the three new public-entity schemas, and the hard rights/privacy boundaries
(catalog-only, no page images unless rights_verified, no living-person data).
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
JIAPU_DIR = ROOT / "data" / "ancestry" / "jiapu"
SURNAME_DIR = ROOT / "data" / "ancestry" / "surnames"
CLAN_DIR = ROOT / "data" / "ancestry" / "clans"


def _load(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def test_first_batch_has_10_catalogs_editions_volumes():
    catalogs = sorted(JIAPU_DIR.glob("JIC-*.yml"))
    editions = sorted(JIAPU_DIR.glob("JIE-*.yml"))
    volumes = sorted(JIAPU_DIR.glob("JIV-*.yml"))
    assert len(catalogs) == 10
    assert len(editions) == 10
    assert len(volumes) == 10
    index = _load(ROOT / "data" / "ancestry" / "jiapu-index.yml")
    assert index["total_jiapu_catalogs"] == 10
    assert index["total_jiapu_editions"] == 10
    assert index["total_jiapu_volumes"] == 10
    assert len({row["catalog_id"] for row in index["catalogs"]}) == 10


def test_jiapu_catalogs_anchor_to_surnames_and_clans_and_stay_catalog_level():
    required = [
        "entity_id", "catalog_id", "title", "surname_id", "holding_institution",
        "catalog_ref", "edition_count", "sources", "rights_status",
        "verification_status", "living_person_excluded", "lineage_auto_completed",
        "concept_boundaries", "created_at", "updated_at",
    ]
    for path in sorted(JIAPU_DIR.glob("JIC-*.yml")):
        c = _load(path)
        for field in required:
            assert field in c, f"{path.name}: missing {field}"
        assert c["entity_id"] == c["catalog_id"]
        assert c["catalog_id"].startswith("JIC-")
        assert (SURNAME_DIR / f"{c['surname_id']}.yml").exists(), c["surname_id"]
        if c.get("clan_id"):
            assert (CLAN_DIR / f"{c['clan_id']}.yml").exists(), c["clan_id"]
        assert c["living_person_excluded"] is True
        assert c["lineage_auto_completed"] is False
        assert c["verification_status"] in {"unverified", "desk_checked", "reviewed"}
        assert c["rights_status"] == "public_derived_reference"
        joined = "".join(c["concept_boundaries"])
        assert "同姓≠同宗" in joined
        assert "同宗说法≠已证血缘" in joined
        assert "史实确凿≠世系已证" in joined
        # catalog numbers not verified -> must not be presented as real
        assert "待核" in c["catalog_ref"]
        assert "待核" in c["holding_institution"]


def test_jiapu_editions_and_volumes_do_not_publish_images():
    editions = sorted(JIAPU_DIR.glob("JIE-*.yml"))
    volumes = sorted(JIAPU_DIR.glob("JIV-*.yml"))
    assert len(editions) == 10 and len(volumes) == 10
    for path in editions:
        e = _load(path)
        for field in ("entity_id", "edition_id", "catalog_id", "edition_label",
                      "publish_era", "format", "volume_count", "digitization_status",
                      "rights_status", "verification_status", "image_publication_allowed",
                      "living_person_excluded", "lineage_auto_completed", "created_at", "updated_at"):
            assert field in e, f"{path.name}: missing {field}"
        assert e["edition_id"].startswith("JIE-")
        assert e["catalog_id"].startswith("JIC-")
        assert e["image_publication_allowed"] is False
        assert e["rights_status"] != "rights_verified", "no rights_verified without verified rights"
        assert e["digitization_status"] in {
            "not_digitized", "catalog_only", "partially_digitized",
            "digitized", "metadata_only", "link_only",
        }
        assert e["living_person_excluded"] is True
        assert e["lineage_auto_completed"] is False
        assert e["volumes"], path.name

    for path in volumes:
        v = _load(path)
        for field in ("entity_id", "volume_id", "edition_id", "volume_no", "page_range",
                      "digitized_url", "evidence_fragment_ids", "rights_status",
                      "verification_status", "caveat", "living_person_excluded",
                      "lineage_auto_completed", "created_at", "updated_at"):
            assert field in v, f"{path.name}: missing {field}"
        assert v["volume_id"].startswith("JIV-")
        assert v["edition_id"].startswith("JIE-")
        assert v["caveat"] == "同姓≠同宗"
        assert v["digitized_url"] is None, "no page image URL unless rights_verified"
        assert v["evidence_fragment_ids"] == [], "no invented page-level evidence fragments"
        assert v["page_range"] == "待考"
        assert v["living_person_excluded"] is True
        assert v["lineage_auto_completed"] is False


def test_jiapu_category_is_indexed_in_site_index():
    index, stats = build_site_index(ROOT)
    cats = stats["counts"]["indexed_by_category"]
    assert "jiapu" in index["categories"]
    assert cats["jiapu"] == 10
    assert stats["counts"]["jiapu_catalogs"] == 10
    assert stats["counts"]["jiapu_editions"] == 10
    assert stats["counts"]["jiapu_volumes"] == 10
    assert stats["counts"]["indexed_items"] == 323
    assert stats["counts"]["indexed_by_category"]["surname"] == 20
    assert stats["counts"]["indexed_by_category"]["clan"] == 10
    jiapu_items = [i for i in index["items"] if i["category"] == "jiapu"]
    assert len(jiapu_items) == 10
    for item in jiapu_items:
        assert item["candidate_identity"] is False
        assert item["synthetic"] is False
        assert item["verification_status"] == "desk_checked"
        assert item["authorization_status"] == "public_derived_reference"
        assert item["search_terms"]
    assert stats["counts"]["real_external_dataset_records"] == 0


def test_jiapu_schemas_declare_required_fields_and_boundaries():
    catalog_schema = json.loads((ROOT / "schema/ancestry/jiapu-catalog.schema.json").read_text(encoding="utf-8"))
    edition_schema = json.loads((ROOT / "schema/ancestry/jiapu-edition.schema.json").read_text(encoding="utf-8"))
    volume_schema = json.loads((ROOT / "schema/ancestry/jiapu-volume.schema.json").read_text(encoding="utf-8"))
    for schema in (catalog_schema, edition_schema, volume_schema):
        assert "$schema" in schema and "$id" in schema
        assert schema["$schema"].endswith("json-schema.org/draft/2020-12/schema")
        for field in ("entity_id", "rights_status", "verification_status", "created_at", "updated_at"):
            assert field in schema["required"], field
    assert catalog_schema["properties"]["living_person_excluded"] == {"const": True}
    assert catalog_schema["properties"]["lineage_auto_completed"] == {"const": False}
    assert edition_schema["properties"]["image_publication_allowed"] == {"const": False}
    assert edition_schema["properties"]["living_person_excluded"] == {"const": True}
    assert volume_schema["properties"]["caveat"] == {"const": "同姓≠同宗"}
    assert volume_schema["properties"]["living_person_excluded"] == {"const": True}
    # Prompt 03/04 boundaries stay intact: SurnameProfile has no clan_id, ClanRecord has no jiapu back-ref
    profile_schema = json.loads((ROOT / "schema/ancestry/surname-profile.schema.json").read_text(encoding="utf-8"))
    clan_schema = json.loads((ROOT / "schema/ancestry/clan-record.schema.json").read_text(encoding="utf-8"))
    assert "clan_id" not in profile_schema["properties"]
    assert "jiapu_id" not in clan_schema["properties"]
    assert "catalog_id" not in clan_schema["properties"]

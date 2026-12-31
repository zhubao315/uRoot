"""Prompt 09 tests: ancestry service center (1.0).

Verifies the 3 ServiceOffering + 5 ConsultationStage reference entities, the two new
public-entity schemas, and the EvidenceFragment service contract, plus the hard
privacy/service boundaries (roadmap 06_PRIVACY_AND_RIGHTS_PLAN §2.6):
- 服务承诺不越界（不保证找到祖先），不收集身份证件号、住址等敏感信息
- 用户提交材料默认私有，公开前须显式授权
- EvidenceFragment 契约一对一派生自既有 data-hub schema，不合并、不修改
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
SERVICES_DIR = ROOT / "data/ancestry/services"
EVIDENCE_SCHEMA = ROOT / "schema/data-hub/evidence-fragment.schema.json"

CAVEAT = "服务协助≠已证祖源"
PROMISE_BOUNDARY = "不保证找到祖先"
SUBMISSION_PRIVACY = "default_private_explicit_opt_in_for_public"
COMMON_REQUIRED = [
    "entity_id", "rights_status", "verification_status", "candidate_identity",
    "lineage_auto_completed", "living_person_excluded", "concept_boundaries",
    "created_at", "updated_at",
]


def _load(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _assert_boundaries(rec: dict, label: str) -> None:
    for field in COMMON_REQUIRED:
        assert field in rec, f"{label}: missing {field}"
    assert rec["caveat"] == CAVEAT, label
    assert rec["promise_boundary"] == PROMISE_BOUNDARY, label
    assert rec["no_sensitive_collection"] is True, label
    assert rec["submission_privacy"] == SUBMISSION_PRIVACY, label
    assert rec["candidate_identity"] is False, label
    assert rec["lineage_auto_completed"] is False, label
    assert rec["living_person_excluded"] is True, label
    joined = "".join(rec["concept_boundaries"])
    assert "同姓≠同宗" in joined, label
    assert "同宗说法≠已证血缘" in joined, label
    assert "史实确凿≠世系已证" in joined, label


def test_first_batch_has_3_services_5_stages_and_1_contract():
    services = sorted(SERVICES_DIR.glob("SRV-*.yml"))
    stages = sorted(SERVICES_DIR.glob("CST-*.yml"))
    assert len(services) == 3
    assert len(stages) == 5
    assert (SERVICES_DIR / "evidence-fragment-service-contract.yml").is_file()
    idx = _load(ROOT / "data/ancestry/services-index.yml")
    assert idx["total_services"] == 3
    assert idx["total_stages"] == 5
    assert idx["caveat"] == CAVEAT
    assert idx["promise_boundary"] == PROMISE_BOUNDARY
    assert idx["no_sensitive_collection"] is True
    assert idx["submission_privacy"] == SUBMISSION_PRIVACY
    assert len({r["service_id"] for r in idx["services"]}) == 3
    assert len({r["stage_id"] for r in idx["stages"]}) == 5


def test_services_preserve_privacy_and_no_promise_boundaries():
    stage_ids = {f"CST-{i:02d}" for i in range(1, 6)}
    for path in sorted(SERVICES_DIR.glob("SRV-*.yml")):
        svc = _load(path)
        _assert_boundaries(svc, path.name)
        assert svc["entity_id"] == svc["service_id"] and svc["service_id"].startswith("SRV-")
        assert set(svc["consultation_stage_ids"]) == stage_ids
        assert svc["evidence_fragment_contract_ref"] == "data/ancestry/services/evidence-fragment-service-contract.yml"
        assert "编造价格" in svc["pricing_note"]
        assert svc["service_scope"] and svc["deliverable"]
    assert len(stage_ids) == 5


def test_stages_preserve_privacy_and_reference_evidence_fragment():
    orders = []
    for path in sorted(SERVICES_DIR.glob("CST-*.yml")):
        stg = _load(path)
        _assert_boundaries(stg, path.name)
        assert stg["entity_id"] == stg["stage_id"] and stg["stage_id"].startswith("CST-")
        assert stg["objective"] and stg["input_note"] and stg["output_note"]
        assert stg["privacy_rule"] and stg["evidence_fragment_note"]
        orders.append(stg["stage_order"])
    assert sorted(orders) == [1, 2, 3, 4, 5]


def test_evidence_fragment_contract_is_1_to_1_from_existing_schema():
    ev = json.loads(EVIDENCE_SCHEMA.read_text(encoding="utf-8"))
    contract = _load(SERVICES_DIR / "evidence-fragment-service-contract.yml")
    assert contract["schema_ref"] == "schema/data-hub/evidence-fragment.schema.json"
    assert contract["required_fields"] == list(ev["required"])
    assert contract["invariants"]["ai_confirmed_relationship"] is False
    assert contract["invariants"]["original_text_preserved"] is True
    assert contract["promise_boundary"] == PROMISE_BOUNDARY
    assert contract["no_sensitive_collection"] is True
    assert contract["submission_privacy"] == SUBMISSION_PRIVACY
    assert contract["never_auto_write_vault"] is True
    assert contract["no_person_merge"] is True
    assert contract["caveat"] == CAVEAT
    joined = "".join(contract["concept_boundaries"])
    for boundary in ("同姓≠同宗", "同宗说法≠已证血缘", "史实确凿≠世系已证"):
        assert boundary in joined


def test_prompt09_categories_are_indexed_in_site_index():
    index, stats = build_site_index(ROOT)
    cats = stats["counts"]["indexed_by_category"]
    assert "service_offering" in index["categories"]
    assert "consultation_stage" in index["categories"]
    assert cats["service_offering"] == 3
    assert cats["consultation_stage"] == 5
    assert stats["counts"]["service_offerings"] == 3
    assert stats["counts"]["consultation_stages"] == 5
    assert stats["counts"]["indexed_items"] == 323
    assert stats["counts"]["real_external_dataset_records"] == 0
    for cat in ("service_offering", "consultation_stage"):
        for item in [i for i in index["items"] if i["category"] == cat]:
            assert item["candidate_identity"] is False
            assert item["synthetic"] is False
            assert item["search_terms"]


def test_prompt09_schemas_declare_required_fields_and_boundaries():
    svc = json.loads((ROOT / "schema/ancestry/service-offering.schema.json").read_text(encoding="utf-8"))
    stg = json.loads((ROOT / "schema/ancestry/consultation-stage.schema.json").read_text(encoding="utf-8"))
    for schema in (svc, stg):
        assert "$schema" in schema and "$id" in schema
        assert schema["$schema"].endswith("json-schema.org/draft/2020-12/schema")
        for field in COMMON_REQUIRED + [
            "promise_boundary", "no_sensitive_collection", "submission_privacy", "caveat",
        ]:
            assert field in schema["required"], field
        assert schema["properties"]["caveat"] == {"const": CAVEAT}
        assert schema["properties"]["promise_boundary"]["const"] == PROMISE_BOUNDARY
        assert schema["properties"]["no_sensitive_collection"]["const"] is True
        assert schema["properties"]["submission_privacy"]["const"] == SUBMISSION_PRIVACY
        assert schema["properties"]["candidate_identity"] == {"const": False}
        assert schema["properties"]["lineage_auto_completed"] == {"const": False}
        assert schema["properties"]["living_person_excluded"] == {"const": True}
    assert svc["properties"]["entity_id"]["pattern"] == "^SRV-[A-Z0-9]+$"
    assert stg["properties"]["entity_id"]["pattern"] == "^CST-[A-Z0-9]+$"
    assert "编造价格" in svc["properties"]["pricing_note"]["const"]


def test_prompt09_static_page_and_navigation_exist():
    page = (ROOT / "docs/services.html").read_text(encoding="utf-8")
    assert "服务协助 ≠ 已证祖源" in page
    assert "不保证找到祖先" in page
    assert "不收集身份证件号、住址等敏感信息" in page
    assert "默认私有" in page and "显式授权" in page
    assert "同姓 ≠ 同宗" in page
    assert "同宗说法≠已证血缘" in page
    assert "史实确凿≠世系已证" in page
    assert "EvidenceFragment" in page
    assert "services.html" in (ROOT / "docs/index.html").read_text(encoding="utf-8")
    assert "/services.html" in (ROOT / "docs/sitemap.xml").read_text(encoding="utf-8")
    assert "service_offering: '祖源服务'" in (ROOT / "docs/library.js").read_text(encoding="utf-8")
    assert "consultation_stage: '咨询流程'" in (ROOT / "docs/library.js").read_text(encoding="utf-8")
    assert "service_offering: '祖源服务'" in (ROOT / "apps/family-atlas/src/public-research.ts").read_text(encoding="utf-8")

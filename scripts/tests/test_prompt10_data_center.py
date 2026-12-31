"""Prompt 10 tests: public research data center upgrade (1.0).

Verifies the ingestion-readiness gate report derived strictly from existing
governance assets, the 6-step compliant ingestion checklist, the upgraded
research-center front-end, and the hard honesty boundaries:
- real_external_dataset_records stays 0; no source is ingested/rights_verified
- no keyless candidate is actually ingested in this offline build
- CI default offline, no credentials on disk, no registry/schema regressions
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

SCRIPTS = Path(__file__).resolve().parents[1]
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from uRoot.data_hub.constants import INGESTION_PRIORITIES, OPERATIONAL_STATUSES
from uRoot.data_hub.data_center import (
    COMPLIANCE_STEPS,
    GATE_LABELS,
    READINESS_GATES,
    READINESS_SCHEMA,
    build_data_center_readiness,
    check_data_center_readiness,
    readiness_gate_of,
)
from uRoot.data_hub.site_index import build_site_index
from uRoot.data_hub.source_operations import build_source_operations_report

ROOT = SCRIPTS.parent
READINESS_PATH = ROOT / "docs/data/data-center-readiness.json"


def test_readiness_report_is_honest_and_matches_generated_file():
    rep = build_data_center_readiness(ROOT)
    assert rep["schema"] == READINESS_SCHEMA
    assert rep["source_count"] == 29
    assert rep["dataset_count"] == 5
    assert rep["readiness_gates"] == list(READINESS_GATES)
    assert rep["operational_statuses"] == list(OPERATIONAL_STATUSES)
    assert rep["ingestion_priorities"] == list(INGESTION_PRIORITIES)
    assert rep["readiness_gate_labels"] == GATE_LABELS
    c = rep["counts"]
    assert c["by_operational_status"]["desk_checked"] == 29
    assert c["ingested_sources"] == 0
    assert c["rights_verified_sources"] == 0
    assert c["real_external_dataset_records"] == 0
    assert c["keyless_open_candidates"] == 5
    assert rep["policy"]["ci_default_fetch"] is False
    assert rep["policy"]["bulk_mirror_allowed"] is False
    assert rep["policy"]["api_key_storage"] == "environment_variable_only"
    assert rep["compliance_steps"] == COMPLIANCE_STEPS
    assert len(COMPLIANCE_STEPS) == 6
    assert check_data_center_readiness(ROOT) == []
    on_disk = json.loads(READINESS_PATH.read_text(encoding="utf-8"))
    assert on_disk == rep


def test_every_source_gate_derived_from_real_fields_and_never_ingested():
    sources = yaml.safe_load((ROOT / "data/registry/sources.yml").read_text(encoding="utf-8"))["sources"]
    by_id = {s["source_id"]: s for s in sources}
    rep = build_data_center_readiness(ROOT)
    assert len(rep["sources"]) == 29
    assert set(by_id) == {r["source_id"] for r in rep["sources"]}
    for row in rep["sources"]:
        gate, reason = readiness_gate_of(by_id[row["source_id"]])
        assert row["readiness_gate"] == gate
        assert row["readiness_gate"] in READINESS_GATES
        assert row["gate_reason"] == reason
        assert row["readiness_gate_label"] == GATE_LABELS[gate]
        assert row["operational_status"] == "desk_checked"
        assert row["can_ingest_offline"] is False
        assert row["real_records_ingested"] == 0
    # Gate counts are internally consistent with the registry.
    assert sum(rep["counts"]["by_readiness_gate"].values()) == 29
    assert sum(rep["counts"]["by_ingestion_priority"].values()) == 29
    assert sum(rep["counts"]["by_operational_status"].values()) == 29


def test_gate_classification_matches_registry_reuse_and_auth():
    assert readiness_gate_of({"reuse_class": "link_only", "authentication": "none"})[0] == "link_only_no_ingest"
    assert readiness_gate_of({"reuse_class": "api_with_agreement", "authentication": "api_key"})[0] == "api_key_required"
    assert readiness_gate_of({"reuse_class": "permission_required", "authentication": "institution_login"})[0] == "institution_login_required"
    assert readiness_gate_of({"reuse_class": "open_redistributable", "authentication": "username", "license": "CC BY"})[0] == "username_required"
    assert readiness_gate_of({"reuse_class": "open_redistributable", "authentication": "none", "license": "CC0"})[0] == "keyless_open_candidate"
    assert readiness_gate_of({"reuse_class": "open_metadata_only", "authentication": "none", "license": "not_assumed"})[0] == "rights_review_required"
    assert readiness_gate_of({"reuse_class": "open_redistributable", "authentication": "none", "license": "not_assumed"})[0] == "rights_review_required"


def test_dataset_manifest_gates_are_honest():
    rep = build_data_center_readiness(ROOT)
    ds = yaml.safe_load((ROOT / "data/catalog/datasets.yml").read_text(encoding="utf-8"))["datasets"]
    by_id = {d["dataset_id"]: d for d in ds}
    assert len(rep["datasets"]) == 5
    assert set(by_id) == {r["dataset_id"] for r in rep["datasets"]}
    ops_by_id = {r["source_id"]: r for r in build_source_operations_report(ROOT)["sources"]}
    for row in rep["datasets"]:
        src = by_id[row["dataset_id"]]
        assert row["permission_status"] == src["permission_status"]
        assert row["redistribution_status"] == src["redistribution_status"]
        assert row["record_count"] == int(src.get("record_count") or 0)
        # Only uRoot self-produced CC0 seed bibliography (public_allowed) has records;
        # no external dataset has any ingested record (honest real_external_dataset_records=0).
        if row["redistribution_status"] != "public_allowed":
            assert row["record_count"] == 0
        assert row["ingested"] is False
        assert row["source_ingestion_priority"] == ops_by_id[src["source_id"]]["ingestion_priority"]


def test_site_index_and_ci_checks_do_not_regress():
    _, stats = build_site_index(ROOT)
    c = stats["counts"]
    assert c["indexed_items"] == 323
    assert c["sources"] == 29
    assert c["sources_desk_checked"] == 29
    assert c["sources_ingested"] == 0
    assert c["real_external_dataset_records"] == 0
    wf = (ROOT / ".github/workflows/validate.yml").read_text(encoding="utf-8")
    assert "scripts/data-center-readiness --check" in wf
    assert "scripts/source-operations-report --check" in wf


def test_research_center_front_end_is_upgraded_and_brand_guard_intact():
    page = (ROOT / "docs/research-center.html").read_text(encoding="utf-8")
    js = (ROOT / "docs/library.js").read_text(encoding="utf-8")
    assert 'id="readiness"' in page
    assert 'id="compliance"' in page
    assert "data/data-center-readiness.json" in page
    assert "data/data-center-readiness.json" in js
    assert "renderReadiness" in js
    assert "rc-filter-gate" in page and "rc-filter-priority" in page
    assert "rc-steps" in page
    assert "keyless_open_candidates" in js
    assert "合规门禁" in page
    # Brand parity: topbar and footer must remain identical to index.html.
    import re
    index = (ROOT / "docs/index.html").read_text(encoding="utf-8")
    def _block(text: str, tag: str) -> str:
        m = re.search(rf'<{tag} class="(?:topbar|footer)">.*?</{tag}>', text, re.S)
        assert m, tag
        return m.group(0)
    assert _block(index, "header").replace(' aria-current="page"', "") == _block(page, "header").replace(' aria-current="page"', "")
    assert _block(index, "footer").split('<div class="wrap footer-bottom">')[0] == _block(page, "footer").split('<div class="wrap footer-bottom">')[0]

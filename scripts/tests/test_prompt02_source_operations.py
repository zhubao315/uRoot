"""Prompt 02 tests: 29-source operational status enum & honest ingestion governance (1.0).

Verifies that all 29 registered sources carry a strict operational_status enum
and ingestion priority/prerequisites, that no source is falsely upgraded to
rights_verified / ingested without last_verified, and that the operations report
honestly reflects zero real external dataset ingestion.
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
from uRoot.data_hub.registry import load_registry, validate_source
from uRoot.data_hub.source_operations import build_source_operations_report

ROOT = SCRIPTS.parent


def _sources() -> list[dict]:
    return yaml.safe_load((ROOT / "data/registry/sources.yml").read_text(encoding="utf-8"))["sources"]


def test_all_29_sources_have_operational_status_and_prerequisites():
    sources = _sources()
    assert len(sources) == 29
    for s in sources:
        assert s.get("operational_status") in OPERATIONAL_STATUSES, s["source_id"]
        assert s.get("ingestion_priority") in INGESTION_PRIORITIES, s["source_id"]
        assert isinstance(s.get("ingestion_prerequisites"), str) and s["ingestion_prerequisites"], s["source_id"]
    assert len({s["source_id"] for s in sources}) == 29


def test_no_source_falsely_upgraded_and_registry_stays_valid():
    reg = load_registry(ROOT)
    assert reg["ok"], reg["errors"]
    for s in _sources():
        assert validate_source(s) == [], s["source_id"]
        assert s["operational_status"] == "desk_checked", "no source is online/rights/ingest verified in this offline build"
        if s["operational_status"] in ("rights_verified", "ingested"):
            assert s.get("last_verified"), s["source_id"]
    # Tightening guard: claiming ingested without last_verified is rejected
    bad = dict(next(s for s in _sources() if not s.get("last_verified")))
    bad["operational_status"] = "ingested"
    assert any("last_verified" in e for e in validate_source(bad))
    bad2 = dict(bad)
    bad2["operational_status"] = "not_in_enum"
    assert any("operational_status" in e for e in validate_source(bad2))


def test_operations_report_is_honest_and_matches_generated_file():
    rep = build_source_operations_report(ROOT)
    assert rep["schema"] == "uRoot-source-operations/1.0"
    assert rep["source_count"] == 29
    c = rep["counts"]
    assert c["by_operational_status"]["desk_checked"] == 29
    assert c["ingested_sources"] == 0
    assert c["rights_verified_sources"] == 0
    assert c["api_tested_sources"] == 0
    assert c["online_verified_sources"] == 0
    assert c["real_external_dataset_records"] == 0
    assert c["by_ingestion_priority"]["P0"] == 5
    assert c["by_ingestion_priority"]["P1"] == 6
    assert c["by_ingestion_priority"]["P2"] == 2
    assert c["by_ingestion_priority"]["P3"] == 2
    assert rep["policy"]["ci_default_fetch"] is False
    assert rep["policy"]["bulk_mirror_allowed"] is False
    assert rep["policy"]["api_key_storage"] == "environment_variable_only"
    on_disk = json.loads((ROOT / "docs/data/source-operations.json").read_text(encoding="utf-8"))
    assert on_disk == rep


def test_site_index_stats_expose_operational_status_counts():
    from uRoot.data_hub.site_index import build_site_index

    _, stats = build_site_index(ROOT)
    c = stats["counts"]
    assert c["sources"] == 29
    assert c["sources_desk_checked"] == 29
    assert c["sources_ingested"] == 0
    assert c["real_external_dataset_records"] == 0
    assert c["indexed_items"] == 323
    assert stats["definitions"]["sources_desk_checked"]

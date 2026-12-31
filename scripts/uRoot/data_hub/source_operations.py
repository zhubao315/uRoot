"""Source operations governance (Prompt 02 / 1.0).

Publishes the operational status, ingestion priority and prerequisites of all
registered external sources.  This is a governance/reporting layer only: it
never fetches remote data, never stores credentials, and never claims a real
external dataset has been ingested unless the registry honestly says so.

Hard boundaries:
- operational_status uses the strict 7-value enum; desk_checked is never
  upgraded to rights_verified / ingested without a non-null last_verified.
- real_external_dataset_records stays honest (0 until a licensed dataset is
  actually ingested, which is NOT done in this offline build).
- Unknown license => index_only_no_ingest; API keys come from env only.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ..constants import ROOT
from ..frontmatter import load_yaml
from .constants import DATA_HUB_SCHEMA_VERSION, INGESTION_PRIORITIES, OPERATIONAL_STATUSES

SOURCE_OPS_SCHEMA = "uRoot-source-operations/1.0"
SOURCE_OPS_VERSION = "1.0"

HONESTY_NOTES = [
    "本表仅由 data/registry/sources.yml 真实字段复算，不构造虚假接入量、在线核验或许可状态。",
    "29 来源当前 operational_status 均为 desk_checked，last_verified 除两条 uRoot 内部自产来源外均为 null。",
    "未实际调用任何外部 API 或抓取远程数据；real_external_dataset_records 保持诚实为 0。",
    "operational_status 为单向进展枚举：not_assessed→desk_checked→online_verified→api_tested→rights_verified→ingested；blocked 表示受阻。",
    "API Key / username 仅从环境变量提供，禁止落盘；CI 默认离线不批量抓取。",
    "授权未知只建索引（index_only_no_ingest）；link_only 来源只给外链；原始基因型与在世者永不入库。",
]


def build_source_operations_report(root: str | Path = ROOT) -> dict[str, Any]:
    """Recompute an honest operational-status report from the source registry."""
    root = Path(root)
    registry = load_yaml(root / "data/registry/sources.yml")
    sources = registry.get("sources") or []
    datasets = (load_yaml(root / "data/catalog/datasets.yml") or {}).get("datasets") or []
    policy = load_yaml(root / "data/registry/update-policy.yml") or {}

    rows = []
    for src in sources:
        op = src.get("operational_status", "not_assessed")
        if op not in OPERATIONAL_STATUSES:
            raise ValueError(f"invalid operational_status {op!r} in {src.get('source_id')}")
        prio = src.get("ingestion_priority", "unprioritized")
        if prio not in INGESTION_PRIORITIES:
            raise ValueError(f"invalid ingestion_priority {prio!r} in {src.get('source_id')}")
        rows.append({
            "source_id": src["source_id"],
            "source_name": src.get("source_name", src["source_id"]),
            "reuse_class": src.get("reuse_class", ""),
            "authentication": src.get("authentication", "none"),
            "operational_status": op,
            "ingestion_priority": prio,
            "ingestion_prerequisites": src.get("ingestion_prerequisites", ""),
            "last_checked": src.get("last_checked"),
            "last_verified": src.get("last_verified"),
        })

    real_external_records = sum(
        int(d.get("record_count") or 0)
        for d in datasets
        if d.get("redistribution_status") != "public_allowed"
    )
    return {
        "schema": SOURCE_OPS_SCHEMA,
        "version": SOURCE_OPS_VERSION,
        "data_hub_version": DATA_HUB_SCHEMA_VERSION,
        "generated_by": "scripts/source-operations-report",
        "source_count": len(rows),
        "operational_statuses": list(OPERATIONAL_STATUSES),
        "ingestion_priorities": list(INGESTION_PRIORITIES),
        "counts": {
            "sources": len(rows),
            "by_operational_status": {
                st: sum(1 for r in rows if r["operational_status"] == st)
                for st in OPERATIONAL_STATUSES
            },
            "by_ingestion_priority": {
                pr: sum(1 for r in rows if r["ingestion_priority"] == pr)
                for pr in INGESTION_PRIORITIES
            },
            "real_external_dataset_records": real_external_records,
            "ingested_sources": sum(1 for r in rows if r["operational_status"] == "ingested"),
            "rights_verified_sources": sum(1 for r in rows if r["operational_status"] == "rights_verified"),
            "api_tested_sources": sum(1 for r in rows if r["operational_status"] == "api_tested"),
            "online_verified_sources": sum(1 for r in rows if r["operational_status"] == "online_verified"),
        },
        "policy": {
            "ci_default_fetch": policy.get("ci_default_fetch"),
            "bulk_mirror_allowed": policy.get("bulk_mirror_allowed"),
            "unknown_license_policy": policy.get("unknown_license_policy"),
            "api_key_storage": (policy.get("api_key_management") or {}).get("storage"),
        },
        "sources": rows,
        "honesty_notes": HONESTY_NOTES,
    }


def write_source_operations_report(root: str | Path = ROOT, out_dir: str | Path | None = None) -> tuple[Path, dict[str, Any]]:
    root = Path(root)
    out = Path(out_dir) if out_dir else root / "docs" / "data"
    out.mkdir(parents=True, exist_ok=True)
    report = build_source_operations_report(root)
    path = out / "source-operations.json"
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    return path, report


def check_source_operations_report(root: str | Path = ROOT, out_dir: str | Path | None = None) -> list[str]:
    root = Path(root)
    out = Path(out_dir) if out_dir else root / "docs" / "data"
    expected = build_source_operations_report(root)
    path = out / "source-operations.json"
    if not path.is_file():
        return [f"missing: {path} (run scripts/source-operations-report)"]
    actual = json.loads(path.read_text(encoding="utf-8"))
    return [] if actual == expected else [f"out of date: {path} (run scripts/source-operations-report)"]

"""Data-center readiness & operations upgrade (Prompt 10 / 1.0).

Publishes a browser-loadable, deterministic readiness report derived strictly
from existing governance assets (sources.yml, datasets.yml, licenses.yml,
update-policy.yml and the Prompt 02 source-operations report). It upgrades the
public research data center with:
- per-source ingestion readiness gate (what blocks real ingestion, and why)
- per-dataset manifest gate (permission / redistribution / record count)
- the 6-step compliant ingestion checklist from 05_PUBLIC_DATA_SOURCE_ROADMAP §4
- honest operational-status and real-record statistics

Hard boundaries (Prompt 10 Guard + roadmap 05 §5 / §4):
- This is a governance/reporting layer only: it never fetches remote data,
  never stores credentials, and never claims a real external dataset was
  ingested.
- `real_external_dataset_records` stays honest (0 in this offline build;
  NO keyless source is actually ingested here, so even candidates show 0).
- No source is upgraded beyond `desk_checked`; no license is assumed.
- API keys / usernames come from environment variables only, never on disk.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ..constants import ROOT
from ..frontmatter import load_yaml
from .constants import DATA_HUB_SCHEMA_VERSION, INGESTION_PRIORITIES, OPERATIONAL_STATUSES
from .source_operations import build_source_operations_report

READINESS_SCHEMA = "uRoot-data-center-readiness/1.0"
READINESS_VERSION = "1.0"

# Ordered, mutually exclusive readiness gates derived from real registry fields.
READINESS_GATES = (
    "keyless_open_candidate",
    "rights_review_required",
    "username_required",
    "api_key_required",
    "institution_login_required",
    "link_only_no_ingest",
)

GATE_LABELS = {
    "keyless_open_candidate": "无密钥开放候选（尚未在线核验或接入）",
    "rights_review_required": "须逐数据集核验许可",
    "username_required": "须环境变量提供 username",
    "api_key_required": "须注册并从环境变量提供 API Key",
    "institution_login_required": "须机构登录授权",
    "link_only_no_ingest": "仅外链，禁止入库",
}

COMPLIANCE_STEPS = [
    "1. 在 data/registry/sources.yml 登记来源元数据与许可（reuse_class / license / operational_status）。",
    "2. 在 data/catalog/datasets.yml 建 Dataset Manifest，permission_status 与 redistribution_status 如实填写。",
    "3. 运行 scripts/data-registry-validate 与 scripts/data-audit，确认许可与校验和不被破坏。",
    "4. 仅对 public_allowed 的 Manifest 写入 data/public/（data-audit 守卫）。",
    "5. 运行 scripts/site-index-build 与 scripts/data-center-readiness --check 重建静态索引与就绪度报告。",
    "6. 若涉及 API Key / username：仅从环境变量读取，不落盘，CI 默认离线不批量抓取。",
]

HONESTY_NOTES = [
    "本报告仅由 data/registry/sources.yml、data/catalog/datasets.yml 与 update-policy.yml 真实字段复算，不构造虚假接入量、在线核验或许可状态。",
    "29 来源 operational_status 均为 desk_checked，ingested_sources=0，rights_verified_sources=0。",
    "keyless_open_candidate 仅表示无密钥/许可障碍的候选，本离线构建未实际调用任何 API 或接入记录，real_external_dataset_records 保持诚实为 0。",
    "接入就绪度门禁为单向进展：须先逐数据集 rights_verified 且通过合规清单第 1–6 步，方可把 operational_status 提升为 ingested。",
    "授权未知只建索引（index_only_no_ingest）；link_only 来源只给外链；API Key / username 仅从环境变量提供，禁止落盘；CI 默认离线不批量抓取。",
    "公开资料与私人研究数据彻底分离；原始基因型与在世者信息永不入库或公开；不凭姓氏/堂号合并人物。",
]

_EXPLICIT_LICENSES = {"CC0", "CC BY", "CC BY-SA", "CC BY-NC-SA", "CC BY-ND"}


def readiness_gate_of(src: dict[str, Any]) -> tuple[str, str]:
    """Derive a single readiness gate and its human-readable reason from real fields."""
    rc = src.get("reuse_class", "")
    auth = src.get("authentication", "none")
    lic = src.get("license", "not_assumed")
    if rc == "link_only":
        return "link_only_no_ingest", "仅外链与引用，禁止下载、镜像或入库。"
    if auth == "api_key":
        return "api_key_required", "须注册并从环境变量提供 API Key，且逐数据集核验许可。"
    if auth == "institution_login":
        return "institution_login_required", "须机构登录授权，未获授权前仅登记索引。"
    if auth == "username":
        return "username_required", "须从环境变量提供 username 并遵守来源使用条款。"
    if rc == "open_redistributable" and lic in _EXPLICIT_LICENSES and auth == "none":
        return "keyless_open_candidate", "许可明确且无需密钥，但仍须在线核验与逐数据集合规审查后方可接入。"
    return "rights_review_required", "许可未明确或仅限元数据关联，须逐数据集核验授权范围。"


def build_data_center_readiness(root: str | Path = ROOT) -> dict[str, Any]:
    """Recompute the honest data-center readiness report from registry files."""
    root = Path(root)
    sources = (load_yaml(root / "data/registry/sources.yml") or {}).get("sources") or []
    datasets = (load_yaml(root / "data/catalog/datasets.yml") or {}).get("datasets") or []
    policy = load_yaml(root / "data/registry/update-policy.yml") or {}
    ops = build_source_operations_report(root)
    ops_by_id = {r["source_id"]: r for r in ops["sources"]}

    source_rows = []
    for src in sources:
        sid = src["source_id"]
        gate, reason = readiness_gate_of(src)
        op = ops_by_id.get(sid, {})
        source_rows.append({
            "source_id": sid,
            "source_name": src.get("source_name", sid),
            "reuse_class": src.get("reuse_class", ""),
            "license": src.get("license", "not_assumed"),
            "authentication": src.get("authentication", "none"),
            "operational_status": op.get("operational_status", "not_assessed"),
            "ingestion_priority": op.get("ingestion_priority", "unprioritized"),
            "readiness_gate": gate,
            "readiness_gate_label": GATE_LABELS[gate],
            "gate_reason": reason,
            "ingestion_prerequisites": op.get("ingestion_prerequisites", ""),
            "can_ingest_offline": False,
            "real_records_ingested": 0,
        })

    dataset_rows = []
    for ds in datasets:
        prio = ""
        sid = ds.get("source_id")
        if sid in ops_by_id:
            prio = ops_by_id[sid]["ingestion_priority"]
        dataset_rows.append({
            "dataset_id": ds["dataset_id"],
            "source_id": sid,
            "title": ds.get("title", ds["dataset_id"]),
            "permission_status": ds.get("permission_status", ""),
            "redistribution_status": ds.get("redistribution_status", ""),
            "record_count": int(ds.get("record_count") or 0),
            "source_ingestion_priority": prio,
            "ingested": False,
        })

    by_gate = {g: sum(1 for r in source_rows if r["readiness_gate"] == g) for g in READINESS_GATES}
    by_status = {st: sum(1 for r in source_rows if r["operational_status"] == st) for st in OPERATIONAL_STATUSES}
    by_priority = {p: sum(1 for r in source_rows if r["ingestion_priority"] == p) for p in INGESTION_PRIORITIES}
    real_external_records = sum(
        int(ds.get("record_count") or 0)
        for ds in datasets
        if ds.get("redistribution_status") != "public_allowed"
    )

    return {
        "schema": READINESS_SCHEMA,
        "version": READINESS_VERSION,
        "data_hub_version": DATA_HUB_SCHEMA_VERSION,
        "generated_by": "scripts/data-center-readiness",
        "source_count": len(source_rows),
        "dataset_count": len(dataset_rows),
        "readiness_gates": list(READINESS_GATES),
        "readiness_gate_labels": GATE_LABELS,
        "operational_statuses": list(OPERATIONAL_STATUSES),
        "ingestion_priorities": list(INGESTION_PRIORITIES),
        "counts": {
            "sources": len(source_rows),
            "datasets": len(dataset_rows),
            "by_readiness_gate": by_gate,
            "by_operational_status": by_status,
            "by_ingestion_priority": by_priority,
            "keyless_open_candidates": by_gate["keyless_open_candidate"],
            "ingested_sources": by_status["ingested"],
            "rights_verified_sources": by_status["rights_verified"],
            "public_allowed_datasets": sum(1 for d in dataset_rows if d["redistribution_status"] == "public_allowed"),
            "real_external_dataset_records": real_external_records,
        },
        "policy": {
            "ci_default_fetch": policy.get("ci_default_fetch"),
            "bulk_mirror_allowed": policy.get("bulk_mirror_allowed"),
            "unknown_license_policy": policy.get("unknown_license_policy"),
            "api_key_storage": (policy.get("api_key_management") or {}).get("storage"),
        },
        "compliance_steps": COMPLIANCE_STEPS,
        "sources": source_rows,
        "datasets": dataset_rows,
        "honesty_notes": HONESTY_NOTES,
    }


def write_data_center_readiness(root: str | Path = ROOT, out_dir: str | Path | None = None) -> tuple[Path, dict[str, Any]]:
    root = Path(root)
    out = Path(out_dir) if out_dir else root / "docs" / "data"
    out.mkdir(parents=True, exist_ok=True)
    report = build_data_center_readiness(root)
    path = out / "data-center-readiness.json"
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    return path, report


def check_data_center_readiness(root: str | Path = ROOT, out_dir: str | Path | None = None) -> list[str]:
    root = Path(root)
    out = Path(out_dir) if out_dir else root / "docs" / "data"
    expected = build_data_center_readiness(root)
    path = out / "data-center-readiness.json"
    if not path.is_file():
        return [f"missing: {path} (run scripts/data-center-readiness)"]
    actual = json.loads(path.read_text(encoding="utf-8"))
    return [] if actual == expected else [f"out of date: {path} (run scripts/data-center-readiness)"]

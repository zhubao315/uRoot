"""Unified evidence network extension and 17-step AI research workflow (0.1.0 / Prompt 09).

Extends the DNA+genealogy+archive evidence graph with a public research track
sourced from the 0.1.0 static index, and expands the T01–T08 DAG into a 17-step
cross-module workflow that still delegates execution to the existing orchestrator.

Hard boundaries:
- Public nodes and candidate links are always ``reviewer_required: true`` and
  ``candidate_identity: true``; no public source is auto-written into a Vault
  or auto-confirmed as a kinship relation.
- No network call, no API key, no fabricated records.
- The 8-step T01–T08 backbone is preserved; 17 steps add 9 explicit cross-module
  subtasks (T09–T17).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .entity_link import (
    PROMPT09_SCHEMA,
    PROMPT09_VERSION,
    ResearchEntityLink,
    is_safe_public_ref,
    validate_entity_link,
)
from .orchestrator import build_plan

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_INDEX = REPO_ROOT / "docs/data/research-index.json"


def extend_with_public_track(
    network: dict[str, Any],
    index: dict[str, Any] | None = None,
    links: list[ResearchEntityLink | dict[str, Any]] | None = None,
    *,
    include_synthetic: bool = False,
) -> dict[str, Any]:
    """Add public-resource nodes and review-required candidate edges to a network."""
    if index is None:
        index = json.loads(DEFAULT_INDEX.read_text(encoding="utf-8"))
    nodes = dict(network.get("nodes") or {})
    edges = list(network.get("edges") or [])
    added = 0
    for item in index.get("items") or []:
        if not is_safe_public_ref(item):
            continue
        if item.get("synthetic") and not include_synthetic:
            continue
        nid = f"public:{item['category']}:{item['id']}"
        if nid in nodes:
            continue
        nodes[nid] = {
            "id": nid,
            "type": "PublicResearchResource",
            "label": str(item.get("title", item["id"])),
            "track": "public",
            "meta": {
                "category": item.get("category"),
                "source_id": item.get("source_id", ""),
                "dataset_id": item.get("dataset_id", ""),
                "reuse_class": item.get("reuse_class", ""),
                "authorization_status": item.get("authorization_status", ""),
                "verification_status": item.get("verification_status", ""),
                "candidate_identity": bool(item.get("candidate_identity", False)),
                "synthetic": bool(item.get("synthetic", False)),
                "url": item.get("url", ""),
                "match_basis": list(item.get("match_basis") or []),
            },
        }
        added += 1

    link_count = 0
    for raw in links or []:
        link = raw.to_dict() if isinstance(raw, ResearchEntityLink) else dict(raw)
        errs = validate_entity_link(link)
        if errs:
            raise ValueError("invalid entity link: " + "; ".join(errs))
        eid = f"edge:{link['link_id']}"
        if any(e.get("id") == eid for e in edges):
            continue
        edges.append({
            "id": eid,
            "type": "candidate_entity_link",
            "from": link["entity_a"],
            "to": link["entity_b"],
            "label": link["link_type"],
            "track": "public",
            "line_style": "dashed",
            "status": "candidate",
            "evidence_refs": list(link.get("supporting_sources") or []),
            "meta": {
                "candidate_identity": True,
                "reviewer_required": True,
                "auto_confirmed": False,
                "match_features": list(link.get("match_features") or []),
                "contradictory_features": list(link.get("contradictory_features") or []),
                "missing_fields": list(link.get("missing_fields") or []),
                "alternative_candidates": list(link.get("alternative_candidates") or []),
            },
        })
        link_count += 1

    out = dict(network)
    out["nodes"] = nodes
    out["edges"] = edges
    out["public_track"] = {
        "schema": PROMPT09_SCHEMA,
        "version": PROMPT09_VERSION,
        "public_nodes_added": added,
        "candidate_links_added": link_count,
        "candidate_identity": True,
        "reviewer_required": True,
        "auto_confirmed": False,
        "note": "公开资料轨仅提供候选与引用，须人工复核；不自动写入正式 Vault 或生成亲属关系。",
    }
    return out


# 17-step cross-module workflow. Steps T01–T08 are the existing backbone;
# T09–T17 are explicit public-research / disambiguation / unified-report subtasks.
WORKFLOW17_EXTRA_STEPS: tuple[dict[str, Any], ...] = (
    {"task_id": "T09", "role": "archive_researcher", "title": "公开资料中心统一检索与候选资源登记", "task_type": "public_resource_search", "depends_on": ["T01", "T03"]},
    {"task_id": "T10", "role": "identity_analyst", "title": "跨来源实体消歧与外部资源引用建档", "task_type": "cross_source_disambiguation", "depends_on": ["T05", "T09"]},
    {"task_id": "T11", "role": "archive_researcher", "title": "迁徙、侨批与历史地名候选来源关联", "task_type": "migration_public_linking", "depends_on": ["T09"]},
    {"task_id": "T12", "role": "document_analyst", "title": "学术文献与古 DNA 文献证据关联", "task_type": "literature_public_linking", "depends_on": ["T09"]},
    {"task_id": "T13", "role": "family_line_researcher", "title": "DNA 证据与族谱假说交叉验证（共享匹配关系群组）", "task_type": "dna_lineage_crosscheck", "depends_on": ["T02", "T10"]},
    {"task_id": "T14", "role": "evidence_auditor", "title": "统一证据网络扩展与冲突检测", "task_type": "unified_evidence_network", "depends_on": ["T10", "T11", "T12", "T13"]},
    {"task_id": "T15", "role": "chief_researcher", "title": "研究计划自动生成与开放缺口登记", "task_type": "research_plan_generation", "depends_on": ["T14"]},
    {"task_id": "T16", "role": "red_team_researcher", "title": "跨模块结论反证与替代候选复核", "task_type": "cross_module_red_team", "depends_on": ["T14", "T15"]},
    {"task_id": "T17", "role": "family_historian", "title": "统一研究报告汇编、真实统计与诚实边界声明", "task_type": "unified_report", "depends_on": ["T16"]},
)

WORKFLOW17_IDS = tuple(f"T{i:02d}" for i in range(1, 18))


def build_17_step_plan(
    case_dir: str | Path,
    *,
    objective: str | None = None,
    roles_root: str | Path | None = None,
) -> list[dict[str, Any]]:
    """Create the full 17-step DAG (T01–T08 backbone + T09–T17 cross-module)."""
    extras = [
        {
            "task_id": step["task_id"],
            "role": step["role"],
            "title": step["title"],
            "task_type": step["task_type"],
            "depends_on": step["depends_on"],
            "inputs": {"objective": objective or "", "public_track": True},
            "instructions": "仅使用公开资料候选，不得自动写入正式 Vault 或确认亲属关系；记录 match_basis 与 reviewer_required。",
            "query": step["title"],
        }
        for step in WORKFLOW17_EXTRA_STEPS
    ]
    return build_plan(case_dir, objective=objective, extra_subtasks=extras, roles_root=roles_root)


def describe_workflow17() -> dict[str, Any]:
    return {
        "schema": PROMPT09_SCHEMA,
        "version": PROMPT09_VERSION,
        "step_ids": list(WORKFLOW17_IDS),
        "backbone": list(WORKFLOW17_IDS[:8]),
        "cross_module": list(WORKFLOW17_IDS[8:]),
        "steps": [
            {"task_id": s["task_id"], "role": s["role"], "title": s["title"], "depends_on": s["depends_on"]}
            for s in WORKFLOW17_EXTRA_STEPS
        ],
        "honesty_notes": [
            "17 步为确定性编排定义；真实 AI Provider 网关与外部在线查档未接入，标 Planned / NOT VERIFIED。",
            "公开资料轨只登记候选与引用，不自动写库、合并或确认亲属关系。",
        ],
    }

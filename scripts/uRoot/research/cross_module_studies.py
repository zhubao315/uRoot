"""Five cross-module research examples and unified report generator (1.0.0 / Prompt 09).

All examples are deterministic, offline and use synthetic/fictional structures or
real public-index metadata only. They demonstrate how the 17-step workflow,
unified search, external references, entity disambiguation and the public evidence
track interoperate — WITHOUT fabricating people, relationships, dates, places,
call numbers or real external dataset records.

Each example is explicitly marked ``synthetic: true`` /
``verification_status: synthetic_not_real`` and never upgrades to a confirmed
identity or kinship conclusion.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .entity_link import (
    PROMPT09_SCHEMA,
    PROMPT09_VERSION,
    build_disambiguation_record,
    build_entity_link,
    make_external_resource_ref,
)
from .research_search import ResearchSearchService
from .unified_evidence_network import (
    describe_workflow17,
    extend_with_public_track,
)

EXAMPLE_IDS = (
    "EX01-lineage-candidate",
    "EX02-migration-place-candidate",
    "EX03-dna-cluster-candidate",
    "EX04-literature-bibliography",
    "EX05-archive-guide-candidate",
)


def _safe_ref(service: ResearchSearchService, query: str, category: str | None = None) -> dict[str, Any] | None:
    r = service.search(query, category=category)
    for hit in r["results"]:
        if hit.get("origin") == "public_index":
            return make_external_resource_ref(hit).to_dict()
    return None


def build_cross_module_examples(
    service: ResearchSearchService | None = None,
) -> list[dict[str, Any]]:
    """Build 5 deterministic cross-module examples; all synthetic, candidate-only."""
    svc = service or ResearchSearchService()
    ref_guide = _safe_ref(svc, "中国", "archive_guide")
    ref_place = _safe_ref(svc, "同安縣", "hint_table")
    ref_lit = _safe_ref(svc, "10.1038", "literature")
    ref_source = _safe_ref(svc, "CBDB", "source")

    def example(eid: str, title: str, modules: list[str], steps: list[str], ref: dict[str, Any] | None, dossier: dict[str, Any] | None, note: str) -> dict[str, Any]:
        link = None
        if ref is not None:
            link = build_entity_link(
                entity_a="SYNTHETIC-PERSON-001",
                entity_b=ref["ref_id"],
                link_type="source_mention",
                supporting_sources=[ref["source_id"]] if ref.get("source_id") else [],
                missing_fields=["verified_dates", "primary_source_call_number"],
                alternative_candidates=["SYNTHETIC-PERSON-002"],
            ).to_dict()
        return {
            "schema": PROMPT09_SCHEMA,
            "version": PROMPT09_VERSION,
            "example_id": eid,
            "title": title,
            "synthetic": True,
            "verification_status": "synthetic_not_real",
            "candidate_identity": True,
            "reviewer_required": True,
            "auto_confirmed": False,
            "modules": modules,
            "workflow_steps": steps,
            "external_reference": ref,
            "disambiguation_dossier": dossier,
            "entity_link": link,
            "note": note,
        }

    dossier = build_disambiguation_record(
        subject="SYNTHETIC 同一姓名候选（纯虚构）",
        candidates=[
            {"id": "SYN-CAND-A", "attributes": {"name": "虚构甲", "dates": "1900s?"}, "sources": ["SYNTHETIC-SRC-1"]},
            {"id": "SYN-CAND-B", "attributes": {"name": "虚构甲", "dates": "1910s?"}, "sources": ["SYNTHETIC-SRC-2"]},
        ],
    )
    examples = [
        example(
            EXAMPLE_IDS[0], "家谱世系与公开来源候选关联",
            ["家谱", "公开资料", "实体消歧"], ["T02", "T05", "T09", "T10", "T14"],
            ref_source, dossier,
            "虚构人物与公开来源登记仅为候选引用；不自动补全世系或确认祖先。",
        ),
        example(
            EXAMPLE_IDS[1], "迁徙事件与历史地名别名候选",
            ["迁徙", "历史地理", "公开资料"], ["T03", "T09", "T11", "T14"],
            ref_place, None,
            "历史地名别名仅作检索线索，requires_verification=true；不自动改写族谱原文地名或绘制无来源迁徙线。",
        ),
        example(
            EXAMPLE_IDS[2], "DNA 共享匹配关系群组与族谱假说交叉验证",
            ["DNA", "家谱", "证据网络"], ["T02", "T10", "T13", "T14"],
            None, None,
            "连通分量仅标「共享匹配关系群组」，Shared cM 区间为非唯一筛查包络，不输出虚假亲属概率；无真实 DNA 数据。",
        ),
        example(
            EXAMPLE_IDS[3], "学术文献书目事实与古 DNA 主题关联",
            ["文献", "古 DNA", "公开资料"], ["T03", "T09", "T12", "T14"],
            ref_lit, None,
            "仅引用 DOI/题名/期刊/年份书目事实，不复制受限摘要全文；群体遗传结果不证明现代个人、姓氏或宗族祖先身份。",
        ),
        example(
            EXAMPLE_IDS[4], "档案检索指南与查档路径候选",
            ["档案", "公开资料", "统一检索"], ["T03", "T09", "T10", "T15"],
            ref_guide, None,
            "档案指南提供机构与查档路径，不代表已在线核验或已入库记录；真实在线查档标 NOT VERIFIED。",
        ),
    ]
    return examples


def generate_unified_report(
    examples: list[dict[str, Any]] | None = None,
    *,
    service: ResearchSearchService | None = None,
) -> dict[str, Any]:
    """Generate a unified Markdown report plus structured payload."""
    svc = service or ResearchSearchService()
    ex = examples or build_cross_module_examples(svc)
    wf = describe_workflow17()
    net = extend_with_public_track({"nodes": {}, "edges": []}, links=[
        e["entity_link"] for e in ex if e.get("entity_link")
    ])
    stats = json.loads((Path(__file__).resolve().parents[3] / "docs/data/research-stats.json").read_text(encoding="utf-8"))
    payload = {
        "schema": PROMPT09_SCHEMA,
        "version": PROMPT09_VERSION,
        "examples": ex,
        "workflow17": wf,
        "public_track": net["public_track"],
        "real_stats": stats["counts"],
        "real_external_dataset_records": 0,
    }
    lines = [
        "# uRoot Prompt 09 跨模块统一研究报告（纯虚构结构演示）",
        "",
        "> 定位：本报告由确定性脚本从 1.0.0 静态公开索引与纯虚构结构样本生成。所有示例均标 `synthetic_not_real`、`candidate_identity`、`reviewer_required`，不自动写库、不确认身份或亲属关系，不把「规划」写为「已实现」。",
        "",
        "## 1. 真实统计（by `scripts/site-index-build`）",
        "",
        f"- 索引可浏览条目：`{stats['counts']['indexed_items']}`；已接入外部真实数据集记录：`0`（如实展示）；虚构结构样本：`{stats['counts']['synthetic_fixture_records']}`（单独标记）。",
        f"- 登记来源：`{stats['counts']['sources']}`；数据集清单：`{stats['counts']['datasets']}`；档案指南：`{stats['counts']['archive_guides']}`；检索提示表：`{stats['counts']['hint_table_entries']}`。",
        "",
        "## 2. 17 步 AI 研究工作流定义",
        "",
        f"- 主干 T01–T08（8 步）+ 跨模块 T09–T17（9 步）= `{len(wf['step_ids'])}` 步。",
        "- 真实 AI Provider 网关与外部在线查档未接入（`Planned / NOT VERIFIED`）；本工作流为确定性编排定义。",
        "",
        "## 3. 五个跨模块研究示例（全部纯虚构结构）",
        "",
    ]
    for e in ex:
        lines.append(f"### {e['example_id']} · {e['title']}")
        lines.append("")
        lines.append(f"- 模块：{' / '.join(e['modules'])}；对应步骤：{', '.join(e['workflow_steps'])}")
        lines.append(f"- 状态：`{e['verification_status']}`；`candidate_identity={str(e['candidate_identity']).lower()}`；`reviewer_required={str(e['reviewer_required']).lower()}`；`auto_confirmed=false`")
        ref = e.get("external_reference")
        if ref:
            lines.append(f"- 公开资源引用：`{ref['ref_id']}`（`{ref['reuse_class'] or '—'}`，`{ref['authorization_status'] or '—'}`）")
        if e.get("entity_link"):
            lines.append(f"- 候选关联：`{e['entity_link']['link_id']}`（须人工复核，不自动写库）")
        lines.append(f"- 说明：{e['note']}")
        lines.append("")
    lines += [
        "## 4. 统一证据网络公开轨",
        "",
        f"- 公共节点：`{net['public_track']['public_nodes_added']}`；候选关联边：`{net['public_track']['candidate_links_added']}`；全部 `candidate_identity=true`、`reviewer_required=true`、`auto_confirmed=false`。",
        "",
        "## 5. 诚实边界",
        "",
        "- 真实外部数据集记录数为 0；真实 AI Provider 网关、外部在线查档、盲评、真 OCR/HTR 模型与大规模性能基准标 `NOT VERIFIED / Planned`。",
        "- 公开资料与私人研究数据彻底分离；不编造人物、亲属关系、日期、地名、堂号、馆藏号、档号、引语或来源；本地执行标 `local_deterministic_simulation`。",
        "- DNA 匹配聚类连通分量统一标注「共享匹配关系群组」，Shared cM 区间为非唯一粗略筛查包络，不输出虚假亲属概率。",
        "",
    ]
    payload["markdown"] = "\n".join(lines)
    return payload

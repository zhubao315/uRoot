# -*- coding: utf-8 -*-
"""Generate data/ancestry/services/*.yml and data/ancestry/services-index.yml (Prompt 09, 1.0).

Single deterministic source of truth derived strictly from existing repository assets:
- ServiceOffering (SRV-*): 3 public service items aligned with the 3 start cards in
  docs/index.html#services (家族线索梳理 / 姓氏与家谱查找 / DNA 与文献协同解读).
- ConsultationStage (CST-*): 5 read-only consultation stages.
- EvidenceFragment service contract: 1:1 derived from the required fields and invariants
  of schema/data-hub/evidence-fragment.schema.json (never merged, never modified).

Hard boundaries (Prompt 09 Guard + roadmap 06_PRIVACY_AND_RIGHTS_PLAN §2.6):
- 服务承诺不越界（不保证找到祖先），不收集身份证件号、住址等敏感信息。
- 用户提交材料默认私有，公开前须显式授权。
- NO invented price, case, success rate, customer record or guaranteed ancestor.
- No auto-write to private Obsidian Vault, no person merge by surname/hall name.
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CREATED = "2026-12-30"
RIGHTS = "public_derived_reference"
VER = "desk_checked"
CAVEAT = "服务协助≠已证祖源"
PROMISE_BOUNDARY = "不保证找到祖先"
SUBMISSION_PRIVACY = "default_private_explicit_opt_in_for_public"
PRICING_NOTE = "待定，须在服务条款与授权流程中明确；不在此编造价格"
EVIDENCE_SCHEMA = "schema/data-hub/evidence-fragment.schema.json"
BOUNDARIES = [
    "同姓≠同宗：同一姓氏的人不必然出自同一祖先或同一宗族。",
    "同宗说法≠已证血缘：服务协助梳理的线索与口述均不是血缘证明。",
    "史实确凿≠世系已证：服务项目与咨询报告均不构成任何个人世系或家系结论。",
]

STAGE_IDS = [
    "CST-01",
    "CST-02",
    "CST-03",
    "CST-04",
    "CST-05",
]

SERVICES = [
    {
        "slug": "CLUE_SORTING",
        "title": "家族线索梳理",
        "service_scope": "把口述、旧照片与旧地址整理成可检索的线索清单，并标出隐私边界；不承诺找到祖先或补齐世系。",
        "deliverable": "线索清单与隐私分级说明；材料默认私有，未经显式授权不公开、不写入公开索引。",
    },
    {
        "slug": "SURNAME_JIAPU",
        "title": "姓氏与家谱查找",
        "service_scope": "依据姓氏、堂号与地域线索定位可能的家谱馆藏目录与档案查档路径；堂号/郡望仅为文化标签，同姓≠同宗。",
        "deliverable": "馆藏目录级查档路径与来源登记清单；不发布谱页影像，不推断个人世系。",
    },
    {
        "slug": "DNA_LITERATURE",
        "title": "DNA 与文献协同解读",
        "service_scope": "在隐私与伦理边界内，把 DNA 摘要与文献证据分开记录、相互参照；群体遗传≠个人家系，不展示个人 DNA 结果。",
        "deliverable": "分离记录的证据对照与核证提示；页码级证据以既有 EvidenceFragment 记录，不自动认定亲属关系。",
    },
]

STAGES = [
    {
        "id": "CST-01",
        "order": 1,
        "title": "需求与边界确认",
        "objective": "确认研究目标并明确服务承诺边界：不保证找到祖先，不收集身份证件号、住址等敏感信息。",
        "input_note": "仅登记研究问题与材料类型；不采集身份证件号、住址、联系方式等敏感字段。",
        "output_note": "服务边界与隐私约定说明；不承诺结果。",
        "evidence_fragment_note": "本阶段不产生页码级证据片段；仅记录服务范围与授权约定。",
        "privacy_rule": "沟通记录默认私有；任何公开示例须经用户显式授权且去除敏感信息。",
    },
    {
        "id": "CST-02",
        "order": 2,
        "title": "线索清点与隐私分级",
        "objective": "将用户提交的口述、旧照片与旧地址整理为可检索线索，并标注隐私等级。",
        "input_note": "用户提交材料默认私有；仅登记材料类型与来源描述，不录入身份证件号、住址等敏感信息。",
        "output_note": "线索清单与隐私分级表；不写入公开索引、不自动写入正式 Obsidian Vault。",
        "evidence_fragment_note": "涉及原始文献页面时，按既有 EvidenceFragment 记录并保留 artifact_sha256 与 page_id；原文不改写。",
        "privacy_rule": "用户提交材料默认私有，公开前须显式授权；不凭姓氏或堂号自动合并人物。",
    },
    {
        "id": "CST-03",
        "order": 3,
        "title": "目录与馆藏路径核查",
        "objective": "依据既有姓氏百科、宗族文化标签、家谱目录与历史地名检索提示，给出馆藏目录级查档路径。",
        "input_note": "仅使用已登记线索与公开目录级索引；不采集敏感个人信息。",
        "output_note": "馆藏目录与查档路径建议；目录号/年代口径未核项标注「待核」，不发布谱页影像。",
        "evidence_fragment_note": "只引用已授权且可追溯 source_id 的页码级证据；授权未知仅登记外链，禁下载或镜像。",
        "privacy_rule": "公开目录级信息与私有用户材料严格分离，私有材料不因参与查档而转为公开。",
    },
    {
        "id": "CST-04",
        "order": 4,
        "title": "页码级证据化与复核",
        "objective": "将可核查的原文与转写按既有 EvidenceFragment 结构记录，保留原文与校勘痕迹。",
        "input_note": "仅处理用户显式授权或已公开许可的材料；不录入身份证件号、住址等敏感信息。",
        "output_note": "带 artifact_sha256、page_id、rights_status、review_status 的证据片段清单；ai_confirmed_relationship 恒为 false。",
        "evidence_fragment_note": "引用 schema/data-hub/evidence-fragment.schema.json，不合并 schema；original_text_preserved 恒为 true。",
        "privacy_rule": "证据片段默认私有，公开前须显式授权；不把 AI 输出当作已证事实。",
    },
    {
        "id": "CST-05",
        "order": 5,
        "title": "研究报告与授权交付",
        "objective": "汇总线索、查档路径与证据化记录，形成可核查的研究报告，并明确三条概念边界。",
        "input_note": "汇总前序阶段默认私有的材料，仅在用户显式授权范围内引用。",
        "output_note": "研究报告与核证提示；不承诺找到祖先、不补齐世系、不自动写入正式 Obsidian Vault。",
        "evidence_fragment_note": "报告引用既有 EvidenceFragment 的 fragment_id 与页码级出处，不复制受限全文。",
        "privacy_rule": "报告与用户材料默认私有；公开或再分发须用户显式授权并遵守来源许可。",
    },
]


def dump_yaml(obj, header: str) -> str:
    return header + yaml.safe_dump(obj, allow_unicode=True, sort_keys=False, default_flow_style=False)


def main() -> None:
    services_dir = ROOT / "data/ancestry/services"
    services_dir.mkdir(parents=True, exist_ok=True)
    for f in services_dir.glob("*.yml"):
        f.unlink()

    # EvidenceFragment contract — derived 1:1 from the existing schema (never merged/modified).
    ev_schema = json.loads((ROOT / EVIDENCE_SCHEMA).read_text(encoding="utf-8"))
    contract = {
        "contract_id": "EFC-SERVICE-01",
        "schema": "uRoot-evidence-fragment-service-contract/1.0",
        "version": "0.1.0",
        "generated_by": "scripts/build_services.py",
        "schema_ref": EVIDENCE_SCHEMA,
        "notice": "服务流程通过 fragment_id 引用既有 EvidenceFragment 页码级证据，不合并也不修改 data-hub schema；用户提交材料默认私有，公开前须显式授权。",
        "required_fields": list(ev_schema["required"]),
        "invariants": {
            "ai_confirmed_relationship": ev_schema["properties"]["ai_confirmed_relationship"]["const"],
            "original_text_preserved": ev_schema["properties"]["original_text_preserved"]["const"],
        },
        "promise_boundary": PROMISE_BOUNDARY,
        "no_sensitive_collection": True,
        "submission_privacy": SUBMISSION_PRIVACY,
        "never_auto_write_vault": True,
        "no_person_merge": True,
        "caveat": CAVEAT,
        "concept_boundaries": BOUNDARIES,
        "created_at": CREATED,
        "updated_at": CREATED,
    }
    (services_dir / "evidence-fragment-service-contract.yml").write_text(
        dump_yaml(contract, "# EvidenceFragment 服务化契约（Prompt 09 / 1.0）\n# 一对一派生自既有 schema/data-hub/evidence-fragment.schema.json，不合并、不修改。\n"),
        encoding="utf-8",
    )

    # 1) ConsultationStage (CST-*)
    stage_rows = []
    for st in STAGES:
        sid = st["id"]
        record = {
            "entity_id": sid,
            "stage_id": sid,
            "entity_type": "ConsultationStage",
            "stage_order": st["order"],
            "title": st["title"],
            "objective": st["objective"],
            "input_note": st["input_note"],
            "output_note": st["output_note"],
            "evidence_fragment_note": st["evidence_fragment_note"],
            "privacy_rule": st["privacy_rule"],
            "promise_boundary": PROMISE_BOUNDARY,
            "no_sensitive_collection": True,
            "submission_privacy": SUBMISSION_PRIVACY,
            "caveat": CAVEAT,
            "rights_status": RIGHTS,
            "verification_status": VER,
            "candidate_identity": False,
            "lineage_auto_completed": False,
            "living_person_excluded": True,
            "concept_boundaries": BOUNDARIES,
            "created_at": CREATED,
            "updated_at": CREATED,
        }
        header = (
            f"# 祖源咨询流程公开参考阶段 · ConsultationStage（{sid}，Prompt 09 / 1.0）\n"
            "# 服务承诺不越界（不保证找到祖先）；不收集身份证件号、住址等敏感信息；\n"
            "# 用户提交材料默认私有，公开前须显式授权；caveat 固定「服务协助≠已证祖源」。\n"
            "# 字段遵循 schema/ancestry/consultation-stage.schema.json。\n"
        )
        (services_dir / f"{sid}.yml").write_text(dump_yaml(record, header), encoding="utf-8")
        stage_rows.append({
            "stage_id": sid,
            "stage_order": st["order"],
            "title": st["title"],
            "record_path": f"data/ancestry/services/{sid}.yml",
        })

    # 2) ServiceOffering (SRV-*)
    service_rows = []
    for sv in SERVICES:
        sid = f"SRV-{sv['slug']}"
        record = {
            "entity_id": sid,
            "service_id": sid,
            "entity_type": "ServiceOffering",
            "title": sv["title"],
            "service_scope": sv["service_scope"],
            "deliverable": sv["deliverable"],
            "consultation_stage_ids": list(STAGE_IDS),
            "evidence_fragment_contract_ref": "data/ancestry/services/evidence-fragment-service-contract.yml",
            "promise_boundary": PROMISE_BOUNDARY,
            "no_sensitive_collection": True,
            "submission_privacy": SUBMISSION_PRIVACY,
            "pricing_note": PRICING_NOTE,
            "caveat": CAVEAT,
            "rights_status": RIGHTS,
            "verification_status": VER,
            "candidate_identity": False,
            "lineage_auto_completed": False,
            "living_person_excluded": True,
            "concept_boundaries": BOUNDARIES,
            "created_at": CREATED,
            "updated_at": CREATED,
        }
        header = (
            f"# 祖源服务公开参考条目 · ServiceOffering（{sid}，Prompt 09 / 1.0）\n"
            "# 对齐 docs/index.html#services 起步卡；不保证找到祖先，不收集身份证件号、住址等敏感信息；\n"
            "# 用户提交材料默认私有，公开前须显式授权；不编造价格、案例或成功率。\n"
            "# 字段遵循 schema/ancestry/service-offering.schema.json。\n"
        )
        (services_dir / f"{sid}.yml").write_text(dump_yaml(record, header), encoding="utf-8")
        service_rows.append({
            "service_id": sid,
            "title": sv["title"],
            "consultation_stage_count": len(STAGE_IDS),
            "record_path": f"data/ancestry/services/{sid}.yml",
        })

    services_index = {
        "schema": "uRoot-services-index/1.0",
        "version": "0.1.0",
        "generated_by": "scripts/build_services.py",
        "notice": f"{len(service_rows)} 项祖源服务与 {len(stage_rows)} 个咨询阶段公开参考；服务承诺不越界（不保证找到祖先），不收集身份证件号、住址等敏感信息，用户提交材料默认私有、公开前须显式授权。",
        "total_services": len(service_rows),
        "total_stages": len(stage_rows),
        "promise_boundary": PROMISE_BOUNDARY,
        "no_sensitive_collection": True,
        "submission_privacy": SUBMISSION_PRIVACY,
        "caveat": CAVEAT,
        "concept_boundaries": BOUNDARIES,
        "evidence_fragment_contract": "data/ancestry/services/evidence-fragment-service-contract.yml",
        "services": service_rows,
        "stages": stage_rows,
    }
    (ROOT / "data/ancestry/services-index.yml").write_text(
        dump_yaml(services_index, "# 祖源服务公开参考索引（Prompt 09 / 1.0）\n"), encoding="utf-8"
    )
    print(f"wrote {len(service_rows)} services, {len(stage_rows)} consultation stages, 1 evidence-fragment contract")


if __name__ == "__main__":
    main()

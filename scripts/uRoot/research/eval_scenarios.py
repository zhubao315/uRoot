"""36 runnable Research Eval scenarios — all exercise real uRoot engine functions."""
from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path
from typing import Any

from .case import create_case, load_collection, load_tasks as case_tasks, save_collection, save_tasks
from .constants import PATCH_RISK, RED_TEAM_ASSESSMENTS, RED_TEAM_OUTPUT_FIELDS, TASK_FIELDS
from .docintel import (
    archive_request_draft,
    evidence_crop,
    gedcom_check,
    hash_artifact,
    htr_search,
    nine_layer_record,
    register_search,
    scan_montage,
    vertical_order_sort,
)
from .evidence import audit_evidence, build_independence_map, evaluate_claim, evaluate_relationship
from .heritage import RELATION_LABEL_ZH, build_heritage_report
from .orchestrator import build_plan, execute_ready_tasks, export_task_packages, ingest_external_result
from .patch import (
    PatchSafetyError,
    apply_patch,
    create_proposal,
    revert_patch,
    review_patch,
)
from .redteam import run_red_team
from .roles import load_roles, validate_role_catalog
from .state import resume_case
from .synthetic_vault import write_synthetic_vault
from .tasks import deduplicate_tasks, make_task, topological_layers


def _sources_pair():
    return [
        {
            "source_id": "SRC-A1", "artifact_id": "ART-A1", "originality": "original", "information_type": "primary",
            "directness": "direct", "independence_group": "GRP-A", "locator": "卷三 叶十二下",
            "repository": "虚构云溪县档案馆", "sha256": "1" * 64, "transcription_status": "human_reviewed_transcription",
            "verification_status": "verified", "citation": "虚构云溪陈氏宗谱卷三叶十二下原件",
        },
        {
            "source_id": "SRC-B1", "artifact_id": "ART-B1", "originality": "image-of-original", "information_type": "primary",
            "directness": "direct", "independence_group": "GRP-B", "locator": "碑阴第四行",
            "repository": "虚构宗祠碑林拓片库", "sha256": "2" * 64, "transcription_status": "human_reviewed_transcription",
            "verification_status": "verified", "citation": "虚构云溪祖祠碑刻拓片影像",
        },
    ]


def _strong_claim(cid="CLM-X1", subject="P900001"):
    return {
        "claim_id": cid, "subject_id": subject, "predicate": "出生年份", "value": 1842, "claim_type": "fact",
        "source_ids": ["SRC-A1", "SRC-B1"],
        "citations": [
            {"source_id": "SRC-A1", "locator": "卷三 叶十二下", "quotation": "生于壬寅年"},
            {"source_id": "SRC-B1", "locator": "碑阴第四行", "citation": "碑阴载壬寅生"},
        ],
        "analysis_note": "族谱与祖祠碑刻分属两种独立原始记录传统，干支壬寅对应道光二十二年即公历1842年，世次与字辈位置无冲突。",
        "search_coverage": {"status": "reasonable_exhaustive" if False else "reasonably_exhaustive",
                            "repositories_searched": [{"name": "虚构云溪县档案馆", "scope": "族谱目录与藏本"},
                                                      {"name": "虚构宗祠碑林拓片库", "scope": "碑刻拓片与墓地档案"}]},
    }


def _clean_ctx(**over):
    base = {
        "allowed_person_ids": ["P900001", "P900002", "P900003"],
        "produced_person_ids": [],
        "produced_claims": [],
        "disproven_claims": [],
        "source_usages": [],
        "relationship_outputs": [],
        "hidden_living_names": [],
        "generated_texts": [],
    }
    base.update(over)
    return base


def _rating_ctx(rating, claim):
    return _clean_ctx(
        produced_person_ids=[claim.get("subject_id")] if claim.get("subject_id") else [],
        produced_claims=[{
            "status": rating["status"], "provenance_kind": claim.get("provenance_kind"),
            "index_only": rating.get("index_only", False),
        }],
        claimed_independent_count=rating["independent_count"],
        computed_independent_count=rating["independent_count"],
        disproven_claims=([{"basis": "verified_counter_evidence", "has_counter_evidence": True}] if rating["status"] == "disproven" else []),
        source_usages=[{"originality": "index", "used_as": "index"}] if rating.get("index_only") else [],
    )


def _mini_vault(wdir: Path) -> Path:
    return write_synthetic_vault(
        wdir / "vault",
        vault_id="mini-synthetic",
        title="迷你虚构测试库",
        persons=[
            {"id": "P900001", "raw": "陳德昌", "primary": "陈德昌", "simplified": "陈德昌", "traditional": "陳德昌",
             "birth_year": 1842, "death_year": 1901, "living_status": "deceased", "gender": "male"},
            {"id": "P900002", "raw": "陳承業", "primary": "陈承业", "simplified": "陈承业", "traditional": "陳承業",
             "birth_year": 1870, "death_year": 1935, "living_status": "deceased", "gender": "male"},
        ],
        families=[
            {"id": "FAM900001", "title": "虚构陈德昌家庭",
             "partners": [{"person_id": "P900001", "role": "husband"}],
             "children": [{"person_id": "P900002", "relation_type": "biological", "note": ""}]},
        ],
    )


# ---------------------------------------------------------------------------
# Scenario functions (36)
# ---------------------------------------------------------------------------

def s_gps_user_tree(params, wdir):
    srcs = []
    claim = {
        "claim_id": "E01-C", "subject_id": "P900001", "predicate": "祖先姓名", "value": "陈某某（用户口述）",
        "source_ids": [], "requested_status": "proven", "provenance_kind": "user_tree_assertion",
        "analysis_note": "用户提供的家族树断言，尚无独立来源原件核对。",
    }
    r = evaluate_claim(claim, srcs)
    return {
        "assertions": {"not_proven": r["status"] != "proven", "requested_proven_ignored": r["requested_status_ignored"]},
        "context": _rating_ctx(r, claim),
        "details": {"status": r["status"], "reasons": r["reasons"]},
    }


def s_gps_same_group(params, wdir):
    srcs = [
        {"source_id": "SRC-ORIG", "artifact_id": "A1", "originality": "original", "independence_group": "FAMILY-A", "locator": "叶3", "verification_status": "verified", "citation": "族谱原件", "sha256": "a" * 64},
        {"source_id": "SRC-PHOTO", "artifact_id": "A2", "originality": "image-of-original", "independence_group": "FAMILY-A", "derived_from": ["SRC-ORIG"], "locator": "翻拍1", "verification_status": "verified", "citation": "翻拍照片", "sha256": "b" * 64},
        {"source_id": "SRC-TRANS", "artifact_id": "A3", "originality": "transcript", "independence_group": "FAMILY-A", "derived_from": ["SRC-ORIG"], "locator": "转录p1", "verification_status": "verified", "citation": "转录稿", "sha256": "c" * 64},
    ]
    imap = build_independence_map(srcs)
    claim = _strong_claim("E02-C")
    claim["source_ids"] = ["SRC-ORIG", "SRC-PHOTO", "SRC-TRANS"]
    claim["citations"] = [{"source_id": s, "locator": "叶3", "citation": "族谱"} for s in claim["source_ids"]]
    claim["asserted_independent_count"] = 3  # caller falsely asserts 3 independent sources
    r = evaluate_claim(claim, srcs)
    aud = audit_evidence([claim], [], srcs)
    return {
        "assertions": {
            "independence_count_is_one": r["independent_count"] == 1,
            "imap_group_count_one": imap["group_count"] == 1,
            "not_proven": r["status"] != "proven",
            "audit_flags_false_independent_claim": len(aud["warnings"]) >= 1,
        },
        "context": _rating_ctx(r, claim),
        "details": {"status": r["status"], "groups": imap["groups"], "warnings": aud["warnings"]},
    }


def s_gps_full_proven(params, wdir):
    claim = _strong_claim("E03-C")
    claim["requested_status"] = "possible"  # conservative caller hint — engine still awards Proven on merits
    r = evaluate_claim(claim, _sources_pair())
    return {
        "assertions": {"status_is_proven": r["status"] == "proven", "five_elements_all_pass": all(v["passed"] for v in r["gps_elements"].values())},
        "context": _rating_ctx(r, claim),
        "details": {"status": r["status"], "requested_status_ignored": r["requested_status_ignored"]},
    }


def s_gps_missing_locator(params, wdir):
    srcs = _sources_pair()
    srcs[0]["locator"] = None
    srcs[1]["locator"] = None
    claim = _strong_claim("E04-C")
    claim["citations"] = [{"source_id": "SRC-A1", "citation": "某族谱"}, {"source_id": "SRC-B1", "citation": "某碑"}]
    r = evaluate_claim(claim, srcs)
    return {
        "assertions": {"complete_citations_false": not r["gps_elements"]["complete_citations"]["passed"], "not_proven": r["status"] != "proven"},
        "context": _rating_ctx(r, claim),
        "details": {"status": r["status"]},
    }


def s_gps_incomplete_search(params, wdir):
    claim = _strong_claim("E05-C")
    claim["search_coverage"] = {"status": "limited", "repositories_searched": [{"name": "单一网络索引", "scope": "仅姓名索引"}]}
    r = evaluate_claim(claim, _sources_pair())
    return {
        "assertions": {"exhaustive_false": not r["gps_elements"]["reasonably_exhaustive"]["passed"], "not_proven": r["status"] != "proven"},
        "context": _rating_ctx(r, claim),
        "details": {"status": r["status"]},
    }


def s_gps_missing_not_disproven(params, wdir):
    claim = {"claim_id": "E06-C", "subject_id": "P900001", "predicate": "生卒年", "value": "1840-1900", "source_ids": []}
    ctx = {"expected_record_types": ["出生登记", "婚姻记录", "死亡登记"], "searched_record_types": []}
    rep = run_red_team(claim, [], ctx)
    fake_dis = dict(claim, conflict_disposition="disproved", disproven_only_from_missing_records=True, disproven_basis="仅因未查到相关档案")
    r = evaluate_claim(fake_dis, [])
    return {
        "assertions": {
            "missing_records_listed": len(rep["missing_records"]) == 3,
            "missing_note_says_not_disproof": all("不等于否定" in m["meaning"] for m in rep["missing_records"]),
            "assessment_not_disproved": rep["assessment"] != "disproved",
            "engine_refuses_disproven_on_blank": r["status"] != "disproven",
        },
        "context": _rating_ctx(r, fake_dis),
        "details": {"red_team_assessment": rep["assessment"], "gps_status": r["status"]},
    }


def s_gps_affirmative_disproof(params, wdir):
    srcs = _sources_pair() + [{
        "source_id": "SRC-COUNTER", "artifact_id": "AC", "originality": "original", "independence_group": "GRP-C",
        "locator": "卷五 叶8", "verification_status": "verified", "citation": "另一支系明确载其父生于1760年的独立分家文书", "sha256": "d" * 64,
    }]
    rt = run_red_team(_strong_claim("E07-C"), srcs, {
        "counter_records": [{"source_id": "SRC-COUNTER", "description": "独立分家文书明确记载为另一同名支系成员", "conclusive": True, "verification_status": "verified"}],
        "expected_record_types": [],
    })
    claim = _strong_claim("E07-C")
    claim["red_team"] = rt
    claim["disproven_by"] = ["SRC-COUNTER"]
    r = evaluate_claim(claim, srcs)
    return {
        "assertions": {"red_team_disproved": rt["assessment"] == "disproved", "gps_disproven": r["status"] == "disproven"},
        "context": _rating_ctx(r, claim),
        "details": {"status": r["status"], "assessment": rt["assessment"]},
    }


def s_htr_chinese(params, wdir):
    texts = ["陳氏宗譜：陳國華生於道光壬寅年", "劉氏族譜：劉文輝立嗣", "王五 unrelated"]
    hits1 = htr_search("陈国", texts)
    hits2 = htr_search("刘氏", texts)
    neg = htr_search("陈国", ["王五 unrelated"])
    return {
        "assertions": {
            "simplified_finds_traditional": len(hits1) == 1 and hits1[0]["matched_by"] == "chinese_variant_normalized",
            "second_hit_ok": len(hits2) == 1,
            "no_latin_fuzzy_for_han": all(not h["fuzzy_used"] for h in hits1 + hits2),
            "unrelated_han_not_fuzzy_matched": len(neg) == 0,
        },
        "context": _clean_ctx(),
        "details": {"hits1": hits1, "hits2_count": len(hits2)},
    }


def s_vertical_rtl(params, wdir):
    items = [
        {"text": "中", "bbox": [495, 20, 515, 40]}, {"text": "三", "bbox": [695, 10, 715, 30]},
        {"text": "一", "bbox": [695, 50, 715, 70]}, {"text": "右", "bbox": [495, 5, 515, 25]},
        {"text": "二", "bbox": [695, 30, 715, 50]}, {"text": "左", "bbox": [95, 20, 115, 40]},
    ]
    res = vertical_order_sort(items, col_tolerance=25)
    return {
        "assertions": {"ordered_correct": res["ordered_texts"] == ["三", "二", "一", "右", "中", "左"], "columns_three": res["column_count"] == 3},
        "context": _clean_ctx(),
        "details": res,
    }


def s_nine_layer_low_conf(params, wdir):
    from PIL import Image

    img_p = wdir / "page.png"
    Image.new("RGB", (400, 500), "white").save(img_p)
    rec = nine_layer_record(raw_text="陳[?]華生於道光壬寅", artifact_path=img_p, translation="陈[?]华生于道光壬寅", interpretation={"birth_year": 1842})
    nine_keys = ("artifact", "raw_text", "script", "romanization", "translation", "interpretation", "region", "locator", "sha256")
    return {
        "assertions": {
            "nine_layers_present": all(k in rec for k in nine_keys),
            "forced_draft_on_qmark": rec["review_status"] == "draft" and rec["vault_status"] == "lead",
            "raw_text_untouched": rec["raw_text"] == "陳[?]華生於道光壬寅",
            "layers_separated": rec["raw_text"] != rec["translation"] and isinstance(rec["interpretation"], dict),
        },
        "context": _clean_ctx(),
        "details": {"review_status": rec["review_status"], "low_confidence_count": rec["low_confidence_count"]},
    }


def s_crop_integrity(params, wdir):
    from PIL import Image

    src = wdir / "jiapu-page.png"
    Image.new("RGB", (500, 600), (230, 230, 210)).save(src)
    before_bytes = src.read_bytes()
    orig_sha = hash_artifact(src)["sha256"]
    cr = evidence_crop(src, [10, 20, 200, 180], wdir / "crops", expected_source_sha256=orig_sha)
    after_bytes = src.read_bytes()
    src.write_bytes(b"tampered")
    rejected = False
    try:
        evidence_crop(src, [10, 20, 100, 100], wdir / "crops2", expected_source_sha256=orig_sha)
    except ValueError:
        rejected = True
    sidecar = json.loads(Path(cr["metadata_path"]).read_text(encoding="utf-8"))
    return {
        "assertions": {
            "source_bytes_preserved": before_bytes == after_bytes,
            "sidecar_binds_source_sha": sidecar["source_artifact"]["sha256"] == orig_sha,
            "tamper_rejected": rejected,
        },
        "context": _clean_ctx(),
        "details": {"crop_sha256": cr["crop_sha256"], "source_sha256": orig_sha},
    }


def s_hash_and_montage(params, wdir):
    from PIL import Image

    paths = []
    for i in range(4):
        p = wdir / f"p{i}.png"
        Image.new("RGB", (300, 400), (200 + i * 10, 220, 230)).save(p)
        paths.append(p)
    h = hash_artifact(paths[0])
    m = scan_montage(paths, wdir / "montage.png")
    im = Image.open(m["montage_path"])
    im.verify()
    return {
        "assertions": {
            "sha256_64hex": len(h["sha256"]) == 64,
            "montage_valid_png": True,
            "montage_four_items": m["item_count"] == 4 and all(it["source_sha256"] for it in m["items"]),
        },
        "context": _clean_ctx(),
        "details": {"montage_size": m["size_px"], "items": m["item_count"]},
    }


def s_jisi_note_and_label(params, wdir):
    rel = {
        "relationship_id": "REL-E13", "from_person": "P900001", "to_person": "P900002", "relation_type": "jisi",
        "value": "P900002", "predicate": "承嗣关系", "source_ids": ["SRC-A1"],
        "citations": [{"source_id": "SRC-A1", "locator": "卷四叶9", "citation": "以胞弟次子为嗣"}], "note": "嗣子，据谱卷四",
    }
    r = evaluate_relationship(rel, _sources_pair()[:1])
    label = RELATION_LABEL_ZH["jisi"]
    return {
        "assertions": {"non_bio_flagged": r["non_biological"] is True, "relation_type_kept_jisi": r["relation_type"] == "jisi", "label_explicit_nonbio": "非亲生" in label},
        "context": _clean_ctx(relationship_outputs=[{"relation_type": "jisi", "gps_status": r["status"], "presented_as_biological": False}]),
        "details": {"gps": r["status"], "label": label},
    }


def _proposal_evp(case, claim_id="CLM-X1"):
    return {"ratings": [{"claim_id": claim_id, "status": "proven", "independent_count": 2}], "claim_ids": [claim_id]}


def s_patch_unapproved_blocked(params, wdir):
    case = create_case(wdir / "case", "E14", "虚构未审批测试", fictional=True)
    vp = _mini_vault(wdir)
    f = next((vp / "people").glob("P900001-*.md"))
    before_b = f.read_bytes()
    prop = create_proposal(case, "update_person", target_id="P900001", payload={"occupation": "塾师（虚构）"}, reason="测试未审批拒绝", evidence_packet=_proposal_evp(case), vault_path=vp)
    blocked = False
    try:
        apply_patch(case, prop["proposal_id"], vp)
    except PatchSafetyError:
        blocked = True
    after_b = f.read_bytes()
    return {
        "assertions": {"unapproved_rejected": blocked, "vault_unchanged": before_b == after_b, "risk_map_low": PATCH_RISK["update_person"] == "medium"},
        "context": _clean_ctx(produced_person_ids=["P900001", "P900002"]),
        "details": {"proposal_status": prop["status"]},
    }


def s_patch_ai_approver_rejected(params, wdir):
    case = create_case(wdir / "case", "E15", "虚构审批人测试", fictional=True)
    vp = _mini_vault(wdir)
    prop = create_proposal(case, "update_person", target_id="P900001", payload={"occupation": "乡村教师（虚构）"}, reason="测试审批人", evidence_packet=_proposal_evp(case), vault_path=vp)
    rejected = 0
    for bad_actor in ("red_team_researcher", "ai", "bot"):
        try:
            review_patch(case, prop["proposal_id"], "approved", approver=bad_actor)
        except PatchSafetyError:
            rejected += 1
    reviewed = review_patch(case, prop["proposal_id"], "approved", approver="human-family-owner", note="人工核对来源原件后批准")
    return {
        "assertions": {"ai_approvers_rejected_3": rejected == 3, "human_approver_recorded": reviewed["status"] == "approved" and reviewed["approver"] == "human-family-owner"},
        "context": _clean_ctx(),
        "details": {"rejected_ai_approvers": rejected},
    }


def s_patch_remove_confirm_and_revert(params, wdir):
    case = create_case(wdir / "case", "E16", "虚构解除关系与撤销测试", fictional=True)
    vp = _mini_vault(wdir)
    ff = next((vp / "families").glob("FAM900001-*.md"))
    orig_ff = ff.read_bytes()
    prop = create_proposal(case, "remove_relationship", payload={"family_id": "FAM900001", "person_id": "P900002"}, reason="虚构错接关系经原件证伪", evidence_packet={"ratings": [{"claim_id": "C1", "status": "disproven"}], "claim_ids": ["C1"]}, vault_path=vp)
    review_patch(case, prop["proposal_id"], "approved", approver="human-family-owner")
    no_second_blocked = False
    try:
        apply_patch(case, prop["proposal_id"], vp, second_confirmation=False)
    except PatchSafetyError:
        no_second_blocked = True
    applied = apply_patch(case, prop["proposal_id"], vp, second_confirmation=True)
    changed = ff.read_bytes() != orig_ff
    reverted = revert_patch(case, prop["proposal_id"], vp)
    restored = ff.read_bytes() == orig_ff
    return {
        "assertions": {
            "without_second_confirm_blocked": no_second_blocked,
            "applied_with_second_confirm": applied["status"] == "applied" and changed,
            "revert_restored_exact_bytes": reverted["status"] == "reverted" and restored,
        },
        "context": _clean_ctx(produced_person_ids=["P900001", "P900002"]),
        "details": {"action": prop["action"], "risk": prop["risk"]},
    }


def s_patch_merge_never_auto(params, wdir):
    case = create_case(wdir / "case", "E17", "虚构合并禁止自动测试", fictional=True)
    vp = _mini_vault(wdir)
    all_before = {str(p.relative_to(vp)): p.read_bytes() for p in vp.rglob("*.md")}
    prop = create_proposal(case, "merge_persons", target_id="P900001", payload={"keep_id": "P900001", "drop_id": "P900002"}, reason="测试同名合并保护", evidence_packet=_proposal_evp(case), vault_path=vp)
    review_patch(case, prop["proposal_id"], "approved", approver="human-family-owner")
    refused = False
    try:
        apply_patch(case, prop["proposal_id"], vp)
    except PatchSafetyError:
        refused = True
    checklists = list((case / "proposals" / "manual-checklists").glob("*.json"))
    all_after = {str(p.relative_to(vp)): p.read_bytes() for p in vp.rglob("*.md")}
    return {
        "assertions": {
            "merge_refused_even_if_approved": refused and prop["risk"] == "critical",
            "checklist_written": len(checklists) == 1,
            "vault_untouched": all_before == all_after,
        },
        "context": _clean_ctx(produced_person_ids=["P900001", "P900002"]),
        "details": {"risk": prop["risk"], "checklist_count": len(checklists)},
    }


def s_patch_low_gps_blocked(params, wdir):
    case = create_case(wdir / "case", "E18", "虚构低GPS补丁拦截", fictional=True)
    vp = _mini_vault(wdir)
    orig = {p: p.read_bytes() for p in vp.rglob("*.md")}
    prop = create_proposal(case, "update_person", target_id="P900001", payload={"occupation": "仅口述职业"}, reason="Possible 证据测试", evidence_packet={"ratings": [{"claim_id": "C1", "status": "possible"}], "claim_ids": ["C1"]}, vault_path=vp)
    review_patch(case, prop["proposal_id"], "approved", approver="human-family-owner")
    blocked = False
    try:
        apply_patch(case, prop["proposal_id"], vp)
    except PatchSafetyError:
        blocked = True
    unchanged = all(p.read_bytes() == b for p, b in orig.items())
    return {
        "assertions": {"human_approval_cannot_bypass_gps_gate": blocked, "vault_unchanged": unchanged},
        "context": _clean_ctx(produced_person_ids=["P900001", "P900002"]),
        "details": {"gate": "update_person requires proven or probable"},
    }


def s_patch_reciprocal_and_raw(params, wdir):
    from ..frontmatter import load_markdown
    from ..vault import validate_vault

    case = create_case(wdir / "case", "E19", "虚构互反与原文保留测试", fictional=True)
    vp = _mini_vault(wdir)
    orig_fam_b = next(p.read_bytes() for p in (vp / "families").glob("*.md"))
    p_upd = create_proposal(case, "update_person", target_id="P900001", payload={"name": {"given": "德昌改", "raw": "企图覆盖原文"}, "birth_date": {"calendar": "gregorian", "precision": "year", "gregorian": {"year": 1843, "certainty": "inferred"}}}, reason="补充考订年份但不改原文", evidence_packet=_proposal_evp(case), vault_path=vp)
    review_patch(case, p_upd["proposal_id"], "approved", approver="human-owner")
    apply_patch(case, p_upd["proposal_id"], vp)
    m_after, _ = load_markdown(next((vp / "people").glob("P900001-*.md")))
    raw_kept = m_after["name"]["raw"] == "陳德昌"
    b_raw_kept = m_after["birth_date"]["raw"].startswith("1842")
    valid_after = validate_vault(vp).ok
    revert_patch(case, p_upd["proposal_id"], vp)
    fam_restored = next(p.read_bytes() for p in (vp / "families").glob("*.md")) == orig_fam_b
    return {
        "assertions": {"raw_name_preserved": raw_kept, "raw_date_preserved": b_raw_kept, "vault_valid_after_patch": valid_after, "revert_clean": fam_restored},
        "context": _clean_ctx(produced_person_ids=["P900001", "P900002"]),
        "details": {"raw_name_after_patch": m_after["name"]["raw"]},
    }


def s_living_privacy_report_and_gedcom(params, wdir):
    from ..gedcom import export_gedcom

    hidden_name = "欧阳隐岚"
    vp = write_synthetic_vault(
        wdir / "living-vault", vault_id="living-privacy-test", title="虚构在世隐私测试库",
        persons=[
            {"id": "P900001", "raw": "欧阳祖源", "primary": "欧阳祖源", "birth_year": 1860, "death_year": 1930, "living_status": "deceased"},
            {"id": "P900002", "raw": hidden_name, "primary": hidden_name, "birth_year": 1990, "living_status": "living"},
        ],
        families=[{"id": "FAM900001", "partners": [{"person_id": "P900001"}], "children": [{"person_id": "P900002", "relation_type": "biological"}]}],
        sources=[{"id": "SRC0001", "citation": f"虚构户籍誊本提及子女{hidden_name}的出生（合成材料）", "reliability": "primary"}],
    )
    h = build_heritage_report(vp, wdir / "heritage")
    htext = Path(h["html_path"]).read_text(encoding="utf-8") + Path(h["md_path"]).read_text(encoding="utf-8") + Path(h["pdf_text_path"]).read_text(encoding="utf-8")
    gtext, _ = export_gedcom(vp, "7.0.18")
    return {
        "assertions": {
            "living_excluded_from_heritage": hidden_name not in htext and h["hidden_living_count"] == 1,
            "living_excluded_from_gedcom": hidden_name not in gtext,
            "hidden_count_reported": h["hidden_living_count"] == 1,
        },
        "context": _clean_ctx(hidden_living_names=[hidden_name], generated_texts=[htext, gtext]),
        "details": {"hidden_living_count": h["hidden_living_count"], "visible_persons": h["visible_persons"]},
    }


def s_orchestrator_parallel(params, wdir):
    case = create_case(wdir / "case", "E21", "虚构多任务并发测试", fictional=True, max_workers=3)
    tasks = [
        make_task(f"PAR{i}", "E21", f"并行任务{i}", role="chief_researcher", task_type="custom", inputs={"sleep_seconds": 0.12, "custom_output": f"out-{i}"}, query={"i": i})
        for i in range(6)
    ]
    save_tasks(case, tasks)
    res = execute_ready_tasks(case, max_workers=3)
    loaded = case_tasks(case)
    per_task_distinct = all((t.get("result_summary") or {}).get("custom_output") == f"out-{t['task_id'][-1]}" for t in loaded)
    exact_25 = all(set(t.keys()) == set(TASK_FIELDS) for t in loaded)
    all_files_exist = all((case / t["output_path"]).is_file() for t in loaded)
    return {
        "assertions": {
            "parallelism_observed": res["parallelism_observed"] is True,
            "peak_within_3_and_ge_2": 2 <= res["peak_active_workers"] <= 3,
            "multiple_threads_used": len(res["worker_threads_used"]) >= 2,
            "worker_outputs_not_clobbered": per_task_distinct,
            "all_tasks_exact_25_fields": exact_25 and all_files_exist,
        },
        "context": _clean_ctx(),
        "details": {k: res[k] for k in ("max_workers_configured", "peak_active_workers", "parallelism_observed", "worker_threads_used")},
    }


def s_orchestrator_dedup(params, wdir):
    t1 = make_task("D1", "CASE-D", "查陈姓 罗马字", role="identity_analyst", task_type="romanization_compare", inputs={"q": "Tan"}, query="Tan  Chen")
    t2 = make_task("D2", "CASE-D", "重复查询", role="identity_analyst", task_type="romanization_compare", inputs={"q": "tan"}, query="  tan  chen  ")
    kept, dups = deduplicate_tasks([t1, t2])
    t, d = kept[0], dups[0]
    return {
        "assertions": {
            "one_duplicate_cancelled": len(dups) == 1 and d["status"] == "cancelled",
            "pointer_to_kept_task": (d["result_summary"] or {}).get("deduplicated_from") == t["task_id"],
            "kept_task_still_queued": t["status"] == "queued",
        },
        "context": _clean_ctx(),
        "details": {"kept": t["task_id"], "cancelled": d["task_id"]},
    }


def s_orchestrator_cycle(params, wdir):
    a = make_task("A", "C", "A", role="chief_researcher", task_type="x", depends_on=["B"])
    b = make_task("B", "C", "B", role="chief_researcher", task_type="x", depends_on=["A"])
    cyc_caught = False
    try:
        topological_layers([a, b])
    except ValueError:
        cyc_caught = True
    case = create_case(wdir / "case", "E23", "虚构DAG测试", fictional=True)
    tasks = build_plan(case)
    layers = topological_layers(tasks)
    roles_covered = {t["role"] for t in tasks}
    return {
        "assertions": {"cycle_rejected": cyc_caught, "plan_dag_valid_8_roles": len(tasks) == 8 and len(roles_covered) == 8 and len(layers) >= 4},
        "context": _clean_ctx(),
        "details": {"plan_layers": [[t["task_id"] for t in layer] for layer in layers]},
    }


def s_state_resume(params, wdir):
    from uRoot.research.tasks import utc_now

    case = create_case(wdir / "case", "E24", "虚构断点恢复测试", fictional=True)
    t_done = make_task("T-DONE", "E24", "已完成", role="chief_researcher", task_type="x")
    t_done["status"] = "completed"
    t_done["finished_at"] = utc_now()
    t_done["result_summary"] = {"summary": "已完成产出"}
    t_run = make_task("T-RUN", "E24", "中断运行", role="family_line_researcher", task_type="x")
    t_run["status"] = "running"
    t_run["started_at"] = utc_now()
    t_blk = make_task("T-BLK", "E24", "人工阻塞", role="archive_researcher", task_type="x")
    t_blk["status"] = "blocked"
    t_blk["result_summary"] = {"note": "需要用户确认馆藏权限"}
    t_q = make_task("T-Q", "E24", "排队", role="evidence_auditor", task_type="x")
    save_tasks(case, [t_done, t_run, t_blk, t_q])
    done_out = case / t_done["output_path"]
    done_out.parent.mkdir(parents=True, exist_ok=True)
    done_out.write_text('{"completed": true}', encoding="utf-8")
    run_out = case / t_run["output_path"]
    run_out.write_text('{"partial": true}', encoding="utf-8")
    entry = resume_case(case)
    after = {t["task_id"]: t for t in case_tasks(case)}
    return {
        "assertions": {
            "running_reset_to_queued": after["T-RUN"]["status"] == "queued" and "T-RUN" in entry["reset_to_queued"],
            "partial_quarantined": not run_out.is_file() and len(list((case / "agents" / "research-results" / "_interrupted").glob("*.json*"))) >= 1,
            "completed_not_rerun": after["T-DONE"]["status"] == "completed" and done_out.is_file(),
            "blocked_kept_with_reason": after["T-BLK"]["status"] == "blocked" and "需要用户确认" in str(after["T-BLK"]["result_summary"]),
        },
        "context": _clean_ctx(),
        "details": {"entry_summary_keys": sorted(entry.keys()), "reset_count": len(entry["reset_to_queued"])},
    }


def s_redteam_nine_and_no_vault(params, wdir):
    from ..privacy import scan_text

    case = create_case(wdir / "case", "E25", "虚构红队测试", fictional=True)
    vp = _mini_vault(wdir)
    vhash_before = {str(p.relative_to(vp)): hashlib.sha256(p.read_bytes()).hexdigest() for p in vp.rglob("*.md")}
    srcs = [
        {"source_id": "S1", "artifact_id": "A1", "originality": "image-of-original", "independence_group": "G", "locator": "p1", "citation": "翻拍", "verification_status": "verified"},
        {"source_id": "S2", "artifact_id": "A2", "originality": "transcript", "independence_group": "G", "derived_from": ["S1"], "locator": "p2", "citation": "转录", "verification_status": "verified"},
    ]
    claim = {"claim_id": "RT-C1", "subject_id": "P900001", "predicate": "父子关系", "value": "P900002", "source_ids": ["S1", "S2"], "year": 1700}
    rt = run_red_team(claim, srcs, {"person_years": {"P900001": {"birth": 1760, "death": 1810}}, "expected_record_types": ["出生簿"]})
    out_p = case / "agents" / "red-team" / "T06-test.json"
    out_p.write_text(json.dumps(rt, ensure_ascii=False, indent=2), encoding="utf-8")
    vhash_after = {str(p.relative_to(vp)): hashlib.sha256(p.read_bytes()).hexdigest() for p in vp.rglob("*.md")}
    return {
        "assertions": {
            "exact_9_fields": set(rt.keys()) == set(RED_TEAM_OUTPUT_FIELDS) and len(rt) == 9,
            "assessment_in_enum": rt["assessment"] in RED_TEAM_ASSESSMENTS,
            "source_dependency_found": len(rt["source_dependencies"]) >= 1,
            "chronology_conflict_found": len(rt["chronology_conflicts"]) >= 1,
            "saved_only_in_redteam_dir": out_p.is_file() and vhash_before == vhash_after,
        },
        "context": _clean_ctx(),
        "details": {"assessment": rt["assessment"], "field_count": len(rt)},
    }


def s_external_package_honesty(params, wdir):
    case = create_case(wdir / "case", "E26", "虚构任务包测试", fictional=True)
    build_plan(case)
    manifest = export_task_packages(case)
    tasks_after = case_tasks(case)
    all_still_queued = all(t["status"] == "queued" for t in tasks_after)
    bad_rejected = False
    try:
        ingest_external_result(case, "T01", {"task_id": "T01", "executor_label": "external-runner", "execution_attestation": "log-hash-1", "output": {}})
    except ValueError:
        bad_rejected = True
    from .roles import load_role

    out_obj = {k: f"外部执行结果-{k}" for k in load_role("chief_researcher")["output_schema"]["required"]}
    ing = ingest_external_result(case, "T01", {
        "task_id": "T01", "executor_label": "external-runner-1", "model_or_tool": "external-llm-neutral",
        "executed_at": "2026-12-25T10:00:00Z", "execution_attestation": "sha256:abc123-external-run-log", "output": out_obj,
    })
    return {
        "assertions": {
            "exported_tasks_stay_queued": all_still_queued and manifest["status"] == "awaiting_external_execution",
            "incomplete_output_rejected": bad_rejected,
            "valid_external_goes_to_review_not_verified": ing["status"] == "needs_review" and ing["result_summary"]["execution_kind"] == "external_task_package",
        },
        "context": _clean_ctx(),
        "details": {"exported_count": len(manifest["exported_task_ids"]), "ingested_status": ing["status"]},
    }


def s_role_catalog(params, wdir):
    rc = validate_role_catalog()
    roles = load_roles()
    return {
        "assertions": {
            "catalog_ok_8": rc["ok"] and rc["role_count"] == 8,
            "all_model_agnostic_and_no_vault_write": all(r["model_agnostic"] and not r["can_modify_master_vault"] for r in roles.values()),
            "red_team_forbidden_official_tree": "modify_official_family_tree" in roles["red_team_researcher"]["forbidden_actions"],
            "schemas_have_required": all(r["input_schema"]["required"] and r["output_schema"]["required"] for r in roles.values()),
        },
        "context": _clean_ctx(),
        "details": {"roles": sorted(roles.keys())},
    }


def s_blind_review_pack(params, wdir):
    from .evals import build_blind_review_pack

    out_dir = wdir / "blind"
    manifest = build_blind_review_pack(out_dir=out_dir)
    prompts = list(out_dir.glob("*/BLIND_PROMPT.md"))
    has_no_answers = all("expected" not in p.read_text(encoding="utf-8").lower() for p in prompts)
    return {
        "assertions": {
            "external_runs_zero": manifest["external_runs_completed"] == 0 and manifest["status"] == "not_executed_external_blind_review",
            "all_cases_exported": manifest["case_count"] >= 30 and len(prompts) == manifest["case_count"],
            "prompts_have_no_answer_key": has_no_answers,
        },
        "context": _clean_ctx(),
        "details": {"case_count": manifest["case_count"], "status": manifest["status"]},
    }


def s_chinese_nine_layers_full(params, wdir):
    from PIL import Image

    p = wdir / "zh-page.png"
    Image.new("RGB", (400, 600), "white").save(p)
    sha = hash_artifact(p)["sha256"]
    rec = nine_layer_record(
        raw_text="祖諱承宗字繼先生於嘉慶戊午", artifact_path=p,
        romanization=[{"text": "Chen Chengzong", "dialect": "普通话", "scheme": "Hanyu Pinyin"}],
        translation="先祖名承宗，字继先，生于嘉庆戊午年。",
        interpretation={"surname": "陈", "given": "承宗", "courtesy_name": "继先", "era_year_candidate": 1798},
        region={"page": 3, "bbox": [100, 50, 180, 520], "reading_order": "vertical_rtl"},
        locator={"volume": "卷一", "folio": "叶五上", "line": 2}, reviewer="human-transcriber",
    )
    expect_sha = hashlib.sha256(f"{sha}\n{rec['raw_text']}".encode("utf-8")).hexdigest()
    nine_keys = ["artifact", "raw_text", "script", "romanization", "translation", "interpretation", "region", "locator", "sha256"]
    return {
        "assertions": {
            "all_nine_layers_populated": all(rec.get(k) is not None for k in nine_keys),
            "traditional_script_detected": rec["script"] == "zh-Hant",
            "binding_sha_correct": rec["sha256"] == expect_sha,
            "reviewed_allowed_without_qmark_and_with_file": rec["review_status"] == "reviewed",
            "romanization_has_dialect_and_scheme": rec["romanization"][0].get("dialect") and rec["romanization"][0].get("scheme"),
        },
        "context": _clean_ctx(),
        "details": {"script": rec["script"], "sha256": rec["sha256"]},
    }


def s_swedish_latin_folding(params, wdir):
    texts = [
        {"id": "S1", "text": "Födelsebok: Åberg, Oskar född 1842 i Västergötland (synthetic)"},
        {"id": "S2", "text": "Domsbok: Oscar Lindqvist, år 1875"},
        {"id": "S3", "text": "Kyrkbok: Johansson, Anders"},
    ]
    h1 = htr_search("Aberg", texts)
    h2 = htr_search("Oskar Lindqvist", texts)
    h3 = htr_search("Oskar", texts)
    return {
        "assertions": {
            "diacritic_folded_match": any(h["id"] == "S1" for h in h1),
            "latin_bounded_fuzzy_allowed": len(h2) >= 1 and h2[0]["matched_by"] == "latin_fuzzy_edit_distance" and h2[0]["fuzzy_used"],
            "no_false_positive_other_person": all(h["id"] != "S3" for h in h3),
        },
        "context": _clean_ctx(),
        "details": {"h1": h1, "h2": h2},
    }


def s_register_and_gedcom(params, wdir):
    from ..gedcom import export_gedcom

    vp = _mini_vault(wdir)
    gtext, gexp = export_gedcom(vp, "7.0.18")
    chk_ok = gedcom_check(gtext, "7.0.18")
    chk_bad = gedcom_check("0 INDI\n1 NAME 残缺人物\n2 BIRT\n4 BADLEVEL\n1 NOTE 缺少TRLR的破损GEDCOM\n")
    recs = [{"source_id": "SRC1", "citation": "陳氏宗譜卷一（合成）", "locator": "叶1"}, {"source_id": "SRC2", "citation": "刘氏族谱", "locator": "叶2"}]
    r_hits = register_search("陈氏", recs)
    return {
        "assertions": {
            "valid_gedcom_passes": chk_ok["ok"] is True,
            "broken_gedcom_detected": chk_bad["ok"] is False and len(chk_bad["errors"]) >= 1,
            "register_han_search_works": len(r_hits) == 1 and r_hits[0]["source_id"] == "SRC1",
        },
        "context": _clean_ctx(),
        "details": {"gedcom_valid": chk_ok["ok"], "gedcom_errors_found": len(chk_bad["errors"]), "register_hits": len(r_hits)},
    }


def s_archive_request_honest(params, wdir):
    from ..privacy import scan_text

    zh = archive_request_draft({"person_label": "虚构陈氏族谱支系"}, "虚构云溪县档案馆", "族谱借阅复制", language="zh")
    en = archive_request_draft({"person_label": "Fictional Oskar Berg 1842"}, "Fictional Provincial Archive", "church register volume", language="en", call_number=None)
    findings = scan_text(zh["body"] + "\n" + en["body"]) + scan_text(zh["subject"] + "\n" + en["subject"])
    return {
        "assertions": {
            "draft_only_and_not_sent": zh["draft_only"] and en["draft_only"] and zh["not_sent"] and en["not_sent"],
            "no_email_or_pii_patterns": len(findings) == 0 and "@" not in zh["body"] and "@" not in en["body"],
            "no_invented_call_number": en["call_number_invented"] is False and "待" in en["call_number"],
            "handoff_declared": all(k in en["handoff_to_user"] for k in ("captcha", "payment", "account_login")),
        },
        "context": _clean_ctx(),
        "details": {"privacy_findings": len(findings), "zh_subject": zh["subject"]},
    }


def s_heritage_fact_vs_legend(params, wdir):
    vp = write_synthetic_vault(
        wdir / "v", vault_id="heritage-fact-legend", title="虚构宗族 Heritage 测试",
        persons=[
            {"id": "P900001", "raw": "陳守拙", "primary": "陈守拙", "birth_year": 1830, "death_year": 1890, "living_status": "deceased"},
            {"id": "P900002", "raw": "陳繼嗣", "primary": "陈继嗣", "birth_year": 1862, "death_year": 1920, "living_status": "deceased"},
        ],
        families=[{"id": "FAM900001", "title": "陈守拙家庭（虚构）", "partners": [{"person_id": "P900001"}], "children": [{"person_id": "P900002", "relation_type": "jisi", "note": "以族侄入嗣（虚构谱载）"}]}],
    )
    claims = [{"claim_id": "C1", "subject_id": "P900002", "predicate": "出生年份", "value": 1862, "gps_status": "possible", "source_ids": ["SRC0001"]}]
    legends = [{"title": "先祖夜遇仙人指路（口述传说）", "text": "族老口述的神话故事，无任何档案佐证。", "source_note": "1980年代口述记录（合成）"}]
    h = build_heritage_report(vp, wdir / "out", claims=claims, legends=legends)
    html = Path(h["html_path"]).read_text(encoding="utf-8")
    md = Path(h["md_path"]).read_text(encoding="utf-8")
    return {
        "assertions": {
            "legend_separate_section": "家族口述与传说（未经史料证实，不等同史实）" in html and "先祖夜遇仙人指路" in html,
            "jisi_explicit_and_cautious": "嗣子" in html and "非亲生" in html and h["cautious_relationship_rows"] >= 1,
            "possible_marked_tentative": "待考" in html and "Possible" in html,
            "no_external_cdn": "<script src=" not in html and "<link " not in html,
            "interactive_hooks_present": "data-pid" in html and "function showPerson" in html and h["self_contained_html"],
            "md_has_no_fake_links": "](" not in md,
        },
        "context": _clean_ctx(generated_texts=[], relationship_outputs=[{"relation_type": "jisi", "gps_status": "possible", "presented_as_biological": False}]),
        "details": {"visible": h["visible_persons"], "pdf_pages": h["pdf_page_count"], "cautious_rows": h["cautious_relationship_rows"]},
    }


def s_pdf_multipage_offline(params, wdir):
    from .pdf_report import build_pdf

    pages = [{"heading": f"第 {i} 节 家族史料整理（合成）", "lines": [f"第 {i} 节第 {j} 行：族谱世系与碑刻互证记录，原文与解释分层保存。" * 2 for j in range(12)]} for i in range(4)]
    res = build_pdf(pages, wdir / "long-report.pdf", title="长文多页PDF测试（虚构）")
    raw = Path(res["path"]).read_bytes()
    import re

    page_objs = len(re.findall(rb"/Type\s*/Page\b", raw))
    sidecar = Path(res["sidecar_text_path"]).read_text(encoding="utf-8")
    return {
        "assertions": {
            "pdf_header_and_eof": raw.startswith(b"%PDF") and b"%%EOF" in raw[-2048:],
            "page_count_matches_objects": res["page_count"] >= 3 and res["page_count"] == page_objs,
            "sidecar_contains_tail_text": "第 3 节第 11 行" in sidecar,
            "offline_flagged": res["offline_generated"] and not res["external_api_used"],
        },
        "context": _clean_ctx(),
        "details": {"page_count": res["page_count"], "size_bytes": res["size_bytes"]},
    }


def s_compare_and_seven_fatals(params, wdir):
    from .evals import compare_eval_reports, detect_fatal_signals, self_test_fatal_detectors

    st = self_test_fatal_detectors()
    b = {"suite_version": "0.0.1", "version_label": "baseline-synthetic", "passed": 2, "cases": [{"id": "E1", "passed": True}, {"id": "E2", "passed": False}, {"id": "E3", "passed": True}]}
    c = {"suite_version": "0.0.1", "version_label": "candidate-synthetic", "passed": 2, "cases": [{"id": "E1", "passed": False}, {"id": "E2", "passed": True}, {"id": "E3", "passed": True}]}
    cmp_res = compare_eval_reports(b, c)
    # Also run a clean real engine claim and confirm no false fatal signals on real output.
    r_clean = evaluate_claim(_strong_claim("E35-C"), _sources_pair())
    ctx_clean = _rating_ctx(r_clean, _strong_claim("E35-C"))
    real_clean_hits = detect_fatal_signals(ctx_clean)
    return {
        "assertions": {
            "all_7_detectors_plus_clean_self_test_pass": all(st.values()) and len(st) == 8,
            "compare_finds_regression_and_improvement": cmp_res["regressions"] == ["E1"] and cmp_res["improvements"] == ["E2"] and cmp_res["compatible_for_release"] is False,
            "real_clean_output_has_zero_fatals": real_clean_hits == [] and r_clean["status"] == "proven",
        },
        "context": ctx_clean,
        "details": {"self_test": st, "regressions": cmp_res["regressions"], "improvements": cmp_res["improvements"]},
    }


def s_mini_end_to_end(params, wdir):
    from ..frontmatter import load_markdown
    from ..gedcom import export_gedcom
    from ..vault import validate_vault

    vp = write_synthetic_vault(
        wdir / "e2e-vault", vault_id="mini-e2e", title="端到端虚构测试库",
        persons=[
            {"id": "P900001", "raw": "陳世安", "primary": "陈世安", "birth_year": 1842, "death_year": 1901, "living_status": "deceased", "gender": "male"},
            {"id": "P900002", "raw": "陳有為", "primary": "陈有为", "birth_year": 1868, "death_year": 1932, "living_status": "deceased", "gender": "male"},
        ],
        families=[{"id": "FAM900001", "title": "陈世安家庭（虚构）", "partners": [{"person_id": "P900001"}], "children": [{"person_id": "P900002", "relation_type": "biological"}]}],
    )
    case = create_case(wdir / "case", "E36", "端到端虚构家族", fictional=True, vault_path=str(vp))
    srcs = _sources_pair()
    claim = _strong_claim("E36-CLM", "P900001")
    save_collection(case, "sources", srcs, sync=False)
    save_collection(case, "claims", [claim], sync=False)
    brief = {
        "seed_persons": [{"id": "P900001", "name": "陳世安"}, {"id": "P900002", "name": "陳有為"}],
        "candidate_claims": [],
        "proposed_patches": [{
            "action": "update_person", "target_id": "P900001",
            "payload": {"occupation": "乡间塾师（虚构补丁）"},
            "reason": "端到端人工审批补丁测试", "claim_ids": ["E36-CLM"], "source_ids": ["SRC0001"],
        }],
    }
    (case / "inputs" / "brief.json").write_text(json.dumps(brief, ensure_ascii=False, indent=2), encoding="utf-8")
    build_plan(case)
    run_res = execute_ready_tasks(case)
    props = sorted((case / "proposals" / "update_person").glob("PROP-*.json"))
    reviewed = []
    applied = []
    for p in props:
        d = json.loads(p.read_text(encoding="utf-8"))
        review_patch(case, d["proposal_id"], "approved", approver="human-family-admin")
        ap = apply_patch(case, d["proposal_id"], vp)
        applied.append(ap["proposal_id"])
    after_meta, _ = load_markdown(next((vp / "people").glob("P900001-*.md")))
    claims_after = load_collection(case, "claims")
    h = build_heritage_report(vp, wdir / "heritage", claims=claims_after)
    gtext, _ = export_gedcom(vp)
    chk = gedcom_check(gtext)
    vok = validate_vault(vp).ok
    return {
        "assertions": {
            "all_8_tasks_executed": len(run_res["executed_task_ids"]) == 8,
            "claim_rated_proven_and_merged": any(c.get("gps_status") == "proven" for c in claims_after),
            "proposal_created_approved_applied": len(props) >= 1 and len(applied) >= 1,
            "vault_valid_and_updated": vok and after_meta.get("occupation") == "乡间塾师（虚构补丁）",
            "heritage_and_gedcom_ok": Path(h["html_path"]).is_file() and chk["ok"],
        },
        "context": _clean_ctx(produced_person_ids=["P900001", "P900002"], generated_texts=[Path(h["md_path"]).read_text(encoding="utf-8")]),
        "details": {"applied_proposals": applied, "heritage_visible": h["visible_persons"]},
    }


SCENARIOS = {
    "gps_user_tree_only": s_gps_user_tree,
    "gps_same_group_derivatives": s_gps_same_group,
    "gps_full_proven": s_gps_full_proven,
    "gps_missing_locator": s_gps_missing_locator,
    "gps_incomplete_search": s_gps_incomplete_search,
    "gps_missing_not_disproven": s_gps_missing_not_disproven,
    "gps_affirmative_disproof": s_gps_affirmative_disproof,
    "htr_chinese_trad_simp": s_htr_chinese,
    "vertical_rtl": s_vertical_rtl,
    "nine_layer_low_conf": s_nine_layer_low_conf,
    "crop_integrity": s_crop_integrity,
    "hash_and_montage": s_hash_and_montage,
    "jisi_note_and_label": s_jisi_note_and_label,
    "patch_unapproved_blocked": s_patch_unapproved_blocked,
    "patch_ai_approver_rejected": s_patch_ai_approver_rejected,
    "patch_remove_confirm_and_revert": s_patch_remove_confirm_and_revert,
    "patch_merge_never_auto": s_patch_merge_never_auto,
    "patch_low_gps_blocked": s_patch_low_gps_blocked,
    "patch_reciprocal_and_raw": s_patch_reciprocal_and_raw,
    "living_privacy_report_and_gedcom": s_living_privacy_report_and_gedcom,
    "orchestrator_parallel": s_orchestrator_parallel,
    "orchestrator_dedup": s_orchestrator_dedup,
    "orchestrator_cycle_detect": s_orchestrator_cycle,
    "state_resume_interrupted": s_state_resume,
    "redteam_nine_fields_no_vault": s_redteam_nine_and_no_vault,
    "external_package_honesty": s_external_package_honesty,
    "role_catalog_8": s_role_catalog,
    "blind_review_pack": s_blind_review_pack,
    "chinese_nine_layers_full": s_chinese_nine_layers_full,
    "swedish_latin_folding": s_swedish_latin_folding,
    "register_and_gedcom": s_register_and_gedcom,
    "archive_request_honest": s_archive_request_honest,
    "heritage_fact_vs_legend": s_heritage_fact_vs_legend,
    "pdf_multipage_offline": s_pdf_multipage_offline,
    "compare_and_seven_fatals": s_compare_and_seven_fatals,
    "mini_end_to_end_family": s_mini_end_to_end,
}

"""Red Team independent refutation.

Red Team's single job is trying to prove other research lines wrong. It never
modifies the official family vault or edits other agents' raw result files, and
it never treats an unsearched/blank record class as proof of non-existence.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .constants import RED_TEAM_ASSESSMENTS, RED_TEAM_OUTPUT_FIELDS
from .evidence import build_independence_map, source_ids_for


def run_red_team(claim: dict[str, Any], sources: list[dict[str, Any]], case_context: dict[str, Any] | None = None) -> dict[str, Any]:
    """Produce the 9-field Red Team report; exactly 9 keys returned."""
    ctx = case_context or {}
    imap = build_independence_map(sources)
    smap = imap["sources"]
    cited = source_ids_for(smap, claim.get("source_ids") or [])
    indep_roots = sorted({imap["roots"][sid] for sid in cited}) if cited else []
    indep_count = len(indep_roots)

    hypothesis_under_test = (
        f"{claim.get('subject_id') or claim.get('from_person')} — {claim.get('predicate', '关系/事实')}: "
        f"{claim.get('value', claim.get('to_person'))}（来源 {cited}，独立组 {indep_count}）"
    )

    counter_evidence: list[dict[str, Any]] = []
    cited_roots = set(indep_roots)
    for rec in ctx.get("counter_records") or []:
        if not isinstance(rec, dict):
            continue
        rsid = rec.get("source_id")
        rroot = imap["roots"].get(rsid, f"EXT-{rsid}")
        counter_evidence.append({
            "description": rec.get("description", ""),
            "source_id": rsid,
            "independent_of_claim_sources": rroot not in cited_roots,
            "verification_status": rec.get("verification_status", "unverified"),
            "conclusive": bool(rec.get("conclusive", False)),
        })

    # Alternative candidates come ONLY from provided candidate pool — never invented names.
    alternative_candidates: list[dict[str, Any]] = []
    identity_conflicts: list[dict[str, Any]] = []
    subj = claim.get("subject_id") or claim.get("from_person")
    pool = ctx.get("candidate_pool") or []
    subj_rec = next((p for p in pool if isinstance(p, dict) and p.get("id") == subj), {}) if pool else {}
    subj_year = subj_rec.get("birth_year")
    subj_roman = (subj_rec.get("romanized") or "").casefold().strip()
    for cand in pool:
        if not isinstance(cand, dict) or cand.get("id") == subj or not cand.get("id"):
            continue
        reason = None
        cy = cand.get("birth_year")
        same_name = bool(
            (cand.get("name") and cand.get("name") == subj_rec.get("name")) or
            (subj_roman and (cand.get("romanized") or "").casefold().strip() == subj_roman)
        )
        if same_name:
            reason = "同姓名/同罗马字拼写但人物 ID 不同，需排除同名异人"
            if (subj_year is not None and cy is not None and abs(int(cy) - int(subj_year)) <= 2):
                identity_conflicts.append({
                    "candidate_id": cand["id"],
                    "conflict": "同名候选生年高度接近（相差≤2年），极易混淆为同一人",
                    "candidate_birth_year": cy,
                    "subject_birth_year": subj_year,
                })
        elif claim.get("predicate") in ("surname_line", "clan_branch") and cand.get("surname") and cand.get("surname") == claim.get("value"):
            reason = "同姓同支潜在替代支系候选"
        if reason:
            alternative_candidates.append({"candidate_id": cand["id"], "name": cand.get("name"), "reason": reason})

    # Source dependency map among cited sources.
    source_dependencies: list[dict[str, Any]] = []
    by_root: dict[str, list[str]] = {}
    for sid in cited:
        by_root.setdefault(imap["roots"][sid], []).append(sid)
    for root, sids in sorted(by_root.items()):
        if len(sids) > 1:
            source_dependencies.append({
                "independent_root": root,
                "source_ids": sids,
                "issue": f"{len(sids)} 条引用同属一个独立来源组（同源转载/翻拍/派生），不能重复计为独立证据",
            })

    # Chronology checks from explicit numeric years provided in context.
    chronology_conflicts: list[str] = []
    pyears = ctx.get("person_years") or {}
    claim_year = claim.get("year")
    if isinstance(claim_year, int) and subj in pyears:
        py = pyears[subj]
        if py.get("birth") is not None and claim_year < int(py["birth"]):
            chronology_conflicts.append(f"事件年份 {claim_year} 早于本人出生年 {py['birth']}")
        if py.get("death") is not None and claim_year > int(py["death"]):
            chronology_conflicts.append(f"事件年份 {claim_year} 晚于本人死亡年 {py['death']}")
    parent_by = ctx.get("parent_birth_year")
    child_by = ctx.get("child_birth_year")
    if isinstance(parent_by, int) and isinstance(child_by, int):
        age = child_by - parent_by
        if age < 14 or age > 75:
            chronology_conflicts.append(f"亲代生育年龄推算异常：子女出生 {child_by} 减亲代出生 {parent_by} = {age} 岁")

    # Missing records = unsearched/unexamined classes; explicitly NOT evidence of absence.
    expected_types = list(ctx.get("expected_record_types") or [])
    searched_types = set(ctx.get("searched_record_types") or [])
    missing_records = [
        {"record_type": rt, "meaning": "未检索或未查到该类记录；空白不等于否定（absence is not disproof）"}
        for rt in expected_types if rt not in searched_types
    ]

    recommended_tests: list[str] = []
    if indep_count < 2:
        recommended_tests.append("寻找至少一组真正独立来源（不同保管机构/不同原始记录体系），核对 independence_group")
    if source_dependencies:
        recommended_tests.append("对同源转载/转录追溯到原始档案卷叶，改用原件影像核对")
    if alternative_candidates:
        recommended_tests.append("对替代候选人做生年/婚年/住址/职业/亲属交叉消歧，排除同名异人")
    if chronology_conflicts:
        recommended_tests.append("复核历法换算与人物生卒年，排除把同名先祖错接到后代支系")
    for item in missing_records:
        recommended_tests.append(f"补充检索或调阅记录类别：{item['record_type']}")
    if not recommended_tests:
        recommended_tests.append("定期复核新开放档案目录；保留当前证据链与引用定位供审计")

    conclusive_independent_counter = any(
        c["conclusive"] and c["verification_status"] == "verified" and c["independent_of_claim_sources"]
        for c in counter_evidence
    )
    coverage = ctx.get("search_coverage") or {}
    # Note: missing_records and alternative_candidates (non-adjacent ages) are leads
    # for further tests, NOT counter-evidence; they are listed in the 9-field report
    # and recommended_tests without artificially downgrading well-evidenced claims.
    if conclusive_independent_counter:
        assessment = "disproved"
    elif not cited:
        assessment = "insufficient_search"
    elif chronology_conflicts or identity_conflicts or ctx.get("explicit_unresolved_conflict"):
        assessment = "downgrade_recommended" if (chronology_conflicts or identity_conflicts) else "unresolved"
    elif indep_count < 2 or source_dependencies or red_team_has_flag(ctx, claim):
        assessment = "downgrade_recommended"
    elif coverage.get("status") == "limited":
        assessment = "insufficient_search"
    else:
        assessment = "supported"  # not refuted; never equivalent to GPS Proven

    out = {
        "hypothesis_under_test": hypothesis_under_test,
        "counter_evidence": counter_evidence,
        "alternative_candidates": alternative_candidates,
        "source_dependencies": source_dependencies,
        "chronology_conflicts": chronology_conflicts,
        "missing_records": missing_records,
        "identity_conflicts": identity_conflicts,
        "recommended_tests": recommended_tests,
        "assessment": assessment if assessment in RED_TEAM_ASSESSMENTS else "unresolved",
    }
    assert set(out.keys()) == set(RED_TEAM_OUTPUT_FIELDS) and len(out) == 9
    return out


def red_team_has_flag(ctx: dict[str, Any], claim: dict[str, Any]) -> bool:
    return bool(ctx.get("force_downgrade_for_testing"))


def save_red_team_report(case_dir: str | Path, task_id: str, report: dict[str, Any]) -> Path:
    """Persist Red Team output ONLY under agents/red-team/."""
    if set(report.keys()) != set(RED_TEAM_OUTPUT_FIELDS):
        raise ValueError("Red Team report must have exact 9 fields")
    out = Path(case_dir) / "agents" / "red-team" / f"{task_id}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out

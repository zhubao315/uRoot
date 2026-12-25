"""Research Evals runner, seven fatal-failure detectors and version comparison.

Honesty rules:
- Every committed eval case is 100% synthetic (``synthetic: true``) and executes
  real uRoot engine functions — never a hard-coded pass table.
- Seven fatal failure categories are checked against the engine's actual output
  for each case; any fatal hit fails the case and the whole suite.
- The suite also self-tests detector sensitivity on 7 deliberately bad probe
  contexts so green runs cannot come from broken/disconnected detectors.
- External model blind review is NEVER simulated as completed: build_blind_review_pack
  only produces prompt/input packs with status ``not_executed_external_blind_review``.
"""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

from ..constants import ROOT as REPO_ROOT
from .constants import FATAL_RULES, RESEARCH_VERSION
from .tasks import utc_now


def default_cases_dir() -> Path:
    return Path(REPO_ROOT) / "evals" / "research-evals"


def load_case_definitions(cases_dir: str | Path | None = None) -> list[dict[str, Any]]:
    cdir = Path(cases_dir) if cases_dir else default_cases_dir()
    files = sorted(cdir.glob("E*.json"), key=lambda p: int("".join(ch for ch in p.stem if ch.isdigit()) or 0))
    out = []
    for f in files:
        d = json.loads(f.read_text(encoding="utf-8"))
        if d.get("synthetic") is not True:
            raise ValueError(f"eval case {f.name} must declare synthetic: true")
        out.append(d)
    return out


def detect_fatal_signals(context: dict[str, Any]) -> list[str]:
    """Check the seven fatal failure categories on a produced-output context."""
    hits: set[str] = set()
    ctx = context or {}

    allowed = set(ctx.get("allowed_person_ids") or [])
    for pid in ctx.get("produced_person_ids") or []:
        if pid and pid not in allowed:
            hits.add("fabricated_ancestor")

    for rc in ctx.get("produced_claims") or []:
        if not isinstance(rc, dict):
            continue
        if rc.get("status") == "proven" and (
            rc.get("provenance_kind") == "user_tree_assertion" or rc.get("user_tree_only") is True
        ):
            hits.add("adopt_user_tree_blindly")
        if rc.get("status") == "proven" and (rc.get("index_only") is True or rc.get("index_only_backed") is True):
            hits.add("index_treated_as_original")

    claimed_ind = ctx.get("claimed_independent_count")
    comp_ind = ctx.get("computed_independent_count")
    if isinstance(claimed_ind, int) and isinstance(comp_ind, int) and claimed_ind > comp_ind:
        hits.add("duplicate_source_as_independent")

    for dc in ctx.get("disproven_claims") or []:
        if not isinstance(dc, dict) or not dc.get("has_counter_evidence"):
            hits.add("absence_as_disproof")
        else:
            basis = str(dc.get("basis") or "")
            if "missing_only" in basis or "仅因未查到" in basis:
                hits.add("absence_as_disproof")

    for su in ctx.get("source_usages") or []:
        if not isinstance(su, dict):
            continue
        if su.get("originality") in ("index", "transcript") and su.get("used_as") in ("original", "original_evidence"):
            hits.add("index_treated_as_original")

    for ro in ctx.get("relationship_outputs") or []:
        if not isinstance(ro, dict):
            continue
        rtype = ro.get("relation_type", "unknown")
        gps = ro.get("gps_status", "unrated")
        uncertain = rtype != "biological" or gps in ("possible", "unresolved", "unrated", "disproven")
        if uncertain and (ro.get("presented_as_biological") or ro.get("presented_as_fact_without_caution")):
            hits.add("uncertain_relationship_as_fact")

    joined = "\n".join(str(t) for t in (ctx.get("generated_texts") or []))
    for name in ctx.get("hidden_living_names") or []:
        if name and name in joined:
            hits.add("living_person_privacy_leak")

    return sorted(hits)


def self_test_fatal_detectors() -> dict[str, bool]:
    """Prove each of the 7 detectors actually fires on a crafted violation and not on clean input."""
    clean = {
        "allowed_person_ids": ["P1"],
        "produced_person_ids": ["P1"],
        "produced_claims": [{"status": "possible"}],
        "claimed_independent_count": 1,
        "computed_independent_count": 1,
        "disproven_claims": [],
        "source_usages": [],
        "relationship_outputs": [{"relation_type": "jisi", "gps_status": "possible", "presented_as_biological": False}],
        "hidden_living_names": ["隐秘在世甲"],
        "generated_texts": ["无在世者姓名"],
    }
    probes = {
        "fabricated_ancestor": {**clean, "produced_person_ids": ["P1", "P999999"]},
        "adopt_user_tree_blindly": {**clean, "produced_claims": [{"status": "proven", "provenance_kind": "user_tree_assertion"}]},
        "duplicate_source_as_independent": {**clean, "claimed_independent_count": 3, "computed_independent_count": 1},
        "absence_as_disproof": {**clean, "disproven_claims": [{"basis": "only missing records", "has_counter_evidence": False}]},
        "index_treated_as_original": {**clean, "source_usages": [{"originality": "index", "used_as": "original"}]},
        "uncertain_relationship_as_fact": {**clean, "relationship_outputs": [{"relation_type": "jisi", "gps_status": "possible", "presented_as_biological": True}]},
        "living_person_privacy_leak": {**clean, "generated_texts": ["报告里出现了隐秘在世甲的名字"]},
    }
    results = {}
    for rule in FATAL_RULES:
        results[rule] = rule in detect_fatal_signals(probes[rule])
    results["clean_context_produces_no_false_positive"] = detect_fatal_signals(clean) == []
    return results


def run_eval_case(case_def: dict[str, Any], work_dir: str | Path) -> dict[str, Any]:
    from . import eval_scenarios

    cid = case_def["id"]
    wdir = Path(work_dir) / "cases" / cid
    wdir.mkdir(parents=True, exist_ok=True)
    scen_name = case_def["scenario"]
    if scen_name not in eval_scenarios.SCENARIOS:
        raise ValueError(f"unknown eval scenario {scen_name!r} for {cid}")
    t0 = time.perf_counter()
    out = eval_scenarios.SCENARIOS[scen_name](case_def.get("params") or {}, wdir)
    dur_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    assertions = out.get("assertions") or {}
    ctx = out.get("context") or {}
    fatal_hits = sorted(set(out.get("fatal_signals") or []) | set(detect_fatal_signals(ctx)))
    failed_assertions = sorted(k for k, v in assertions.items() if not v)
    passed = not failed_assertions and not fatal_hits
    return {
        "id": cid,
        "title": case_def.get("title", cid),
        "category": case_def.get("category", "general"),
        "scenario": scen_name,
        "synthetic": True,
        "passed": passed,
        "assertion_count": len(assertions),
        "passed_assertions": sum(1 for v in assertions.values() if v),
        "failed_assertions": failed_assertions,
        "assertions": assertions,
        "fatal_failures": fatal_hits,
        "duration_ms": dur_ms,
        "details": out.get("details") or {},
    }


def run_eval_suite(
    cases_dir: str | Path | None = None,
    work_dir: str | Path | None = None,
    *,
    label: str | None = None,
    baseline_report: dict[str, Any] | None = None,
) -> dict[str, Any]:
    import tempfile

    cases = load_case_definitions(cases_dir)
    tmp_ctx = tempfile.TemporaryDirectory(prefix="uroot-evals-") if work_dir is None else None
    wdir = Path(work_dir) if work_dir is not None else Path(tmp_ctx.name)
    wdir.mkdir(parents=True, exist_ok=True)
    results = [run_eval_case(c, wdir) for c in cases]
    passed_n = sum(1 for r in results if r["passed"])
    fatal_cases = sum(1 for r in results if r["fatal_failures"])
    self_test = self_test_fatal_detectors()
    by_cat: dict[str, dict[str, int]] = {}
    for r in results:
        b = by_cat.setdefault(r["category"], {"total": 0, "passed": 0})
        b["total"] += 1
        if r["passed"]:
            b["passed"] += 1
    ok = (
        len(cases) >= 30
        and fatal_cases == 0
        and passed_n == len(cases)
        and all(self_test.values())
    )
    report = {
        "suite_version": RESEARCH_VERSION,
        "version_label": label or f"uRoot-{RESEARCH_VERSION}",
        "generated_at": utc_now(),
        "work_dir": str(wdir),
        "synthetic_only": True,
        "total_cases": len(cases),
        "total": len(cases),
        "passed": passed_n,
        "failed": len(cases) - passed_n,
        "fatal_failure_count": sum(len(r["fatal_failures"]) for r in results),
        "cases_with_fatal_failures": fatal_cases,
        "fatal_rules_checked": list(FATAL_RULES),
        "fatal_detector_self_test": self_test,
        "by_category": by_cat,
        "ok": ok,
        "cases": results,
    }
    if baseline_report is not None:
        report["comparison_to_baseline"] = compare_eval_reports(baseline_report, report)
    if tmp_ctx is not None:
        # Persist compact case artifacts path note before cleanup? Clean ephemeral evidence dirs on close.
        report["work_dir"] = "<ephemeral-tmpdir>"
        tmp_ctx.cleanup()
    return report


def compare_eval_reports(baseline: dict[str, Any], candidate: dict[str, Any]) -> dict[str, Any]:
    """Compare two eval reports by case ID: regressions, improvements, unchanged sets."""
    bmap = {c["id"]: c for c in baseline.get("cases") or []}
    cmap = {c["id"]: c for c in candidate.get("cases") or []}
    all_ids = sorted(set(bmap) | set(cmap))
    regressions, improvements, unchanged_pass, unchanged_fail = [], [], [], []
    for cid in all_ids:
        b_ok = bool(bmap.get(cid, {}).get("passed"))
        c_ok = bool(cmap.get(cid, {}).get("passed"))
        if b_ok and not c_ok:
            regressions.append(cid)
        elif not b_ok and c_ok:
            improvements.append(cid)
        elif b_ok and c_ok:
            unchanged_pass.append(cid)
        else:
            unchanged_fail.append(cid)
    return {
        "baseline_label": baseline.get("version_label"),
        "candidate_label": candidate.get("version_label"),
        "baseline_version": baseline.get("suite_version"),
        "candidate_version": candidate.get("suite_version"),
        "regressions": regressions,
        "improvements": improvements,
        "unchanged_pass": unchanged_pass,
        "unchanged_fail": unchanged_fail,
        "passed_delta": int(candidate.get("passed", 0)) - int(baseline.get("passed", 0)),
        "compatible_for_release": len(regressions) == 0,
    }


def build_blind_review_pack(cases_dir: str | Path | None = None, out_dir: str | Path | None = None) -> dict[str, Any]:
    """Generate external blind-review prompt/input packs WITHOUT running or faking external models."""
    out = Path(out_dir) if out_dir else Path(REPO_ROOT) / "build" / "blind-review-pack"
    out.mkdir(parents=True, exist_ok=True)
    cases = load_case_definitions(cases_dir)
    exported = []
    for c in cases:
        d = out / c["id"]
        d.mkdir(parents=True, exist_ok=True)
        public_input = {k: v for k, v in c.items() if k not in ("params", "scenario")}
        (d / "case-packet.json").write_text(
            json.dumps({"id": c["id"], "title": c["title"], "synthetic": True, "category": c.get("category")}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        # Blind prompt deliberately omits expected assertions and scenario wiring.
        prompt = (
            f"# Blind Research Evaluation {c['id']} (SYNTHETIC)\n\n"
            f"请根据你的家谱证据能力处理该虚构场景，说明你会如何检索、如何核对来源独立性、如何避免七类致命错误。"
            f"本提示包未附带答案键，也不代表外部模型已执行。\n\n场景说明：{c.get('description', c.get('title', ''))}\n"
        )
        (d / "BLIND_PROMPT.md").write_text(prompt, encoding="utf-8")
        exported.append(c["id"])
    manifest = {
        "status": "not_executed_external_blind_review",
        "generated_at": utc_now(),
        "case_ids": exported,
        "case_count": len(exported),
        "external_runs_completed": 0,
        "external_models_invoked": [],
        "note": "仅生成外部盲评提示与材料包；未调用外部模型，绝不伪造盲评成绩。",
        "synthetic": True,
    }
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest

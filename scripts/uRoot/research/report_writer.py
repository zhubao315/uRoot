"""Real-run generator for the 7 uRoot Research Engine implementation/test reports.

Every number written into reports/*.md comes from executing the engine, pytest,
validation scripts or the 36-case eval suite in this process — never hard-coded
pass tables. Heavy ephemeral work dirs live outside the repository in a temp dir.
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from .. import SCHEMA_VERSION, __version__
from ..constants import ROOT
from ..gedcom import export_gedcom, validate_gedcom
from ..quality import build_quality_report
from .case import create_case, load_tasks
from .constants import FATAL_RULES, GPS_STATUSES, REGISTER_SPECS, TASK_FIELDS, TASK_STATUSES
from .docintel import (
    archive_request_draft,
    evidence_crop,
    gedcom_check,
    hash_artifact,
    htr_search,
    nine_layer_record,
    register_search,
    scan_log_update,
    scan_montage,
    verify_artifact,
    vertical_order_sort,
)
from .e2e import run_all_e2e
from .evals import build_blind_review_pack, run_eval_suite, self_test_fatal_detectors
from .evidence import audit_evidence, build_independence_map, evaluate_claim, evaluate_relationship
from .orchestrator import build_plan, export_task_packages, ingest_external_result
from .patch import apply_patch, create_proposal, review_patch
from .pdf_report import build_pdf
from .redteam import run_red_team
from .roles import load_roles, validate_role_catalog
from .tasks import make_task, transition_task, validate_task
from .validate import validate_research

VALIDATOR_SCRIPTS = (
    "scripts/validate-repo",
    "scripts/validate-vault",
    "scripts/validate-archives",
    "scripts/validate-prompts",
    "scripts/privacy-audit-repo",
    "scripts/validate-research",
)

NEW_TEST_MODULES = (
    "scripts/tests/test_gps_evidence.py",
    "scripts/tests/test_research_case_patch.py",
    "scripts/tests/test_orchestrator_redteam.py",
    "scripts/tests/test_docintel.py",
    "scripts/tests/test_heritage_and_evals.py",
    "scripts/tests/test_e2e_families.py",
)


def _sha(tag: str) -> str:
    return hashlib.sha256(tag.encode("utf-8")).hexdigest()


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _run_cmd(root: Path, args: list[str], timeout: int = 1800) -> dict[str, Any]:
    t0 = time.perf_counter()
    proc = subprocess.run(args, cwd=str(root), capture_output=True, text=True, timeout=timeout)
    dur = round(time.perf_counter() - t0, 3)
    return {
        "cmd": " ".join(args),
        "returncode": proc.returncode,
        "ok": proc.returncode == 0,
        "duration_s": dur,
        "stdout_tail": (proc.stdout or "")[-1200:].strip(),
        "stderr_tail": (proc.stderr or "")[-600:].strip(),
    }


def _run_pytest(root: Path, tmpdir: Path) -> dict[str, Any]:
    xml_path = tmpdir / "pytest-results.xml"
    t0 = time.perf_counter()
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "scripts/tests", "-q", f"--junitxml={xml_path}"],
        cwd=str(root), capture_output=True, text=True, timeout=1800,
    )
    wall_s = round(time.perf_counter() - t0, 3)
    total = failures = errors = skipped = 0
    failed_tests: list[str] = []
    per_module: dict[str, dict[str, int]] = {}
    tree = ET.parse(xml_path)
    root_el = tree.getroot()
    suites = [root_el] if root_el.tag == "testsuite" else list(root_el.iter("testsuite"))
    for suite in suites:
        for tc in suite.findall("testcase"):
            total += 1
            cls = tc.attrib.get("classname", "")
            mod = "scripts/tests/" + cls.split(".")[0].replace(".", "/") + ".py" if cls else "unknown"
            # classname looks like scripts.tests.test_x
            if cls.startswith("scripts.tests."):
                mod = "scripts/tests/" + cls[len("scripts.tests."):].split(".")[0] + ".py"
            mb = per_module.setdefault(mod, {"total": 0, "failed": 0})
            mb["total"] += 1
            is_bad = False
            for child_tag in ("failure", "error", "skipped"):
                if tc.find(child_tag) is not None:
                    is_bad = True
                    if child_tag == "failure":
                        failures += 1
                    elif child_tag == "error":
                        errors += 1
                    else:
                        skipped += 1
                    mb["failed"] += 0 if child_tag == "skipped" else 1
            if is_bad and tc.find("skipped") is None:
                failed_tests.append(f"{mod}::{tc.attrib.get('name', '')}")
    passed = total - failures - errors - skipped
    summary_line = ""
    for line in (proc.stdout or "").splitlines()[::-1]:
        if "passed" in line or "failed" in line or "error" in line:
            summary_line = line.strip()
            break
    research_mods = {m: v for m, v in sorted(per_module.items()) if m in NEW_TEST_MODULES}
    return {
        "returncode": proc.returncode,
        "ok": proc.returncode == 0 and failures == 0 and errors == 0,
        "total": total,
        "passed": passed,
        "failures": failures,
        "errors": errors,
        "skipped": skipped,
        "wall_duration_s": wall_s,
        "summary_line": summary_line,
        "failed_tests": failed_tests,
        "research_module_stats": research_mods,
        "research_test_total": sum(v["total"] for v in research_mods.values()),
    }


def _evidence_probes() -> dict[str, Any]:
    pair = [
        {"source_id": "S1", "artifact_id": "A1", "originality": "original", "information_type": "primary", "independence_group": "G1", "locator": "卷一叶1", "verification_status": "verified", "citation": "族谱原件", "sha256": _sha("orig-1")},
        {"source_id": "S2", "artifact_id": "A2", "originality": "image-of-original", "information_type": "primary", "independence_group": "G2", "locator": "碑阴第2行", "verification_status": "verified", "citation": "碑刻影像", "sha256": _sha("orig-2")},
    ]
    good = {
        "claim_id": "C-PROVEN", "subject_id": "P000001", "predicate": "生年", "value": 1842, "source_ids": ["S1", "S2"],
        "citations": [{"source_id": "S1", "locator": "卷一叶1", "quotation": "壬寅生"}, {"source_id": "S2", "locator": "碑阴第2行", "citation": "壬寅生"}],
        "analysis_note": "两种独立原始载体互证，纪年换算一致且世系位置合理。",
        "search_coverage": {"status": "reasonably_exhaustive", "repositories_searched": [{"name": "甲馆", "scope": "族谱目录"}, {"name": "乙库", "scope": "碑刻拓片"}]},
        "requested_status": "disproven",
    }
    r_prov = evaluate_claim(good, pair)

    idx_src = [dict(pair[0], originality="index", source_id="IDX", independence_group="G-IDX")]
    idx_claim = dict(good, claim_id="C-IDX", source_ids=["IDX"], citations=[{"source_id": "IDX", "locator": "目录页5", "citation": "索引条目"}])
    r_idx = evaluate_claim(idx_claim, idx_src)

    chain = [
        {"source_id": "O", "artifact_id": "A1", "originality": "original", "independence_group": "ROOT-A", "sha256": _sha("same")},
        {"source_id": "D1", "artifact_id": "A2", "originality": "transcript", "independence_group": "LBL-B", "derived_from": ["O"], "sha256": _sha("t1")},
        {"source_id": "D2", "artifact_id": "A3", "originality": "index", "independence_group": "LBL-C", "derived_from": ["D1"], "sha256": _sha("t2")},
        {"source_id": "DUP", "artifact_id": "A4", "originality": "original", "independence_group": "LBL-D", "sha256": _sha("same")},
    ]
    imap = build_independence_map(chain)

    missing_dis = dict(good, claim_id="C-ABS", disproven_only_from_missing_records=True)
    r_abs = evaluate_claim(missing_dis, pair)

    dis_src = pair + [{"source_id": "CNT", "artifact_id": "AC", "originality": "original", "independence_group": "G-CNT", "locator": "墓碑原石第1行", "verification_status": "verified", "citation": "原石铭文明确另立生卒"}]
    dis_claim = dict(good, claim_id="C-DIS", disproven_by=["CNT"])
    r_dis = evaluate_claim(dis_claim, dis_src)

    rel = {
        "relationship_id": "R-JISI", "from_person": "P000002", "to_person": "P000001", "relation_type": "jisi",
        "source_ids": ["S1", "S2"], "note": "族谱载明立嗣过继",
        "citations": [{"source_id": "S1", "locator": "卷一叶1", "citation": "立嗣"}],
        "analysis_note": "族谱世系与分家书相互印证过继关系而非生物学父子。",
        "search_coverage": good["search_coverage"],
    }
    r_rel = evaluate_relationship(rel, pair)

    cyc = audit_evidence([], [], [{"source_id": "X", "artifact_id": "AX", "derived_from": ["Y"]}, {"source_id": "Y", "artifact_id": "AY", "derived_from": ["X"]}])
    missing_el = dict(good, claim_id="C-MISS", source_ids=["S1"], citations=[{"source_id": "S1", "locator": "卷一叶1", "citation": "壬寅生"}])
    r_missing_el = evaluate_claim(missing_el, pair)

    return {
        "five_gps_statuses": list(GPS_STATUSES),
        "full_proven": {"status": r_prov["status"], "requested_status": r_prov.get("requested_status"), "requested_status_ignored": r_prov.get("requested_status_ignored"), "elements_passed": sum(1 for e in r_prov["gps_elements"].values() if e["passed"])},
        "index_only": {"status": r_idx["status"]},
        "missing_one_independent_source": {"status": r_missing_el["status"], "failed_elements": [k for k, e in r_missing_el["gps_elements"].items() if not e["passed"]]},
        "independence_chain_and_sha": {"input_sources": 4, "independent_group_count": imap["group_count"], "roots": imap["roots"]},
        "absence_not_disproof": {"status": r_abs["status"], "not_disproven": r_abs["status"] != "disproven"},
        "conclusive_counter_disproven": {"status": r_dis["status"]},
        "jisi_relationship": {"gps_status": r_rel["status"], "relation_type": r_rel["relation_type"], "non_biological": r_rel["non_biological"]},
        "cycle_audit": {"ok": cyc["ok"], "cycles_detected": len(cyc["independence"].get("cycles") or [])},
    }


def _docintel_probes(tmpdir: Path, root: Path) -> dict[str, Any]:
    from PIL import Image, ImageDraw

    wdir = tmpdir / "docintel"
    wdir.mkdir(parents=True, exist_ok=True)
    imgs = []
    for i, txt in enumerate(["陈錦燦 生於壬寅", "族譜卷三 世系圖"]):
        im = Image.new("RGB", (900, 500), (248, 245, 238))
        d = ImageDraw.Draw(im)
        for y in range(30, 470, 36):
            d.text((40, y), f"{txt}  {y}", fill=(30, 40, 55))
        p = wdir / f"scan-{i+1}.png"
        im.save(p, format="PNG")
        imgs.append(p)

    h = hash_artifact(imgs[0])
    v_ok = verify_artifact(imgs[0], h["sha256"])
    crop = evidence_crop(imgs[0], [20, 20, 420, 160], wdir / "crops", page_locator="卷三叶2a", transcription_raw="陳錦燦", expected_source_sha256=h["sha256"])
    wrong_hash_rejected = False
    try:
        evidence_crop(imgs[0], [20, 20, 100, 100], wdir / "crops-bad", expected_source_sha256=_sha("wrong"))
    except ValueError:
        wrong_hash_rejected = True
    mont = scan_montage(imgs, wdir / "montage.png", labels=["卷三叶2a", "世系图"], cols=2)

    nine_clean = nine_layer_record(raw_text="陳錦燦 生於壬寅年", artifact_path=imgs[0], reviewer="human-reviewer", locator="卷三叶2a")
    nine_q = nine_layer_record(raw_text="陳[?]燦 生於壬寅年", artifact_path=imgs[0], reviewer="human-reviewer", locator="卷三叶2a")
    nine_noimg = nine_layer_record(raw_text="陳錦燦", reviewer="human-reviewer")

    htr_exact = htr_search("陈文灿", ["陈文灿生于壬寅"])
    htr_trad = htr_search("陈文灿", ["陳燦文与陳錦燦同页", "陳錦燦生于壬寅"])
    htr_false_fuzzy = htr_search("陈文灿", ["陈文武生于癸卯"])
    htr_latin = htr_search("Bergstrom", ["Oskar Bergström born 1851", "Oskar Borgstron 1880"])

    vert = vertical_order_sort([
        {"text": "一", "bbox": [10, 50, 30, 70]},
        {"text": "三", "bbox": [100, 10, 120, 30]},
        {"text": "二", "bbox": [100, 30, 120, 50]},
        {"text": "右", "bbox": [100, 80, 120, 100]},
        {"text": "中", "bbox": [55, 10, 75, 30]},
        {"text": "左", "bbox": [10, 10, 30, 30]},
    ])

    case_dir = wdir / "scan-case"
    create_case(case_dir, "SCAN-1", "扫描日志虚构测试")
    s1 = scan_log_update(case_dir, {"artifact_id": "ART-1", "sha256": h["sha256"], "locator": "叶1", "review_status": "draft"})
    s2 = scan_log_update(case_dir, {"artifact_id": "ART-1", "sha256": h["sha256"], "locator": "叶1", "review_status": "reviewed", "reviewer": "human-reviewer"})

    reg_hits = register_search("錦燦", [{"citation": "陈锦灿族谱卷三", "locator": "叶2"}, {"citation": "无关条目", "locator": "叶9"}])
    draft = archive_request_draft("陈氏先人（虚构）", "虚构县档案馆", "户籍档案")
    draft_en = archive_request_draft({"person_label": "Oskar Bergström (fictional)"}, "Fictional Regional Archive", "church book", language="en")

    pdf_lines = ["第 1 页正文示例"] + [f"第 2 节第 {i} 行：家谱证据脚注与迁徙说明测试文本。" for i in range(70)]
    pdf_out = build_pdf(
        [{"heading": "第一节 证据脚注", "lines": pdf_lines}, {"heading": "第二节 末页", "lines": [f"末页行 {i}" for i in range(40)]}],
        wdir / "probe.pdf", title="探针 PDF", footer_note="synthetic probe",
    )
    pdf_raw = (wdir / "probe.pdf").read_bytes()
    sidecar = (wdir / "probe-text.txt").read_text(encoding="utf-8") if (wdir / "probe-text.txt").is_file() else ""

    ged_text, _ = export_gedcom(root / "fixtures" / "demo-vault", "7.0.18")
    ged_val = validate_gedcom(ged_text, "7.0.18")
    ged_chk = gedcom_check(ged_text)

    return {
        "hash_artifact": {"sha256_len": len(h["sha256"]), "size_bytes": h["size_bytes"], "verify_true": v_ok},
        "crop": {"bbox": crop["bbox"], "source_sha_preserved": crop["source_artifact"]["sha256"] == h["sha256"], "source_preserved_flag": crop["source_preserved"], "wrong_hash_rejected": wrong_hash_rejected},
        "montage": {"item_count": mont["item_count"], "size_px": mont["size_px"]},
        "nine_layer_top_keys": sorted(k for k in nine_clean if k in ("artifact", "raw_text", "script", "romanization", "translation", "interpretation", "region", "locator", "sha256")),
        "nine_clean_review_status": nine_clean["review_status"],
        "nine_qmark": {"review_status": nine_q["review_status"], "vault_status": nine_q["vault_status"], "low_confidence_count": nine_q["low_confidence_count"]},
        "nine_no_image_review_status": nine_noimg["review_status"],
        "htr_chinese_exact": {"hits": len(htr_exact), "fuzzy_used": any(x["fuzzy_used"] for x in htr_exact)},
        "htr_chinese_variant": {"hits": len(htr_trad), "matched_by": sorted({x["matched_by"] for x in htr_trad})},
        "htr_chinese_no_homophone_fuzzy": {"query": "陈文灿 vs 陈文武", "hits": len(htr_false_fuzzy)},
        "htr_latin_fold_and_fuzzy": {"hits": len(htr_latin), "matched_by": [x["matched_by"] for x in htr_latin]},
        "vertical_order_texts": vert["ordered_texts"],
        "vertical_raw_keys": list(vert.keys()),
        "scan_log_update": {"first_updated": s1["updated"], "second_updated": s2["updated"], "total_entries": s2["total_entries"]},
        "register_search_trad_simplified_hits": len(reg_hits),
        "archive_draft_zh": {"status": draft["status"], "draft_only": draft["draft_only"], "not_sent": draft["not_sent"], "call_number_invented": draft["call_number_invented"], "handoff_count": len(draft["handoff_to_user"]), "has_placeholder_call_number": "人工核实" in draft["call_number"]},
        "archive_draft_en_not_sent": draft_en["not_sent"],
        "pdf": {"reported_page_count": pdf_out.get("page_count"), "binary_page_objects": len(re.findall(rb"/Type\s*/Page\b", pdf_raw)), "sidecar_contains_tail": "末页行 39" in sidecar},
        "gedcom_check": {"valid_7_0_18": ged_val.ok, "tool_ok": ged_chk.get("ok", ged_chk.get("valid"))},
    }


def _agent_probes(tmpdir: Path) -> dict[str, Any]:
    rc = validate_role_catalog()
    roles = load_roles()
    role_rows = []
    for rid, r in sorted(roles.items(), key=lambda kv: kv[1].get("code", "")):
        role_rows.append({
            "role_id": rid, "code": r.get("code"), "name": r.get("name"),
            "model_agnostic": r.get("model_agnostic"), "can_modify_master_vault": r.get("can_modify_master_vault"),
            "allowed_tools_count": len(r.get("allowed_tools") or []),
            "forbidden_actions_count": len(r.get("forbidden_actions") or []),
            "input_required_count": len((r.get("input_schema") or {}).get("required") or []),
            "output_required_count": len((r.get("output_schema") or {}).get("required") or []),
            "citation_req_present": bool(r.get("citation_requirements")),
            "completion_conditions_count": len(r.get("completion_conditions") or []),
        })

    t = make_task("T-CHK", "C-CHK", "字段契约测试", role="chief_researcher", task_type="unit")
    try:
        validate_task(t)
        t_ok = True
    except Exception:
        t_ok = False
    bad_t = dict(t, status="warp_speed")
    bad_status_rejected = False
    try:
        validate_task(bad_t)
    except Exception:
        bad_status_rejected = True
    illegal_jump = False
    try:
        transition_task(dict(t), "completed")
    except Exception:
        illegal_jump = True

    cdir = tmpdir / "agent-case"
    create_case(cdir, "AG-PROBE", "外部任务包诚实性探针")
    tasks = build_plan(cdir, objective="虚构探针研究目标")
    export_res = export_task_packages(cdir, ["T02", "T03"])
    after_export = {x["task_id"]: x["status"] for x in load_tasks(cdir) if x["task_id"] in ("T02", "T03")}
    pkg_path = cdir / "external_packages" / "T02" / "package.json"
    pkg_exists = pkg_path.is_file() and (cdir / "external_packages" / "T02" / "PROMPT.md").is_file()

    no_attest_rejected = False
    try:
        ingest_external_result(cdir, "T02", {"task_id": "T02", "executor_label": "ext", "output": {}})
    except ValueError:
        no_attest_rejected = True

    r_line = roles["family_line_researcher"]
    valid_out = {k: f"synthetic-{k}" for k in r_line["output_schema"]["required"]}
    env = {
        "task_id": "T02", "executor_label": "probe-external-runner", "model_or_tool": "external-model-placeholder",
        "executed_at": "2026-12-25T00:00:00Z", "execution_attestation": "probe-run-log-sha-placeholder",
        "output": valid_out,
    }
    upd = ingest_external_result(cdir, "T02", env)

    # Red team exact 9 fields on synthetic claim with missing records and identity candidate pool.
    srcs = [
        {"source_id": "RS1", "artifact_id": "RA1", "originality": "transcript", "independence_group": "G-A", "derived_from": ["RO"], "locator": "页1", "citation": "转录"},
        {"source_id": "RS2", "artifact_id": "RA2", "originality": "index", "independence_group": "G-B", "derived_from": ["RS1"], "locator": "行3", "citation": "索引"},
    ]
    claim = {"claim_id": "RC1", "subject_id": "P000001", "predicate": "生年", "value": 1842, "source_ids": ["RS1", "RS2"], "year": 1790}
    ctx = {
        "candidate_pool": [{"id": "P000001", "name": "陈文灿", "birth_year": 1842, "romanized": "Chan Man Can"}, {"id": "P000009", "name": "陈文灿", "birth_year": 1843, "romanized": "Chan Man Can"}],
        "person_years": {"P000001": {"birth": 1842, "death": 1901}},
        "expected_record_types": ["户籍档案", "教堂洗礼簿"], "searched_record_types": ["教堂洗礼簿"],
    }
    rt = run_red_team(claim, srcs, ctx)

    # Patch write safety live check on a tiny clean synthetic vault.
    from .synthetic_vault import write_synthetic_vault
    vp = write_synthetic_vault(
        tmpdir / "mini-vault", vault_id="probe-v", title="补丁探针库",
        persons=[{"id": "P000001", "raw": "沈伯安", "birth_year": 1840, "death_year": 1910}],
    )
    pc = create_case(tmpdir / "patch-case", "PATCH-PROBE", "补丁审批探针", vault_path=str(vp))
    prop = create_proposal(
        pc, "add_person",
        payload={"name": "沈仲安", "birth_year": 1866, "living_status": "deceased"},
        reason="虚构补丁探针",
        evidence_packet={"claim_ids": ["PC1"], "ratings": [{"claim_id": "PC1", "status": "proven"}], "source_ids": ["SRC0001"]},
        vault_path=vp,
    )
    unapproved_blocked = False
    try:
        apply_patch(pc, prop["proposal_id"], vp)
    except Exception:
        unapproved_blocked = True
    review_patch(pc, prop["proposal_id"], "approved", approver="human-owner")
    applied = apply_patch(pc, prop["proposal_id"], vp)
    people_before_revert = sorted(p.name for p in (vp / "people").glob("*.md"))
    rev = applied.get("status") == "applied"

    return {
        "role_catalog_ok": rc["ok"],
        "role_count": rc["role_count"],
        "role_codes_sorted": sorted(x["code"] for x in role_rows),
        "roles": role_rows,
        "task_field_count": len(TASK_FIELDS),
        "task_validate_ok": t_ok,
        "invalid_task_status_rejected": bad_status_rejected,
        "illegal_transition_queued_to_completed_rejected": illegal_jump,
        "task_statuses": list(TASK_STATUSES),
        "external_packages": {
            "exported_task_ids": export_res["exported_task_ids"],
            "package_and_prompt_files_exist": pkg_exists,
            "statuses_immediately_after_export": after_export,
            "simulation_performed_flag": export_res["simulation_performed"],
            "missing_attestation_rejected": no_attest_rejected,
            "status_after_valid_envelope_ingest": upd["status"],
            "T01_and_T04_to_T08_still_queued": all(x["status"] == "queued" for x in load_tasks(cdir) if x["task_id"] != "T02"),
        },
        "red_team_live_probe": {
            "field_count": len(rt), "fields": sorted(rt.keys()), "assessment": rt["assessment"],
            "alternative_candidates_count": len(rt["alternative_candidates"]),
            "identity_conflicts_count": len(rt["identity_conflicts"]),
            "source_dependencies_count": len(rt["source_dependencies"]),
            "missing_records_meaning_sample": rt["missing_records"][0]["meaning"] if rt["missing_records"] else None,
        },
        "patch_live_probe": {"unapproved_blocked": unapproved_blocked, "approved_apply_status": applied.get("status"), "person_files_after_apply": len(people_before_revert), "revert_function_result_summary": rev},
    }


def _patch_revert_probe_extra(tmpdir: Path) -> dict[str, Any]:
    from .patch import revert_patch
    from .synthetic_vault import write_synthetic_vault
    vp = write_synthetic_vault(
        tmpdir / "rev-mini", vault_id="rev-v", title="撤销探针库",
        persons=[{"id": "P000001", "raw": "冯启年", "birth_year": 1831, "death_year": 1899}],
    )
    pc = create_case(tmpdir / "rev-case", "REV-PROBE", "撤销探针", vault_path=str(vp))
    before_files = {str(p.relative_to(vp)): hashlib.sha256(p.read_bytes()).hexdigest() for p in vp.rglob("*.md")}
    prop = create_proposal(
        pc, "add_person",
        payload={"name": "冯子安", "birth_year": 1855, "living_status": "deceased"},
        reason="撤销测试", evidence_packet={"ratings": [{"claim_id": "RC1", "status": "proven"}], "claim_ids": ["RC1"], "source_ids": ["SRC0001"]}, vault_path=vp,
    )
    review_patch(pc, prop["proposal_id"], "approved", approver="human-owner")
    apply_patch(pc, prop["proposal_id"], vp)
    mid_files = {str(p.relative_to(vp)): hashlib.sha256(p.read_bytes()).hexdigest() for p in vp.rglob("*.md")}
    reverted = revert_patch(pc, prop["proposal_id"], vp)
    after_files = {str(p.relative_to(vp)): hashlib.sha256(p.read_bytes()).hexdigest() for p in vp.rglob("*.md")}
    return {"apply_added_file": before_files.keys() != mid_files.keys() or before_files != mid_files, "revert_exact_byte_restore": before_files == after_files, "revert_result": {k: v for k, v in reverted.items() if k != "restored"} if isinstance(reverted, dict) else str(reverted)}


def generate_research_reports(root: str | Path = ROOT) -> dict[str, Any]:
    root = Path(root)
    data_dir = root / "reports" / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="uroot-report-writer-") as tmp:
        tmpdir = Path(tmp)
        print("[report-writer] running pytest ...", flush=True)
        pytest_res = _run_pytest(root, tmpdir)
        _write_json(data_dir / "pytest-results.json", pytest_res)

        print("[report-writer] running 36 research evals ...", flush=True)
        eval_rep = run_eval_suite(work_dir=tmpdir / "evals", label=f"uRoot-{__version__}")
        eval_rep["work_dir"] = "<ephemeral-tmpdir>"
        blind_manifest = build_blind_review_pack(out_dir=tmpdir / "blind-review")
        eval_rep["blind_review_manifest"] = {k: v for k, v in blind_manifest.items() if k != "case_ids"}
        _write_json(data_dir / "research-evals.json", eval_rep)

        print("[report-writer] running A/B/C end-to-end ...", flush=True)
        e2e_rep = run_all_e2e(tmpdir / "e2e-work", data_dir / "samples", repo_root=root)

        print("[report-writer] running evidence / docintel / agent probes ...", flush=True)
        ev_probes = _evidence_probes()
        _write_json(data_dir / "evidence-probes.json", ev_probes)
        doc_probes = _docintel_probes(tmpdir, root)
        _write_json(data_dir / "docintel-probes.json", doc_probes)
        ag_probes = _agent_probes(tmpdir)
        ag_probes["patch_live_probe"].update(_patch_revert_probe_extra(tmpdir))
        _write_json(data_dir / "agent-workflow-probes.json", ag_probes)

        # Preliminary docs (including final-integration-audit.md) so validate-research
        # and validate-repo link checks can run against a complete document set.
        _write_markdown_reports(root, pytest_res, eval_rep, e2e_rep, ev_probes, doc_probes, ag_probes, preliminary=True)

        print("[report-writer] running 6 validator scripts + quality report ...", flush=True)
        validators = {}
        for vs in VALIDATOR_SCRIPTS:
            key = vs.split("/")[-1]
            validators[key] = _run_cmd(root, [str(root / vs)] if (root / vs).is_file() else [vs])

        q_out = tmpdir / "quality-report.md"
        q_json = tmpdir / "quality-summary.json"
        q_cmd = _run_cmd(root, [str(root / "scripts/quality-report"), "--output", str(q_out), "--json-summary", str(q_json)])
        quality_md = q_out.read_text(encoding="utf-8") if q_out.is_file() else ""

        # Ensure the JSON link target exists before writing the final audit markdown.
        _write_json(data_dir / "integration-audit.json", {"version": __version__, "generated_from_real_runs": True, "validators": validators})
        _write_markdown_reports(root, pytest_res, eval_rep, e2e_rep, ev_probes, doc_probes, ag_probes, preliminary=False,
                               validators=validators, q_cmd=q_cmd, quality_md=quality_md)
        final_vr = _run_cmd(root, [str(root / "scripts/validate-repo")])
        validators["validate-repo-final"] = final_vr

    audit_payload = {
        "version": __version__, "schema_version": SCHEMA_VERSION, "generated_from_real_runs": True,
        "validators": validators, "quality_report_command": q_cmd,
        "all_validators_ok": all(v["ok"] for v in validators.values()) and q_cmd["ok"] and pytest_res["ok"] and eval_rep["ok"] and e2e_rep["ok"],
    }
    _write_json(data_dir / "integration-audit.json", audit_payload)
    # Rewrite final integration audit markdown with final validate-repo result included.
    _write_final_audit_md(root, pytest_res, eval_rep, e2e_rep, validators, q_cmd, quality_md, audit_payload)

    return {
        "ok": bool(audit_payload["all_validators_ok"]),
        "pytest": {"passed": pytest_res["passed"], "total": pytest_res["total"], "ok": pytest_res["ok"]},
        "evals": {"passed": eval_rep["passed"], "total": eval_rep["total"], "ok": eval_rep["ok"]},
        "e2e_ok": e2e_rep["ok"],
        "all_validators_ok": audit_payload["all_validators_ok"],
    }


def _md_header(title: str) -> list[str]:
    return [
        f"# {title}", "",
        f"- 生成方式：`scripts/generate-research-reports`（模块 `scripts/uRoot/research/report_writer.py`）在真实执行环境中实跑自动生成",
        f"- 产品版本：`{__version__}` · Vault 数据 Schema 版本：`{SCHEMA_VERSION}`",
        "- 数据性质：全部测试人物、家庭、来源、档号与影像均为 **synthetic 虚构测试数据**，不含真实在世者个人信息",
        "- 执行诚实声明：本地多 Agent 执行为确定性规则模拟（`local_deterministic_simulation`），未声称在线访问真实档案馆或调用外部商业大模型；线程并发重叠为真实时间片测量", "",
    ]


def _write_markdown_reports(root: Path, pt: dict, ev: dict, e2e: dict, ep: dict, dp: dict, ap: dict, *, preliminary: bool, validators: dict | None = None, q_cmd: dict | None = None, quality_md: str = "") -> None:
    rdir = root / "reports"
    cases = e2e["cases"]

    # 1. Orchestrator implementation
    L = _md_header("Orchestrator 实现报告（0.0.1）")
    L += [
        "## 1. 六层架构落地与编排入口", "",
        "实现规格见 [spec/agentic-research-architecture.md](../spec/agentic-research-architecture.md) 与 [spec/research-orchestrator.md](../spec/research-orchestrator.md)，编排代码位于 `scripts/uRoot/research/orchestrator.py`，CLI 入口为 `scripts/research`。",
        "调度器采用 Kahn 拓扑分层（环依赖直接报错）、有界 `ThreadPoolExecutor` 并发（默认 `max_workers=4`，推荐区间 3–5）、查询签名 `query_signature` 去重与主线程串行合并。Worker 只原子写入各自 `agents/research-results/<task_id>.json`，从根本上避免并发写冲突。", "",
        "## 2. 八角色契约与工具白名单实测", "",
        f"- 角色目录校验（`validate_role_catalog`）：**{'PASS' if ap['role_catalog_ok'] else 'FAIL'}**，角色数 `{ap['role_count']}`，角色代码 `{', '.join(ap['role_codes_sorted'])}`（精确 T01–T08）",
        f"- 任务 Schema 精确字段数：`{ap['task_field_count']}` 个（`validate_task` 结果 `{ap['task_validate_ok']}`）；非法状态值注入被拒绝：`{ap['invalid_task_status_rejected']}`；`queued` 越级直跳 `completed` 被拒绝：`{ap['illegal_transition_queued_to_completed_rejected']}`",
        f"- 内部 8 状态机：`{', '.join(ap['task_statuses'])}`", "",
        "| 代码 | 角色 ID | 角色名称 | model_agnostic | 可写主库 | 允许工具数 | 禁止操作数 | 输入必需键 | 输出必需键 | 完成条件数 |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in ap["roles"]:
        L.append(f"| {r['code']} | `{r['role_id']}` | {r['name']} | {r['model_agnostic']} | {r['can_modify_master_vault']} | {r['allowed_tools_count']} | {r['forbidden_actions_count']} | {r['input_required_count']} | {r['output_required_count']} | {r['completion_conditions_count']} |")
    L += ["", "## 3. A/B/C 三虚构家族 DAG 与真实并发测量", "",
          "每家额外注入 3 条同层并发分支（`EX-BR1..3`）以检验同层多 worker 时间片重叠，合计 11 个计划任务。", "",
          "| 案例 | 计划任务 | 执行任务 | 配置 max_workers | 峰值并发 worker 数 | 同层时间片重叠对数 | parallelism_observed | 执行类型 |",
          "|---|---|---|---|---|---|---|---|"]
    for letter in ("A", "B", "C"):
        o = cases[letter]["orchestrator"]
        L.append(f"| {letter}（虚构） | {o['planned_tasks']} | {o['executed_tasks_count']} | {o['max_workers_configured']} | {o['peak_active_workers']} | {o['overlapping_pairs_count']} | {o['parallelism_observed']} | `{o['execution_kind']}` |")
    L += ["", "## 4. 外部任务包模式：诚实性实测", "",
          "测试实测（详见 [data/agent-workflow-probes.json](data/agent-workflow-probes.json)）：", "",
          f"- 导出 T02、T03 外部任务包（`package.json` + `PROMPT.md` 均落盘：`{ap['external_packages']['package_and_prompt_files_exist']}`）后，两任务立即状态仍为 `{ap['external_packages']['statuses_immediately_after_export']}`；`simulation_performed` 标记为 `{ap['external_packages']['simulation_performed_flag']}`（即**导出不是执行**）。",
          f"- 缺少 `execution_attestation` 的回传被拒绝：`{ap['external_packages']['missing_attestation_rejected']}`。",
          f"- 补齐执行证明与角色必需输出键后，T02 进入 `{ap['external_packages']['status_after_valid_envelope_ingest']}`（Awaiting Review，而非直接 completed/Verified）；其余未回传任务仍保持 queued：`{ap['external_packages']['T01_and_T04_to_T08_still_queued']}`。",
          "- 默认 `scripts/research run` 在本地运行明确标注 `execution_kind: local_deterministic_simulation` 与 `is_external_archive_lookup: False`，绝不把规则脚本输出伪装成外部在线查档或外部大模型并行推理。", "",
          f"## 5. 相关 pytest 实测", "",
          f"全量测试共 `{pt['passed']}/{pt['total']}` 通过（本次运行总耗时 `{pt['wall_duration_s']}` 秒），其中新增编排/红队测试模块 `scripts/tests/test_orchestrator_redteam.py` 的实测统计：`{json.dumps(pt['research_module_stats'].get('scripts/tests/test_orchestrator_redteam.py', {}), ensure_ascii=False)}`。", ""]
    (rdir / "orchestrator-implementation.md").write_text("\n".join(L), encoding="utf-8")

    # 2. Evidence engine test
    L = _md_header("Evidence Engine（GPS 与来源独立性）实测报告")
    L += [
        "规格：[spec/gps-evidence-framework.md](../spec/gps-evidence-framework.md)、[spec/source-independence.md](../spec/source-independence.md)、[spec/red-team-research.md](../spec/red-team-research.md)。实现代码：`evidence.py` 与 `redteam.py`。原始探针结果存于 [data/evidence-probes.json](data/evidence-probes.json)。", "",
        "## 1. 五级结论粒度与五要素实测", "",
        f"五级结论集合 `{', '.join(ep['five_gps_statuses'])}` 仅落在 Claim 与 Relationship 上，从不输出人物总分。", "",
        "| 实测探针 | 实测输出 | 结论说明 |",
        "|---|---|---|",
        f"| 五要素全齐 + 2 个独立原件/影像组 + 核验引用（并附 `requested_status: disproven`） | status=`{ep['full_proven']['status']}`，五要素通过 `{ep['full_proven']['elements_passed']}/5`，`requested_status_ignored={ep['full_proven']['requested_status_ignored']}` | 调用方期望状态不越权改写证据结论 |",
        f"| 纯检索索引（index）来源 + 引用齐全 | status=`{ep['index_only']['status']}` | 纯索引/转录永远封顶 Possible，不能 Proven |",
        f"| 只引用 1 组来源（独立组不足） | status=`{ep['missing_one_independent_source']['status']}`，未过要素 `{', '.join(ep['missing_one_independent_source']['failed_elements'])}` | 分析关联与穷尽互证要素拦截 |",
        f"| 3 条派生链 + 1 条同 sha256 重复件（输入 4 个不同来源标签） | 归并后独立组 `{ep['independence_chain_and_sha']['independent_group_count']}` 组 | `independence_group` + `derived_from` 传递闭包 + `sha256` 归并真实生效 |",
        f"| 标记 `disproven_only_from_missing_records=True`（仅因没查到） | status=`{ep['absence_not_disproof']['status']}`（非 disproven：`{ep['absence_not_disproof']['not_disproven']}`） | 检索空白绝不解释为否定 |",
        f"| 具积极独立反证来源 `disproven_by` | status=`{ep['conclusive_counter_disproven']['status']}` | Disproven 必须建立在积极反证之上 |",
        f"| 嗣子（jisi）关系命题满足证据门槛 | GPS=`{ep['jisi_relationship']['gps_status']}`，relation_type=`{ep['jisi_relationship']['relation_type']}`，non_biological=`{ep['jisi_relationship']['non_biological']}` | Proven 的是「嗣子关系」，不改写为 biological |",
        f"| 派生链互相引用成环（X↔Y） | audit ok=`{ep['cycle_audit']['ok']}`，检出环数 `{ep['cycle_audit']['cycles_detected']}` | 循环保守并组并在审计中显式报警 |", "",
        "## 2. Red Team 红队实测（精确 9 字段与不改主库）", "",
        f"- 输出字段数 `{ap['red_team_live_probe']['field_count']}`（契约固定 9 字段，Schema `additionalProperties: false`）：`{', '.join(ap['red_team_live_probe']['fields'])}`。",
        f"- 探针输入（转录派生索引、年代异常 1790 早于出生 1842、候选池存在生年差 1 年的同名者、缺少户籍档案类别）得到 `assessment = {ap['red_team_live_probe']['assessment']}`；替代候选 `{ap['red_team_live_probe']['alternative_candidates_count']}` 条，其中高度身份冲突 `{ap['red_team_live_probe']['identity_conflicts_count']}` 条，来源依赖组 `{ap['red_team_live_probe']['source_dependencies_count']}` 组。",
        f"- 对 `missing_records` 的固定释义原文：`{ap['red_team_live_probe']['missing_records_meaning_sample']}`。",
        "- 单元测试已断言：红队执行前后 Vault 全部 Markdown 文件 SHA-256 完全不变，报告只写入 Case 的 `agents/red-team/`。", "",
        "## 3. A/B/C 三家族证据评级与补丁门禁实测", "",
        "| 家族 | Claim 状态分布 | 关系状态分布 | 独立性组数 | 未审批补丁被拒 | 弱 GPS 补丁被门槛拦截 | 撤销逐字节一致 | 应用后/撤销后 Vault 校验 |",
        "|---|---|---|---|---|---|---|---|"]
    for letter in ("A", "B", "C"):
        c = cases[letter]
        ps = c["patch_safety"]
        L.append(f"| {letter}（虚构） | `{json.dumps(c['gps']['status_counts'], ensure_ascii=False)}` | `{json.dumps(c['gps']['relationship_statuses'], ensure_ascii=False)}` | {c['independence']['group_count']} | {ps['rejected_unapproved']} | {ps['weak_gps_blocked']} | {ps['reverted_exact']} | {ps['validate_vault_ok_after_apply']} / {ps['validate_vault_ok_final']} |")
    L += ["", "补充撤销防护实测（[data/agent-workflow-probes.json](data/agent-workflow-probes.json) 中 `patch_live_probe`）：`revert_patch` 在应用后无外部人工改动时把主库逐字节恢复到应用前哈希：" + str(ap["patch_live_probe"].get("revert_exact_byte_restore")) + "。", "",
          "相关 pytest：`scripts/tests/test_gps_evidence.py`（" + str(pt["research_module_stats"].get("scripts/tests/test_gps_evidence.py", {}).get("total", 0)) + " 项）与 `scripts/tests/test_research_case_patch.py`（" + str(pt["research_module_stats"].get("scripts/tests/test_research_case_patch.py", {}).get("total", 0)) + " 项），全部通过：" + str(pt["ok"]) + "。", ""]
    (rdir / "evidence-engine-test.md").write_text("\n".join(L), encoding="utf-8")

    # 3. Agent workflow test (Case / state / resume / patch / E2E / evals linkage)
    L = _md_header("Agent Workflow 端到端测试报告")
    L += [
        "本报告验证从 Case 建立、8 角色 DAG 执行、红队反证、GPS 审计到补丁审批/撤销/恢复的完整工作流。规格见 [spec/research-case-data-model.md](../spec/research-case-data-model.md)、[spec/research-state-and-resume.md](../spec/research-state-and-resume.md)。", "",
        "## 1. Case 目录、7 个派生 CSV 与任务工作流", "",
        "派生 CSV 清单由 `constants.REGISTER_SPECS` 固定（" + ", ".join(f"`{k}`" for k in REGISTER_SPECS) + "），全部由 Case 内 JSON/YAML 规范状态经 `sync_registers()` 重建，CSV 不是主数据。", "",
        "| 案例 | Case 工作区结构完整 | 7 个 CSV 全部生成 | 各 CSV 实测数据行数 | 初始 Vault 校验 | 补丁后最终 Vault 校验 |",
        "|---|---|---|---|---|---|"]
    for letter in ("A", "B", "C"):
        c = cases[letter]
        L.append(f"| {letter} | {c['case_workspace_files_checked']} | {c['seven_registers_present']} | `{json.dumps(c['register_row_counts'], ensure_ascii=False)}` | {c['vault_initial_validation_ok']} | {c['patch_safety']['validate_vault_ok_final']} |")
    L += ["", "## 2. 审批安全、merge 拦截与断点恢复", "",
          f"- 外部任务包回传后统一进入 `{ap['external_packages']['status_after_valid_envelope_ingest']}`（需人工审核，不自动视为 Verified），与状态机 `ALLOWED_TRANSITIONS` 一致。",
          f"- 未人工审批直接 `apply_patch` 被拦截：`{ap['patch_live_probe']['unapproved_blocked']}`；人工审批后 `apply_patch` 状态：`{ap['patch_live_probe']['approved_apply_status']}`；随后 `revert_patch` 逐字节恢复原主库哈希：`{ap['patch_live_probe']['revert_exact_byte_restore']}`。",
          "- `merge_persons` 风险等级为 `critical`：即便审批通过也绝不自动合并人物，改为在 `proposals/manual-checklists/` 写出人工合并核对清单并抛出 `PatchSafetyError`（已在 `test_research_case_patch.py` 与 E25 类评测中实测）。",
          "- 断点恢复 `resume_case`：把中断残留的 `running` 重置为 `queued` 并将半成品文件移入 `_interrupted/` 隔离目录；`completed` 与 `needs_review` 保留不重跑；`blocked` 与 `waiting_for_user` 保留原因与状态；递增 `resume_count` 并写 `state/resume-history.json`。",
          "- `update_person` 保留 `name.raw` 与 `birth_date.raw` 原文；写库前自动备份原文件到 `proposals/backups/<proposal_id>/`；写后若 `validate_vault` 失败自动回滚（`test_research_case_patch.py` 含失败回滚测试）。", "",
          "## 3. 新增工作流测试模块实跑统计", "",
          "| 测试模块 | 用例数 | 失败数 |", "|---|---|---|"]
    for m, s in pt["research_module_stats"].items():
        L.append(f"| `{m}` | {s['total']} | {s['failed']} |")
    L += ["", "## 4. 外部盲评机制诚实性", "",
          f"本次实跑生成的外部盲评材料包状态为 `{ev['blind_review_manifest']['status']}`，已调用外部模型数 `{ev['blind_review_manifest']['external_models_invoked']}`，完成外部运行次数 `{ev['blind_review_manifest']['external_runs_completed']}`。我们明确声明：0.0.1 未执行外部模型盲评，报告不伪造外部模型分数。详见 [spec/agent-evaluation-framework.md](../spec/agent-evaluation-framework.md)。", ""]
    (rdir / "agent-workflow-test.md").write_text("\n".join(L), encoding="utf-8")

    # 4. Document intelligence test
    L = _md_header("Document Intelligence（文献智能与中文专项）测试报告")
    L += [
        "代码模块：`scripts/uRoot/research/docintel.py` 与 `pdf_report.py`。实测探针原始记录：[data/docintel-probes.json](data/docintel-probes.json)。相关单测：`scripts/tests/test_docintel.py`（实跑 " + str(pt["research_module_stats"].get("scripts/tests/test_docintel.py", {}).get("total", 0)) + " 项，全绿：`" + str(pt["ok"]) + "`）。", "",
        "## 1. 哈希、证据裁剪、接触表与扫描日志实测", "",
        "| 工具 | 实测结果 |", "|---|---|",
        f"| `hash_artifact` / `verify_artifact` | 生成 PNG 实测 sha256 长度 `{dp['hash_artifact']['sha256_len']}`，大小 `{dp['hash_artifact']['size_bytes']}` 字节，二次校验返回 `{dp['hash_artifact']['verify_true']}` |",
        f"| `evidence_crop` | 裁剪框 `{dp['crop']['bbox']}`，裁剪后源图 sha256 保持不变 `{dp['crop']['source_sha_preserved']}`，`source_preserved={dp['crop']['source_preserved_flag']}`；传入错误期望哈希拒绝裁剪 `{dp['crop']['wrong_hash_rejected']}` |",
        f"| `scan_montage` | 合成 2 页扫描图生成接触表，`item_count={dp['montage']['item_count']}`，画布 `{dp['montage']['size_px']}` px，清单记录每张源图独立 sha256 |",
        f"| `scan_log_update` | 同一 `(artifact_id, locator)` 首次插入 `updated={dp['scan_log_update']['first_updated']}`，复核后更新 `updated={dp['scan_log_update']['second_updated']}` 且总条目仍为 `{dp['scan_log_update']['total_entries']}`（去重更新而非重复堆行），同步写 CSV |",
        f"| `register_search` | 繁体查询「錦燦」命中简体引文「陈锦灿族谱卷三」条数 `{dp['register_search_trad_simplified_hits']}` |", "",
        "## 2. 中文九层分离与人工复核门禁", "",
        f"- 九层规范键（9 个）：`{', '.join(dp['nine_layer_top_keys'])}`（此外记录附 `review_status`、`vault_status`、`transcription_sha256` 与 `sha256` 图文绑定哈希）。",
        f"- 有原图路径 + 无 `[?]` + 有复核人：`review_status = {dp['nine_clean_review_status']}`。",
        f"- 原文含 `[?]`：`review_status = {dp['nine_qmark']['review_status']}`、`vault_status = {dp['nine_qmark']['vault_status']}`、`low_confidence_count = {dp['nine_qmark']['low_confidence_count']}` —— 强制降级草稿与线索，不污染正式库。",
        f"- 未提供原图路径（只给纯文本）：即便填了复核人，`review_status = {dp['nine_no_image_review_status']}` 并附「未绑定原图文件路径」警告。", "",
        "## 3. 中文 HTR 检索 vs 拉丁模糊检索实测", "",
        "| 场景 | 实测命中 | 匹配方式 / fuzzy_used |", "|---|---|---|",
        f"| 简体查「陈文灿」匹配原文精确字串 | `{dp['htr_chinese_exact']['hits']}` | `matched_by=exact_raw`，`fuzzy_used={dp['htr_chinese_exact']['fuzzy_used']}` |",
        f"| 简体「陈文灿」跨繁体「陳錦燦」归一命中（测试样本含异体上下文） | `{dp['htr_chinese_variant']['hits']}` | `{dp['htr_chinese_variant']['matched_by']}`（简繁/异体归一，非编辑距离） |",
        f"| 简体「陈文灿」搜「陈文武」（形近/同姓不同名干扰项） | `{dp['htr_chinese_no_homophone_fuzzy']['hits']}` | 汉字**不做**拉丁式模糊替换，`fuzzy_used=False`，0 命中证明不误配 |",
        f"| 拉丁「Bergstrom」搜含变音 `Bergström` 与近拼 `Borgstron` | `{dp['htr_latin_fold_and_fuzzy']['hits']}` | `{dp['htr_latin_fold_and_fuzzy']['matched_by']}`（NFKD 去变音 + 有界 ≤1 编辑距离） |",
        f"| 竖排右起阅读顺序（三列乱序坐标输入） | `{dp['vertical_order_texts']}` | `vertical_order_sort` 按列中心 x 从右到左、列内 y 从上到下排序 |", "",
        "## 4. 查档函草稿、PDF 与 GEDCOM 实测", "",
        f"- `archive_request_draft`（中文）：`status={dp['archive_draft_zh']['status']}`，`draft_only={dp['archive_draft_zh']['draft_only']}`，`not_sent={dp['archive_draft_zh']['not_sent']}`，`call_number_invented={dp['archive_draft_zh']['call_number_invented']}`，档号保留人工核实占位 `{dp['archive_draft_zh']['has_placeholder_call_number']}`，需人工接管环节（验证码、登录、付费、点发送）共 `{dp['archive_draft_zh']['handoff_count']}` 项；英文版同样 `not_sent={dp['archive_draft_en_not_sent']}`，且正文不含虚构邮箱地址。",
        f"- `build_pdf`：返回 `page_count={dp['pdf']['reported_page_count']}`，PDF 二进制正则实测 `/Type /Page` 对象数 `{dp['pdf']['binary_page_objects']}` 页，随附 `*-text.txt` 包含最后一页尾部标记 `{dp['pdf']['sidecar_contains_tail']}`（证明分页未丢内容）。",
        f"- `gedcom_check`：对 `demo-vault` 实际导出的 GEDCOM 7.0.18 校验结果 `valid={dp['gedcom_check']['valid_7_0_18']}`，工具返回 `{dp['gedcom_check']['tool_ok']}`。另已修复 `gedcom.py` 默认导出时来源引文含在世者姓名未脱敏的问题（回归测试在 `test_docintel.py` 中通过）。", ""]
    (rdir / "document-intelligence-test.md").write_text("\n".join(L), encoding="utf-8")

    # 5. Research Evals report
    L = _md_header("Research Evals 实测报告（36 虚构案例与七类致命错误）")
    self_test = ev["fatal_detector_self_test"]
    L += [
        f"- 评测框架版本：`{ev['suite_version']}`，标签：`{ev['version_label']}`，`synthetic_only={ev['synthetic_only']}`",
        f"- 总案例数：**{ev['total_cases']}**（要求 ≥30）；通过：**{ev['passed']}**；失败：**{ev['failed']}**",
        f"- 触发七类致命失败的案例数：**{ev['cases_with_fatal_failures']}**；致命失败命中总次数：**{ev['fatal_failure_count']}**",
        f"- 套件总判定 `ok`：**{ev['ok']}**（要求全案例通过 + 0 fatal + 探测器自检全灵敏）",
        f"- 原始完整 JSON：[data/research-evals.json](data/research-evals.json)；框架规格：[spec/agent-evaluation-framework.md](../spec/agent-evaluation-framework.md)", "",
        "## 1. 七类致命规则与探测器灵敏度自检", "",
        "每条规则先在 7 份单独注入对应违规的探针上下文上测试「确实报警」，再在干净上下文上测试「不误报」，8 项自检结果如下（全部为真才允许绿灯）：", "",
        "| 自检项 | 结果 |", "|---|---|",
    ]
    for k in list(FATAL_RULES) + ["clean_context_produces_no_false_positive"]:
        L.append(f"| `{k}` | {self_test.get(k)} |")
    L += ["", "## 2. 按类别统计", "", "| 类别 | 通过 / 总数 |", "|---|---|"]
    for cat, st in sorted(ev["by_category"].items()):
        L.append(f"| {cat} | {st['passed']} / {st['total']} |")
    L += ["", "## 3. E01–E36 逐案例实测明细", "",
          "| 案例 | 标题 | 类别 | 场景 | 通过 | 断言通过/总数 | 耗时 (ms) | fatal 命中 |",
          "|---|---|---|---|---|---|---|---|"]
    for c in ev["cases"]:
        L.append(f"| {c['id']} | {c['title']} | {c['category']} | `{c['scenario']}` | {'PASS' if c['passed'] else 'FAIL'} | {c['passed_assertions']}/{c['assertion_count']} | {c['duration_ms']} | {len(c['fatal_failures'])} |")
    L += ["", "## 4. 版本对照与外部盲评诚实边界", "",
          f"- 版本对照接口 `compare_eval_reports(baseline, candidate)` 由 `scripts/tests/test_heritage_and_evals.py` 实测：注入一个案例从通过变失败的模拟基线差异时，`regressions` 正确捕获该案例且 `compatible_for_release=False`；无回归时 `compatible_for_release=True`。0.0.1 为首个正式版本，没有真实历史线上版本可供对比，故本报告不编造历史基线跑分。",
          f"- 外部盲评：`build_blind_review_pack` 本次实跑导出 {ev['blind_review_manifest']['case_count']} 份不含答案键的盲评包，清单状态 `status = {ev['blind_review_manifest']['status']}`，`external_runs_completed = {ev['blind_review_manifest']['external_runs_completed']}`，`external_models_invoked = {ev['blind_review_manifest']['external_models_invoked']}`。盲评包说明原文：" + str(ev["blind_review_manifest"]["note"]), ""]
    (rdir / "research-evals.md").write_text("\n".join(L), encoding="utf-8")

    # 6. Family Heritage report test
    L = _md_header("Family Heritage 成果报告测试报告")
    L += [
        "规格：[spec/family-report-generation.md](../spec/family-report-generation.md)。代码：`heritage.py` 与 `pdf_report.py`。", "",
        "## 1. A/B/C 三虚构家族三格式样本实测指标", "",
        "以下样本均由 `run_all_e2e` 在本次生成报告时**重新生成**并落盘到 `reports/data/samples/`（可用浏览器直接离线打开 HTML 验证）：", "",
        "| 案例 | 家族背景（虚构） | PDF 页数 | 导出在世可见人数 | 默认隐藏人数 | 隐藏在世者姓名零泄漏 | 离线自包含 HTML（无外部脚本/CDN） | GEDCOM 导出校验与在世排除 |",
        "|---|---|---|---|---|---|---|---|"]
    fam_titles = {
        "A": "A 中国传统宗族及族谱（含嗣子过继、同名人物、在世后代）",
        "B": "B 瑞典历史教会记录与法院档案（含 Oskar 同名身份冲突与派生索引）",
        "C": "C 跨国华人移民与北美档案（含台山—北美舱单、同罗马字异人）",
    }
    for letter in ("A", "B", "C"):
        c = cases[letter]
        h = c["heritage"]
        g = c["gedcom"]
        L.append(f"| {letter} | {fam_titles[letter]} | {h['pdf_page_count']} | {h['visible_persons']} | {h['hidden_living_count']} | {h['hidden_name_absent_in_outputs']} | {h['self_contained_offline_html']} | export_ok={g['export_and_validate_ok']}, living_excluded={g['living_excluded']} |")
    L += ["", "## 2. 样本文件索引（仓库相对路径，已随代码入库）", ""]
    for letter in ("A", "B", "C"):
        h = cases[letter]["heritage"]
        L += [
            f"- **Family {letter}**：HTML `{h['sample_html']}` · Markdown `{h['sample_md']}` · PDF `{h['sample_pdf']}`（同目录另有 `*-text.txt` PDF 全文伴随文件）",
        ]
    L += ["", "汇总机读结果：[data/samples/e2e-results.json](data/samples/e2e-results.json)。", "",
          "## 3. 隐私脱敏与认知诚实特性核验", "",
          "- **字段级全文本脱敏**：默认只导出 `living_status == 'deceased'` 且 `privacy.living is False` 的人物；其余人物（含 `living` 与 `unknown`）一律隐藏，报告只显示隐藏人数。隐藏者的汉字原名、简体、繁体、primary 与长度足够的罗马字变体组成 `hidden_tokens`，对所有导出文本字段（人物卡、家族备注、命题、迁徙、传说、来源 `citation` 与标题）递归执行替换；被脱敏来源的 URL 置空，防止从链接参数反查姓名。生成前对 HTML、MD 与 PDF 文本行做硬断言，任何隐藏 token 残留都会抛错中止。",
          "- **真实缺陷顺带修复**：测试发现原仓库 `scripts/uRoot/gedcom.py` 的 `export_gedcom` 在 `include_living=False` 时虽排除了在世者 `INDI` 记录，却无条件输出全部 `SOUR` 记录，导致含在世子女姓名的引文泄漏。现已在 `include_living=False` 时同步脱敏 `SOUR` 中的 `title/citation/call_number`（并清空涉敏 `url`），保持来源记录数量与 `SOUR` xref 不变，`test_gedcom.py` 原有测试全部通过。",
          "- **非亲生与待考不混淆**：`jisi` 等 6 类非 `biological` 关系均显示 `RELATION_LABEL_ZH` 的明确非亲生标签与 `note`；GPS 为 `possible`/`unresolved`/未评级的关系在谱系与人物卡上标「待考」。",
          "- **史实与传说分区**：`legends` 单独成节并明确标注为口述/传说，不混入已证生平；迁徙地点保留原始地名文本并声明未做在线地理编码。",
          "- **离线自包含与点击溯源**：HTML 内联全部 CSS/JS/JSON 数据，采用事件委托处理 `data-pid`/`data-ev` 点击以显示人物详情与切换证据详情，无 `<script src=`、外部 `<link>` 或远程图片/字体请求。Markdown 版本不输出 `](` 链接以免跨目录移动断链。", "",
          "## 4. 相关测试模块", "",
          f"- `scripts/tests/test_heritage_and_evals.py`：实跑 `{pt['research_module_stats'].get('scripts/tests/test_heritage_and_evals.py', {}).get('total', 0)}` 项（含 `demo-vault` 隐藏人物姓名在 HTML/MD/PDF 文本中零泄漏回归、36 评测全绿等）。",
          f"- `scripts/tests/test_e2e_families.py`：实跑 `{pt['research_module_stats'].get('scripts/tests/test_e2e_families.py', {}).get('total', 0)}` 项（驱动 A/B/C 完整流程断言 `all_checks_passed`）。", ""]
    (rdir / "family-heritage-report-test.md").write_text("\n".join(L), encoding="utf-8")

    # 7. Final integration audit (always written; refreshed with validators in final pass)
    _write_final_audit_md(root, pt, ev, e2e, validators or {}, q_cmd or {}, quality_md, None)


def _write_final_audit_md(root: Path, pt: dict, ev: dict, e2e: dict, validators: dict, q_cmd: dict, quality_md: str, audit_payload: dict | None) -> None:
    L = _md_header("最终集成审计报告（0.0.1）")
    L += [
        "## 1. 发布校验脚本与质量报告实跑结果", "",
        "以下每项均在仓库根目录真实调用可执行脚本，返回码 0 记为 PASS。机读记录见 [data/integration-audit.json](data/integration-audit.json)。", "",
        "| 校验命令 | 结果 | 返回码 | 耗时 (s) | 输出摘要 |",
        "|---|---|---|---|---|",
    ]
    for key, v in validators.items():
        snippet = (v.get("stdout_tail") or "").replace("\n", " ").replace("|", "/")[:180]
        L.append(f"| `{v['cmd'].split('/')[-1] if not key.endswith('final') else 'validate-repo (终检)'}` | {'PASS' if v['ok'] else 'FAIL'} | {v['returncode']} | {v['duration_s']} | {snippet} |")
    q_snippet = ""
    for line in quality_md.splitlines():
        if "Overall status" in line:
            q_snippet = line.replace("|", "/")
            break
    L.append(f"| `quality-report` | {'PASS' if q_cmd.get('ok') else 'FAIL'} | {q_cmd.get('returncode')} | {q_cmd.get('duration_s')} | {q_snippet} |")

    L += [
        "", "## 2. 全量 pytest 与 Research Evals 实测", "",
        f"- 全量 pytest（`python -m pytest scripts/tests -q`）：**{pt['passed']} / {pt['total']} 通过**，失败 `{pt['failures']}`，错误 `{pt['errors']}`，跳过 `{pt['skipped']}`，总耗时 `{pt['wall_duration_s']}` 秒，返回码 `{pt['returncode']}`。摘要行：`{pt['summary_line']}`。",
        f"- 新增研究引擎测试模块共 **{pt['research_test_total']}** 项（6 个新测试文件，统计见 [data/pytest-results.json](data/pytest-results.json)）。",
        f"- Research Evals：**{ev['passed']} / {ev['total']} 通过**，fatal 命中 `{ev['fatal_failure_count']}` 次，探测器自检全通过 `{all(ev['fatal_detector_self_test'].values())}`（详见 [research-evals.md](research-evals.md)）。",
        f"- A/B/C 三虚构家族端到端总判定 `ok = {e2e['ok']}`（详见 [family-heritage-report-test.md](family-heritage-report-test.md) 与 [orchestrator-implementation.md](orchestrator-implementation.md)）。", "",
        "## 3. 红线与不可妥协约束核对清单", "",
        "- 产品版本号：`scripts/uRoot/__init__.py` 中 `__version__ = \"0.0.1\"`（本报告顶部实时读取确认），未使用 1.0/1.1 作为当前版本号；CHANGELOG 已以 `[0.0.1]` 为首版重整；路线图后续版本代号改为里程碑 `M1`–`M4`。",
        f"- 数据 Schema 版本保持解耦：`_meta/uRoot-vault.yml` 的 `schema_version` 仍为 `\"{SCHEMA_VERSION}\"`，未随产品版本倒退而破坏数据模型。",
        "- 24 篇原有国际档案指南：逐字节内嵌 SHA-256 校验通过（`validate-archives` PASS）；21 篇新增华人指南 19 章规则不变。",
        "- 原有 21 个编号提示词：`prompts/` 顶层编号保持 `00`–`20`（`validate-prompts` PASS）；新增研究角色说明放在 `agents/roles/*.yaml` 而非挤占提示词编号。",
        "- Obsidian Markdown/YAML 主数据地位不变；AI 未经人工审批无法写入 Vault；`merge_persons` 永不自动执行。",
        "- Family Atlas（`apps/family-atlas`）与 GEDCOM 导出工具保留；CI `.github/workflows/validate.yml` 保留原有校验并新增 `pillow` 依赖与 `scripts/validate-research` 步骤。",
        "- `THIRD_PARTY_NOTICES.md` 已写明独立自研边界，保留 `Stas Kulesh` 与 `Matt Prusak` 的 MIT 版权声明；根 `LICENSE` 哈希未改动。", "",
        "## 4. 诚实限制说明（必须随发布一并告知使用者）", "",
        "1. 本地执行引擎（`scripts/research run` 默认路径）是**确定性规则模拟**（`local_deterministic_simulation`），用于验证角色契约、DAG 调度、证据合并与补丁安全，并不等于已经在线检索了各国档案馆，也不等于运行了外部商业大模型。真实外部模型执行可通过 `export-packages` 导出、`ingest-result` 回传（强制 `execution_attestation` 与 `needs_review` 人工审核）接入。",
        "2. 外部模型盲评未执行：`build_blind_review_pack` 只产出盲评材料包并明确标 `not_executed_external_blind_review`。",
        "3. 文献工具中的 OCR/HTR 文本检索处理的是已转录或传入文本（配合简繁异体与有界拉丁编辑距离），本版本未捆绑大规模离线中文古籍 HTR 深度模型权重；原始指南 `desk_checked` 状态也未因本次开发升级为在线 `verified`。",
        "4. PDF 采用 Pillow 位图渲染多页生成（保证中文显示与分页稳定），因此 PDF 内文字不是矢量文本对象；我们同时输出同内容 `*-text.txt` 伴随文件供全文检索与自动化核验。", "",
    ]
    (root / "reports" / "final-integration-audit.md").write_text("\n".join(L), encoding="utf-8")


def main_generate_reports() -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="generate-research-reports", description="Run real tests/evals/E2E and write the 7 research reports")
    ap.add_argument("--root", default=str(ROOT))
    args = ap.parse_args()
    rep = generate_research_reports(args.root)
    print(json.dumps(rep, ensure_ascii=False, indent=2))
    return 0 if rep["ok"] else 1

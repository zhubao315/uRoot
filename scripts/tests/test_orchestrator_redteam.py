"""Tests for 8 roles, orchestrator DAG concurrency, task packages and Red Team."""
from __future__ import annotations

import sys
from pathlib import Path as _Path
SCRIPTS = _Path(__file__).resolve().parents[1]
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import hashlib
import json
import shutil
from pathlib import Path

import pytest
import yaml

from uRoot.constants import ROOT
from uRoot.research.case import create_case, load_collection, load_tasks, save_collection, save_tasks
from uRoot.research.constants import ROLE_CODES, ROLES, TASK_FIELDS, TASK_STATUSES
from uRoot.research.orchestrator import (
    build_plan,
    execute_ready_tasks,
    export_task_packages,
    ingest_external_result,
)
from uRoot.research.redteam import run_red_team
from uRoot.research.roles import load_roles, validate_role_catalog, validate_role_doc
from uRoot.research.synthetic_vault import write_synthetic_vault
from uRoot.research.tasks import make_task, transition_task, validate_task


def test_eight_roles_yaml_contract_and_catalog_tamper_detection(tmp_path):
    rc = validate_role_catalog()
    assert rc["ok"] and rc["role_count"] == 8
    roles = load_roles()
    assert set(roles) == set(ROLES)
    for rid, r in roles.items():
        assert ROLE_CODES[rid] == r["code"]
        assert r["model_agnostic"] is True and r["can_modify_master_vault"] is False
        assert r["instructions"] and r["input_schema"]["required"] and r["output_schema"]["required"]
    # Copy catalog to tmp and tamper with red team permission -> validator catches it.
    tdir = tmp_path / "agents" / "roles"
    tdir.mkdir(parents=True)
    for p in (Path(ROOT) / "agents" / "roles").glob("*.yaml"):
        shutil.copy2(p, tdir / p.name)
    rt_file = tdir / "red_team_researcher.yaml"
    doc = yaml.safe_load(rt_file.read_text(encoding="utf-8"))
    doc["can_modify_master_vault"] = True
    rt_file.write_text(yaml.safe_dump(doc, allow_unicode=True), encoding="utf-8")
    bad = validate_role_catalog(tmp_path)
    assert bad["ok"] is False and any("can_modify_master_vault" in e for e in bad["errors"])


def test_task_25_fields_statuses_and_transitions():
    t = make_task("T-X", "C1", "任务", role="chief_researcher", task_type="case_intake")
    assert len(t) == 25 and set(t) == set(TASK_FIELDS)
    validate_task(t)
    assert t["status"] == "queued" and t["assigned_model"] is None
    transition_task(t, "running")
    assert t["status"] == "running" and t["attempt"] == 1
    t_other = make_task("T-Y", "C1", "另一任务", role="chief_researcher", task_type="x")
    with pytest.raises(Exception):
        transition_task(t_other, "completed")  # queued cannot jump straight to completed
    t["status"] = "completed"
    with pytest.raises(Exception):
        transition_task(t, "queued", force=False)
    assert len(TASK_STATUSES) == 8


def test_dag_parallel_execution_is_real_and_bounded(tmp_path):
    c = create_case(tmp_path / "case", "P-DAG", "并发测试 Case", max_workers=3)
    tasks = [
        make_task(f"W{i}", "P-DAG", f"并行 {i}", role="chief_researcher", task_type="custom_work", inputs={"sleep_seconds": 0.12, "custom_output": f"val-{i}"}, query={"k": i})
        for i in range(6)
    ]
    save_tasks(c, tasks)
    res = execute_ready_tasks(c, max_workers=3)
    assert res["parallelism_observed"] is True
    assert 2 <= res["peak_active_workers"] <= 3
    assert len(res["overlapping_task_pairs"]) >= 1
    for t in load_tasks(c):
        assert t["status"] == "completed"
        assert (c / t["output_path"]).is_file()
    # Manifest and outputs consistent: custom_output merged from task input not clobbered.
    outs = [json.loads((c / t["output_path"]).read_text(encoding="utf-8"))["custom_output"] for t in load_tasks(c)]
    assert sorted(outs) == sorted(f"val-{i}" for i in range(6))


def test_t01_t08_plan_and_local_run_honesty(tmp_path):
    c = create_case(tmp_path / "case", "P-MAIN", "T01–T08 主干测试")
    srcs = [
        {"source_id": "SRC1", "artifact_id": "A1", "originality": "original", "independence_group": "G1", "locator": "叶1", "verification_status": "verified", "citation": "族谱"},
        {"source_id": "SRC2", "artifact_id": "A2", "originality": "original", "independence_group": "G2", "locator": "第2行", "verification_status": "verified", "citation": "碑"},
    ]
    clm = {
        "claim_id": "C-MAIN", "subject_id": "P1", "predicate": "生年", "value": 1850, "source_ids": ["SRC1", "SRC2"],
        "citations": [{"source_id": "SRC1", "locator": "叶1", "citation": "族谱"}, {"source_id": "SRC2", "locator": "第2行", "citation": "碑"}],
        "analysis_note": "族谱与碑刻两套独立原始资料相互印证，纪年与世代间隔均无冲突。",
        "search_coverage": {"status": "reasonably_exhaustive", "repositories_searched": [{"name": "馆甲", "scope": "谱"}]},
    }
    save_collection(c, "sources", srcs, sync=False)
    save_collection(c, "claims", [clm], sync=False)
    tasks = build_plan(c)
    assert {t["role"] for t in tasks} == set(ROLES)
    res = execute_ready_tasks(c)
    assert res["execution_kind"] == "local_deterministic_simulation"
    after_claims = load_collection(c, "claims")
    assert after_claims[0]["gps_status"] == "proven"
    rt_files = list((c / "agents" / "red-team").glob("T06-*.json"))
    assert len(rt_files) >= 1


def test_exported_task_packages_stay_queued_and_ingest_needs_review(tmp_path):
    c = create_case(tmp_path / "case", "P-EXT", "外部任务包测试")
    build_plan(c)
    man = export_task_packages(c, task_ids=["T02"])
    assert man["exported_task_ids"] == ["T02"] and man["simulation_performed"] is False
    t2 = next(t for t in load_tasks(c) if t["task_id"] == "T02")
    assert t2["status"] == "queued"  # never faked as running/completed
    pkg_file = c / "external_packages" / "T02" / "package.json"
    assert pkg_file.is_file()
    with pytest.raises(ValueError):
        ingest_external_result(c, "T02", {"task_id": "T02", "executor_label": "x", "execution_attestation": "y", "output": {}})
    roles = load_roles()
    good_out = {k: "demo-value" for k in roles["family_line_researcher"]["output_schema"]["required"]}
    updated = ingest_external_result(c, "T02", {
        "task_id": "T02", "executor_label": "lab-external-agent", "model_or_tool": "model-x",
        "executed_at": "2026-12-25T00:00:00Z", "execution_attestation": "run-log-digest-001", "output": good_out,
    })
    assert updated["status"] == "needs_review"


def test_red_team_nine_fields_and_zero_vault_write(tmp_path):
    vp = write_synthetic_vault(
        tmp_path / "v", vault_id="rt-v", title="红队虚构库",
        persons=[{"id": "P000001", "raw": "周甲", "birth_year": 1800, "death_year": 1860}],
    )
    hashes_before = {str(p.relative_to(vp)): hashlib.sha256(p.read_bytes()).hexdigest() for p in vp.rglob("*.md")}
    claim = {"claim_id": "RC", "subject_id": "P000001", "predicate": "事件", "value": "迁徙", "source_ids": ["S1"], "year": 1780}
    srcs = [{"source_id": "S1", "artifact_id": "A1", "originality": "index", "independence_group": "G", "locator": "r1", "citation": "索引"}]
    rep = run_red_team(claim, srcs, {"person_years": {"P000001": {"birth": 1800, "death": 1860}}, "expected_record_types": ["户籍"]})
    assert len(rep) == 9
    assert rep["assessment"] in ("downgrade_recommended", "unresolved", "insufficient_search", "disproved", "supported")
    assert rep["chronology_conflicts"] and rep["missing_records"]
    hashes_after = {str(p.relative_to(vp)): hashlib.sha256(p.read_bytes()).hexdigest() for p in vp.rglob("*.md")}
    assert hashes_before == hashes_after

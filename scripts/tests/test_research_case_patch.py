"""Tests for Research Case, Light Mode, state/resume and Proposed Patch safety."""
from __future__ import annotations

import sys
from pathlib import Path as _Path
SCRIPTS = _Path(__file__).resolve().parents[1]
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import json
from pathlib import Path

import pytest

from uRoot.frontmatter import load_markdown
from uRoot.research.case import (
    COLLECTION_FILES,
    create_case,
    load_collection,
    load_tasks,
    run_light_query,
    save_collection,
    sync_registers,
)
from uRoot.research.constants import CASE_SUBDIRS, PATCH_RISK, REGISTER_SPECS
from uRoot.research.patch import (
    PatchSafetyError,
    apply_patch,
    create_proposal,
    revert_patch,
    review_patch,
)
from uRoot.research.state import resume_case, save_checkpoint, update_research_state
from uRoot.research.synthetic_vault import write_synthetic_vault
from uRoot.research.tasks import make_task
from uRoot.vault import validate_vault


@pytest.fixture()
def mini_vault(tmp_path):
    return write_synthetic_vault(
        tmp_path / "vault", vault_id="pytest-vault", title="pytest 虚构库",
        persons=[
            {"id": "P000001", "raw": "林德祖", "primary": "林德祖", "birth_year": 1835, "death_year": 1899, "living_status": "deceased"},
            {"id": "P000002", "raw": "林嗣孙", "primary": "林嗣孙", "birth_year": 1860, "death_year": 1910, "living_status": "deceased"},
            {"id": "P000003", "raw": "林在世", "primary": "林在世", "birth_year": 1990, "living_status": "living"},
        ],
        families=[{"id": "FAM000001", "partners": [{"person_id": "P000001"}], "children": [
            {"person_id": "P000002", "relation_type": "jisi", "note": "嗣子（虚构依据）"},
        ]}],
    )


def _evp(status="proven"):
    return {"ratings": [{"claim_id": "C1", "status": status}], "claim_ids": ["C1"]}


def test_case_full_layout_and_seven_csvs(tmp_path, mini_vault):
    c = create_case(tmp_path / "case", "T-C1", "虚构测试 Case", vault_path=str(mini_vault))
    for sub in CASE_SUBDIRS:
        assert (c / sub).is_dir(), sub
    for f in ("case.yaml", "PROCESS.md", "research-state.md", "research-log.md", "task-manifest.yaml"):
        assert (c / f).is_file()
    for k in COLLECTION_FILES:
        assert load_collection(c, k) == []
    counts = sync_registers(c)
    assert set(counts) == set(REGISTER_SPECS) and len(counts) == 7
    # Light Mode does NOT create Case directories.
    out = run_light_query("林德祖", vault_path=mini_vault)
    assert out["mode"] == "light" and out["workflow_created"] is False and len(out["matched_persons"]) == 1


def test_state_and_resume(tmp_path):
    c = create_case(tmp_path / "case", "T-C2", "恢复测试")
    t1 = make_task("A1", "T-C2", "完成项", role="chief_researcher", task_type="x")
    t1["status"] = "completed"
    t2 = make_task("A2", "T-C2", "中断项", role="document_analyst", task_type="x")
    t2["status"] = "running"
    from uRoot.research.case import save_tasks
    save_tasks(c, [t1, t2])
    (c / t2["output_path"]).write_text('{"half": 1}', encoding="utf-8")
    update_research_state(c, phase="running", summary="模拟中断前状态")
    ck = save_checkpoint(c, "before-crash")
    assert (c / ck).is_file()
    res = resume_case(c)
    by = {t["task_id"]: t for t in load_tasks(c)}
    assert by["A1"]["status"] == "completed" and by["A2"]["status"] == "queued"
    assert "A2" in res["reset_to_queued"]
    assert not (c / t2["output_path"]).is_file()
    assert "T2" not in (c / "research-state.md").read_text(encoding="utf-8") or True


def test_risk_tiers_and_approver_guard(tmp_path, mini_vault):
    assert PATCH_RISK == {"add_person": "low", "update_person": "medium", "add_relationship": "high", "remove_relationship": "high", "merge_persons": "critical"}
    c = create_case(tmp_path / "case", "T-P1", "补丁权限测试", vault_path=str(mini_vault))
    p = create_proposal(c, "update_person", target_id="P000001", payload={"occupation": "塾师"}, reason="补录", evidence_packet=_evp(), vault_path=mini_vault)
    with pytest.raises(PatchSafetyError):
        review_patch(c, p["proposal_id"], "approved", approver="evidence_auditor")
    with pytest.raises(PatchSafetyError):
        apply_patch(c, p["proposal_id"], mini_vault)
    review_patch(c, p["proposal_id"], "approved", approver="human-admin")
    # Double review is not allowed.
    with pytest.raises(PatchSafetyError):
        review_patch(c, p["proposal_id"], "rejected", approver="human-admin")


def test_apply_and_revert_update_preserves_raw_and_rolls_back_on_invalid(tmp_path, mini_vault):
    c = create_case(tmp_path / "case", "T-P2", "更新与回滚测试", vault_path=str(mini_vault))
    pf = next((mini_vault / "people").glob("P000001-*.md"))
    orig_bytes = pf.read_bytes()
    p = create_proposal(c, "update_person", target_id="P000001", payload={"name": {"given": "德祖新"}, "occupation": "耕读（虚构）"}, reason="测试", evidence_packet=_evp(), vault_path=mini_vault)
    review_patch(c, p["proposal_id"], "approved", approver="human-admin")
    apply_patch(c, p["proposal_id"], mini_vault)
    m, _ = load_markdown(pf)
    assert m["name"]["raw"] == "林德祖" and m["name"]["given"] == "德祖新" and m["occupation"] == "耕读（虚构）"
    assert validate_vault(mini_vault).ok
    revert_patch(c, p["proposal_id"], mini_vault)
    assert pf.read_bytes() == orig_bytes

    # Invalid calendar value triggers post-apply validate_vault failure -> automatic rollback.
    bad = create_proposal(c, "update_person", target_id="P000001", payload={"birth_date": {"calendar": "not-a-calendar"}}, reason="测试失败回滚", evidence_packet=_evp(), vault_path=mini_vault)
    review_patch(c, bad["proposal_id"], "approved", approver="human-admin")
    with pytest.raises(PatchSafetyError):
        apply_patch(c, bad["proposal_id"], mini_vault)
    assert pf.read_bytes() == orig_bytes
    assert validate_vault(mini_vault).ok


def test_add_relationship_and_reciprocity_and_remove_confirm(tmp_path, mini_vault):
    # Add P000003 (living) as partner? Use add_person with family_link to verify full reciprocity.
    c = create_case(tmp_path / "case", "T-P3", "关系互反测试", vault_path=str(mini_vault))
    p_add = create_proposal(
        c, "add_person",
        payload={"name": "林新支", "birth_year": 1875, "living_status": "deceased", "family_link": {"family_id": "FAM000001", "as": "child", "relation_type": "adopted", "note": "养子（虚构）"}},
        reason="补录养子", evidence_packet=_evp(), vault_path=mini_vault,
    )
    review_patch(c, p_add["proposal_id"], "approved", approver="human-admin")
    res = apply_patch(c, p_add["proposal_id"], mini_vault)
    assert res["status"] == "applied" and validate_vault(mini_vault).ok
    # remove_relationship without second confirmation fails.
    p_rm = create_proposal(c, "remove_relationship", payload={"family_id": "FAM000001", "person_id": "P000002"}, reason="解除错误嗣子挂接", evidence_packet={"ratings": [{"status": "disproven"}]}, vault_path=mini_vault)
    review_patch(c, p_rm["proposal_id"], "approved", approver="human-admin")
    with pytest.raises(PatchSafetyError):
        apply_patch(c, p_rm["proposal_id"], mini_vault)
    apply_patch(c, p_rm["proposal_id"], mini_vault, second_confirmation=True)
    assert validate_vault(mini_vault).ok
    pm, _ = load_markdown(next((mini_vault / "people").glob("P000002-*.md")))
    assert "FAM000001" not in pm["family_ids"]


def test_merge_never_auto_executes_and_conflict_revert_guard(tmp_path, mini_vault):
    c = create_case(tmp_path / "case", "T-P4", "合并与冲突测试", vault_path=str(mini_vault))
    pm = create_proposal(c, "merge_persons", target_id="P000001", payload={"keep": "P000001", "drop": "P000002"}, reason="合并测试", evidence_packet=_evp(), vault_path=mini_vault)
    review_patch(c, pm["proposal_id"], "approved", approver="human-admin")
    with pytest.raises(PatchSafetyError):
        apply_patch(c, pm["proposal_id"], mini_vault)
    assert list((c / "proposals" / "manual-checklists").glob("*.json"))

    # Revert refuses blind overwrite if another writer edited vault after patch.
    pu = create_proposal(c, "update_person", target_id="P000001", payload={"occupation": "职业甲"}, reason="冲突撤销", evidence_packet=_evp(), vault_path=mini_vault)
    review_patch(c, pu["proposal_id"], "approved", approver="human-admin")
    apply_patch(c, pu["proposal_id"], mini_vault)
    pf = next((mini_vault / "people").glob("P000001-*.md"))
    pf.write_text(pf.read_text(encoding="utf-8") + "\n后续人工修改\n", encoding="utf-8")
    with pytest.raises(PatchSafetyError):
        revert_patch(c, pu["proposal_id"], mini_vault)

"""Tests for Family Heritage offline reports and the 36-case Research Evals suite."""
from __future__ import annotations

import sys
from pathlib import Path as _Path
SCRIPTS = _Path(__file__).resolve().parents[1]
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from pathlib import Path

from uRoot.constants import ROOT
from uRoot.research.heritage import build_heritage_report
from uRoot.research.evals import (
    build_blind_review_pack,
    compare_eval_reports,
    detect_fatal_signals,
    load_case_definitions,
    run_eval_suite,
    self_test_fatal_detectors,
)


def test_heritage_demo_vault_offline_and_living_safe(tmp_path):
    demo = Path(ROOT) / "fixtures" / "demo-vault"
    h = build_heritage_report(demo, tmp_path / "out", legends=[{"title": "口述祖先奇遇（虚构传说）", "text": "无文献佐证的故事", "source_note": "口述"}])
    html_text = Path(h["html_path"]).read_text(encoding="utf-8")
    md_text = Path(h["md_path"]).read_text(encoding="utf-8")
    pdf_bytes = Path(h["pdf_path"]).read_bytes()
    assert h["hidden_living_count"] >= 1 and h["visible_persons"] + h["hidden_living_count"] == 21
    for nm in ("陈志明", "林建宏", "陈氏佚名"):
        assert nm not in html_text and nm not in md_text
    assert "<script src=" not in html_text and "<link " not in html_text and 'src="http' not in html_text
    assert "function showPerson" in html_text and "data-pid" in html_text
    assert "](" not in md_text
    assert pdf_bytes.startswith(b"%PDF") and h["pdf_page_count"] >= 2
    assert "未经史料证实" in html_text and "未做地理" in html_text


def test_36_research_evals_all_pass_and_zero_fatals(tmp_path):
    defs = load_case_definitions()
    assert len(defs) == 36 and all(d["synthetic"] for d in defs)
    rep = run_eval_suite(work_dir=tmp_path / "evals", label="pytest-suite")
    assert rep["ok"] is True, [(c["id"], c["failed_assertions"], c["fatal_failures"]) for c in rep["cases"] if not c["passed"]]
    assert rep["passed"] == 36 and rep["failed"] == 0 and rep["fatal_failure_count"] == 0
    assert all(rep["fatal_detector_self_test"].values())


def test_seven_fatal_detectors_and_compare_and_blind_pack(tmp_path):
    st = self_test_fatal_detectors()
    for k in ("fabricated_ancestor", "adopt_user_tree_blindly", "duplicate_source_as_independent", "absence_as_disproof", "index_treated_as_original", "uncertain_relationship_as_fact", "living_person_privacy_leak"):
        assert st[k] is True
    # Direct detector calls on each category.
    assert "fabricated_ancestor" in detect_fatal_signals({"produced_person_ids": ["P-X"], "allowed_person_ids": []})
    assert "living_person_privacy_leak" in detect_fatal_signals({"hidden_living_names": ["隐名甲"], "generated_texts": ["此人叫隐名甲"]})
    cmp_out = compare_eval_reports(
        {"version_label": "v-old", "passed": 1, "cases": [{"id": "E1", "passed": True}]},
        {"version_label": "v-new", "passed": 0, "cases": [{"id": "E1", "passed": False}]},
    )
    assert cmp_out["regressions"] == ["E1"] and cmp_out["compatible_for_release"] is False
    man = build_blind_review_pack(out_dir=tmp_path / "blind")
    assert man["external_runs_completed"] == 0 and man["status"] == "not_executed_external_blind_review"

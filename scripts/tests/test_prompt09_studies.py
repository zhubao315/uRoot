"""Prompt 09 tests: five cross-module examples and unified report."""
from __future__ import annotations

import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from uRoot.research.cross_module_studies import (
    EXAMPLE_IDS,
    build_cross_module_examples,
    generate_unified_report,
)
from uRoot.research.entity_link import is_safe_public_ref


def test_five_examples_all_synthetic_and_candidate_only():
    examples = build_cross_module_examples()
    assert [e["example_id"] for e in examples] == list(EXAMPLE_IDS)
    for e in examples:
        assert e["synthetic"] is True
        assert e["verification_status"] == "synthetic_not_real"
        assert e["candidate_identity"] is True
        assert e["reviewer_required"] is True
        assert e["auto_confirmed"] is False
        assert is_safe_public_ref(e)
        assert all(s.startswith("T") for s in e["workflow_steps"])


def test_unified_report_honest_stats_and_boundaries():
    report = generate_unified_report()
    md = report["markdown"]
    assert report["real_external_dataset_records"] == 0
    assert report["real_stats"]["indexed_items"] == 323  # 0.1.0 baseline 226 + Prompt 03 20 surnames + Prompt 04 10 clans + Prompt 05 10 jiapu + Prompt 06 16 ytree + Prompt 07 10 migration + 23 places + Prompt 09 3 services + 5 stages
    assert report["public_track"]["public_nodes_added"] == 317  # 323 - 6 synthetic
    assert "synthetic_not_real" in md
    assert "共享匹配关系群组" in md
    assert "NOT VERIFIED" in md
    assert "自动写库" in md or "不自动写库" in md
    assert len(report["workflow17"]["step_ids"]) == 17

"""End-to-end tests across the three fictional family case studies A, B and C."""
from __future__ import annotations

import sys
from pathlib import Path as _Path
SCRIPTS = _Path(__file__).resolve().parents[1]
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import pytest

from uRoot.research.e2e import run_all_e2e


@pytest.fixture(scope="module")
def e2e_results(tmp_path_factory):
    root = tmp_path_factory.mktemp("e2e-families")
    return run_all_e2e(root / "work", root / "samples")


def test_all_three_families_pass_all_checks(e2e_results):
    assert e2e_results["ok"] is True
    for letter in ("A", "B", "C"):
        c = e2e_results["cases"][letter]
        assert c["synthetic"] and c["all_checks_passed"]
        assert c["vault_initial_validation_ok"] and c["seven_registers_present"]
        assert c["orchestrator"]["parallelism_observed"] and c["orchestrator"]["execution_kind"] == "local_deterministic_simulation"
        assert c["patch_safety"]["rejected_unapproved"] == 1 and c["patch_safety"]["weak_gps_blocked"] == 1
        assert c["patch_safety"]["reverted_exact"] == 1 and c["patch_safety"]["validate_vault_ok_final"]
        assert c["heritage"]["hidden_name_absent_in_outputs"] and c["gedcom"]["living_excluded"] and c["gedcom"]["export_and_validate_ok"]


def test_independence_and_gps_specific_outcomes_per_family(e2e_results):
    a, b, c = (e2e_results["cases"][k] for k in ("A", "B", "C"))
    # A: Proven primary birth claim; derivative copy collapses (not proven); jisi relation rated.
    assert a["gps"]["claim_statuses"]["CLM-A-BIRTH"] == "proven"
    assert a["gps"]["claim_statuses"]["CLM-A-COPY-REL"] != "proven"
    assert a["document_intelligence"]["htr_hits_count"] >= 1
    # B: proven from church book + court inventory; index-only request for Proven refused.
    assert b["gps"]["claim_statuses"]["CLM-B-BIRTH"] == "proven"
    assert b["gps"]["claim_statuses"]["CLM-B-INDEX-ONLY"] != "proven"
    assert b["gps"]["requested_status_overrides_ignored"] >= 1
    # C: manifest + jiapu proven; manifest + its derived index NOT two independent groups (claim not Proven).
    assert c["gps"]["claim_statuses"]["CLM-C-ORIGIN"] == "proven"
    assert c["gps"]["claim_statuses"]["CLM-C-INDEX-DUP"] != "proven"
    # Heritage artifacts exist inside output dirs (relative paths present and non-null).
    for fam in (a, b, c):
        assert fam["heritage"]["pdf_page_count"] >= 2

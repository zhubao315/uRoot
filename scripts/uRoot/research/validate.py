"""Repository-level validator for the uRoot Research Engine (scripts/validate-research)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .. import __version__
from ..constants import ROOT
from .constants import PATCH_ACTIONS, ROLES, TASK_STATUSES
from .roles import load_roles, validate_role_catalog

REQUIRED_SPECS = (
    "spec/agentic-research-architecture.md",
    "spec/research-orchestrator.md",
    "spec/gps-evidence-framework.md",
    "spec/source-independence.md",
    "spec/red-team-research.md",
    "spec/research-case-data-model.md",
    "spec/research-state-and-resume.md",
    "spec/agent-evaluation-framework.md",
    "spec/family-report-generation.md",
    "spec/upstream-integration-plan.md",
)
REQUIRED_REPORTS = (
    "reports/orchestrator-implementation.md",
    "reports/evidence-engine-test.md",
    "reports/agent-workflow-test.md",
    "reports/document-intelligence-test.md",
    "reports/research-evals.md",
    "reports/family-heritage-report-test.md",
    "reports/final-integration-audit.md",
)


def validate_research(root: str | Path = ROOT, *, require_docs: bool = True) -> dict[str, Any]:
    root = Path(root)
    errors: list[str] = []
    rc = validate_role_catalog(root)
    if not rc["ok"]:
        errors.extend(rc["errors"])
    if __version__ != "0.0.1":
        errors.append(f"package __version__ must be 0.0.1, got {__version__!r}")
    # Role files present for all 8 roles and no duplicate codes.
    roles = load_roles(root)
    codes = [r.get("code") for r in roles.values()]
    if sorted(codes) != [f"T0{i}" for i in range(1, 9)]:
        errors.append(f"role codes must be T01..T08 uniquely, got {codes}")

    schemas = sorted((root / "schema" / "research").glob("*.json")) if (root / "schema" / "research").is_dir() else []
    for sp in schemas:
        try:
            d = json.loads(sp.read_text(encoding="utf-8"))
            if not isinstance(d, dict) or d.get("type") != "object":
                errors.append(f"{sp.relative_to(root)}: JSON Schema must be an object schema")
        except Exception as exc:
            errors.append(f"{sp.relative_to(root)}: invalid JSON {exc}")
    if len(schemas) < 4:
        errors.append(f"expected >=4 research JSON schemas under schema/research, found {len(schemas)}")

    if require_docs:
        for rel in (*REQUIRED_SPECS, *REQUIRED_REPORTS, "THIRD_PARTY_NOTICES.md"):
            p = root / rel
            if not p.is_file():
                errors.append(f"missing research deliverable doc: {rel}")
            elif len(p.read_text(encoding="utf-8").strip()) < 600:
                errors.append(f"research deliverable doc unexpectedly short (<600 chars): {rel}")

    return {
        "ok": not errors,
        "version": __version__,
        "role_catalog_ok": rc["ok"],
        "role_count": rc["role_count"],
        "schemas_checked": len(schemas),
        "spec_docs_required": len(REQUIRED_SPECS),
        "report_docs_required": len(REQUIRED_REPORTS),
        "errors": errors,
        "constants": {"task_statuses": list(TASK_STATUSES), "roles": list(ROLES), "patch_actions": list(PATCH_ACTIONS)},
    }


def main_validate_research() -> int:
    rep = validate_research()
    print(f"validate-research: {'PASS' if rep['ok'] else 'FAIL'} (version={rep['version']}, roles={rep['role_count']}, schemas={rep['schemas_checked']})")
    for e in rep["errors"]:
        print(f"  ERROR: {e}")
    return 0 if rep["ok"] else 1

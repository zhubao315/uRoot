"""CLI for uRoot Research Engine (entry point: scripts/research)."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .case import create_case, run_light_query
from .constants import GPS_STATUSES, ROLES
from .docintel import gedcom_check, hash_artifact, htr_search
from .evidence import audit_evidence, evaluate_claim
from .heritage import build_heritage_report
from .orchestrator import (
    build_plan,
    execute_ready_tasks,
    export_task_packages,
    ingest_external_result,
)
from .patch import apply_patch, create_proposal, revert_patch, review_patch
from .state import resume_case, update_research_state


def _print(obj) -> None:
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="research", description="uRoot Global Genealogy AI Research Engine 0.0.1")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("init-case")
    p.add_argument("case_dir")
    p.add_argument("--case-id", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--vault-path", default=None)
    p.add_argument("--max-workers", type=int, default=4)

    p = sub.add_parser("light")
    p.add_argument("question")
    p.add_argument("--vault-path", default=None)

    p = sub.add_parser("plan")
    p.add_argument("case_dir")
    p.add_argument("--objective", default=None)

    p = sub.add_parser("run")
    p.add_argument("case_dir")
    p.add_argument("--max-workers", type=int, default=None)

    p = sub.add_parser("resume")
    p.add_argument("case_dir")

    p = sub.add_parser("export-packages")
    p.add_argument("case_dir")

    p = sub.add_parser("ingest-result")
    p.add_argument("case_dir")
    p.add_argument("task_id")
    p.add_argument("envelope_json")

    p = sub.add_parser("hash-artifact")
    p.add_argument("path")

    p = sub.add_parser("htr-search")
    p.add_argument("query")
    p.add_argument("texts", nargs="+")

    p = sub.add_parser("gedcom-check")
    p.add_argument("path")
    p.add_argument("--version", default=None)

    p = sub.add_parser("eval")
    p.add_argument("claim_json")
    p.add_argument("sources_json")

    p = sub.add_parser("audit")
    p.add_argument("case_dir")

    p = sub.add_parser("propose")
    p.add_argument("case_dir")
    p.add_argument("proposal_json")

    p = sub.add_parser("review")
    p.add_argument("case_dir")
    p.add_argument("proposal_id")
    p.add_argument("decision", choices=["approved", "rejected"])
    p.add_argument("--approver", required=True)
    p.add_argument("--note", default="")

    p = sub.add_parser("apply-patch")
    p.add_argument("case_dir")
    p.add_argument("proposal_id")
    p.add_argument("--vault-path", default=None)
    p.add_argument("--second-confirmation", action="store_true")

    p = sub.add_parser("revert-patch")
    p.add_argument("case_dir")
    p.add_argument("proposal_id")

    p = sub.add_parser("heritage")
    p.add_argument("vault_path")
    p.add_argument("out_dir")
    p.add_argument("--title", default=None)

    p = sub.add_parser("evals")
    p.add_argument("--cases-dir", default=None)
    p.add_argument("--work-dir", required=True)
    p.add_argument("--out", default=None)

    args = ap.parse_args(argv)
    if args.cmd == "init-case":
        c = create_case(args.case_dir, args.case_id, args.title, vault_path=args.vault_path, max_workers=args.max_workers)
        _print({"ok": True, "case_dir": str(c)})
    elif args.cmd == "light":
        _print(run_light_query(args.question, vault_path=args.vault_path))
    elif args.cmd == "plan":
        _print({"tasks": [t["task_id"] for t in build_plan(args.case_dir, objective=args.objective)]})
    elif args.cmd == "run":
        _print(execute_ready_tasks(args.case_dir, max_workers=args.max_workers))
    elif args.cmd == "resume":
        _print(resume_case(args.case_dir))
    elif args.cmd == "export-packages":
        _print(export_task_packages(args.case_dir))
    elif args.cmd == "ingest-result":
        env = json.loads(Path(args.envelope_json).read_text(encoding="utf-8"))
        _print(ingest_external_result(args.case_dir, args.task_id, env))
    elif args.cmd == "hash-artifact":
        _print(hash_artifact(args.path))
    elif args.cmd == "htr-search":
        _print(htr_search(args.query, args.texts))
    elif args.cmd == "gedcom-check":
        _print(gedcom_check(args.path, args.version))
    elif args.cmd == "eval":
        claim = json.loads(Path(args.claim_json).read_text(encoding="utf-8"))
        sources = json.loads(Path(args.sources_json).read_text(encoding="utf-8"))
        _print(evaluate_claim(claim, sources))
    elif args.cmd == "audit":
        from .case import load_collection

        cdir = Path(args.case_dir)
        _print(audit_evidence(load_collection(cdir, "claims"), load_collection(cdir, "relationships"), load_collection(cdir, "sources")))
    elif args.cmd == "propose":
        spec = json.loads(Path(args.proposal_json).read_text(encoding="utf-8"))
        _print(create_proposal(args.case_dir, **spec))
    elif args.cmd == "review":
        _print(review_patch(args.case_dir, args.proposal_id, args.decision, approver=args.approver, note=args.note))
    elif args.cmd == "apply-patch":
        _print(apply_patch(args.case_dir, args.proposal_id, args.vault_path, second_confirmation=args.second_confirmation))
    elif args.cmd == "revert-patch":
        _print(revert_patch(args.case_dir, args.proposal_id))
    elif args.cmd == "heritage":
        _print(build_heritage_report(args.vault_path, args.out_dir, title=args.title))
    elif args.cmd == "evals":
        from .evals import run_eval_suite

        rep = run_eval_suite(args.cases_dir, args.work_dir)
        if args.out:
            Path(args.out).write_text(json.dumps(rep, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        _print({k: rep[k] for k in ("total", "passed", "failed", "fatal_failure_count", "ok")})
        return 0 if rep["ok"] else 1
    return 0

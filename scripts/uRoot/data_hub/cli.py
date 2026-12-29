"""CLI entry points for uRoot Open Research Data Hub.

Commands: data-registry-validate, data-audit, data-fetch, data-update, data-report.
None of these fetch remote data by default; CI never runs a bulk fetch.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

from ..constants import ROOT
from .constants import DATA_HUB_VERSION, OFFLINE_SIMULATION_LABEL
from .literature import build_query_plan
from .registry import audit_data_hub, classify_operations, load_registry, verify_checksums


def _print_json(payload: dict[str, Any]) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))


def main_registry_validate(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="data-registry-validate")
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    reg = load_registry(args.root)
    chk = verify_checksums(args.root)
    ok = reg["ok"] and chk["ok"]
    if args.json:
        _print_json({"ok": ok, "errors": reg["errors"] + chk["errors"], "stats": reg["stats"]})
    else:
        print(f"data-registry-validate: {'PASS' if ok else 'FAIL'} (version={DATA_HUB_VERSION}, sources={reg['stats']['source_count']}, datasets={reg['stats']['dataset_count']})")
        for e in reg["errors"] + chk["errors"]:
            print(f"  ERROR: {e}")
        if ok:
            print("  license tiers A-I enforced; no unauthorized public data.")
    return 0 if ok else 1


def main_data_audit(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="data-audit")
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    rep = audit_data_hub(args.root)
    if args.json:
        _print_json(rep)
    else:
        print(f"data-audit: {'PASS' if rep['ok'] else 'FAIL'} (sources={rep['stats']['source_count']}, datasets={rep['stats']['dataset_count']}, checksum_files={rep['checksum_files_checked']})")
        for e in rep["errors"]:
            print(f"  ERROR: {e}")
    return 0 if rep["ok"] else 1


def main_data_fetch(argv: list[str] | None = None) -> int:
    """Explicit, license-gated fetch.  Never runs in CI by default."""
    ap = argparse.ArgumentParser(prog="data-fetch")
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--source-id", required=True)
    ap.add_argument("--query", default="")
    ap.add_argument("--limit", type=int, default=25)
    ap.add_argument("--api-key-env", default="")
    ap.add_argument("--allow-network", action="store_true")
    args = ap.parse_args(argv)
    reg = load_registry(args.root)
    src = reg["sources"].get(args.source_id)
    if not src:
        print(f"data-fetch: FAIL unknown source_id {args.source_id!r}")
        return 1
    ops = classify_operations(
        src["reuse_class"],
        explicit_allowed=src.get("allowed_operations"),
        explicit_forbidden=src.get("restricted_operations"),
    )
    if "metadata_search" not in ops["allowed_operations"]:
        print(f"data-fetch: FAIL source {args.source_id} forbids metadata_search ({ops['status_class']})")
        return 1
    api_key = os.environ.get(args.api_key_env) if args.api_key_env else None
    if args.allow_network:
        # Live connectors are intentionally not shipped; credentials are never
        # read from files.  Report honestly rather than simulating a live fetch.
        print(
            "data-fetch: BLOCKED live connector not implemented in this offline build; "
            f"use --api-key-env to supply credentials later (source={args.source_id}, "
            f"reuse_class={src['reuse_class']})."
        )
        return 2
    out = {
        "ok": True,
        "status": "planned_offline_no_network",
        "execution_mode": OFFLINE_SIMULATION_LABEL,
        "source_id": args.source_id,
        "official_url": src["official_url"],
        "api_url": src.get("api_url"),
        "authentication": src.get("authentication"),
        "credentials_from_env_only": bool(args.api_key_env),
        "allowed_operations": ops["allowed_operations"],
        "forbidden_operations": ops["forbidden_operations"],
        "query": args.query,
        "limit": args.limit,
    }
    _print_json(out)
    return 0


def main_data_update(argv: list[str] | None = None) -> int:
    """Incremental update plan with ETag/Last-Modified and backoff (offline)."""
    ap = argparse.ArgumentParser(prog="data-update")
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--since", default=None)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    reg = load_registry(args.root)
    plan = build_query_plan(since=args.since, limit=25)
    plan["incremental_policy"] = reg["policy"].get("incremental", {})
    plan["rate_limit_and_backoff"] = reg["policy"].get("rate_limit_and_backoff", {})
    plan["etag_last_modified"] = True
    plan["resume_state"] = reg["policy"].get("resume_state", {})
    plan["default_ci_fetch"] = False
    if args.json:
        _print_json(plan)
    else:
        print(
            f"data-update: {'PASS' if plan['ok'] else 'FAIL'} "
            f"(planned_requests={plan['planned_requests']}, execution_mode={OFFLINE_SIMULATION_LABEL}, "
            "no remote fetch performed)"
        )
    return 0 if plan["ok"] else 1


def main_data_report(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="data-report")
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    rep = audit_data_hub(args.root)
    reg = load_registry(args.root)
    lines = [
        "# uRoot Open Research Data Hub 报告",
        "",
        f"> 版本 {DATA_HUB_VERSION} · 离线确定性审计（`{OFFLINE_SIMULATION_LABEL}`）· 默认不在 CI 抓取远程数据",
        "",
        f"- 来源总数：{rep['stats']['source_count']}",
        f"- 数据集总数：{rep['stats']['dataset_count']}",
        f"- 允许公开发布的数据集：{rep['stats']['public_dataset_count']}",
        f"- 校验文件数：{rep['checksum_files_checked']}",
        f"- 审计结论：{'PASS' if rep['ok'] else 'FAIL'}",
        "",
        "## reuse_class 分布",
        "",
        "| reuse_class | 来源数 |",
        "|---|---|",
    ]
    for rc, count in rep["stats"]["reuse_class_counts"].items():
        lines.append(f"| `{rc}` | {count} |")
    lines += [
        "",
        "## 操作上限（由 reuse_class 决定）",
        "",
        "| source_id | reuse_class | allowed | forbidden |",
        "|---|---|---|---|",
    ]
    for sid, src in sorted(reg["sources"].items()):
        ops = classify_operations(
            src["reuse_class"],
            explicit_allowed=src.get("allowed_operations"),
            explicit_forbidden=src.get("restricted_operations"),
        )
        lines.append(
            f"| `{sid}` | `{src['reuse_class']}` | {', '.join(ops['allowed_operations']) or '—'} | {', '.join(ops['forbidden_operations']) or '—'} |"
        )
    lines += [
        "",
        "## 诚实边界",
        "",
        "- 本报告不表示已在线逐馆核验；除明确标注在线抽查的条目外，`last_verified` 均为 `null`。",
        "- 原始数据、原始基因型、在世者资料与受限馆藏影像永不入库或公开。",
        "",
    ]
    if args.json:
        _print_json({"ok": rep["ok"], "report": "\n".join(lines), "errors": rep["errors"]})
    else:
        print("\n".join(lines))
    return 0 if rep["ok"] else 1

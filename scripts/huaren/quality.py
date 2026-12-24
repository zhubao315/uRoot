"""Release quality report generator."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import platform
import sys
from pathlib import Path

import yaml

from . import SCHEMA_VERSION, __version__
from .constants import ROOT
from .archives import validate_archives
from .gedcom import SUPPORTED_5, SUPPORTED_7, completeness_report, export_gedcom, validate_gedcom
from .privacy import audit_repo
from .prompts import validate_prompts
from .repo import validate_repo
from .vault import load_vault, validate_vault


def _check_line(name: str, ok: bool, detail: str) -> str:
    return f"| {name} | {'PASS' if ok else 'FAIL'} | {detail} |"


def build_quality_report(root: str | Path = ROOT, *, generated_at: str | None = None) -> tuple[str, bool, dict]:
    root = Path(root).resolve()
    generated_at = generated_at or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    demo = root / "fixtures" / "demo-vault"
    minimal = root / "fixtures" / "minimal-vault"

    repo_res = validate_repo(root)
    archive_res = validate_archives(root)
    prompt_res = validate_prompts(root)
    privacy_res = audit_repo(root)
    vault_results = {}
    for name, path in (("demo-vault", demo), ("minimal-vault", minimal)):
        if path.is_dir():
            vr = validate_vault(path)
            vault_results[name] = vr

    gedcom_results: list[dict] = []
    if demo.is_dir():
        v = load_vault(demo)
        for ver in (SUPPORTED_7, SUPPORTED_5):
            text, rep = export_gedcom(demo, ver)
            val = validate_gedcom(text, ver)
            comp = completeness_report(demo, version=ver)
            gedcom_results.append(
                {
                    "version": ver,
                    "ok": rep.ok and val.ok,
                    "characters": len(text),
                    "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
                    "export_info": rep.info,
                    "validation": val.info,
                    "errors": rep.errors + val.errors,
                    "warnings": rep.warnings + val.warnings,
                    "completeness": comp,
                }
            )

    all_ok = (
        repo_res.ok
        and archive_res.ok
        and prompt_res.ok
        and privacy_res["ok"]
        and all(v.ok for v in vault_results.values())
        and all(g["ok"] for g in gedcom_results)
    )

    demo_stats = vault_results.get("demo-vault").stats if vault_results.get("demo-vault") else {}
    counts = demo_stats.get("counts", {})
    manifest = root / "spec" / "upstream_archives_sha256.txt"
    manifest_sha = hashlib.sha256(manifest.read_bytes()).hexdigest() if manifest.is_file() else "missing"

    lines: list[str] = []
    lines.append("# 华人寻根 · Release Quality Report")
    lines.append("")
    lines.append(f"- Generated: {generated_at}")
    lines.append(f"- Kit version: `{__version__}` · schema `{SCHEMA_VERSION}`")
    lines.append(f"- Repository root: `{root.name}`")
    lines.append(f"- Overall status: **{'PASS' if all_ok else 'FAIL'}**")
    lines.append("")
    lines.append("## Validation summary")
    lines.append("")
    lines.append("| Check | Result | Detail |")
    lines.append("|---|---|---|")
    lines.append(
        _check_line(
            "validate-repo",
            repo_res.ok,
            f"{len(repo_res.errors)} errors, {len(repo_res.warnings)} warnings, "
            f"{repo_res.stats.get('links_checked', 0)} links checked",
        )
    )
    lines.append(
        _check_line(
            "validate-archives",
            archive_res.ok,
            f"{archive_res.stats.get('upstream_guides')} upstream guides byte-preserved; "
            f"{archive_res.stats.get('new_guides')} new guides; total {archive_res.stats.get('total_guides')}",
        )
    )
    lines.append(
        _check_line(
            "validate-prompts",
            prompt_res.ok,
            f"{prompt_res.stats.get('numbered_prompts')} prompts, "
            f"{prompt_res.stats.get('review_cards')} review cards, "
            f"{len(prompt_res.stats.get('user_templates', []))} user templates",
        )
    )
    for name, vr in vault_results.items():
        lines.append(
            _check_line(
                f"validate-vault ({name})",
                vr.ok,
                f"{vr.stats.get('total_entities', 0)} entities, {len(vr.errors)} errors",
            )
        )
    lines.append(
        _check_line(
            "privacy-audit-repo",
            privacy_res["ok"],
            f"{privacy_res['scanned_files']} files scanned, {len(privacy_res['findings'])} PII findings, "
            f"{len(privacy_res['fixture_files_missing_marker'])} fixture marker gaps",
        )
    )

    lines.append("")
    lines.append("## Archive preservation")
    lines.append("")
    lines.append(f"- Baseline manifest: `spec/upstream_archives_sha256.txt` (SHA-256 `{manifest_sha}`)")
    lines.append(f"- Upstream archive guides preserved byte-for-byte: **{archive_res.stats.get('upstream_guides', 0)} / 24**")
    lines.append(f"- New Chinese/diaspora archive guides validated: **{archive_res.stats.get('new_guides', 0)} / 21**")
    lines.append(f"- Total archive guides: **{archive_res.stats.get('total_guides', 0)} / 45**")
    lines.append(f"- New guides with `verification_status: verified`: {archive_res.stats.get('verified_new_guides', 0)}")
    lines.append("- Guides marked `desk_checked` or `needs_verification` state their verification limits in frontmatter and in `## 最近核验`.")
    if archive_res.errors:
        lines.append("")
        lines.append("Archive errors:")
        for e in archive_res.errors:
            lines.append(f"- {e}")

    lines.append("")
    lines.append("## Demo vault coverage (fictional data)")
    lines.append("")
    lines.append("| Entity type | Count |")
    lines.append("|---|---:|")
    for etype, count in counts.items():
        lines.append(f"| `{etype}` | {count} |")
    lines.append(f"| **Total** | **{sum(counts.values())}** |")
    lines.append("")
    lines.append("All people, records and cases in `fixtures/` and `examples/` are explicitly synthetic/fictional and are not connected to real individuals or archives.")

    lines.append("")
    lines.append("## GEDCOM export checks (demo vault)")
    lines.append("")
    lines.append("| Version | Result | Individuals | Families | Sources | SHA-256 (first 16) |")
    lines.append("|---|---|---:|---:|---:|---|")
    for g in gedcom_results:
        info = g["validation"] or {}
        lines.append(
            f"| {g['version']} | {'PASS' if g['ok'] else 'FAIL'} | {info.get('individuals', 0)} | "
            f"{info.get('families', 0)} | {info.get('sources', 0)} | `{g['sha256'][:16]}` |"
        )
    if gedcom_results:
        comp = gedcom_results[0]["completeness"]
        lines.append("")
        lines.append(
            "Shareable export excludes living/unknown-status people by default; demo export: "
            f"{comp['counts']['people_exported']} of {comp['counts']['people_total']} people; "
            f"excluded: {', '.join(comp['living_or_unknown_excluded']) or 'none'}."
        )
        lines.append(
            "Completeness gaps are advisory (missing dates/places/sources are reported, not fabricated)."
        )
        for g in gedcom_results:
            for e in g["errors"]:
                lines.append(f"- GEDCOM {g['version']} error: {e}")

    lines.append("")
    lines.append("## Privacy and synthetic markers")
    lines.append("")
    lines.append(f"- Files scanned (excluding upstream archive baseline and private denylist): {privacy_res['scanned_files']}")
    lines.append(f"- PII-pattern findings: {len(privacy_res['findings'])}")
    lines.append(f"- Fixture files missing synthetic markers: {len(privacy_res['fixture_files_missing_marker'])}")
    lines.append(f"- Optional private denylist terms loaded: {privacy_res['denylist_terms']}")
    lines.append("- Living or unknown-status people are excluded from the default shareable GEDCOM export.")
    if privacy_res["findings"]:
        lines.append("")
        lines.append("Privacy findings are listed below by rule/path (values redacted):")
        for f in privacy_res["findings"]:
            lines.append(f"- `{f['rule']}` at `{f['path']}:{f['line']}`")

    lines.append("")
    lines.append("## Toolchain")
    lines.append("")
    lines.append(f"- Python: {sys.version.split()[0]} ({platform.system()} {platform.machine()})")
    lines.append(f"- PyYAML: {yaml.__version__}")
    lines.append(f"- Kit: `{__version__}`")
    lines.append("- Optional lunar conversion dependency: `lunardate` (imported lazily; not required for year-level conversions)")
    lines.append("- Test runner: pytest (run in CI before this report is generated)")

    lines.append("")
    lines.append("## Remaining errors and warnings")
    lines.append("")
    if repo_res.errors:
        lines.append("### Errors")
        for e in repo_res.errors:
            lines.append(f"- {e}")
    if repo_res.warnings:
        lines.append("### Warnings")
        for w in repo_res.warnings:
            lines.append(f"- {w}")
    if not repo_res.errors:
        lines.append("No validation errors.")
    if not repo_res.warnings:
        lines.append("No validation warnings.")
    lines.append("")

    payload = {
        "ok": all_ok,
        "generated_at": generated_at,
        "repo_errors": repo_res.errors,
        "repo_warnings": repo_res.warnings,
        "archive_stats": archive_res.stats,
        "prompt_stats": prompt_res.stats,
        "vault_stats": {k: v.stats for k, v in vault_results.items()},
        "gedcom": [{k: v for k, v in g.items() if k != "completeness"} for g in gedcom_results],
        "privacy": privacy_res["summary"],
    }
    return "\n".join(lines) + "\n", all_ok, payload

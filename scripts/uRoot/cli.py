"""Command-line entry points used by the thin executable wrappers in scripts/."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from .constants import ROOT
from .archives import validate_archives
from .dates import (
    chinese_numeral_to_int,
    era_to_gregorian,
    ganzhi_for_year,
    ganzhi_year_candidates,
    normalize_date,
    parse_iso_date,
    republic_to_gregorian,
)
from .frontmatter import FrontmatterError
from .gedcom import (
    SUPPORTED_5,
    SUPPORTED_7,
    completeness_report,
    export_gedcom,
    normalize_export_version,
    validate_gedcom,
)
from .names import compare_names, compare_person_names
from .ocr import OCRBackendError, run_ocr
from .places import resolve_place
from .privacy import audit_repo, format_text_report
from .prompts import validate_prompts
from .repo import validate_repo
from .vault import load_vault, validate_vault


def _dump_json(obj: Any) -> None:
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def _add_root(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--root", default=str(ROOT), help="repository root (default: kit root)")


def main_validate_repo(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="validate-repo", description="Validate the complete uRoot repository")
    _add_root(ap)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--no-links", action="store_true")
    ap.add_argument("--no-privacy", action="store_true")
    args = ap.parse_args(argv)
    res = validate_repo(args.root, check_links=not args.no_links, check_privacy=not args.no_privacy)
    if args.json:
        _dump_json({"ok": res.ok, "errors": res.errors, "warnings": res.warnings, "stats": res.stats})
    else:
        print(f"validate-repo: {'PASS' if res.ok else 'FAIL'}")
        for e in res.errors:
            print(f"  ERROR: {e}")
        for w in res.warnings:
            print(f"  WARN: {w}")
        print(
            f"  archives={res.stats.get('archives', {}).get('total_guides')} "
            f"prompts={res.stats.get('prompts', {}).get('numbered_prompts')} "
            f"links_checked={res.stats.get('links_checked')} "
            f"errors={len(res.errors)} warnings={len(res.warnings)}"
        )
    return 0 if res.ok else 1


def main_validate_vault(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="validate-vault", description="Validate Markdown/YAML research vaults")
    ap.add_argument("paths", nargs="*", help="vault directories (default: fixture vaults)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    paths = [Path(p) for p in args.paths] or [
        ROOT / "fixtures" / "minimal-vault",
        ROOT / "fixtures" / "demo-vault",
    ]
    all_ok = True
    reports = []
    for path in paths:
        try:
            res = validate_vault(path)
        except Exception as exc:
            res = None
            all_ok = False
            reports.append({"vault": str(path), "ok": False, "errors": [str(exc)], "warnings": [], "stats": {}})
            continue
        all_ok = all_ok and res.ok
        reports.append(
            {
                "vault": str(path),
                "ok": res.ok,
                "errors": res.errors,
                "warnings": res.warnings,
                "stats": res.stats,
            }
        )
    if args.json:
        _dump_json({"ok": all_ok, "vaults": reports})
    else:
        for rep in reports:
            print(f"validate-vault [{rep['vault']}]: {'PASS' if rep['ok'] else 'FAIL'}")
            for e in rep["errors"]:
                print(f"  ERROR: {e}")
            for w in rep["warnings"]:
                print(f"  WARN: {w}")
            counts = rep.get("stats", {}).get("counts", {})
            if counts:
                print("  entities=" + ", ".join(f"{k}:{v}" for k, v in counts.items() if v))
    return 0 if all_ok else 1


def main_validate_archives(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="validate-archives", description="Validate preserved international archive guides and new Chinese/diaspora guides")
    _add_root(ap)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    res = validate_archives(args.root)
    if args.json:
        _dump_json({"ok": res.ok, "errors": res.errors, "warnings": res.warnings, "stats": res.stats})
    else:
        print(f"validate-archives: {'PASS' if res.ok else 'FAIL'}")
        for e in res.errors:
            print(f"  ERROR: {e}")
        for w in res.warnings:
            print(f"  WARN: {w}")
        s = res.stats
        print(
            f"  preserved={s.get('preserved_guides')} new={s.get('new_guides')} "
            f"total={s.get('total_guides')} verified_new={s.get('verified_new_guides')}"
        )
    return 0 if res.ok else 1


def main_validate_prompts(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="validate-prompts", description="Validate prompts, review cards and user templates")
    _add_root(ap)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    res = validate_prompts(args.root)
    if args.json:
        _dump_json({"ok": res.ok, "errors": res.errors, "warnings": res.warnings, "stats": res.stats})
    else:
        print(f"validate-prompts: {'PASS' if res.ok else 'FAIL'}")
        for e in res.errors:
            print(f"  ERROR: {e}")
        for w in res.warnings:
            print(f"  WARN: {w}")
        s = res.stats
        print(
            f"  numbered_prompts={s.get('numbered_prompts')} review_cards={s.get('review_cards')} "
            f"user_templates={len(s.get('user_templates', []))}"
        )
    return 0 if res.ok else 1


def main_privacy_audit_repo(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="privacy-audit-repo", description="Scan repository for PII patterns and verify synthetic fixture markers")
    _add_root(ap)
    ap.add_argument("--denylist", default=None, help="optional private denylist file (not committed)")
    ap.add_argument("--format", choices=["text", "json"], default="text")
    ap.add_argument("--no-fixtures", action="store_true", help="skip synthetic-marker checks")
    args = ap.parse_args(argv)
    report = audit_repo(args.root, denylist_path=args.denylist, check_fixtures=not args.no_fixtures)
    if args.format == "json":
        _dump_json(report)
    else:
        sys.stdout.write(format_text_report(report))
    return 0 if report["ok"] else 1


def _date_cmd(args: argparse.Namespace) -> int:
    record: dict[str, Any] = {}
    extra: dict[str, Any] = {}
    if args.raw:
        record["raw"] = args.raw
    if args.era:
        if args.era_year is None:
            raise SystemExit("--era requires --era-year")
        rec = {
            "raw": args.raw or f"{args.era}{args.era_year}年",
            "calendar": "regnal",
            "era": args.era,
            "era_year": args.era_year,
            "precision": "year",
        }
        record = rec
        extra["era_conversion"] = era_to_gregorian(args.era, args.era_year)
    elif args.republic_year is not None:
        record = {
            "raw": args.raw or f"民國{args.republic_year}年",
            "calendar": "republic",
            "republic_year": args.republic_year,
            "precision": "year",
        }
        extra["republic_conversion"] = {
            "republic_year": args.republic_year,
            "gregorian_year": republic_to_gregorian(args.republic_year),
        }
    elif args.ganzhi:
        rec: dict[str, Any] = {
            "raw": args.raw or f"{args.ganzhi}年",
            "calendar": "ganzhi",
            "ganzhi_year": args.ganzhi,
            "precision": "year",
        }
        if args.near is not None:
            rec["near_year"] = args.near
        record = rec
        extra["ganzhi_candidates"] = ganzhi_year_candidates(args.ganzhi)
    elif args.lunar_year is not None:
        rec = {
            "raw": args.raw or f"农历{args.lunar_year}-{args.lunar_month}-{args.lunar_day}",
            "calendar": "lunar",
            "year": args.lunar_year,
            "month": args.lunar_month,
            "day": args.lunar_day,
            "leap_month": bool(args.leap),
            "precision": "day" if args.lunar_day else "year",
        }
        record = rec
    elif args.gregorian:
        parsed = parse_iso_date(args.gregorian)
        record = {
            "raw": args.raw or args.gregorian,
            "calendar": "gregorian",
            "year": parsed["year"],
            "month": parsed["month"],
            "day": parsed["day"],
            "precision": "day",
        }
    elif args.raw:
        # auto-parse raw using normalize_date; it infers calendar from the text
        record = {"raw": args.raw}
        if args.near is not None:
            record["near_year"] = args.near
    else:
        raise SystemExit("provide one of --raw/--era/--republic-year/--ganzhi/--lunar-year/--gregorian")
    if args.near is not None and "near_year" not in record:
        record["near_year"] = args.near
    result = normalize_date(record, near_year=args.near)
    out = {
        "input": record,
        "raw_preserved": record.get("raw"),
        "normalized": result.get("gregorian"),
        "warnings": result.get("warnings", []),
        "notes": result.get("notes", []),
        **extra,
    }
    if args.near is not None:
        out["context_year"] = args.near
    _dump_json(out)
    return 0


def main_calendar_convert(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="calendar_convert",
        description="Convert Chinese era / Republic / Ganzhi / lunar dates without discarding the raw date",
    )
    ap.add_argument("--raw", help="raw date text such as 光緒二十三年 or 民國二十年")
    ap.add_argument("--near", type=int, help="context Gregorian year for selecting an ambiguous Ganzhi year")
    ap.add_argument("--era", help="era name, e.g. 光緒")
    ap.add_argument("--era-year", type=int)
    ap.add_argument("--republic-year", type=int)
    ap.add_argument("--ganzhi", help="two-character sexagenary year, e.g. 丁酉")
    ap.add_argument("--lunar-year", type=int)
    ap.add_argument("--lunar-month", type=int)
    ap.add_argument("--lunar-day", type=int)
    ap.add_argument("--leap", action="store_true")
    ap.add_argument("--gregorian", help="YYYY-MM-DD")
    args = ap.parse_args(argv)
    try:
        return _date_cmd(args)
    except (ValueError, KeyError) as exc:
        _dump_json({"ok": False, "error": str(exc)})
        return 2


def main_name_match(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="name_match", description="Conservative name candidate comparison (never merges people)")
    ap.add_argument("--a")
    ap.add_argument("--b")
    ap.add_argument("--vault", help="vault directory for comparing two person records")
    ap.add_argument("--person-a")
    ap.add_argument("--person-b")
    args = ap.parse_args(argv)
    try:
        if args.vault:
            if not (args.person_a and args.person_b):
                raise SystemExit("--vault requires --person-a and --person-b")
            v = load_vault(args.vault)
            pa, pb = v.entities.get(args.person_a), v.entities.get(args.person_b)
            if not pa or not pb or pa.entity_type != "person" or pb.entity_type != "person":
                raise SystemExit("both person ids must exist in the vault")
            out = compare_person_names(pa.meta, pb.meta)
        else:
            if not (args.a and args.b):
                raise SystemExit("provide --a and --b (or --vault/--person-a/--person-b)")
            out = compare_names(args.a, args.b)
        _dump_json(out)
        return 0
    except SystemExit as exc:
        _dump_json({"ok": False, "error": str(exc)})
        return 2
    except Exception as exc:
        _dump_json({"ok": False, "error": str(exc)})
        return 2


def main_place_resolve(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="place_resolve", description="Conservative historical place hints")
    ap.add_argument("query", nargs="+")
    args = ap.parse_args(argv)
    out = resolve_place(" ".join(args.query))
    _dump_json(out)
    return 0


def main_gedcom_export(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="gedcom_export", description="Export a uRoot vault to GEDCOM 7.0.18 or 5.5.1")
    ap.add_argument("vault")
    ap.add_argument("--version", default=SUPPORTED_7, help="7.0.18 (default) or 5.5.1")
    ap.add_argument("-o", "--output", default="-", help="output .ged path, or - for stdout")
    ap.add_argument("--include-living", action="store_true", help="private local export: include living and unknown-status people")
    ap.add_argument("--export-date", default="24 DEC 2026")
    ap.add_argument("--report-json", help="write export/completeness report as JSON")
    args = ap.parse_args(argv)
    try:
        version = normalize_export_version(args.version)
        text, report = export_gedcom(
            args.vault, version, include_living=args.include_living, export_date=args.export_date
        )
        check = validate_gedcom(text, version)
        comp = completeness_report(args.vault, version=version, include_living=args.include_living)
        payload = {
            "ok": report.ok and check.ok,
            "export": report.info,
            "export_errors": report.errors,
            "validation": {"ok": check.ok, "errors": check.errors, "warnings": check.warnings, "info": check.info},
            "completeness": comp,
        }
        if args.report_json:
            Path(args.report_json).write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if args.output == "-":
            sys.stdout.write(text)
            print(json.dumps(payload, ensure_ascii=False, indent=2), file=sys.stderr)
        else:
            Path(args.output).write_bytes(text.encode("utf-8"))
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0 if payload["ok"] else 1
    except Exception as exc:
        _dump_json({"ok": False, "error": str(exc)})
        return 2


def main_gedcom_validate(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="gedcom_validate", description="Validate GEDCOM 7.0.18 / 5.5.1 structure and run completeness checks")
    ap.add_argument("path")
    ap.add_argument("--version", default=None)
    ap.add_argument("--completeness-vault", default=None)
    ap.add_argument("--include-living", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    try:
        raw = Path(args.path).read_bytes()
        text = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        out = {"ok": False, "errors": [f"file is not valid UTF-8: {exc}"], "warnings": [], "info": {}}
        _dump_json(out) if args.json else print(f"gedcom_validate: FAIL\n  ERROR: {out['errors'][0]}")
        return 1
    try:
        version = normalize_export_version(args.version) if args.version else None
    except ValueError as exc:
        out = {"ok": False, "errors": [str(exc)], "warnings": [], "info": {}}
        _dump_json(out) if args.json else print(out["errors"][0])
        return 2
    res = validate_gedcom(text, version)
    out = {"ok": res.ok, "errors": res.errors, "warnings": res.warnings, "info": res.info}
    if args.completeness_vault:
        try:
            out["completeness"] = completeness_report(
                args.completeness_vault,
                version=version or SUPPORTED_7,
                include_living=args.include_living,
            )
        except Exception as exc:
            out["completeness_error"] = str(exc)
            out["ok"] = False
    if args.json:
        _dump_json(out)
    else:
        print(f"gedcom_validate: {'PASS' if out['ok'] else 'FAIL'}")
        for e in out["errors"]:
            print(f"  ERROR: {e}")
        for w in out["warnings"]:
            print(f"  WARN: {w}")
        info = out.get("info", {})
        if info:
            print(
                f"  detected={info.get('detected_version')} individuals={info.get('individuals')} "
                f"families={info.get('families')} sources={info.get('sources')} lines={info.get('lines')}"
            )
        if "completeness" in out:
            comp = out["completeness"]
            print("  completeness: " + json.dumps(comp.get("missing", {}), ensure_ascii=False))
    return 0 if out["ok"] else 1


def main_ocr_pipeline(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="ocr_pipeline", description="Run review-first OCR; raw text saved separately from draft markers")
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--backend", choices=["mock", "tesseract"], default="mock")
    ap.add_argument("--document-id", default="DOC0001")
    ap.add_argument("--start-id", default="TRN0001")
    ap.add_argument("--threshold", type=float, default=0.8)
    ap.add_argument("--date", default="2026-12-24")
    ap.add_argument("--tesseract-lang", default="chi_tra+eng")
    ap.add_argument("--source-id", action="append", default=[])
    ap.add_argument("--synthetic", action="store_true")
    args = ap.parse_args(argv)
    try:
        manifest = run_ocr(
            args.input,
            args.output,
            backend=args.backend,
            document_id=args.document_id,
            start_id=args.start_id,
            threshold=args.threshold,
            date=args.date,
            tesseract_lang=args.tesseract_lang,
            source_ids=args.source_id,
            synthetic=args.synthetic,
        )
        _dump_json({"ok": True, "manifest": manifest})
        return 0
    except (OCRBackendError, ValueError, OSError) as exc:
        _dump_json({"ok": False, "error": str(exc)})
        return 2

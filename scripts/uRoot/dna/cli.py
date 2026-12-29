"""CLI for uRoot DNA research (entry point: scripts/dna-research)."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from .agents import (
    detect_prompt_injection,
    dna_evals,
    generate_dna_report,
    generate_hypotheses,
    role_capability_matrix,
    run_dna_research_cycle,
)
from .analysis import analyze_profile
from .evidence_network import build_evidence_network, generate_evidence_report
from .importers import (
    import_haplogroups,
    import_matches,
    import_segments,
    import_shared_matches,
)
from .models import (
    DNAClaim,
    DNACluster,
    DNAMatch,
    DNAProfile,
    DNASegment,
    DNATriangulation,
    HaplogroupObservation,
)
from .store import DNAVaultStore


def _dump(data: Any) -> None:
    sys.stdout.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def _read(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")


def cmd_import_matches(args: argparse.Namespace) -> int:
    store = DNAVaultStore(args.store)
    store.ensure_layout()
    existing = store.load_typed("matches")
    matches, report, profile = import_matches(
        _read(args.input),
        Path(args.input).name,
        profile_id=args.profile_id,
        provider=args.provider,
        genome_build=args.genome_build,
    )
    # Cross-import dedupe against existing store records.
    existing_keys = {(m.profile_id, m.external_match_id) for m in existing}
    kept = []
    skipped = 0
    for m in matches:
        if (m.profile_id, m.external_match_id) in existing_keys:
            skipped += 1
            continue
        existing_keys.add((m.profile_id, m.external_match_id))
        kept.append(m)
    report.duplicates += skipped
    report.rows_accepted = len(kept)
    store.save_records("matches", kept)
    if not any(p.profile_id == profile.profile_id for p in store.load_typed("kits")):
        store.save_record("kits", profile)
    store.save_record("reports", report)
    _dump({"ok": True, "report": report.to_dict(), "saved_matches": len(kept), "profile_id": profile.profile_id})
    return 0


def cmd_import_segments(args: argparse.Namespace) -> int:
    store = DNAVaultStore(args.store)
    store.ensure_layout()
    existing = store.load_typed("segments")
    segments, report = import_segments(
        _read(args.input),
        Path(args.input).name,
        profile_id=args.profile_id,
        genome_build_default=args.genome_build,
    )
    existing_ids = {s.segment_id for s in existing}
    kept = [s for s in segments if s.segment_id not in existing_ids]
    report.duplicates += len(segments) - len(kept)
    report.rows_accepted = len(kept)
    store.save_records("segments", kept)
    store.save_record("reports", report)
    _dump({"ok": True, "report": report.to_dict(), "saved_segments": len(kept)})
    return 0


def cmd_import_shared(args: argparse.Namespace) -> int:
    store = DNAVaultStore(args.store)
    store.ensure_layout()
    edges, report = import_shared_matches(_read(args.input), Path(args.input).name, profile_id=args.profile_id)
    # Store edges as a report + in matches' shared_match_refs?  Keep a dedicated bundle file.
    bundle_path = store.dna_dir / "shared_matches.json"
    existing: list[dict[str, str]] = []
    if bundle_path.is_file():
        existing = json.loads(bundle_path.read_text(encoding="utf-8")).get("edges", [])
    seen = {(e.get("profile_id"), e.get("match_id"), e.get("shared_match_id")) for e in existing}
    added = 0
    for e in edges:
        key = (e.get("profile_id"), e.get("match_id"), e.get("shared_match_id"))
        if key not in seen:
            existing.append(e)
            seen.add(key)
            added += 1
    bundle_path.write_text(json.dumps({"schema_version": "1.0", "edges": existing}, ensure_ascii=False, indent=2), encoding="utf-8")
    store.save_record("reports", report)
    _dump({"ok": True, "report": report.to_dict(), "saved_edges": added, "total_edges": len(existing)})
    return 0


def cmd_import_haplogroups(args: argparse.Namespace) -> int:
    store = DNAVaultStore(args.store)
    store.ensure_layout()
    observations, report = import_haplogroups(_read(args.input), Path(args.input).name, profile_id=args.profile_id)
    existing = {o.observation_id for o in store.load_typed("haplogroups")}
    kept = [o for o in observations if o.observation_id not in existing]
    report.duplicates += len(observations) - len(kept)
    report.rows_accepted = len(kept)
    store.save_records("haplogroups", kept)
    store.save_record("reports", report)
    _dump({"ok": True, "report": report.to_dict(), "saved_observations": len(kept)})
    return 0


def _load_shared_edges(store: DNAVaultStore) -> list[dict[str, str]]:
    path = store.dna_dir / "shared_matches.json"
    if not path.is_file():
        return []
    return json.loads(path.read_text(encoding="utf-8")).get("edges", [])


def _store_bundle(store: DNAVaultStore) -> dict[str, Any]:
    return {
        "profiles": store.load_collection("kits"),
        "matches": store.load_collection("matches"),
        "segments": store.load_collection("segments"),
        "shared_matches": _load_shared_edges(store),
        "clusters": store.load_collection("clusters"),
        "triangulations": store.load_collection("triangulations"),
        "haplogroups": store.load_collection("haplogroups"),
        "claims": store.load_collection("claims"),
    }


def cmd_analyze(args: argparse.Namespace) -> int:
    store = DNAVaultStore(args.store)
    bundle = _store_bundle(store)
    matches = [DNAMatch.from_dict(m) for m in bundle["matches"]]
    segments = [DNASegment.from_dict(s) for s in bundle["segments"]]
    observations = [HaplogroupObservation.from_dict(h) for h in bundle["haplogroups"]]
    result = analyze_profile(
        args.profile_id,
        matches,
        segments,
        bundle["shared_matches"],
        observations,
        created_at="2026-12-28T00:00:00+00:00",
    )
    if args.save:
        for c in result["clusters"]:
            store.save_record("clusters", c)
        for t in result["triangulations"]:
            store.save_record("triangulations", t)
    _dump({"ok": True, "analysis": result})
    return 0


def cmd_evals(_args: argparse.Namespace) -> int:
    report = dna_evals()
    _dump(report)
    return 0 if report["all_passed"] else 1


def cmd_report(args: argparse.Namespace) -> int:
    store = DNAVaultStore(args.store)
    bundle = _store_bundle(store)
    cycle = run_dna_research_cycle(
        args.profile_id,
        bundle["matches"],
        bundle["segments"],
        bundle["shared_matches"],
        profiles=bundle["profiles"],
        observations=bundle["haplogroups"],
        created_at="2026-12-28T00:00:00+00:00",
    )
    analysis = analyze_profile(
        args.profile_id,
        [DNAMatch.from_dict(m) for m in bundle["matches"]],
        [DNASegment.from_dict(s) for s in bundle["segments"]],
        bundle["shared_matches"],
        [HaplogroupObservation.from_dict(h) for h in bundle["haplogroups"]],
        created_at="2026-12-28T00:00:00+00:00",
    )
    text = generate_dna_report(args.profile_id, cycle, analysis=analysis)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        _dump({"ok": True, "out": args.out, "hypotheses": len(cycle["hypotheses"]), "conflicts": len(cycle["conflicts"])})
    else:
        sys.stdout.write(text)
    return 0


def cmd_network(args: argparse.Namespace) -> int:
    store = DNAVaultStore(args.store) if args.store else None
    dna_bundle = _store_bundle(store) if store else {"profiles": [], "matches": [], "segments": [], "shared_matches": [], "clusters": [], "triangulations": [], "haplogroups": [], "claims": []}
    atlas = json.loads(_read(args.atlas)) if args.atlas else {"people": [], "families": [], "sources": [], "migrations": [], "places": []}
    network = build_evidence_network(atlas, dna_bundle)
    text = generate_evidence_report(network)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        _dump({"ok": True, "out": args.out, "nodes": len(network["nodes"]), "edges": len(network["edges"]), "conflicts": len(network["conflicts"])})
    else:
        sys.stdout.write(text)
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    store = DNAVaultStore(args.store)
    _dump(store.validate_store())
    return 0


def cmd_roles(_args: argparse.Namespace) -> int:
    _dump(role_capability_matrix())
    return 0


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="dna-research", description="uRoot DNA Research Data Layer & Analysis Engine")
    sub = ap.add_subparsers(dest="command", required=True)

    p = sub.add_parser("import-matches")
    p.add_argument("--input", required=True)
    p.add_argument("--profile-id", required=True)
    p.add_argument("--store", required=True)
    p.add_argument("--provider", default=None)
    p.add_argument("--genome-build", default="unknown")
    p.set_defaults(func=cmd_import_matches)

    p = sub.add_parser("import-segments")
    p.add_argument("--input", required=True)
    p.add_argument("--profile-id", required=True)
    p.add_argument("--store", required=True)
    p.add_argument("--genome-build", default="unknown")
    p.set_defaults(func=cmd_import_segments)

    p = sub.add_parser("import-shared")
    p.add_argument("--input", required=True)
    p.add_argument("--profile-id", required=True)
    p.add_argument("--store", required=True)
    p.set_defaults(func=cmd_import_shared)

    p = sub.add_parser("import-haplogroups")
    p.add_argument("--input", required=True)
    p.add_argument("--profile-id", required=True)
    p.add_argument("--store", required=True)
    p.set_defaults(func=cmd_import_haplogroups)

    p = sub.add_parser("analyze")
    p.add_argument("--profile-id", required=True)
    p.add_argument("--store", required=True)
    p.add_argument("--save", action="store_true")
    p.set_defaults(func=cmd_analyze)

    p = sub.add_parser("report")
    p.add_argument("--profile-id", required=True)
    p.add_argument("--store", required=True)
    p.add_argument("--out", default=None)
    p.set_defaults(func=cmd_report)

    p = sub.add_parser("network")
    p.add_argument("--atlas", default=None)
    p.add_argument("--store", default=None)
    p.add_argument("--out", default=None)
    p.set_defaults(func=cmd_network)

    p = sub.add_parser("validate")
    p.add_argument("--store", required=True)
    p.set_defaults(func=cmd_validate)

    p = sub.add_parser("roles")
    p.set_defaults(func=cmd_roles)

    p = sub.add_parser("evals")
    p.set_defaults(func=cmd_evals)

    p = sub.add_parser("detect-injection")
    p.add_argument("--text", required=True)
    p.set_defaults(func=lambda a: (_dump(detect_prompt_injection(a.text)), 0)[1])

    return ap


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())

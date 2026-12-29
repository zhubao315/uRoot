"""CSV/TSV import adapters for user-exported DNA summary tables.

Only user-authorised exports (match lists, shared matches, segment tables,
haplogroup tables) are parsed.  No scraper, login bypass or third-party API
access is implemented.  Raw genotype files are explicitly rejected.
"""
from __future__ import annotations

import csv
import hashlib
import io
import re
from datetime import datetime, timezone
from typing import Any

from .constants import RAW_GENOTYPE_EXTENSIONS, TEST_TYPES
from .models import (
    DNAMatch,
    DNAProfile,
    DNASegment,
    HaplogroupObservation,
    ImportReport,
)
from .privacy import redact_direct_identifiers, sanitize_raw_fields

_COMMENT_PREFIXES = ("#", "//")
_MARKER_WORDS = ("synthetic", "fictional", "虚构", "示例数据")


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _norm_header(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", value.strip().lower()).strip("_")


def reject_raw_genotype(filename: str, text: str = "") -> None:
    """Raise ValueError if a raw genotype/sequencing file is supplied."""
    lower = filename.lower()
    if any(lower.endswith(ext) for ext in RAW_GENOTYPE_EXTENSIONS):
        raise ValueError(f"raw genotype/sequencing file is not accepted: {filename}")
    sample = "\n".join(text.splitlines()[:20])
    if re.search(r"(?im)^\s*#?\s*(rsid|rs\d+)\s*[\t, ]", sample):
        raise ValueError("file appears to contain raw genotype/rsID rows; only summary exports are accepted")
    if re.search(r"(?im)^\s*(allele1|allele2|genotype)\b", sample):
        raise ValueError("file appears to contain raw genotype columns; only summary exports are accepted")


def _read_table(text: str) -> tuple[list[str], list[list[str]], str, list[str]]:
    """Return (headers, rows, delimiter, leading_comments)."""
    if text.startswith("\ufeff"):
        text = text[1:]
    lines = text.splitlines()
    comments: list[str] = []
    data_lines: list[str] = []
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        if any(stripped.startswith(prefix) for prefix in _COMMENT_PREFIXES):
            comments.append(stripped)
            continue
        data_lines.append(line)
    if not data_lines:
        return [], [], ",", comments
    first = data_lines[0]
    delimiter = "\t" if first.count("\t") > first.count(",") else ","
    reader = csv.reader(io.StringIO("\n".join(data_lines)), delimiter=delimiter)
    parsed = [row for row in reader if any(cell.strip() for cell in row)]
    if not parsed:
        return [], [], delimiter, comments
    headers = [cell.strip() for cell in parsed[0]]
    rows = parsed[1:]
    return headers, rows, delimiter, comments


def _has_marker(comments: list[str], text: str) -> bool:
    haystack = " ".join(comments).lower()
    return any(word.lower() in haystack for word in _MARKER_WORDS) or any(
        word.lower() in text[:500].lower() for word in _MARKER_WORDS
    )


_MATCH_ALIASES: dict[str, tuple[str, ...]] = {
    "match_id": ("match_id",),
    "profile_id": ("profile_id", "kit_profile_id"),
    "external_match_id": (
        "external_match_id",
        "match_id",
        "match_name",
        "display_name",
        "name",
        "match",
        "test_id",
        "kit_id",
    ),
    "display_alias": ("display_alias", "alias", "display_name", "match_name", "name"),
    "total_shared_cm": (
        "total_shared_cm",
        "shared_dna_cm",
        "shared_cm",
        "shared_dna",
        "shared_centimorgans",
        "dna_matches_shared_dna_cm",
        "shared_dna_cm_total",
    ),
    "segment_count": (
        "segment_count",
        "shared_segments",
        "segments",
        "number_of_shared_segments",
        "shared_segments_count",
        "total_segments",
    ),
    "largest_segment_cm": (
        "largest_segment_cm",
        "longest_segment_cm",
        "longest_block",
        "longest_segment",
        "largest_segment",
        "longest_shared_segment_cm",
        "longest_block_cm",
    ),
    "provider_relationship_raw": (
        "provider_relationship_raw",
        "relationship",
        "relationship_range",
        "predicted_relationship",
        "provider_relationship",
        "relationship_estimate",
    ),
    "shared_match_refs": ("shared_match_refs", "shared_matches", "shared_match_ids"),
    "linked_person_ref": ("linked_person_ref", "person_ref", "linked_person"),
}


def _detect_adapter(headers: list[str], filename: str = "") -> tuple[str, str]:
    """Return (adapter_name, provider_name)."""
    norm = {_norm_header(h) for h in headers}
    if "external_match_id" in norm or "total_shared_cm" in norm:
        return "uroot", "uroot"
    if "shared_dna_cm" in norm and ("longest_segment_cm" in norm or "longest_segment" in norm):
        if "match_name" in norm:
            return "ancestrydna", "ancestrydna"
    if "shared_dna" in norm and ("segments" in norm or "shared_segments" in norm) and "relationship" in norm:
        return "23andme", "23andme"
    if any(h in norm for h in ("dna_matches_shared_dna_cm", "longest_shared_segment_cm")) or "myheritage" in filename.lower():
        return "myheritage", "myheritage"
    if "shared_centimorgans" in norm and ("longest_block" in norm or "relationship_range" in norm):
        return "familytreedna", "familytreedna"
    return "generic", "generic"


def _map_headers(headers: list[str], aliases: dict[str, tuple[str, ...]]) -> dict[str, str]:
    normalized = {_norm_header(h): h for h in headers}
    mapping: dict[str, str] = {}
    for canonical, options in aliases.items():
        for option in options:
            if option in normalized:
                mapping[canonical] = normalized[option]
                break
    return mapping


def _parse_float(value: str, *, default: float | None = None) -> float | None:
    if value is None:
        return default
    cleaned = str(value).strip().replace(",", "")
    if cleaned == "":
        return default
    try:
        return float(cleaned)
    except ValueError:
        return None


def _parse_int(value: str, *, default: int | None = None) -> int | None:
    if value is None:
        return default
    cleaned = str(value).strip().replace(",", "")
    if cleaned == "":
        return default
    try:
        return int(float(cleaned))
    except ValueError:
        return None


def _split_refs(value: str) -> list[str]:
    return [part.strip() for part in re.split(r"[;|]", value or "") if part.strip()]


def import_matches(
    text: str,
    filename: str,
    *,
    profile_id: str,
    provider: str | None = None,
    genome_build: str = "unknown",
    imported_at: str | None = None,
    existing: list[DNAMatch] | None = None,
    test_type: str = "autosomal",
) -> tuple[list[DNAMatch], ImportReport, DNAProfile]:
    """Import a match summary table into validated DNAMatch records."""
    reject_raw_genotype(filename, text)
    imported_at = imported_at or _now()
    digest = sha256_text(text)
    headers, rows, _delimiter, comments = _read_table(text)
    if not headers:
        raise ValueError(f"{filename}: empty table")
    adapter, detected_provider = _detect_adapter(headers, filename)
    provider = provider or detected_provider
    if provider not in ("uroot", "ancestrydna", "23andme", "myheritage", "familytreedna", "generic", "unknown"):
        provider = "generic"
    if test_type not in TEST_TYPES:
        test_type = "autosomal"
    mapping = _map_headers(headers, _MATCH_ALIASES)
    if "external_match_id" not in mapping or "total_shared_cm" not in mapping:
        raise ValueError(
            f"{filename}: cannot find required match columns (match name + shared cM); headers={headers}"
        )
    existing_keys = {(m.profile_id, m.external_match_id) for m in (existing or [])}
    seen_in_file: set[tuple[str, str]] = set()
    matches: list[DNAMatch] = []
    report = ImportReport(
        import_id=f"IMP-{digest[:12]}",
        source_file=filename,
        sha256=digest,
        adapter=adapter,
        test_type=test_type,
        profile_id=profile_id,
        rows_total=len(rows),
        created_at=imported_at,
        raw_retained=False,
    )
    if not _has_marker(comments, text):
        report.warnings.append("source file has no synthetic/authorised-use marker; verify authorisation before storing")
    for index, row in enumerate(rows, start=2):
        record = {headers[i]: (row[i] if i < len(row) else "") for i in range(len(headers))}
        external_id = (record.get(mapping["external_match_id"]) or "").strip()
        cm = _parse_float(record.get(mapping["total_shared_cm"], ""))
        if not external_id or cm is None:
            report.rows_rejected += 1
            report.errors.append(f"row {index}: missing match id or non-numeric shared cM")
            continue
        if cm < 0:
            report.rows_rejected += 1
            report.errors.append(f"row {index}: negative shared cM rejected")
            continue
        segments = _parse_int(record.get(mapping.get("segment_count", ""), ""), default=0) or 0
        largest = _parse_float(record.get(mapping.get("largest_segment_cm", ""), ""), default=0.0) or 0.0
        if largest < 0:
            report.rows_rejected += 1
            report.errors.append(f"row {index}: negative largest segment rejected")
            continue
        if largest > cm + 1e-6:
            report.rows_rejected += 1
            report.errors.append(f"row {index}: largest segment {largest} exceeds total {cm}")
            continue
        if segments < 0:
            report.rows_rejected += 1
            report.errors.append(f"row {index}: negative segment count rejected")
            continue
        if segments == 0 and cm > 0:
            report.warnings.append(f"row {index}: segment_count is 0 while shared cM > 0")
        alias = (record.get(mapping.get("display_alias", ""), "") or external_id).strip()
        alias, hits = redact_direct_identifiers(alias)
        if hits:
            report.warnings.append(f"row {index}: direct identifier redacted from display alias")
        raw_fields, raw_hits = sanitize_raw_fields(record)
        if raw_hits:
            report.warnings.append(f"row {index}: direct identifiers redacted in raw fields ({', '.join(raw_hits)})")
        key = (profile_id, external_id)
        if key in seen_in_file or key in existing_keys:
            report.duplicates += 1
            continue
        seen_in_file.add(key)
        shared_refs = _split_refs(record.get(mapping.get("shared_match_refs", ""), ""))
        match_id = record.get(mapping.get("match_id", ""), "").strip() if "match_id" in mapping else ""
        if not match_id:
            match_id = "M-" + hashlib.sha256(f"{profile_id}|{external_id}".encode("utf-8")).hexdigest()[:10].upper()
        match = DNAMatch(
            match_id=match_id,
            profile_id=profile_id,
            external_match_id=external_id,
            display_alias=alias,
            total_shared_cm=round(float(cm), 2),
            segment_count=int(segments),
            largest_segment_cm=round(float(largest), 2),
            provider_relationship_raw=(record.get(mapping.get("provider_relationship_raw", ""), "") or "").strip(),
            shared_match_refs=shared_refs,
            provider=provider,  # type: ignore[arg-type]
            source_artifact_sha256=digest,
            imported_at=imported_at,
            linked_person_ref=(record.get(mapping.get("linked_person_ref", ""), "") or "").strip() or None,
            raw_fields=raw_fields,
        )
        problems = match.validate()
        if problems:
            report.rows_rejected += 1
            report.errors.extend(f"row {index}: {p}" for p in problems)
            continue
        matches.append(match)
    report.rows_accepted = len(matches)
    profile = DNAProfile(
        profile_id=profile_id,
        pseudonymous_kit_id=f"KIT-{hashlib.sha256(profile_id.encode('utf-8')).hexdigest()[:8].upper()}",
        provider=provider,  # type: ignore[arg-type]
        test_type=test_type,  # type: ignore[arg-type]
        genome_build=genome_build,  # type: ignore[arg-type]
        imported_at=imported_at,
        source_sha256=digest,
        raw_retained=False,
    )
    return matches, report, profile


_SEGMENT_ALIASES: dict[str, tuple[str, ...]] = {
    "segment_id": ("segment_id",),
    "match_id": ("match_id", "match", "match_name", "external_match_id"),
    "chromosome": ("chromosome", "chr", "chrom"),
    "start_position": ("start_position", "start", "start_bp", "position_start"),
    "end_position": ("end_position", "end", "end_bp", "position_end"),
    "start_cm": ("start_cm", "cm_start"),
    "end_cm": ("end_cm", "cm_end"),
    "snp_count": ("snp_count", "snps", "num_snps", "snp"),
    "genome_build": ("genome_build", "build", "reference_genome"),
    "phase": ("phase", "paternal_or_maternal_phase", "parent_side"),
}


def import_segments(
    text: str,
    filename: str,
    *,
    profile_id: str,
    genome_build_default: str = "unknown",
    imported_at: str | None = None,
) -> tuple[list[DNASegment], ImportReport]:
    reject_raw_genotype(filename, text)
    imported_at = imported_at or _now()
    digest = sha256_text(text)
    headers, rows, _delimiter, comments = _read_table(text)
    if not headers:
        raise ValueError(f"{filename}: empty table")
    mapping = _map_headers(headers, _SEGMENT_ALIASES)
    required = ("match_id", "chromosome", "start_position", "end_position")
    missing = [k for k in required if k not in mapping]
    if missing:
        raise ValueError(f"{filename}: missing segment columns {missing}; headers={headers}")
    report = ImportReport(
        import_id=f"IMP-{digest[:12]}",
        source_file=filename,
        sha256=digest,
        adapter="segments",
        test_type="autosomal",
        profile_id=profile_id,
        rows_total=len(rows),
        created_at=imported_at,
    )
    if not _has_marker(comments, text):
        report.warnings.append("segment file has no synthetic/authorised-use marker; verify authorisation before storing")
    segments: list[DNASegment] = []
    seen: set[tuple[str, str, int, int]] = set()
    for index, row in enumerate(rows, start=2):
        record = {headers[i]: (row[i] if i < len(row) else "") for i in range(len(headers))}
        match_id = (record.get(mapping["match_id"]) or "").strip()
        chrom = (record.get(mapping["chromosome"]) or "").strip().upper().replace("CHR", "")
        start = _parse_int(record.get(mapping["start_position"], ""))
        end = _parse_int(record.get(mapping["end_position"], ""))
        build = (record.get(mapping.get("genome_build", ""), "") or genome_build_default or "unknown").strip()
        if build not in {"GRCh37", "GRCh38", "T2T-CHM13", "unknown"}:
            report.warnings.append(f"row {index}: unrecognised genome build {build!r}; set to unknown")
            build = "unknown"
        if not match_id or start is None or end is None:
            report.rows_rejected += 1
            report.errors.append(f"row {index}: missing match/chromosome/coordinates")
            continue
        phase = (record.get(mapping.get("phase", ""), "") or "").strip().lower()
        if phase not in {"paternal", "maternal", "unknown", ""}:
            report.warnings.append(f"row {index}: unknown phase {phase!r}; set to empty")
            phase = ""
        segment_id = (record.get(mapping.get("segment_id", ""), "") or "").strip()
        if not segment_id:
            segment_id = "S-" + hashlib.sha256(f"{match_id}|{chrom}|{start}|{end}".encode("utf-8")).hexdigest()[:10].upper()
        seg = DNASegment(
            segment_id=segment_id,
            match_id=match_id,
            chromosome=chrom,
            start_position=start,
            end_position=end,
            start_cm=_parse_float(record.get(mapping.get("start_cm", ""), "")),
            end_cm=_parse_float(record.get(mapping.get("end_cm", ""), "")),
            snp_count=_parse_int(record.get(mapping.get("snp_count", ""), "")),
            genome_build=build,  # type: ignore[arg-type]
            phase=phase,  # type: ignore[arg-type]
            source_row_ref=f"{filename}:row{index}",
            quality_status="valid",
        )
        problems = seg.validate()
        if problems:
            report.rows_rejected += 1
            report.errors.extend(f"row {index}: {p}" for p in problems)
            continue
        dedupe_key = (seg.match_id, seg.chromosome, seg.start_position, seg.end_position)
        if dedupe_key in seen:
            report.duplicates += 1
            continue
        seen.add(dedupe_key)
        segments.append(seg)
    report.rows_accepted = len(segments)
    return segments, report


def import_shared_matches(
    text: str,
    filename: str,
    *,
    profile_id: str,
    imported_at: str | None = None,
) -> tuple[list[dict[str, str]], ImportReport]:
    reject_raw_genotype(filename, text)
    imported_at = imported_at or _now()
    digest = sha256_text(text)
    headers, rows, _delimiter, _comments = _read_table(text)
    if not headers:
        raise ValueError(f"{filename}: empty table")
    norm = {_norm_header(h): h for h in headers}
    if "match_id" in norm and "shared_match_id" in norm:
        match_col, shared_col = norm["match_id"], norm["shared_match_id"]
    elif "match_a" in norm and "match_b" in norm:
        match_col, shared_col = norm["match_a"], norm["match_b"]
    else:
        raise ValueError(f"{filename}: shared matches requires match_id + shared_match_id (or match_a/match_b)")
    report = ImportReport(
        import_id=f"IMP-{digest[:12]}",
        source_file=filename,
        sha256=digest,
        adapter="shared_matches",
        test_type="autosomal",
        profile_id=profile_id,
        rows_total=len(rows),
        created_at=imported_at,
    )
    edges: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for index, row in enumerate(rows, start=2):
        record = {headers[i]: (row[i] if i < len(row) else "") for i in range(len(headers))}
        a = (record.get(match_col) or "").strip()
        b = (record.get(shared_col) or "").strip()
        if not a or not b or a == b:
            report.rows_rejected += 1
            report.errors.append(f"row {index}: invalid shared-match pair")
            continue
        key = tuple(sorted((a, b)))
        if key in seen:
            report.duplicates += 1
            continue
        seen.add(key)
        edges.append({"profile_id": profile_id, "match_id": a, "shared_match_id": b})
    report.rows_accepted = len(edges)
    return edges, report


_HAPLO_ALIASES: dict[str, tuple[str, ...]] = {
    "observation_id": ("observation_id",),
    "profile_id": ("profile_id",),
    "lineage_type": ("lineage_type", "lineage", "test_type"),
    "haplogroup": ("haplogroup", "haplogroup_name", "terminal_haplogroup"),
    "terminal_snp": ("terminal_snp", "terminal_snp_or_marker", "snp"),
    "marker_data_reference": ("marker_data_reference", "marker_reference"),
    "provider": ("provider", "platform"),
    "resolution": ("resolution", "test_resolution"),
    "observation_date": ("observation_date", "date", "tested_at"),
    "source_ref": ("source_ref", "source"),
}


def import_haplogroups(
    text: str,
    filename: str,
    *,
    profile_id: str,
    imported_at: str | None = None,
) -> tuple[list[HaplogroupObservation], ImportReport]:
    reject_raw_genotype(filename, text)
    imported_at = imported_at or _now()
    digest = sha256_text(text)
    headers, rows, _delimiter, _comments = _read_table(text)
    if not headers:
        raise ValueError(f"{filename}: empty table")
    mapping = _map_headers(headers, _HAPLO_ALIASES)
    if "lineage_type" not in mapping or "haplogroup" not in mapping:
        raise ValueError(f"{filename}: haplogroup table requires lineage_type and haplogroup columns")
    report = ImportReport(
        import_id=f"IMP-{digest[:12]}",
        source_file=filename,
        sha256=digest,
        adapter="haplogroups",
        test_type="y_dna",
        profile_id=profile_id,
        rows_total=len(rows),
        created_at=imported_at,
    )
    observations: list[HaplogroupObservation] = []
    for index, row in enumerate(rows, start=2):
        record = {headers[i]: (row[i] if i < len(row) else "") for i in range(len(headers))}
        lineage = (record.get(mapping["lineage_type"]) or "").strip().lower().replace("-", "_")
        if lineage in {"y", "ydna", "y_dna", "y-chromosome"}:
            lineage = "y_dna"
        elif lineage in {"mt", "mtdna", "mt_dna", "mitochondrial"}:
            lineage = "mt_dna"
        hap = (record.get(mapping["haplogroup"]) or "").strip()
        if lineage not in {"y_dna", "mt_dna"} or not hap:
            report.rows_rejected += 1
            report.errors.append(f"row {index}: lineage_type must be y_dna/mt_dna and haplogroup non-empty")
            continue
        provider = (record.get(mapping.get("provider", ""), "") or "generic").strip().lower()
        if provider not in {"uroot", "ancestrydna", "23andme", "myheritage", "familytreedna", "generic", "unknown"}:
            provider = "generic"
        obs_id = (record.get(mapping.get("observation_id", ""), "") or "").strip() or (
            "H-" + hashlib.sha256(f"{profile_id}|{lineage}|{hap}".encode("utf-8")).hexdigest()[:10].upper()
        )
        obs = HaplogroupObservation(
            observation_id=obs_id,
            profile_id=profile_id,
            lineage_type=lineage,
            haplogroup=hap,
            terminal_snp=(record.get(mapping.get("terminal_snp", ""), "") or "").strip(),
            marker_data_reference=(record.get(mapping.get("marker_data_reference", ""), "") or "").strip(),
            provider=provider,  # type: ignore[arg-type]
            resolution=(record.get(mapping.get("resolution", ""), "") or "unknown").strip(),
            observation_date=(record.get(mapping.get("observation_date", ""), "") or "").strip(),
            source_ref=(record.get(mapping.get("source_ref", ""), "") or "").strip(),
        )
        problems = obs.validate()
        if problems:
            report.rows_rejected += 1
            report.errors.extend(f"row {index}: {p}" for p in problems)
            continue
        observations.append(obs)
    report.rows_accepted = len(observations)
    if observations:
        report.test_type = "y_dna" if observations[0].lineage_type == "y_dna" else "mt_dna"
    return observations, report

"""GEDCOM interoperability & round-trip fidelity checks (uRoot 0.0.3).

Independently implemented; no upstream source code is copied.  This module
addresses the interoperability matrix called for in the 0.0.3 competitive
review: instead of only asking "does an import succeed", it verifies whether
semantically meaningful content survives a GEDCOM parse -> reserialize cycle.

Fidelity dimensions checked:
  * person / family / source record counts
  * source citations (SOUR / _APID / PAGE / DATA) attached to events
  * non-biological parentage (PEDI OTHER / ADO / FOSTER, _HRRL / _HRPL)
  * original & uncertain dates (ABT / EST / BEF / AFT / CAL / INT / FROM-TO)
  * unknown custom / extension tags (``_XXX``) preserved verbatim
  * version-specific headers (GEDCOM 7.0.18 SCHMA vs 5.5.1 CHAR UTF-8)

Markdown/YAML remains uRoot's sole master data.  GEDCOM is an interchange and
audit format, not a sync target; this module is a fidelity *auditor*, never a
silent rewriter of the master vault.
"""
from __future__ import annotations

import re
from typing import Any

from ..gedcom import SUPPORTED_5, SUPPORTED_7, _parse_gedcom, normalize_export_version

# Date qualifiers whose presence must survive a fidelity pass.
DATE_QUALIFIERS = ("ABT", "EST", "BEF", "AFT", "CAL", "INT", "FROM", "TO")
# Non-biological / non-default parentage markers.
NON_BIO_PEDI = ("OTHER", "ADOPTED", "ADO", "FOSTER", "SEALING", "STEP")
CUSTOM_TAG = re.compile(r"^_[A-Z0-9_]+$")


def serialize_lines(lines: list[dict[str, Any]], *, version: str = SUPPORTED_7) -> str:
    """Reserialize parsed GEDCOM lines without dropping any tag or value."""
    eol = "\n" if version == SUPPORTED_7 else "\r\n"
    out: list[str] = []
    for ln in lines:
        parts = [str(ln["level"])]
        if ln.get("xref"):
            parts.append(str(ln["xref"]))
        parts.append(str(ln["tag"]))
        if ln.get("value") is not None and ln["value"] != "":
            parts.append(str(ln["value"]))
        out.append(" ".join(parts))
    return eol.join(out) + eol


def _snapshot(text: str) -> dict[str, Any]:
    """Extract the semantic fingerprint that must be preserved across a cycle."""
    lines, report = _parse_gedcom(text)
    roots = [ln for ln in lines if ln["level"] == 0]
    counts: dict[str, int] = {}
    for ln in roots:
        counts[ln["tag"]] = counts.get(ln["tag"], 0) + 1

    custom_tags: list[str] = []
    date_qualifiers: list[str] = []
    pedi_values: list[str] = []
    citations: list[str] = []
    for ln in lines:
        tag = ln["tag"]
        val = str(ln.get("value") or "").strip().upper()
        if CUSTOM_TAG.match(tag):
            custom_tags.append(tag)
        if tag == "DATE":
            for q in DATE_QUALIFIERS:
                if re.search(rf"\b{q}\b", val):
                    date_qualifiers.append(q)
        if tag == "PEDI" and val in NON_BIO_PEDI:
            pedi_values.append(val)
        if tag in ("SOUR", "_APID", "PAGE"):
            if val:
                citations.append(val)

    return {
        "lines": lines,
        "parse_ok": report.ok,
        "parse_errors": list(report.errors),
        "counts": counts,
        "custom_tags": sorted(set(custom_tags)),
        "date_qualifiers": sorted(set(date_qualifiers)),
        "pedi_values": sorted(set(pedi_values)),
        "citations": sorted(set(citations)),
        "eol": "\r\n" if "\r\n" in text else "\n",
    }


def roundtrip_fidelity(text: str, *, version: str | None = None) -> dict[str, Any]:
    """Audit parse -> reserialize -> reparse fidelity of a GEDCOM document.

    Returns a structured report with ``ok``, per-dimension ``preserved`` flags,
    and ``deltas`` describing any loss.  Never modifies the master vault.
    """
    if version is not None:
        version = normalize_export_version(version)
    before = _snapshot(text)
    reserialized = serialize_lines(before["lines"], version=version or SUPPORTED_7)
    after = _snapshot(reserialized)

    dims = {
        "record_counts": before["counts"] == after["counts"],
        "custom_tags": before["custom_tags"] == after["custom_tags"],
        "date_qualifiers": before["date_qualifiers"] == after["date_qualifiers"],
        "non_biological_pedi": before["pedi_values"] == after["pedi_values"],
        "citations": before["citations"] == after["citations"],
        "parse_clean": before["parse_ok"] and after["parse_ok"],
    }

    deltas: list[str] = []
    if not dims["record_counts"]:
        deltas.append(f"record counts changed: {before['counts']} -> {after['counts']}")
    for dim_key, snap_key in (
        ("custom_tags", "custom_tags"),
        ("date_qualifiers", "date_qualifiers"),
        ("non_biological_pedi", "pedi_values"),
        ("citations", "citations"),
    ):
        if not dims[dim_key]:
            deltas.append(f"{snap_key} changed: {before[snap_key]} -> {after[snap_key]}")
    if not dims["parse_clean"]:
        deltas.append("parse produced errors")

    return {
        "ok": all(dims.values()),
        "dimensions": dims,
        "deltas": deltas,
        "before": {k: v for k, v in before.items() if k != "lines"},
        "after": {k: v for k, v in after.items() if k != "lines"},
        "reserialized_lines": len(after["lines"]),
    }


def interop_matrix() -> list[dict[str, Any]]:
    """Capability matrix across interchange formats (documentation + audit aid).

    ``status`` is deliberately honest: ``implemented`` means the capability is
    present and tested in uRoot 0.0.3; ``partial`` / ``planned`` are labelled so
    the matrix never overstates interoperability.
    """
    return [
        {
            "format": "GEDCOM 7.0.18",
            "role": "primary interchange export",
            "status": "implemented",
            "details": "UTF-8 / LF, SCHMA extension header, PEDI OTHER + PHRASE, custom _XXX tags retained",
        },
        {
            "format": "GEDCOM 5.5.1",
            "role": "legacy interchange export",
            "status": "implemented",
            "details": "CHAR UTF-8 / CRLF, _HRRL + NOTE for non-biological relations",
        },
        {
            "format": "uRoot Markdown/YAML",
            "role": "sole master data",
            "status": "implemented",
            "details": "entities, frontmatter schema, privacy and GPS evidence fields",
        },
        {
            "format": "Family Atlas internal model",
            "role": "client-side working model",
            "status": "implemented",
            "details": "parseGedcom, ZIP export/import preserving original vault files",
        },
        {
            "format": "Gramps XML",
            "role": "external database bridge",
            "status": "planned",
            "details": "not implemented in 0.0.3; evaluate via Gramps MCP / XML adapter in a later version",
        },
    ]


def version_header_check(text: str, version: str | None = None) -> dict[str, Any]:
    """Verify version-specific GEDCOM header invariants."""
    target = normalize_export_version(version) if version else (SUPPORTED_7 if "SCHMA" in text else SUPPORTED_5)
    lines, _ = _parse_gedcom(text)
    head = [ln for ln in lines if ln["level"] == 0 and ln["tag"] == "HEAD"]
    if not head:
        return {"ok": False, "version": target, "errors": ["missing HEAD record"]}
    errors: list[str] = []
    has_schma = any(ln["tag"] == "SCHMA" for ln in lines)
    has_char = any(ln["tag"] == "CHAR" for ln in lines)
    if target == SUPPORTED_7:
        if has_char:
            errors.append("GEDCOM 7 must not contain HEAD.CHAR")
        if not has_schma:
            errors.append("GEDCOM 7 SCHMA header recommended for extensions")
        if "\r\n" in text:
            errors.append("GEDCOM 7 export should use LF line endings")
    else:
        if not has_char:
            errors.append("GEDCOM 5.5.1 requires HEAD.CHAR UTF-8")
        if has_schma:
            errors.append("GEDCOM 5.5.1 must not contain SCHMA")
    return {"ok": not errors, "version": target, "errors": errors}

"""Evidence & archive-image ledger (uRoot 0.0.3).

Independently implemented, building on ``docintel`` primitives
(``hash_artifact``, ``evidence_crop``, ``register_search``).  Addresses the
0.0.3 competitive review's direction 4: bind a raw archive image to its page
locator, normalized region, transcription and OCR/HTR human-verification state,
and keep an explicit negative-search record ("absence is not disproof").

All records are in-memory dictionaries; callers persist to their own vault or
case store.  No real personal data is embedded in this module.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from .docintel import hash_artifact, register_search, verify_artifact

# OCR/HTR human-verification states.
VERIFICATION_STATES = ("unverified", "machine_only", "human_reviewed", "verified", "failed")
NORMALIZED_BBOX_BOUNDS = (0.0, 1.0)


def register_evidence_image(
    image_path: str | Path,
    *,
    source_id: str,
    page_locator: str | None = None,
    bbox_normalized: tuple[float, float, float, float] | list[float] | None = None,
    transcription: str = "",
    ocr_method: str = "none",
    verification: str = "unverified",
    expected_sha256: str | None = None,
) -> dict[str, Any]:
    """Bind a raw archive image to a verifiable evidence record.

    ``bbox_normalized`` is ``(x0, y0, x1, y1)`` in ``[0, 1]`` coordinates so it
    stays resolution-independent; callers convert to pixels before cropping.
    """
    info = hash_artifact(image_path)
    if verification not in VERIFICATION_STATES:
        raise ValueError(f"verification must be one of {VERIFICATION_STATES}")
    if expected_sha256 and info["sha256"] != expected_sha256.lower():
        raise ValueError("source artifact sha256 mismatch — refusing to bind evidence")
    bbox = None
    if bbox_normalized is not None:
        vals = [float(v) for v in bbox_normalized]
        if len(vals) != 4:
            raise ValueError("bbox_normalized must have 4 values (x0, y0, x1, y1)")
        if any(v < NORMALIZED_BBOX_BOUNDS[0] or v > NORMALIZED_BBOX_BOUNDS[1] for v in vals):
            raise ValueError("bbox_normalized values must be within [0, 1]")
        if vals[0] >= vals[2] or vals[1] >= vals[3]:
            raise ValueError("bbox_normalized must satisfy x0 < x1 and y0 < y1")
        bbox = vals

    return {
        "record_type": "evidence_image",
        "source_id": source_id,
        "artifact": {
            "filename": info["filename"],
            "sha256": info["sha256"],
            "size_bytes": info["size_bytes"],
            "media_type": info["media_type"],
        },
        "page_locator": page_locator,
        "bbox_normalized": bbox,
        "transcription": transcription,
        "ocr_method": ocr_method,
        "verification": verification,
        "image_bound": True,
    }


def set_verification(
    record: dict[str, Any], state: str, *, reviewer_note: str = ""
) -> dict[str, Any]:
    """Return a copy of an evidence record with an updated human-verification state."""
    if state not in VERIFICATION_STATES:
        raise ValueError(f"verification must be one of {VERIFICATION_STATES}")
    updated = dict(record)
    updated["verification"] = state
    if reviewer_note:
        updated["reviewer_note"] = reviewer_note
    return updated


def negative_search_record(
    *,
    query: str,
    repository: str,
    scope: str,
    searched_at: str,
    result: str = "not_found",
    note: str = "",
) -> dict[str, Any]:
    """Log a documented negative search — absence is NOT disproof.

    This makes source coverage auditable without silently treating a miss as
    evidence of non-existence.
    """
    if not (query or "").strip():
        raise ValueError("query must not be empty")
    if result not in ("not_found", "partial", "restricted", "pending"):
        raise ValueError("result must be one of not_found / partial / restricted / pending")
    return {
        "record_type": "negative_search",
        "query": query.strip(),
        "repository": repository.strip(),
        "scope": scope.strip(),
        "searched_at": searched_at.strip(),
        "result": result,
        "absence_is_not_disproof": True,
        "note": note,
    }


def historical_place_timeline(
    place: str, entries: list[dict[str, Any]]
) -> dict[str, Any]:
    """Attach historical place-name / administrative-jurisdiction changes to a place.

    Each entry should provide ``year`` (sortable key), ``name`` and optional
    ``jurisdiction`` / ``source_id``.  Entries are sorted by ``year`` ascending.
    """
    if not place.strip():
        raise ValueError("place must not be empty")
    cleaned = []
    for e in entries:
        if not str(e.get("name") or "").strip():
            raise ValueError("timeline entry requires a name")
        cleaned.append(dict(e))
    cleaned.sort(key=lambda e: str(e.get("year") or ""))
    return {"record_type": "historical_place", "place": place.strip(), "timeline": cleaned}


def ledger_search(records: list[dict[str, Any]], query: str) -> list[dict[str, Any]]:
    """Han-aware / accent-aware search across evidence ledger records."""
    return register_search(
        query,
        records,
        fields=("source_id", "page_locator", "transcription", "query", "repository", "scope", "place"),
    )


def verify_ledger_image(record: dict[str, Any], path: str | Path) -> bool:
    """Verify an evidence image still matches its recorded sha256."""
    art = record.get("artifact") or {}
    return verify_artifact(path, art.get("sha256", ""))

"""Unified external resource references and cross-source entity disambiguation (1.0.0 / Prompt 09).

This module adds two deterministic, offline-first structures on top of the
1.0.0 Open Research Data Hub static index:

- ``ExternalResourceRef``: a lightweight, safe reference to a public/documented
  resource so a research case can cite it without ingesting or copying records.
- ``ResearchEntityLink``: an explicit, review-required link between entities
  (or a candidate identity and a public source) with transparent matching and
  contradictory features, never auto-confirming identity or kinship.

Hard boundaries:
- No network calls, no API keys, no server-side secrets.
- Private research data, living-person records, raw genotype files and
  credentials are NEVER carried in a reference or link.
- Every external historical person is ``candidate_identity: true`` and every
  link is ``reviewer_required: true``; no probability or auto-merge is emitted.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass, field
from typing import Any

from ..data_hub.constants import REUSE_CLASSES, REUSE_ALLOWED

PROMPT09_SCHEMA = "uroot-research-entity-link/1"
PROMPT09_VERSION = "0.1.0"

# Operation sets a public reference may be used for (never exceed reuse_class rights).
PUBLIC_REF_OPERATIONS = ("metadata_search", "metadata_linking", "external_link", "citation_only")

# Tokens that must never appear in a serialized public reference or entity link.
FORBIDDEN_TOKENS = (
    "private-family-vault",
    ".vcf",
    ".bam",
    ".cram",
    ".fastq",
    ".fasta",
    ".sam",
    ".bed",
    "api_key=",
    "sk-",
)

LINK_TYPES = (
    "same_name_candidate",
    "romanization_candidate",
    "historical_place_candidate",
    "bibliographic_citation",
    "source_mention",
    "chronological_candidate",
)


def _stable_sha(payload: str) -> str:
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def is_safe_public_ref(obj: dict[str, Any]) -> bool:
    """Return True only when a serialized reference/link contains no forbidden content."""
    blob = json.dumps(obj, ensure_ascii=False, sort_keys=True).lower()
    if any(token in blob for token in FORBIDDEN_TOKENS):
        return False
    if obj.get("synthetic") and obj.get("verification_status") != "synthetic_not_real":
        return False
    return True


@dataclass
class ExternalResourceRef:
    """A safe, citable reference to a public or documented resource."""

    ref_id: str
    title: str
    category: str
    uri: str
    source_id: str = ""
    dataset_id: str = ""
    reuse_class: str = ""
    authorization_status: str = ""
    verification_status: str = "needs_verification"
    candidate_identity: bool = False
    synthetic: bool = False
    local: bool = False
    match_basis: list[str] = field(default_factory=list)
    note: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def make_external_resource_ref(item: dict[str, Any]) -> ExternalResourceRef:
    """Build an ExternalResourceRef from a static site-index item."""
    ref_id = f"EXT-{item['category']}:{item['id']}"
    return ExternalResourceRef(
        ref_id=ref_id,
        title=str(item.get("title", item["id"])),
        category=str(item.get("category", "")),
        uri=str(item.get("url", "")),
        source_id=str(item.get("source_id", "")),
        dataset_id=str(item.get("dataset_id", "")),
        reuse_class=str(item.get("reuse_class", "")),
        authorization_status=str(item.get("authorization_status", "")),
        verification_status=str(item.get("verification_status", "needs_verification")),
        candidate_identity=bool(item.get("candidate_identity", False)),
        synthetic=bool(item.get("synthetic", False)),
        local=bool(item.get("local", False)),
        match_basis=list(item.get("match_basis") or []),
        note="仅作候选与参考；不得自动写入正式 Vault 或生成亲属关系。",
    )


def validate_external_ref(ref: ExternalResourceRef | dict[str, Any]) -> list[str]:
    """Validate a reference; never allow rights amplification or forbidden content."""
    data = ref.to_dict() if isinstance(ref, ExternalResourceRef) else dict(ref)
    errors: list[str] = []
    if not data.get("ref_id"):
        errors.append("missing ref_id")
    if not data.get("title"):
        errors.append("missing title")
    uri = str(data.get("uri", ""))
    if uri and not uri.startswith(("https://", "http://")):
        errors.append("uri must be an absolute http(s) URL or empty")
    rc = data.get("reuse_class", "")
    if rc and rc not in REUSE_CLASSES:
        errors.append(f"unknown reuse_class: {rc}")
    if not isinstance(data.get("candidate_identity"), bool):
        errors.append("candidate_identity must be a boolean")
    if data.get("synthetic") and data.get("verification_status") != "synthetic_not_real":
        errors.append("synthetic references must carry verification_status=synthetic_not_real")
    if not is_safe_public_ref(data):
        errors.append("reference contains forbidden private/genotype/credential content")
    return errors


@dataclass
class ResearchEntityLink:
    """An explicit cross-source candidate link with transparent disambiguation evidence."""

    link_id: str
    entity_a: str
    entity_b: str
    link_type: str
    candidate_identity: bool = True
    reviewer_required: bool = True
    auto_confirmed: bool = False
    match_features: list[str] = field(default_factory=list)
    contradictory_features: list[str] = field(default_factory=list)
    supporting_sources: list[str] = field(default_factory=list)
    missing_fields: list[str] = field(default_factory=list)
    alternative_candidates: list[str] = field(default_factory=list)
    note: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def build_entity_link(
    *,
    entity_a: str,
    entity_b: str,
    link_type: str,
    match_features: list[str] | None = None,
    contradictory_features: list[str] | None = None,
    supporting_sources: list[str] | None = None,
    missing_fields: list[str] | None = None,
    alternative_candidates: list[str] | None = None,
    note: str = "",
) -> ResearchEntityLink:
    """Create a review-required candidate link; never auto-confirms identity or kinship."""
    if link_type not in LINK_TYPES:
        raise ValueError(f"unknown link_type: {link_type}")
    seed = "|".join([
        PROMPT09_SCHEMA, entity_a, entity_b, link_type,
        ",".join(sorted(match_features or [])),
        ",".join(sorted(supporting_sources or [])),
    ])
    return ResearchEntityLink(
        link_id="LINK-" + _stable_sha(seed)[:16],
        entity_a=entity_a,
        entity_b=entity_b,
        link_type=link_type,
        candidate_identity=True,
        reviewer_required=True,
        auto_confirmed=False,
        match_features=list(match_features or []),
        contradictory_features=list(contradictory_features or []),
        supporting_sources=list(supporting_sources or []),
        missing_fields=list(missing_fields or []),
        alternative_candidates=list(alternative_candidates or []),
        note=note or "候选关联，须人工复核；不构成身份认定或亲属关系确认。",
    )


def validate_entity_link(link: ResearchEntityLink | dict[str, Any]) -> list[str]:
    data = link.to_dict() if isinstance(link, ResearchEntityLink) else dict(link)
    errors: list[str] = []
    if not data.get("entity_a") or not data.get("entity_b"):
        errors.append("missing entity_a or entity_b")
    if data.get("link_type") not in LINK_TYPES:
        errors.append(f"unknown link_type: {data.get('link_type')}")
    if data.get("candidate_identity") is not True:
        errors.append("entity link must keep candidate_identity=true")
    if data.get("reviewer_required") is not True:
        errors.append("entity link must keep reviewer_required=true")
    if data.get("auto_confirmed") is not False:
        errors.append("entity link must never set auto_confirmed=true")
    if not is_safe_public_ref(data):
        errors.append("entity link contains forbidden private/genotype/credential content")
    return errors


DISAMBIGUATION_FIELDS = (
    "candidate_identity",
    "match_features",
    "contradictory_features",
    "supporting_sources",
    "missing_fields",
    "alternative_candidates",
    "reviewer_required",
)


def build_disambiguation_record(
    *,
    subject: str,
    candidates: list[dict[str, Any]],
    required_fields: list[str] | None = None,
) -> dict[str, Any]:
    """Produce a deterministic, review-required disambiguation dossier.

    ``candidates`` is a list of ``{"id", "attributes": {...}, "sources": [...]}``.
    Each candidate is compared on shared attribute values, contradictions and
    missing required fields. Nothing is auto-selected; all candidates remain
    ``candidate_identity: true`` with ``reviewer_required: true``.
    """
    required = list(required_fields or ["name", "dates", "place"])
    results: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for cand in candidates:
        cid = str(cand.get("id", "")).strip()
        if not cid or cid in seen_ids:
            raise ValueError(f"invalid or duplicate candidate id: {cid!r}")
        seen_ids.add(cid)
        attrs = cand.get("attributes") or {}
        sources = list(cand.get("sources") or [])
        missing = [f for f in required if f not in attrs or attrs[f] in ("", None, "unknown", "待核实")]
        results.append({
            "candidate_id": cid,
            "candidate_identity": True,
            "reviewer_required": True,
            "attributes": dict(attrs),
            "supporting_sources": sources,
            "missing_fields": missing,
        })

    # Cross-candidate shared values (weak cues) and contradictions (blocking cues).
    pair_notes: list[dict[str, Any]] = []
    for i, a in enumerate(results):
        for b in results[i + 1:]:
            shared = sorted(set(a["attributes"]) & set(b["attributes"]))
            matched = [k for k in shared if a["attributes"][k] == b["attributes"][k]]
            contradicted = [k for k in shared if a["attributes"][k] != b["attributes"][k]]
            pair_notes.append({
                "pair": [a["candidate_id"], b["candidate_id"]],
                "match_features": [f"shared:{k}" for k in matched],
                "contradictory_features": [f"differs:{k}" for k in contradicted],
            })

    dossier = {
        "schema": PROMPT09_SCHEMA,
        "version": PROMPT09_VERSION,
        "subject": subject,
        "fields": list(DISAMBIGUATION_FIELDS),
        "candidates": results,
        "pairwise_comparison": pair_notes,
        "selected_candidate": None,
        "auto_confirmed": False,
        "candidate_identity": True,
        "reviewer_required": True,
        "note": "消歧档案仅列候选与特征差异，不自动选择或确认身份。",
    }
    errs = validate_disambiguation_record(dossier)
    if errs:
        raise ValueError("invalid disambiguation record: " + "; ".join(errs))
    return dossier


def validate_disambiguation_record(record: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    for key in ("candidate_identity", "reviewer_required"):
        if record.get(key) is not True:
            errors.append(f"{key} must be true")
    if record.get("auto_confirmed") is not False:
        errors.append("auto_confirmed must be false")
    if record.get("selected_candidate") is not None:
        errors.append("selected_candidate must remain null until human review")
    for key in DISAMBIGUATION_FIELDS:
        if key not in record.get("fields", []):
            errors.append(f"missing disambiguation field: {key}")
    if not is_safe_public_ref(record):
        errors.append("disambiguation record contains forbidden content")
    return errors

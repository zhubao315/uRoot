"""Source Registry and Dataset Manifest governance for uRoot Open Research Data Hub.

A registry entry tells the agent where a source comes from and what it may do.
It is the guard against "a website is publicly browsable, therefore we may
mirror and republish it".  Unknown license => index only, never ingest.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from ..constants import ROOT
from ..frontmatter import load_yaml
from .constants import (
    DATA_HUB_SCHEMA_VERSION,
    INGESTION_PRIORITIES,
    LICENSE_TIERS,
    OPERATIONAL_STATUSES,
    PERMISSION_STATUSES,
    PUBLIC_OPERATIONS,
    REDISTRIBUTION_STATUSES,
    REUSE_ALLOWED,
    REUSE_CLASS_TO_STATUS,
    REUSE_CLASSES,
    REUSE_FORBIDDEN,
    SOURCE_STATUS_CLASSES,
    VALID_OPERATIONS,
)

SOURCE_REGISTRY_FIELDS = (
    "source_id",
    "source_name",
    "institution",
    "official_url",
    "api_url",
    "api_version",
    "region",
    "language",
    "resource_type",
    "authentication",
    "terms_url",
    "license",
    "attribution",
    "reuse_class",
    "allowed_operations",
    "restricted_operations",
    "privacy_class",
    "last_checked",
    "last_verified",
    "update_frequency",
    "contact",
    "status",
)

DATASET_MANIFEST_FIELDS = (
    "dataset_id",
    "source_id",
    "title",
    "description",
    "data_version",
    "release_date",
    "retrieved_at",
    "license",
    "citation",
    "file_list",
    "file_size",
    "sha256",
    "record_count",
    "schema_version",
    "transformation_history",
    "source_record_range",
    "pii_risk",
    "permission_status",
    "redistribution_status",
)


@dataclass
class SourceRegistry:
    source_id: str
    source_name: str
    institution: str
    official_url: str
    api_url: str | None = None
    api_version: str | None = None
    region: list[str] = field(default_factory=list)
    language: list[str] = field(default_factory=list)
    resource_type: list[str] = field(default_factory=list)
    authentication: str = "none"
    terms_url: str | None = None
    license: str = "not_assumed"
    attribution: str = "required"
    reuse_class: str = "link_only"
    allowed_operations: list[str] = field(default_factory=list)
    restricted_operations: list[str] = field(default_factory=list)
    privacy_class: str = "public_or_unknown"
    last_checked: str | None = None
    last_verified: str | None = None
    update_frequency: str = "unknown"
    contact: str | None = None
    status: str = "needs_rights_review"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class DatasetManifest:
    dataset_id: str
    source_id: str
    title: str
    description: str = ""
    data_version: str = "1.0"
    release_date: str | None = None
    retrieved_at: str | None = None
    license: str = "not_assumed"
    citation: str = ""
    file_list: list[str] = field(default_factory=list)
    file_size: int = 0
    sha256: str = ""
    record_count: int = 0
    schema_version: str = DATA_HUB_SCHEMA_VERSION
    transformation_history: list[str] = field(default_factory=list)
    source_record_range: str = ""
    pii_risk: str = "unknown"
    permission_status: str = "needs_api_registration_and_rights_review"
    redistribution_status: str = "not_allowed"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def classify_operations(
    reuse_class: str,
    *,
    explicit_allowed: list[str] | None = None,
    explicit_forbidden: list[str] | None = None,
) -> dict[str, Any]:
    """Return permitted/forbidden operation sets for a reuse class.

    Explicit lists act as additional constraints, never as a way to grant an
    operation that the reuse class forbids (except ``local_authorized_import``
    for ``prohibited`` class which is handled strictly as user-local only).
    """
    if reuse_class not in REUSE_CLASSES:
        raise ValueError(f"unknown reuse_class: {reuse_class!r}")
    allowed = set(REUSE_ALLOWED[reuse_class])
    forbidden = set(REUSE_FORBIDDEN[reuse_class])
    for op in explicit_allowed or []:
        if op not in VALID_OPERATIONS:
            raise ValueError(f"unknown operation: {op!r}")
        if op in forbidden:
            continue  # never escalate rights by listing an operation
        allowed.add(op)
    for op in explicit_forbidden or []:
        if op not in VALID_OPERATIONS:
            raise ValueError(f"unknown operation: {op!r}")
        allowed.discard(op)
        forbidden.add(op)
    return {
        "reuse_class": reuse_class,
        "status_class": REUSE_CLASS_TO_STATUS[reuse_class],
        "allowed_operations": sorted(allowed),
        "forbidden_operations": sorted(forbidden),
        "requires_attribution": reuse_class not in ("prohibited",),
        "public_directory_allowed": any(op in PUBLIC_OPERATIONS for op in allowed),
    }


def validate_source(raw: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    sid = str(raw.get("source_id") or "")
    if not sid or not all(ch.isalnum() or ch in "-_" for ch in sid):
        errors.append(f"invalid source_id: {sid!r}")
    if not raw.get("source_name"):
        errors.append(f"{sid}: missing source_name")
    if not raw.get("institution"):
        errors.append(f"{sid}: missing institution")
    official = str(raw.get("official_url") or "")
    if not official.startswith(("https://", "http://")):
        errors.append(f"{sid}: official_url must be an absolute http(s) URL")
    rc = raw.get("reuse_class")
    if rc not in REUSE_CLASSES:
        errors.append(f"{sid}: invalid reuse_class {rc!r}")
    status = raw.get("status")
    if status and status not in SOURCE_STATUS_CLASSES:
        errors.append(f"{sid}: invalid status {status!r}")
    lic = raw.get("license")
    if lic and lic not in ("not_assumed", "unknown") and lic not in {t["code"] for t in LICENSE_TIERS.values()}:
        errors.append(f"{sid}: unrecognized license {lic!r}")
    for op in list(raw.get("allowed_operations") or []) + list(raw.get("restricted_operations") or []):
        if op not in VALID_OPERATIONS:
            errors.append(f"{sid}: unknown operation {op!r}")
    lc = raw.get("last_checked")
    lv = raw.get("last_verified")
    if lc and lv and str(lv) < str(lc):
        errors.append(f"{sid}: last_verified precedes last_checked")
    if rc == "open_redistributable" and raw.get("license") in ("not_assumed", "unknown", None):
        errors.append(f"{sid}: open_redistributable requires an explicit license")
    # Prompt 02 / 1.0 operational status governance (tightening only).
    op = raw.get("operational_status")
    if op is not None and op not in OPERATIONAL_STATUSES:
        errors.append(f"{sid}: invalid operational_status {op!r}")
    if op in ("rights_verified", "ingested") and not lv:
        errors.append(f"{sid}: operational_status {op!r} requires a non-null last_verified")
    prio = raw.get("ingestion_priority")
    if prio is not None and prio not in INGESTION_PRIORITIES:
        errors.append(f"{sid}: invalid ingestion_priority {prio!r}")
    return errors


def validate_manifest(raw: dict[str, Any], sources: dict[str, dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    did = str(raw.get("dataset_id") or "")
    if not did or not all(ch.isalnum() or ch in "-_" for ch in did):
        errors.append(f"invalid dataset_id: {did!r}")
    sid = str(raw.get("source_id") or "")
    if sid not in sources:
        errors.append(f"{did}: unknown source_id {sid!r}")
    else:
        src = sources[sid]
        ops = classify_operations(
            src["reuse_class"],
            explicit_allowed=src.get("allowed_operations"),
            explicit_forbidden=src.get("restricted_operations"),
        )
        if raw.get("redistribution_status") not in REDISTRIBUTION_STATUSES:
            errors.append(f"{did}: invalid redistribution_status")
        if raw.get("permission_status") not in PERMISSION_STATUSES:
            errors.append(f"{did}: invalid permission_status")
        if raw.get("redistribution_status") == "public_allowed" and not ops["public_directory_allowed"]:
            errors.append(f"{did}: public_allowed conflicts with source {sid} reuse_class {src['reuse_class']}")
        if raw.get("redistribution_status") == "not_allowed" and src["reuse_class"] == "open_redistributable":
            errors.append(f"{did}: source {sid} is open_redistributable but dataset says not_allowed; verify")
        if src["reuse_class"] == "prohibited" and raw.get("redistribution_status") != "not_allowed":
            errors.append(f"{did}: prohibited source must never have redistribution rights")
    planned_only = (
        not raw.get("file_list")
        and int(raw.get("record_count") or 0) == 0
        and str(raw.get("permission_status") or "").startswith("needs_")
    )
    if raw.get("license") in ("not_assumed", "unknown", None):
        if not planned_only:
            errors.append(f"{did}: dataset license must be explicit (inherits no MIT code license)")
        elif raw.get("redistribution_status") == "public_allowed":
            errors.append(f"{did}: planned dataset with unknown license cannot be public_allowed")
    if raw.get("pii_risk") not in ("none", "low", "medium", "high", "unknown"):
        errors.append(f"{did}: invalid pii_risk")
    if not isinstance(raw.get("record_count", 0), int) or raw.get("record_count", 0) < 0:
        errors.append(f"{did}: record_count must be a non-negative integer")
    return errors


def sha256_file(path: str | Path) -> str:
    p = Path(path)
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_registry(root: str | Path = ROOT) -> dict[str, Any]:
    root = Path(root)
    src_path = root / "data" / "registry" / "sources.yml"
    lic_path = root / "data" / "registry" / "licenses.yml"
    pol_path = root / "data" / "registry" / "update-policy.yml"
    cat_path = root / "data" / "catalog" / "datasets.yml"
    sources_raw = load_yaml(src_path).get("sources", []) if src_path.is_file() else []
    datasets_raw = load_yaml(cat_path).get("datasets", []) if cat_path.is_file() else []
    licenses = load_yaml(lic_path) if lic_path.is_file() else {}
    policy = load_yaml(pol_path) if pol_path.is_file() else {}
    sources = {str(s["source_id"]): s for s in sources_raw if isinstance(s, dict) and s.get("source_id")}
    datasets = {str(d["dataset_id"]): d for d in datasets_raw if isinstance(d, dict) and d.get("dataset_id")}
    errors: list[str] = []
    for s in sources.values():
        errors.extend(validate_source(s))
    for d in datasets.values():
        errors.extend(validate_manifest(d, sources))
    # Public data directory guard: every file under data/public/ must be backed
    # by an allowed dataset whose source permits public redistribution.
    public_dir = root / "data" / "public"
    if public_dir.is_dir():
        for p in sorted(public_dir.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(root).as_posix()
            backing = [d for d in datasets.values() if rel in (d.get("file_list") or [])]
            if not backing:
                errors.append(f"public data without dataset manifest: {rel}")
                continue
            if not any(d.get("redistribution_status") == "public_allowed" for d in backing):
                errors.append(f"public data lacks public_allowed manifest: {rel}")
    return {
        "ok": not errors,
        "errors": errors,
        "sources": sources,
        "datasets": datasets,
        "licenses": licenses,
        "policy": policy,
        "stats": {
            "source_count": len(sources),
            "dataset_count": len(datasets),
            "reuse_class_counts": {
                rc: sum(1 for s in sources.values() if s.get("reuse_class") == rc) for rc in REUSE_CLASSES
            },
            "public_dataset_count": sum(1 for d in datasets.values() if d.get("redistribution_status") == "public_allowed"),
        },
    }


def verify_checksums(root: str | Path = ROOT) -> dict[str, Any]:
    """Verify data/manifests/checksums.json against files on disk."""
    root = Path(root)
    path = root / "data" / "manifests" / "checksums.json"
    if not path.is_file():
        return {"ok": False, "errors": ["missing data/manifests/checksums.json"], "checked": 0}
    data = json.loads(path.read_text(encoding="utf-8"))
    entries = data.get("files", [])
    errors: list[str] = []
    for entry in entries:
        rel = entry.get("path")
        p = root / rel
        if not p.is_file():
            errors.append(f"checksum target missing: {rel}")
            continue
        if sha256_file(p) != entry.get("sha256"):
            errors.append(f"checksum mismatch: {rel}")
    return {"ok": not errors, "errors": errors, "checked": len(entries)}


def audit_data_hub(root: str | Path = ROOT) -> dict[str, Any]:
    """Produce a structured data-hub audit without fetching anything remotely."""
    reg = load_registry(root)
    chk = verify_checksums(root)
    errors = list(reg["errors"]) + list(chk["errors"])
    return {
        "ok": not errors,
        "errors": errors,
        "stats": reg["stats"],
        "checksum_files_checked": chk["checked"],
        "ci_default_fetch": False,
        "note": "Audit is offline and deterministic; no remote data is fetched.",
    }

"""Typed records for the DNA Research Data Layer (schema 1.0).

Every record is a plain dataclass with ``to_dict`` / ``from_dict`` and a
``validate`` method returning a list of error strings.  Validation is
deliberately strict about provenance and genome builds but never infers or
upgrades biological relationships on its own.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from .constants import (
    CLAIM_STATUSES,
    CONSENT_STATUSES,
    DNA_SCHEMA_VERSION,
    GENOME_BUILDS,
    GENETIC_OBSERVATION_TYPES,
    GPS_STATUSES,
    LINEAGE_TYPES,
    MATCH_STATUSES,
    PHASE_VALUES,
    PROVIDERS,
    QUALITY_STATUSES,
    TEST_TYPES,
    TRIANGULATION_STATUSES,
)


def _req(errors: list[str], data: dict[str, Any], *names: str) -> None:
    for name in names:
        value = data.get(name)
        if value is None or value == "" or value == []:
            errors.append(f"missing required field: {name}")


def _enum(errors: list[str], name: str, value: Any, allowed: tuple[str, ...]) -> None:
    if value is not None and value != "" and value not in allowed:
        errors.append(f"{name} must be one of {allowed}, got {value!r}")


def _nonneg_number(errors: list[str], name: str, value: Any) -> None:
    if value is None:
        return
    try:
        number = float(value)
    except (TypeError, ValueError):
        errors.append(f"{name} must be a number, got {value!r}")
        return
    if number < 0:
        errors.append(f"{name} must be >= 0, got {value!r}")


@dataclass
class ConsentRecord:
    consent_id: str
    subject_ref: str
    provider: str
    scope: list[str] = field(default_factory=list)
    purpose: str = "family_history_research"
    granted_at: str = ""
    expires_at: str | None = None
    status: str = "granted"
    withdrawn_at: str | None = None
    notes: str = ""

    def validate(self) -> list[str]:
        errors: list[str] = []
        data = self.to_dict()
        _req(errors, data, "consent_id", "subject_ref", "provider", "scope", "granted_at")
        _enum(errors, "status", self.status, CONSENT_STATUSES)
        if self.status == "withdrawn" and not self.withdrawn_at:
            errors.append("withdrawn consent must record withdrawn_at")
        return errors

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ConsentRecord":
        return cls(**{k: data.get(k, cls.__dataclass_fields__[k].default) for k in cls.__dataclass_fields__})


@dataclass
class DNAProfile:
    profile_id: str
    pseudonymous_kit_id: str
    provider: str
    test_type: str
    genome_build: str = "unknown"
    owner_person_ref: str | None = None
    data_version: str = DNA_SCHEMA_VERSION
    tested_at: str | None = None
    imported_at: str = ""
    consent_ref: str | None = None
    encryption_status: str = "not_applicable"
    source_sha256: str = ""
    raw_retained: bool = False
    notes: str = ""

    def validate(self) -> list[str]:
        errors: list[str] = []
        data = self.to_dict()
        _req(errors, data, "profile_id", "pseudonymous_kit_id", "provider", "test_type", "imported_at")
        _enum(errors, "provider", self.provider, PROVIDERS)
        _enum(errors, "test_type", self.test_type, TEST_TYPES)
        _enum(errors, "genome_build", self.genome_build, GENOME_BUILDS)
        if self.raw_retained:
            errors.append("raw genotype data must not be retained in the research data layer")
        if not self.pseudonymous_kit_id.startswith(("SYN-", "KIT-", "UROOT-", "DEMO-", "TEST-")):
            errors.append("pseudonymous_kit_id must use a pseudonymous prefix (SYN-/KIT-/UROOT-/DEMO-/TEST-)")
        return errors

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "DNAProfile":
        return cls(**{k: data.get(k, cls.__dataclass_fields__[k].default) for k in cls.__dataclass_fields__})


@dataclass
class DNAMatch:
    match_id: str
    profile_id: str
    external_match_id: str
    display_alias: str = ""
    total_shared_cm: float = 0.0
    segment_count: int = 0
    largest_segment_cm: float = 0.0
    provider_relationship_raw: str = ""
    shared_match_refs: list[str] = field(default_factory=list)
    provider: str = "uroot"
    source_artifact_sha256: str = ""
    imported_at: str = ""
    linked_person_ref: str | None = None
    status: str = "unreviewed"
    raw_fields: dict[str, Any] = field(default_factory=dict)

    def validate(self) -> list[str]:
        errors: list[str] = []
        data = self.to_dict()
        _req(errors, data, "match_id", "profile_id", "external_match_id", "imported_at")
        _enum(errors, "provider", self.provider, PROVIDERS)
        _enum(errors, "status", self.status, MATCH_STATUSES)
        _nonneg_number(errors, "total_shared_cm", self.total_shared_cm)
        _nonneg_number(errors, "largest_segment_cm", self.largest_segment_cm)
        if self.segment_count < 0:
            errors.append("segment_count must be >= 0")
        if self.largest_segment_cm > self.total_shared_cm + 1e-6:
            errors.append("largest_segment_cm cannot exceed total_shared_cm")
        return errors

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "DNAMatch":
        return cls(**{k: data.get(k, cls.__dataclass_fields__[k].default) for k in cls.__dataclass_fields__})


@dataclass
class DNASegment:
    segment_id: str
    match_id: str
    chromosome: str
    start_position: int
    end_position: int
    start_cm: float | None = None
    end_cm: float | None = None
    snp_count: int | None = None
    genome_build: str = "unknown"
    phase: str = ""
    source_row_ref: str = ""
    quality_status: str = "unchecked"

    def validate(self) -> list[str]:
        errors: list[str] = []
        data = self.to_dict()
        _req(errors, data, "segment_id", "match_id", "chromosome", "genome_build")
        _enum(errors, "genome_build", self.genome_build, GENOME_BUILDS)
        _enum(errors, "phase", self.phase, PHASE_VALUES)
        _enum(errors, "quality_status", self.quality_status, QUALITY_STATUSES)
        if str(self.chromosome).upper() not in {str(i) for i in range(1, 23)} | {"X", "Y", "MT"}:
            errors.append(f"chromosome must be 1-22, X, Y or MT, got {self.chromosome!r}")
        if self.start_position < 0 or self.end_position <= self.start_position:
            errors.append("segment coordinates must satisfy 0 <= start_position < end_position")
        if self.start_cm is not None and self.start_cm < 0:
            errors.append("start_cm must be >= 0")
        if self.end_cm is not None and self.start_cm is not None and self.end_cm < self.start_cm:
            errors.append("end_cm must be >= start_cm")
        if self.snp_count is not None and self.snp_count < 0:
            errors.append("snp_count must be >= 0")
        return errors

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "DNASegment":
        return cls(**{k: data.get(k, cls.__dataclass_fields__[k].default) for k in cls.__dataclass_fields__})


@dataclass
class HaplogroupObservation:
    observation_id: str
    profile_id: str
    lineage_type: str
    haplogroup: str
    terminal_snp: str = ""
    marker_data_reference: str = ""
    provider: str = "uroot"
    resolution: str = "unknown"
    observation_date: str = ""
    source_ref: str = ""

    def validate(self) -> list[str]:
        errors: list[str] = []
        data = self.to_dict()
        _req(errors, data, "observation_id", "profile_id", "lineage_type", "haplogroup", "provider")
        _enum(errors, "lineage_type", self.lineage_type, LINEAGE_TYPES)
        _enum(errors, "provider", self.provider, PROVIDERS)
        return errors

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "HaplogroupObservation":
        return cls(**{k: data.get(k, cls.__dataclass_fields__[k].default) for k in cls.__dataclass_fields__})


@dataclass
class DNACluster:
    cluster_id: str
    profile_id: str
    match_ids: list[str] = field(default_factory=list)
    algorithm: str = "connected_components_shared_matches"
    algorithm_version: str = "1.0"
    shared_match_edges: list[list[str]] = field(default_factory=list)
    candidate_branch_label: str = ""
    status: str = "unreviewed"
    created_at: str = ""

    def validate(self) -> list[str]:
        errors: list[str] = []
        data = self.to_dict()
        _req(errors, data, "cluster_id", "profile_id", "match_ids", "algorithm", "created_at")
        if len(set(self.match_ids)) != len(self.match_ids):
            errors.append("cluster match_ids must be unique")
        if self.status not in {"unreviewed", "in_review", "labeled", "excluded"}:
            errors.append(f"invalid cluster status {self.status!r}")
        return errors

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "DNACluster":
        return cls(**{k: data.get(k, cls.__dataclass_fields__[k].default) for k in cls.__dataclass_fields__})


@dataclass
class DNATriangulation:
    triangulation_id: str
    profile_id: str
    participants: list[str] = field(default_factory=list)
    chromosome: str = ""
    genome_build: str = "unknown"
    overlap_start: int = 0
    overlap_end: int = 0
    overlap_bp: int = 0
    pair_checks: list[dict[str, Any]] = field(default_factory=list)
    status: str = "candidate"
    notes: str = ""
    created_at: str = ""

    def validate(self) -> list[str]:
        errors: list[str] = []
        data = self.to_dict()
        _req(errors, data, "triangulation_id", "profile_id", "participants", "chromosome", "genome_build", "created_at")
        _enum(errors, "genome_build", self.genome_build, GENOME_BUILDS)
        _enum(errors, "status", self.status, TRIANGULATION_STATUSES)
        if len(set(self.participants)) < 3:
            errors.append("triangulation requires at least 3 distinct participants")
        if self.overlap_end <= self.overlap_start:
            errors.append("triangulation overlap_end must be > overlap_start")
        return errors

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "DNATriangulation":
        return cls(**{k: data.get(k, cls.__dataclass_fields__[k].default) for k in cls.__dataclass_fields__})


@dataclass
class DNAClaim:
    claim_id: str
    claim_type: str
    subject_refs: list[str] = field(default_factory=list)
    hypothesis: str = ""
    supporting_evidence: list[str] = field(default_factory=list)
    opposing_evidence: list[str] = field(default_factory=list)
    status: str = "unresolved"
    gps_status: str = "unresolved"
    created_by: str = ""
    reviewed_by: str = ""
    notes: str = ""
    created_at: str = ""

    def validate(self) -> list[str]:
        errors: list[str] = []
        data = self.to_dict()
        _req(errors, data, "claim_id", "claim_type", "subject_refs", "hypothesis", "created_at")
        if self.claim_type not in {"genealogical_relationship", "biological_relationship", "identity", "conflict"}:
            errors.append(f"invalid claim_type {self.claim_type!r}")
        _enum(errors, "status", self.status, CLAIM_STATUSES)
        _enum(errors, "gps_status", self.gps_status, GPS_STATUSES)
        if self.claim_type in GENETIC_OBSERVATION_TYPES:
            errors.append("claim_type must be a research claim type, not a raw observation type")
        return errors

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "DNAClaim":
        return cls(**{k: data.get(k, cls.__dataclass_fields__[k].default) for k in cls.__dataclass_fields__})


@dataclass
class ImportReport:
    import_id: str
    source_file: str
    sha256: str
    adapter: str
    test_type: str
    profile_id: str
    rows_total: int = 0
    rows_accepted: int = 0
    rows_rejected: int = 0
    duplicates: int = 0
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    raw_retained: bool = False
    created_at: str = ""

    def validate(self) -> list[str]:
        errors: list[str] = []
        data = self.to_dict()
        _req(errors, data, "import_id", "source_file", "sha256", "adapter", "test_type", "profile_id", "created_at")
        _enum(errors, "test_type", self.test_type, TEST_TYPES)
        if self.raw_retained:
            errors.append("import reports must not retain raw genotype files")
        if self.rows_accepted + self.rows_rejected > self.rows_total:
            errors.append("rows_accepted + rows_rejected cannot exceed rows_total")
        return errors

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ImportReport":
        return cls(**{k: data.get(k, cls.__dataclass_fields__[k].default) for k in cls.__dataclass_fields__})

"""Structured public research record models for the uRoot Open Research Data Hub.

Every record carries a provenance chain
``Source -> Dataset -> Record -> Document -> Page -> Evidence -> Claim``,
separates ``raw`` from ``normalized`` values, and never auto-confirms identity,
kinship, or call numbers.  Historical external persons are always Candidate
Identities, never written automatically into a user's formal genealogy.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from typing import Any

from .constants import (
    DATA_HUB_SCHEMA_VERSION,
    EVIDENCE_FRAGMENT_FIELDS,
    PROVENANCE_CHAIN,
)

# Values that indicate a field is a documented placeholder, NOT verified data.
PLACEHOLDERS = ("", "待核实", "待核验", "unknown", "null", None)


@dataclass
class ResearchRecord:
    record_id: str
    record_type: str
    source_id: str
    dataset_id: str
    source_url: str | None = None
    citation: str = ""
    rights_status: str = "needs_rights_review"
    verification_status: str = "needs_verification"
    synthetic: bool = False
    raw: dict[str, Any] = field(default_factory=dict)
    normalized: dict[str, Any] = field(default_factory=dict)
    provenance: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _require(value: Any, label: str, errors: list[str]) -> None:
    if value in PLACEHOLDERS:
        errors.append(f"missing {label}")


def _abs_url(value: str | None, label: str, errors: list[str]) -> None:
    if not value or not str(value).startswith(("https://", "http://")):
        errors.append(f"{label} must be an absolute http(s) URL")


def provenance_chain(
    *,
    source_id: str,
    dataset_id: str,
    record_id: str,
    document_id: str | None = None,
    page_id: str | None = None,
    evidence_id: str | None = None,
    claim_id: str | None = None,
) -> dict[str, Any]:
    """Build the 7-layer traceability chain with explicit unresolved layers."""
    return {
        "chain": list(PROVENANCE_CHAIN),
        "source": source_id,
        "dataset": dataset_id,
        "record": record_id,
        "document": document_id,
        "page": page_id,
        "evidence": evidence_id,
        "claim": claim_id,
        "claim_is_candidate_only": True,
        "auto_confirmed_relationship": False,
    }


def jiapu_catalog_record(
    *,
    jiapu_id: str,
    title: str,
    surname: str,
    source_id: str,
    dataset_id: str,
    source_url: str | None = None,
    hall_name: str = "",
    ancestral_place: str = "",
    compilation_date: str = "",
    dynasty: str = "",
    compiler: str = "",
    edition: str = "",
    volume_count: int | None = None,
    repository: str = "",
    collection_id: str = "",
    call_number: str = "",
    digital_object_url: str | None = None,
    language: str = "zh-Hant",
    rights_status: str = "needs_rights_review",
    citation: str = "",
    verification_status: str = "needs_verification",
    synthetic: bool = False,
) -> ResearchRecord:
    """Structured JiapuCatalog entry.  Never auto-completes lineage."""
    errors: list[str] = []
    for k, v in (("jiapu_id", jiapu_id), ("title", title), ("surname", surname), ("repository", repository)):
        _require(v, k, errors)
    _abs_url(source_url, "source_url", errors)
    if digital_object_url:
        _abs_url(digital_object_url, "digital_object_url", errors)
    if errors:
        raise ValueError("; ".join(errors))
    raw = {
        "title": title,
        "surname": surname,
        "hall_name": hall_name,
        "ancestral_place": ancestral_place,
        "compilation_date": compilation_date,
        "dynasty": dynasty,
        "compiler": compiler,
        "edition": edition,
        "volume_count": volume_count,
        "repository": repository,
        "collection_id": collection_id,
        "call_number": call_number,
    }
    return ResearchRecord(
        record_id=jiapu_id,
        record_type="JiapuCatalog",
        source_id=source_id,
        dataset_id=dataset_id,
        source_url=source_url,
        citation=citation,
        rights_status=rights_status,
        verification_status=verification_status,
        synthetic=synthetic,
        raw=raw,
        normalized={"surname_normalized": surname, "lineage_auto_completed": False},
        provenance=provenance_chain(source_id=source_id, dataset_id=dataset_id, record_id=jiapu_id),
    )


def person_authority_record(
    *,
    person_id: str,
    name_zh: str,
    source_id: str,
    dataset_id: str,
    source_url: str | None = None,
    authority_id: str = "",
    authority_provider: str = "",
    aliases: list[str] | None = None,
    birth_date: str = "",
    death_date: str = "",
    native_place: str = "",
    activity_places: list[str] | None = None,
    offices: list[str] | None = None,
    bibliography: list[str] | None = None,
    citation: str = "",
    rights_status: str = "needs_rights_review",
    synthetic: bool = False,
) -> ResearchRecord:
    """External historical PersonAuthority.  Always a Candidate Identity."""
    errors: list[str] = []
    for k, v in (("person_id", person_id), ("name_zh", name_zh)):
        _require(v, k, errors)
    _abs_url(source_url, "source_url", errors)
    if errors:
        raise ValueError("; ".join(errors))
    return ResearchRecord(
        record_id=person_id,
        record_type="PersonAuthority",
        source_id=source_id,
        dataset_id=dataset_id,
        source_url=source_url,
        citation=citation,
        rights_status=rights_status,
        verification_status="needs_verification",
        synthetic=synthetic,
        raw={
            "name_zh": name_zh,
            "aliases": list(aliases or []),
            "birth_date": birth_date,
            "death_date": death_date,
            "native_place": native_place,
            "activity_places": list(activity_places or []),
            "offices": list(offices or []),
            "bibliography": list(bibliography or []),
            "authority_id": authority_id,
            "authority_provider": authority_provider,
        },
        normalized={
            "candidate_identity": True,
            "auto_written_to_formal_genealogy": False,
            "distinct_from_user_ancestor_records": True,
        },
        provenance=provenance_chain(source_id=source_id, dataset_id=dataset_id, record_id=person_id),
    )


def gazetteer_entry(
    *,
    place_id: str,
    original_place: str,
    historical_place: str,
    modern_place: str,
    time_range: str,
    admin_level: str,
    mapping_method: str,
    source_id: str,
    dataset_id: str,
    source_url: str | None = None,
    verification_status: str = "needs_verification",
    citation: str = "",
    synthetic: bool = False,
) -> ResearchRecord:
    """Three-layer historical place: original / historical / modern.

    Original place from a genealogy or archive is NEVER overwritten by the
    historical or modern normalization.
    """
    errors: list[str] = []
    for k, v in (
        ("place_id", place_id),
        ("original_place", original_place),
        ("historical_place", historical_place),
        ("modern_place", modern_place),
        ("time_range", time_range),
        ("admin_level", admin_level),
        ("mapping_method", mapping_method),
    ):
        _require(v, k, errors)
    _abs_url(source_url, "source_url", errors)
    if errors:
        raise ValueError("; ".join(errors))
    return ResearchRecord(
        record_id=place_id,
        record_type="HistoricalPlaceMapping",
        source_id=source_id,
        dataset_id=dataset_id,
        source_url=source_url,
        citation=citation,
        rights_status="metadata_only",
        verification_status=verification_status,
        synthetic=synthetic,
        raw={"original_place": original_place},
        normalized={
            "historical_place": historical_place,
            "modern_place": modern_place,
            "time_range": time_range,
            "admin_level": admin_level,
            "mapping_method": mapping_method,
            "original_overwritten": False,
        },
        provenance=provenance_chain(source_id=source_id, dataset_id=dataset_id, record_id=place_id),
    )


def migration_event_record(
    *,
    migration_id: str,
    person_label: str,
    origin_place_raw: str,
    destination_place_raw: str,
    source_id: str,
    dataset_id: str,
    source_url: str | None = None,
    romanized_name: str = "",
    name_language: str = "",
    historical_place_ref: str = "",
    departure_date: str = "",
    arrival_date: str = "",
    date_precision: str = "unknown",
    vessel: str = "",
    port_of_departure: str = "",
    port_of_arrival: str = "",
    migration_reason: str = "",
    migration_category: str = "unknown",
    family_refs: list[str] | None = None,
    travel_companions: list[str] | None = None,
    source_refs: list[str] | None = None,
    evidence_refs: list[str] | None = None,
    privacy_status: str = "restricted",
    verification_status: str = "needs_verification",
    map_line_basis: str = "recorded_or_unmapped",
    citation: str = "",
    synthetic: bool = False,
) -> ResearchRecord:
    """MigrationEvent.  Map lines must come from a real record or be marked hypothesis."""
    errors: list[str] = []
    for k, v in (("migration_id", migration_id), ("origin_place_raw", origin_place_raw), ("destination_place_raw", destination_place_raw)):
        _require(v, k, errors)
    _abs_url(source_url, "source_url", errors)
    if map_line_basis not in ("recorded_or_unmapped", "research_hypothesis"):
        errors.append("map_line_basis must be recorded_or_unmapped or research_hypothesis")
    if errors:
        raise ValueError("; ".join(errors))
    return ResearchRecord(
        record_id=migration_id,
        record_type="MigrationEvent",
        source_id=source_id,
        dataset_id=dataset_id,
        source_url=source_url,
        citation=citation,
        rights_status="restricted_living_protected",
        verification_status=verification_status,
        synthetic=synthetic,
        raw={
            "person_label": person_label,
            "original_name": person_label,
            "origin_place_raw": origin_place_raw,
            "destination_place_raw": destination_place_raw,
            "departure_date": departure_date,
            "arrival_date": arrival_date,
            "date_precision": date_precision,
            "vessel": vessel,
            "port_of_departure": port_of_departure,
            "port_of_arrival": port_of_arrival,
        },
        normalized={
            "romanized_name": romanized_name,
            "name_language": name_language,
            "historical_place_ref": historical_place_ref,
            "migration_reason": migration_reason,
            "migration_category": migration_category,
            "family_refs": list(family_refs or []),
            "travel_companions": list(travel_companions or []),
            "source_refs": list(source_refs or []),
            "evidence_refs": list(evidence_refs or []),
            "privacy_status": privacy_status,
            "map_line_basis": map_line_basis,
            "map_line_drawn_without_source": False,
        },
        provenance=provenance_chain(source_id=source_id, dataset_id=dataset_id, record_id=migration_id),
    )


def qiaopi_record(
    *,
    qiaopi_id: str,
    sender: str,
    sending_location: str,
    receiving_location: str,
    date: str,
    remittance_amount: str,
    currency: str,
    source_id: str,
    dataset_id: str,
    source_url: str | None = None,
    recipient: str = "",
    correspondence_type: str = "qiaopi",
    document_id: str = "",
    original_transcription: str = "",
    normalized_transcription: str = "",
    source_institution: str = "",
    image_url: str | None = None,
    rights_status: str = "needs_rights_review",
    citation: str = "",
    synthetic: bool = False,
) -> ResearchRecord:
    """Qiaopi Catalog entry.  Original amount/date preserved; no inferred kinship."""
    errors: list[str] = []
    for k, v in (("qiaopi_id", qiaopi_id), ("sender", sender), ("date", date), ("currency", currency)):
        _require(v, k, errors)
    _abs_url(source_url, "source_url", errors)
    if image_url:
        _abs_url(image_url, "image_url", errors)
    if errors:
        raise ValueError("; ".join(errors))
    return ResearchRecord(
        record_id=qiaopi_id,
        record_type="QiaopiCatalog",
        source_id=source_id,
        dataset_id=dataset_id,
        source_url=source_url,
        citation=citation,
        rights_status=rights_status,
        verification_status="needs_verification",
        synthetic=synthetic,
        raw={
            "sender": sender,
            "recipient": recipient,
            "sending_location": sending_location,
            "receiving_location": receiving_location,
            "date": date,
            "remittance_amount": remittance_amount,
            "currency": currency,
            "original_transcription": original_transcription,
        },
        normalized={
            "correspondence_type": correspondence_type,
            "document_id": document_id,
            "normalized_transcription": normalized_transcription,
            "source_institution": source_institution,
            "image_url": image_url,
            "recipient_kinship_inferred": False,
            "original_amount_and_date_preserved": True,
        },
        provenance=provenance_chain(source_id=source_id, dataset_id=dataset_id, record_id=qiaopi_id),
    )


def literature_record(
    *,
    literature_id: str,
    title: str,
    source_id: str,
    dataset_id: str,
    doi: str = "",
    pmid: str = "",
    pmcid: str = "",
    title_zh: str = "",
    authors: list[str] | None = None,
    journal: str = "",
    publication_date: str = "",
    abstract: str = "",
    abstract_rights: str = "not_reproduced",
    open_access_status: str = "unknown",
    full_text_url: str | None = None,
    license: str = "not_assumed",
    dataset_refs: list[str] | None = None,
    sample_count: int | None = None,
    geographic_scope: str = "",
    temporal_scope: str = "",
    population_groups: list[str] | None = None,
    research_methods: list[str] | None = None,
    main_findings: str = "",
    limitations: str = "",
    topic_ids: list[str] | None = None,
    quality_level: str = "Peer-reviewed Article",
    citation: str = "",
    source_url: str | None = None,
    retrieved_at: str = "",
    metadata_provider: str = "",
    synthetic: bool = False,
) -> ResearchRecord:
    """LiteratureRecord.  Abstract/full text follow their own rights, never assumed CC."""
    errors: list[str] = []
    for k, v in (("literature_id", literature_id), ("title", title)):
        _require(v, k, errors)
    if not any((doi, pmid, pmcid, source_url)):
        errors.append("literature requires at least one of doi/pmid/pmcid/source_url")
    if full_text_url:
        _abs_url(full_text_url, "full_text_url", errors)
    if source_url:
        _abs_url(source_url, "source_url", errors)
    if errors:
        raise ValueError("; ".join(errors))
    return ResearchRecord(
        record_id=literature_id,
        record_type="LiteratureRecord",
        source_id=source_id,
        dataset_id=dataset_id,
        source_url=source_url or (f"https://doi.org/{doi}" if doi else None),
        citation=citation,
        rights_status="metadata_only",
        verification_status="desk_checked",
        synthetic=synthetic,
        raw={
            "title": title,
            "title_zh": title_zh,
            "authors": list(authors or []),
            "journal": journal,
            "publication_date": publication_date,
            "doi": doi,
            "pmid": pmid,
            "pmcid": pmcid,
            "citation": citation,
        },
        normalized={
            "abstract": abstract,
            "abstract_rights": abstract_rights,
            "open_access_status": open_access_status,
            "full_text_url": full_text_url,
            "license": license,
            "dataset_refs": list(dataset_refs or []),
            "sample_count": sample_count,
            "geographic_scope": geographic_scope,
            "temporal_scope": temporal_scope,
            "population_groups": list(population_groups or []),
            "research_methods": list(research_methods or []),
            "main_findings": main_findings,
            "limitations": limitations,
            "topic_ids": list(topic_ids or []),
            "quality_level": quality_level,
            "retrieved_at": retrieved_at,
            "metadata_provider": metadata_provider,
            "population_result_applied_to_modern_family": False,
        },
        provenance=provenance_chain(source_id=source_id, dataset_id=dataset_id, record_id=literature_id),
    )


def ancient_dna_sample_reference(
    *,
    sample_id: str,
    dataset_id: str,
    source_id: str,
    original_study_doi: str,
    archaeological_site: str,
    region: str,
    dating_raw: str,
    data_license: str,
    source_url: str | None = None,
    aadr_version: str = "",
    archaeological_culture: str = "",
    latitude: float | None = None,
    longitude: float | None = None,
    date_start: int | None = None,
    date_end: int | None = None,
    reference_genome: str = "",
    haplogroup_y: str = "",
    haplogroup_mt: str = "",
    sample_quality: str = "",
    archive_url: str | None = None,
    synthetic: bool = False,
) -> ResearchRecord:
    """AncientDNASampleReference.  Must bind to an original study DOI."""
    errors: list[str] = []
    for k, v in (
        ("sample_id", sample_id),
        ("original_study_doi", original_study_doi),
        ("archaeological_site", archaeological_site),
        ("region", region),
        ("dating_raw", dating_raw),
        ("data_license", data_license),
    ):
        _require(v, k, errors)
    if source_url:
        _abs_url(source_url, "source_url", errors)
    if archive_url:
        _abs_url(archive_url, "archive_url", errors)
    if errors:
        raise ValueError("; ".join(errors))
    return ResearchRecord(
        record_id=sample_id,
        record_type="AncientDNASampleReference",
        source_id=source_id,
        dataset_id=dataset_id,
        source_url=source_url,
        citation=f"Ancient DNA sample {sample_id}, original study DOI {original_study_doi}",
        rights_status="metadata_only",
        verification_status="needs_verification",
        synthetic=synthetic,
        raw={
            "sample_id": sample_id,
            "archaeological_site": archaeological_site,
            "dating_raw": dating_raw,
            "region": region,
            "original_study_doi": original_study_doi,
        },
        normalized={
            "aadr_version": aadr_version,
            "archaeological_culture": archaeological_culture,
            "latitude": latitude,
            "longitude": longitude,
            "date_start": date_start,
            "date_end": date_end,
            "reference_genome": reference_genome,
            "haplogroup_y": haplogroup_y,
            "haplogroup_mt": haplogroup_mt,
            "sample_quality": sample_quality,
            "archive_url": archive_url,
            "data_license": data_license,
            "population_level_only": True,
            "inferred_modern_surname_or_clan_ancestry": False,
        },
        provenance=provenance_chain(source_id=source_id, dataset_id=dataset_id, record_id=sample_id),
    )


def evidence_fragment(
    *,
    fragment_id: str,
    source_id: str,
    document_id: str,
    artifact_sha256: str,
    page_id: str,
    original_text: str,
    transcription_text: str,
    rights_status: str,
    folio: str = "",
    page_number: int | None = None,
    bbox: list[float] | None = None,
    correction_history: list[str] | None = None,
    ocr_model: str = "not_applied",
    ocr_version: str = "",
    confidence: float | None = None,
    reviewer: str = "",
    review_status: str = "draft",
    dataset_id: str = "",
) -> dict[str, Any]:
    """Page-level traceable evidence fragment (all 16 required fields)."""
    fragment = {
        "fragment_id": fragment_id,
        "source_id": source_id,
        "document_id": document_id,
        "artifact_sha256": artifact_sha256,
        "page_id": page_id,
        "folio": folio,
        "page_number": page_number,
        "bbox": bbox,
        "original_text": original_text,
        "transcription_text": transcription_text,
        "correction_history": list(correction_history or []),
        "ocr_model": ocr_model,
        "ocr_version": ocr_version,
        "confidence": confidence,
        "reviewer": reviewer,
        "review_status": review_status,
        "rights_status": rights_status,
        "ai_confirmed_relationship": False,
        "original_text_preserved": True,
    }
    missing = [f for f in EVIDENCE_FRAGMENT_FIELDS if f not in fragment]
    if missing:
        raise ValueError(f"evidence_fragment missing required fields: {missing}")
    if not artifact_sha256 or len(artifact_sha256) != 64:
        raise ValueError("artifact_sha256 must be a 64-hex SHA-256 digest")
    if review_status == "reviewed" and not reviewer:
        raise ValueError("reviewed evidence_fragment requires a reviewer")
    fragment["provenance"] = provenance_chain(
        source_id=source_id,
        dataset_id=dataset_id or source_id,
        record_id=fragment_id,
        document_id=document_id,
        page_id=page_id,
        evidence_id=fragment_id,
    )
    return fragment


def records_digest(records: list[ResearchRecord] | list[dict[str, Any]]) -> str:
    payload = [r.to_dict() if hasattr(r, "to_dict") else r for r in records]
    canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

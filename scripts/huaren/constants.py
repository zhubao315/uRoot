"""Shared constants and small helpers for the huaren package."""
from __future__ import annotations

import datetime as _dt
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

ENTITY_TYPES = [
    "person",
    "family",
    "clan",
    "surname",
    "jiapu",
    "place",
    "source",
    "document",
    "transcription",
    "migration",
    "event",
    "archive_request",
    "interview",
    "hypothesis",
]

ENTITY_PREFIX = {
    "person": "P",
    "family": "FAM",
    "clan": "CLAN",
    "surname": "SUR",
    "jiapu": "JIAPU",
    "place": "PLACE",
    "source": "SRC",
    "document": "DOC",
    "transcription": "TRN",
    "migration": "MIG",
    "event": "EVT",
    "archive_request": "REQ",
    "interview": "INT",
    "hypothesis": "HYP",
}

# ID widths per entity type.  All IDs are stable once assigned.
ID_WIDTH = {
    "person": 6,
    "family": 6,
    "clan": 4,
    "surname": 4,
    "jiapu": 4,
    "place": 4,
    "source": 4,
    "document": 4,
    "transcription": 4,
    "migration": 4,
    "event": 4,
    "archive_request": 4,
    "interview": 4,
    "hypothesis": 4,
}

FOLDER_BY_ENTITY = {
    "person": "people",
    "family": "families",
    "clan": "clans",
    "surname": "surnames",
    "jiapu": "jiapu",
    "place": "places",
    "source": "sources",
    "document": "documents",
    "transcription": "transcriptions",
    "migration": "migrations",
    "event": "events",
    "archive_request": "archive-requests",
    "interview": "interviews",
    "hypothesis": "hypotheses",
}
ENTITY_BY_FOLDER = {v: k for k, v in FOLDER_BY_ENTITY.items()}

STATUSES = ["lead", "transcribed", "reviewed", "corroborated", "verified", "rejected"]
EVIDENCE_TIERS = ["strong_signal", "moderate_signal", "speculative"]

RELATION_TYPES = [
    "biological",
    "adopted",
    "step",
    "foster",
    "jisi",
    "lineage_designated",
    "unknown",
]
NON_BIOLOGICAL_RELATIONS = [r for r in RELATION_TYPES if r != "biological"]

PRIVACY_LEVELS = ["public", "family", "private"]
LIVING_STATUSES = ["living", "deceased", "unknown"]

NAME_CALENDARS = ["gregorian", "lunar", "regnal", "ganzhi", "republic", "julian", "unknown"]
DATE_CERTAINTIES = ["exact", "inferred", "range", "unknown"]
PLACE_REF_KEYS = ("raw", "place_id")

# Every nested field name matching one of these maps to the referenced type.
# ``source_ids`` is handled specially for source records themselves.
REF_FIELD_TYPES = {
    "source_ids": "source",
    "source_id": "source",
    "place_id": "place",
    "place_ids": "place",
    "origin_place_id": "place",
    "associated_place_ids": "place",
    "ancestral_hall_place_ids": "place",
    "target_place_id": "place",
    "family_ids": "family",
    "family_id": "family",
    "clan_id": "clan",
    "clan_ids": "clan",
    "surname_id": "surname",
    "jiapu_id": "jiapu",
    "jiapu_ids": "jiapu",
    "genealogy_ids": "jiapu",
    "document_id": "document",
    "document_ids": "document",
    "transcription_ids": "transcription",
    "migration_id": "migration",
    "migration_ids": "migration",
    "event_id": "event",
    "event_ids": "event",
    "interview_id": "interview",
    "interview_ids": "interview",
    "person_id": "person",
    "person_ids": "person",
    "interviewee_person_id": "person",
    "target_person_ids": "person",
    "related_person_ids": "person",
    "related_family_ids": "family",
    "related_clan_ids": "clan",
    "related_place_ids": "place",
    "related_jiapu_ids": "jiapu",
    "related_event_ids": "event",
    "related_migration_ids": "migration",
    "related_source_ids": "source",
    "linked_person_ids": "person",
}

ID_RE = re.compile(r"^[A-Z]+\d+$")
DATE_STR_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def expected_id(entity_type: str) -> re.Pattern:
    prefix = ENTITY_PREFIX[entity_type]
    width = ID_WIDTH[entity_type]
    return re.compile(rf"^{prefix}\d{{{width}}}$")


def id_matches(entity_type: str, value: object) -> bool:
    return isinstance(value, str) and bool(expected_id(entity_type).fullmatch(value))


def iso_date(value: object) -> str | None:
    """Return YYYY-MM-DD for YAML dates or ISO strings, else None."""
    if value is None:
        return None
    if isinstance(value, _dt.datetime):
        return value.date().isoformat()
    if isinstance(value, _dt.date):
        return value.isoformat()
    if isinstance(value, str) and DATE_STR_RE.match(value):
        try:
            _dt.date.fromisoformat(value)
        except ValueError:
            return None
        return value
    return None


def as_list(value: object) -> list:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    if isinstance(value, tuple):
        return list(value)
    return [value]


def today_iso() -> str:
    return _dt.date.today().isoformat()


def slugify(text: str, max_len: int = 32) -> str:
    """Small ASCII-safe slug for generated file names; CJK kept as-is."""
    text = re.sub(r"[^\w\u3400-\u9fff-]+", "-", text.strip(), flags=re.UNICODE)
    return text.strip("-")[:max_len] or "untitled"

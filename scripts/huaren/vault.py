"""Vault loading and validation.

The vault is the single source of truth: Markdown files with YAML frontmatter.
Validation is deliberately strict about structure and cross-references, while
never inventing data or silently "fixing" research records.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from .constants import (
    DATE_CERTAINTIES,
    ENTITY_BY_FOLDER,
    ENTITY_TYPES,
    EVIDENCE_TIERS,
    FOLDER_BY_ENTITY,
    LIVING_STATUSES,
    NAME_CALENDARS,
    NON_BIOLOGICAL_RELATIONS,
    PRIVACY_LEVELS,
    REF_FIELD_TYPES,
    RELATION_TYPES,
    ROOT,
    STATUSES,
    as_list,
    id_matches,
    iso_date,
)
from .frontmatter import FrontmatterError, load_markdown, load_yaml

ENTITY_TYPE_ENUM = set(ENTITY_TYPES)
DATE_CALENDARS = set(NAME_CALENDARS)
VARIANT_TYPES = {
    "simplified",
    "traditional",
    "alias",
    "courtesy",
    "art_name",
    "childhood",
    "genealogical_form",
    "married",
    "maiden",
    "immigrant_name",
    "romanized",
    "dialect",
    "official",
    "other",
}
GENDERS = {"male", "female", "unknown", "other"}
RELATIONSHIP_TYPES = {
    "monogamous_marriage",
    "polygynous_union",
    "concubinage",
    "remarriage",
    "cohabitation",
    "lineage_succession",
    "unknown",
    "other",
}
RESIDENCE_TYPES = {"patrilocal", "uxorilocal", "neolocal", "matrilocal", "unknown"}
PARTNER_ROLES = {"husband", "wife", "spouse", "partner", "unknown"}
SOURCE_TYPES = {
    "jiapu_scan",
    "archive_record",
    "oral_interview",
    "gazetteer",
    "tombstone",
    "website",
    "book",
    "database",
    "letter",
    "photograph",
    "other",
}
SOURCE_RELIABILITY = {"primary", "secondary", "derivative", "unknown"}
DOCUMENT_TYPES = {
    "jiapu_volume",
    "tombstone_rubbing",
    "household_register",
    "letter",
    "certificate",
    "photograph",
    "gazetteer_page",
    "passenger_list",
    "other",
}
HOLDING_ACCESS = {
    "online_open",
    "online_restricted",
    "offline",
    "unknown",
    "needs_verification",
}
MIGRATION_TYPES = {"internal", "overseas", "return", "forced", "unknown"}
EVENT_TYPES = {
    "birth",
    "marriage",
    "death",
    "burial",
    "census",
    "purchase",
    "migration",
    "reunion",
    "occupation",
    "education",
    "other",
}
REQUEST_STATES = {"draft", "submitted", "acknowledged", "answered", "closed", "rejected"}
SHARING_SCOPES = {"private", "family_only", "research_share", "public"}
PLACE_NAME_STATUS = {"historical", "current", "alias", "variant"}


@dataclass
class Result:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    stats: dict[str, Any] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return not self.errors

    def err(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)


@dataclass
class Entity:
    id: str
    entity_type: str
    meta: dict
    body: str
    path: Path
    relpath: str


@dataclass
class Vault:
    root: Path
    meta: dict
    entities: dict[str, Entity] = field(default_factory=dict)
    raw_files: list[Path] = field(default_factory=list)
    load_errors: list[str] = field(default_factory=list)

    def of_type(self, entity_type: str) -> list[Entity]:
        return [e for e in self.entities.values() if e.entity_type == entity_type]


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _valid_url(value: str) -> bool:
    try:
        p = urlparse(value)
        return p.scheme in ("http", "https") and bool(p.netloc)
    except Exception:
        return False


def _check_iso_date_field(value: Any, label: str, res: Result, *, required: bool = False) -> bool:
    if value is None:
        if required:
            res.err(f"{label}: required ISO date is missing")
        return False
    if iso_date(value) is None:
        res.err(f"{label}: expected YYYY-MM-DD, got {value!r}")
        return False
    return True


def _check_date(obj: Any, label: str, res: Result, *, required: bool = False) -> None:
    if obj is None:
        if required:
            res.err(f"{label}: required date object missing")
        return
    if not isinstance(obj, dict):
        res.err(f"{label}: must be a mapping with raw/calendar")
        return
    raw = obj.get("raw")
    if not isinstance(raw, str) or not raw.strip():
        res.err(f"{label}.raw: original date text is required and may not be empty")
    cal = obj.get("calendar")
    if cal not in DATE_CALENDARS:
        res.err(f"{label}.calendar: must be one of {sorted(DATE_CALENDARS)}")
    precision = obj.get("precision")
    if precision not in {"year", "month", "day", "unknown"}:
        res.err(f"{label}.precision: must be year|month|day|unknown")
    for key in ("year", "month", "day"):
        if key in obj and obj[key] is not None and not _is_int(obj[key]):
            res.err(f"{label}.{key}: must be an integer or null")
    if cal == "regnal":
        if not isinstance(obj.get("era"), str) or not obj.get("era"):
            res.err(f"{label}.era: required for regnal dates")
        if not _is_int(obj.get("era_year")) or obj.get("era_year", 0) < 1:
            res.err(f"{label}.era_year: positive integer required for regnal dates")
    if cal == "republic":
        ry = obj.get("republic_year")
        if not _is_int(ry) or ry < 1:
            res.err(f"{label}.republic_year: positive integer required for Republic dates")
    if cal == "ganzhi" and not (obj.get("ganzhi_year") or obj.get("ganzhi")):
        res.err(f"{label}.ganzhi_year: required for ganzhi dates")
    g = obj.get("gregorian")
    if g is not None:
        if not isinstance(g, dict):
            res.err(f"{label}.gregorian: must be a mapping or null")
        else:
            y = g.get("year")
            if not _is_int(y) or not (1 <= y <= 2200):
                res.err(f"{label}.gregorian.year: integer 1..2200 required")
            mo, d = g.get("month"), g.get("day")
            if mo is not None and (not _is_int(mo) or not (1 <= mo <= 12)):
                res.err(f"{label}.gregorian.month: 1..12 required when present")
            if d is not None and (not _is_int(d) or not (1 <= d <= 31)):
                res.err(f"{label}.gregorian.day: 1..31 required when present")
            if g.get("certainty") not in DATE_CERTAINTIES:
                res.err(f"{label}.gregorian.certainty: must be one of {DATE_CERTAINTIES}")
            if d is not None and mo is None:
                res.err(f"{label}.gregorian: day present without month")
            if g.get("certainty") == "exact" and (mo is None or d is None):
                res.err(f"{label}.gregorian: certainty 'exact' requires year, month and day")
            if _is_int(y) and _is_int(mo) and _is_int(d):
                import datetime as _dt

                try:
                    _dt.date(y, mo, d)
                except ValueError:
                    res.err(f"{label}.gregorian: invalid calendar date {y}-{mo}-{d}")


def _check_place_ref(obj: Any, label: str, res: Result, *, required: bool = False) -> None:
    if obj is None:
        if required:
            res.err(f"{label}: required place reference missing")
        return
    if not isinstance(obj, dict):
        res.err(f"{label}: must be a mapping with raw/place_id")
        return
    allowed = {"raw", "place_id", "note"}
    extra = set(obj) - allowed
    if extra:
        res.err(f"{label}: unknown keys {sorted(extra)}")
    raw = obj.get("raw")
    if raw is not None and (not isinstance(raw, str) or not raw.strip()):
        res.err(f"{label}.raw: must be non-empty text when present")
    pid = obj.get("place_id")
    if pid is not None:
        if not id_matches("place", pid):
            res.err(f"{label}.place_id: invalid PLACE id {pid!r}")
        if not (isinstance(raw, str) and raw.strip()):
            res.err(f"{label}.raw: raw place text must be preserved alongside place_id")
    if not raw and pid is None:
        res.err(f"{label}: needs raw place text or place_id")


def _check_string_list(value: Any, label: str, res: Result, *, required: bool = False) -> None:
    if value is None:
        if required:
            res.err(f"{label}: required list missing")
        return
    if not isinstance(value, list):
        res.err(f"{label}: must be a list")
        return
    for idx, item in enumerate(value):
        if not isinstance(item, str) or not item.strip():
            res.err(f"{label}[{idx}]: must be non-empty string")


def _check_privacy(meta: dict, etype: str, label: str, res: Result) -> None:
    priv = meta.get("privacy")
    if not isinstance(priv, dict):
        res.err(f"{label}.privacy: required mapping with level/living/sensitive")
        return
    if priv.get("level") not in PRIVACY_LEVELS:
        res.err(f"{label}.privacy.level: must be one of {PRIVACY_LEVELS}")
    living = priv.get("living")
    if not (isinstance(living, bool) or living == "unknown"):
        res.err(f"{label}.privacy.living: must be true, false, or 'unknown'")
    if not isinstance(priv.get("sensitive"), bool):
        res.err(f"{label}.privacy.sensitive: must be boolean")
    if etype == "person":
        ls = meta.get("living_status")
        if ls not in LIVING_STATUSES:
            res.err(f"{label}.living_status: must be one of {LIVING_STATUSES}")
        else:
            if ls == "living" and living is not True:
                res.err(f"{label}.privacy.living: must be true when living_status is living")
            if ls == "deceased" and living is not False:
                res.err(f"{label}.privacy.living: must be false when living_status is deceased")
            if ls == "unknown" and living is False:
                res.err(f"{label}.privacy.living: cannot be false when living_status is unknown")
            if ls != "deceased" and priv.get("level") == "public":
                res.err(
                    f"{label}.privacy.level: living/unknown-status people cannot be marked public"
                )
    if priv.get("sensitive") is True and priv.get("level") != "private":
        res.err(f"{label}.privacy.level: sensitive records must be private")


def _check_person(meta: dict, label: str, res: Result, vault: "Vault") -> None:
    name = meta.get("name")
    if not isinstance(name, dict):
        res.err(f"{label}.name: required mapping")
    else:
        for key in ("raw", "primary", "simplified", "traditional", "surname", "given", "variants"):
            if key not in name:
                res.err(f"{label}.name.{key}: required key missing")
        for key in ("raw", "primary"):
            if not isinstance(name.get(key), str) or not name.get(key, "").strip():
                res.err(f"{label}.name.{key}: non-empty text required")
        for key in ("simplified", "traditional", "surname", "given"):
            if key in name and name[key] is not None and not isinstance(name[key], str):
                res.err(f"{label}.name.{key}: must be text or null")
        variants = name.get("variants")
        if not isinstance(variants, list):
            res.err(f"{label}.name.variants: must be a list")
        else:
            for idx, var in enumerate(variants):
                vlabel = f"{label}.name.variants[{idx}]"
                if not isinstance(var, dict):
                    res.err(f"{vlabel}: must be a mapping")
                    continue
                if not isinstance(var.get("text"), str) or not var.get("text", "").strip():
                    res.err(f"{vlabel}.text: non-empty string required")
                if var.get("type") not in VARIANT_TYPES:
                    res.err(f"{vlabel}.type: must be one of {sorted(VARIANT_TYPES)}")
                if var.get("type") == "romanized":
                    if not any(
                        isinstance(var.get(k), str) and var.get(k, "").strip()
                        for k in ("dialect", "romanization_scheme", "variety")
                    ):
                        res.err(
                            f"{vlabel}: romanized variant must record dialect or romanization_scheme"
                        )
    if meta.get("gender") not in GENDERS:
        res.err(f"{label}.gender: must be one of {sorted(GENDERS)}")
    _check_string_list(meta.get("family_ids"), f"{label}.family_ids", res, required=True)
    if "clan_ids" in meta:
        _check_string_list(meta.get("clan_ids"), f"{label}.clan_ids", res)
    _check_date(meta.get("birth_date"), f"{label}.birth_date", res)
    _check_date(meta.get("death_date"), f"{label}.death_date", res)
    _check_place_ref(meta.get("birth_place"), f"{label}.birth_place", res)
    _check_place_ref(meta.get("death_place"), f"{label}.death_place", res)
    if "residence_places" in meta:
        rp = meta.get("residence_places")
        if not isinstance(rp, list):
            res.err(f"{label}.residence_places: must be a list")
        else:
            for idx, item in enumerate(rp):
                _check_place_ref(item, f"{label}.residence_places[{idx}]", res)
    occ = meta.get("occupation")
    if occ is not None and not isinstance(occ, (str, list)):
        res.err(f"{label}.occupation: must be text or list")


def _check_family(meta: dict, label: str, res: Result, vault: "Vault") -> None:
    partners = meta.get("partners")
    if not isinstance(partners, list) or not partners:
        res.err(f"{label}.partners: non-empty list required (single-partner lineage families are allowed)")
    else:
        seen: set[str] = set()
        for idx, p in enumerate(partners):
            pl = f"{label}.partners[{idx}]"
            if not isinstance(p, dict):
                res.err(f"{pl}: must be a mapping")
                continue
            pid = p.get("person_id")
            if not id_matches("person", pid):
                res.err(f"{pl}.person_id: invalid person id {pid!r}")
            elif pid in seen:
                res.err(f"{pl}.person_id: duplicate partner {pid}")
            seen.add(pid)
            if p.get("role") is not None and p.get("role") not in PARTNER_ROLES:
                res.err(f"{pl}.role: must be one of {sorted(PARTNER_ROLES)}")
    if meta.get("relationship_type") not in RELATIONSHIP_TYPES:
        res.err(f"{label}.relationship_type: must be one of {sorted(RELATIONSHIP_TYPES)}")
    if meta.get("residence_type") not in RESIDENCE_TYPES:
        res.err(f"{label}.residence_type: must be one of {sorted(RESIDENCE_TYPES)}")
    children = meta.get("children")
    if not isinstance(children, list):
        res.err(f"{label}.children: must be a list (may be empty)")
    else:
        seen_c: set[str] = set()
        partner_ids = {
            p.get("person_id") for p in (partners or []) if isinstance(p, dict)
        }
        for idx, c in enumerate(children):
            cl = f"{label}.children[{idx}]"
            if not isinstance(c, dict):
                res.err(f"{cl}: must be a mapping")
                continue
            cid = c.get("person_id")
            if not id_matches("person", cid):
                res.err(f"{cl}.person_id: invalid person id {cid!r}")
            elif cid in seen_c:
                res.err(f"{cl}.person_id: duplicate child {cid}")
            elif cid in partner_ids:
                res.err(f"{cl}.person_id: {cid} is both partner and child in the same family")
            seen_c.add(cid)
            rtype = c.get("relation_type")
            if rtype not in RELATION_TYPES:
                res.err(f"{cl}.relation_type: must be one of {RELATION_TYPES}")
            if rtype in NON_BIOLOGICAL_RELATIONS:
                if not isinstance(c.get("note"), str) or not c.get("note", "").strip():
                    res.err(
                        f"{cl}.note: non-biological relation '{rtype}' requires an explanatory note"
                    )
            if "birth_order" in c and c["birth_order"] is not None:
                if not _is_int(c["birth_order"]) or c["birth_order"] < 1:
                    res.err(f"{cl}.birth_order: positive integer or null")
    _check_date(meta.get("marriage_date"), f"{label}.marriage_date", res)
    _check_place_ref(meta.get("marriage_place"), f"{label}.marriage_place", res)


def _check_surname(meta: dict, label: str, res: Result) -> None:
    name = meta.get("name")
    if not isinstance(name, dict):
        res.err(f"{label}.name: required mapping")
    else:
        for key in ("primary", "traditional"):
            if not isinstance(name.get(key), str) or not name.get(key, "").strip():
                res.err(f"{label}.name.{key}: non-empty text required")
        roms = name.get("romanizations")
        if not isinstance(roms, list):
            res.err(f"{label}.name.romanizations: must be a list")
        else:
            for idx, r in enumerate(roms):
                rl = f"{label}.name.romanizations[{idx}]"
                if not isinstance(r, dict) or not isinstance(r.get("text"), str) or not r.get("text", "").strip():
                    res.err(f"{rl}: must be a mapping with non-empty text")
    _check_string_list(meta.get("tanghao"), f"{label}.tanghao", res)
    _check_string_list(meta.get("junwang"), f"{label}.junwang", res)
    if "zibei" in meta:
        zb = meta.get("zibei")
        if not isinstance(zb, list):
            res.err(f"{label}.zibei: must be a list")
        else:
            for idx, z in enumerate(zb):
                zl = f"{label}.zibei[{idx}]"
                if not isinstance(z, dict) or not isinstance(z.get("text"), str) or not z.get("text", "").strip():
                    res.err(f"{zl}: must be a mapping with non-empty text")
                else:
                    if "generation_chars" in z:
                        _check_string_list(z.get("generation_chars"), f"{zl}.generation_chars", res)
                    if "source_ids" in z:
                        _check_string_list(z.get("source_ids"), f"{zl}.source_ids", res)


def _check_clan(meta: dict, label: str, res: Result) -> None:
    if not isinstance(meta.get("name"), str) or not meta.get("name", "").strip():
        res.err(f"{label}.name: non-empty text required")
    if not id_matches("surname", meta.get("surname_id")):
        res.err(f"{label}.surname_id: required SUR#### id")
    for key in ("family_ids", "jiapu_ids", "person_ids", "associated_place_ids"):
        if key in meta:
            _check_string_list(meta.get(key), f"{label}.{key}", res)


def _check_jiapu(meta: dict, label: str, res: Result) -> None:
    if not id_matches("clan", meta.get("clan_id")):
        res.err(f"{label}.clan_id: required CLAN#### id")
    if not id_matches("surname", meta.get("surname_id")):
        res.err(f"{label}.surname_id: required SUR#### id")
    for key in ("edition", "script"):
        if not isinstance(meta.get(key), str) or not meta.get(key, "").strip():
            res.err(f"{label}.{key}: non-empty text required")
    _check_date(meta.get("compiled_date"), f"{label}.compiled_date", res)
    coverage = meta.get("coverage")
    if not isinstance(coverage, dict):
        res.err(f"{label}.coverage: required mapping")
    else:
        sy, ey = coverage.get("start_year"), coverage.get("end_year")
        for k, v in (("start_year", sy), ("end_year", ey)):
            if v is not None and not _is_int(v):
                res.err(f"{label}.coverage.{k}: integer or null")
        if _is_int(sy) and _is_int(ey) and sy > ey:
            res.err(f"{label}.coverage: start_year cannot exceed end_year")
        if "place_ids" in coverage:
            _check_string_list(coverage.get("place_ids"), f"{label}.coverage.place_ids", res)
    holdings = meta.get("holdings")
    if not isinstance(holdings, list) or not holdings:
        res.err(f"{label}.holdings: non-empty list required (use 'unknown/needs verification' entries rather than guessing)")
    else:
        for idx, h in enumerate(holdings):
            hl = f"{label}.holdings[{idx}]"
            if not isinstance(h, dict):
                res.err(f"{hl}: must be a mapping")
                continue
            if not isinstance(h.get("repository"), str) or not h.get("repository", "").strip():
                res.err(f"{hl}.repository: non-empty text required")
            if h.get("access_status") not in HOLDING_ACCESS:
                res.err(f"{hl}.access_status: must be one of {sorted(HOLDING_ACCESS)}")
            if h.get("url") is not None and not _valid_url(str(h.get("url"))):
                res.err(f"{hl}.url: must be http(s) URL or null")
    if "document_ids" in meta:
        _check_string_list(meta.get("document_ids"), f"{label}.document_ids", res)
    if "volumes" in meta:
        v = meta.get("volumes")
        if not (_is_int(v) and v > 0) and v not in ("unknown", None):
            res.err(f"{label}.volumes: positive integer, 'unknown', or null")


def _check_place(meta: dict, label: str, res: Result) -> None:
    if not isinstance(meta.get("place_type"), str) or not meta.get("place_type", "").strip():
        res.err(f"{label}.place_type: non-empty text required")
    names = meta.get("names")
    if not isinstance(names, list) or not names:
        res.err(f"{label}.names: non-empty list required")
    else:
        for idx, n in enumerate(names):
            nl = f"{label}.names[{idx}]"
            if not isinstance(n, dict) or not isinstance(n.get("text"), str) or not n.get("text", "").strip():
                res.err(f"{nl}: mapping with non-empty text required")
                continue
            if n.get("status") not in PLACE_NAME_STATUS:
                res.err(f"{nl}.status: must be one of {sorted(PLACE_NAME_STATUS)}")
            if "source_ids" in n:
                _check_string_list(n.get("source_ids"), f"{nl}.source_ids", res)
    for key in ("historical_hierarchy", "modern_mapping"):
        if key in meta and not isinstance(meta.get(key), list):
            res.err(f"{label}.{key}: must be a list")
        elif key in meta:
            for idx, item in enumerate(meta[key]):
                if not isinstance(item, (str, dict)):
                    res.err(f"{label}.{key}[{idx}]: must be text or mapping")
    if "coordinates" in meta and meta["coordinates"] is not None:
        res.warn(f"{label}.coordinates: verify against an official map source before relying on it")


def _check_source(meta: dict, label: str, res: Result) -> None:
    if meta.get("source_type") not in SOURCE_TYPES:
        res.err(f"{label}.source_type: must be one of {sorted(SOURCE_TYPES)}")
    if not isinstance(meta.get("citation"), str) or not meta.get("citation", "").strip():
        res.err(f"{label}.citation: non-empty citation text required")
    if meta.get("reliability") not in SOURCE_RELIABILITY:
        res.err(f"{label}.reliability: must be one of {sorted(SOURCE_RELIABILITY)}")
    url = meta.get("url")
    if url is not None and not _valid_url(str(url)):
        res.err(f"{label}.url: must be an http(s) URL or null")
    if "accessed_date" in meta and meta["accessed_date"] is not None:
        _check_iso_date_field(meta.get("accessed_date"), f"{label}.accessed_date", res)
    if "language" in meta and meta["language"] is not None and not isinstance(meta["language"], str):
        res.err(f"{label}.language: text or null")


def _check_document(meta: dict, label: str, res: Result, vault: "Vault") -> None:
    if meta.get("document_type") not in DOCUMENT_TYPES:
        res.err(f"{label}.document_type: must be one of {sorted(DOCUMENT_TYPES)}")
    if "jiapu_id" in meta and meta["jiapu_id"] is not None and not id_matches("jiapu", meta["jiapu_id"]):
        res.err(f"{label}.jiapu_id: invalid JIAPU id {meta['jiapu_id']!r}")
    pages = meta.get("pages")
    if "page_count" in meta and meta["page_count"] is not None:
        if not _is_int(meta["page_count"]) or meta["page_count"] < 1:
            res.err(f"{label}.page_count: positive integer or null")
    if pages is not None:
        if not isinstance(pages, list):
            res.err(f"{label}.pages: must be a list")
        else:
            for idx, p in enumerate(pages):
                pl = f"{label}.pages[{idx}]"
                if not isinstance(p, dict):
                    res.err(f"{pl}: must be a mapping")
                    continue
                if not _is_int(p.get("page")) or p.get("page") < 1:
                    res.err(f"{pl}.page: positive integer required")
                if "transcription_ids" in p:
                    _check_string_list(p.get("transcription_ids"), f"{pl}.transcription_ids", res)
    # file paths (document level, page level)
    paths: list[tuple[str, Any]] = [("file", meta.get("file"))]
    if isinstance(pages, list):
        for idx, p in enumerate(pages):
            if isinstance(p, dict):
                paths.append((f"pages[{idx}].file", p.get("file")))
    for key, rel in paths:
        if rel is None:
            continue
        if not isinstance(rel, str) or not rel.strip():
            res.err(f"{label}.{key}: path text or null required")
            continue
        if rel.startswith("/") or ".." in Path(rel).parts:
            res.err(f"{label}.{key}: must be a relative path inside the vault")
            continue
        if not (vault.root / rel).exists():
            res.err(f"{label}.{key}: referenced attachment does not exist: {rel}")


def _check_transcription(meta: dict, label: str, res: Result) -> None:
    if not id_matches("document", meta.get("document_id")):
        res.err(f"{label}.document_id: required DOC#### id")
    if not isinstance(meta.get("page_ref"), (str, int)) or not str(meta.get("page_ref", "")).strip():
        res.err(f"{label}.page_ref: required")
    raw_text = meta.get("raw_text")
    if not isinstance(raw_text, str) or not raw_text.strip():
        res.err(f"{label}.raw_text: non-empty transcription text required")
        raw_text = ""
    markers = meta.get("uncertainty_markers")
    if markers is None:
        markers = []
    _check_string_list(markers, f"{label}.uncertainty_markers", res, required=True)
    if "[?]" in raw_text and "[?]" not in (markers or []):
        res.err(f"{label}.uncertainty_markers: raw_text contains '[?]' but markers does not list it")
    if meta.get("ocr_generated") is True:
        if meta.get("status") in ("reviewed", "corroborated", "verified"):
            res.err(
                f"{label}.status: OCR-generated transcriptions must stay lead/transcribed until a human reviewer signs off"
            )
        if meta.get("reviewed_by"):
            res.err(f"{label}.reviewed_by: OCR drafts cannot claim a human reviewer without manual review")


def _check_migration(meta: dict, label: str, res: Result) -> None:
    ids = meta.get("person_ids")
    if not isinstance(ids, list) or not ids:
        res.err(f"{label}.person_ids: non-empty list required")
    _check_place_ref(meta.get("from_place"), f"{label}.from_place", res, required=True)
    _check_place_ref(meta.get("to_place"), f"{label}.to_place", res, required=True)
    _check_date(meta.get("date"), f"{label}.date", res, required=True)
    if meta.get("migration_type") not in MIGRATION_TYPES:
        res.err(f"{label}.migration_type: must be one of {sorted(MIGRATION_TYPES)}")


def _check_event(meta: dict, label: str, res: Result) -> None:
    if meta.get("event_type") not in EVENT_TYPES:
        res.err(f"{label}.event_type: must be one of {sorted(EVENT_TYPES)}")
    ids = meta.get("person_ids")
    if not isinstance(ids, list) or not ids:
        res.err(f"{label}.person_ids: non-empty list required")
    _check_date(meta.get("date"), f"{label}.date", res)
    _check_place_ref(meta.get("place"), f"{label}.place", res)
    if not isinstance(meta.get("description"), str) or not meta.get("description", "").strip():
        res.err(f"{label}.description: non-empty text required")


def _check_archive_request(meta: dict, label: str, res: Result) -> None:
    for key in ("institution", "question", "channel"):
        if not isinstance(meta.get(key), str) or not meta.get(key, "").strip():
            res.err(f"{label}.{key}: non-empty text required")
    state = meta.get("request_state")
    if state not in REQUEST_STATES:
        res.err(f"{label}.request_state: must be one of {sorted(REQUEST_STATES)}")
    for key in ("submitted_date", "response_date", "follow_up_date"):
        if key in meta:
            _check_iso_date_field(meta.get(key), f"{label}.{key}", res)
    if state in ("submitted", "acknowledged", "answered", "closed") and not meta.get("submitted_date"):
        res.err(f"{label}.submitted_date: required once request_state is {state}")
    if state in ("answered", "closed"):
        if not meta.get("response_date"):
            res.err(f"{label}.response_date: required when request_state is {state}")
        if not isinstance(meta.get("response_summary"), str) or not meta.get("response_summary", "").strip():
            res.err(f"{label}.response_summary: required when request_state is {state}")
    if "records_searched" in meta:
        _check_string_list(meta.get("records_searched"), f"{label}.records_searched", res)
    _check_place_ref(meta.get("target_place"), f"{label}.target_place", res)


def _check_interview(meta: dict, label: str, res: Result) -> None:
    if not isinstance(meta.get("interviewee_name"), str) or not meta.get("interviewee_name", "").strip():
        res.err(f"{label}.interviewee_name: non-empty name/label required")
    if "interviewee_person_id" in meta and meta["interviewee_person_id"] is not None:
        if not id_matches("person", meta["interviewee_person_id"]):
            res.err(f"{label}.interviewee_person_id: invalid person id")
    _check_date(meta.get("date"), f"{label}.date", res, required=True)
    _check_place_ref(meta.get("place"), f"{label}.place", res)
    consent = meta.get("consent")
    if not isinstance(consent, dict):
        res.err(f"{label}.consent: required mapping")
    else:
        if not isinstance(consent.get("recorded"), bool):
            res.err(f"{label}.consent.recorded: boolean required")
        if consent.get("sharing_scope") not in SHARING_SCOPES:
            res.err(f"{label}.consent.sharing_scope: must be one of {sorted(SHARING_SCOPES)}")
        if not isinstance(consent.get("anonymize"), bool):
            res.err(f"{label}.consent.anonymize: boolean required")
    claims = meta.get("key_claims")
    if not isinstance(claims, list):
        res.err(f"{label}.key_claims: must be a list")
    else:
        for idx, c in enumerate(claims):
            cl = f"{label}.key_claims[{idx}]"
            if not isinstance(c, dict) or not isinstance(c.get("claim"), str) or not c.get("claim", "").strip():
                res.err(f"{cl}.claim: non-empty text required")
                continue
            if c.get("evidence_tier") not in EVIDENCE_TIERS:
                res.err(f"{cl}.evidence_tier: must be one of {EVIDENCE_TIERS}")


def _check_hypothesis(meta: dict, label: str, res: Result) -> None:
    if not isinstance(meta.get("claim"), str) or not meta.get("claim", "").strip():
        res.err(f"{label}.claim: non-empty text required")
    for key in ("supporting_evidence", "counter_evidence"):
        val = meta.get(key, [])
        if not isinstance(val, list):
            res.err(f"{label}.{key}: must be a list")
            continue
        for idx, item in enumerate(val):
            il = f"{label}.{key}[{idx}]"
            if not isinstance(item, dict):
                res.err(f"{il}: must be a mapping")
                continue
            if not id_matches("source", item.get("source_id")):
                res.err(f"{il}.source_id: valid SRC#### id required")
            if not isinstance(item.get("summary"), str) or not item.get("summary", "").strip():
                res.err(f"{il}.summary: non-empty text required")
    if meta.get("status") == "rejected" and not (
        isinstance(meta.get("decision"), str) and meta.get("decision", "").strip()
    ):
        res.err(f"{label}.decision: rejected hypotheses require a decision/reason")
    tp = meta.get("test_plan")
    if tp is not None and not isinstance(tp, (str, list)):
        res.err(f"{label}.test_plan: text or list required")
    for key in (
        "related_person_ids",
        "related_family_ids",
        "related_clan_ids",
        "related_place_ids",
        "related_jiapu_ids",
        "related_event_ids",
        "related_migration_ids",
        "related_source_ids",
    ):
        if key in meta:
            _check_string_list(meta.get(key), f"{label}.{key}", res)


TYPE_CHECKERS = {
    "person": _check_person,
    "family": _check_family,
    "clan": lambda m, l, r, v: _check_clan(m, l, r),
    "surname": lambda m, l, r, v: _check_surname(m, l, r),
    "jiapu": lambda m, l, r, v: _check_jiapu(m, l, r),
    "place": lambda m, l, r, v: _check_place(m, l, r),
    "source": lambda m, l, r, v: _check_source(m, l, r),
    "document": _check_document,
    "transcription": lambda m, l, r, v: _check_transcription(m, l, r),
    "migration": lambda m, l, r, v: _check_migration(m, l, r),
    "event": lambda m, l, r, v: _check_event(m, l, r),
    "archive_request": lambda m, l, r, v: _check_archive_request(m, l, r),
    "interview": lambda m, l, r, v: _check_interview(m, l, r),
    "hypothesis": lambda m, l, r, v: _check_hypothesis(m, l, r),
}


def load_vault(vault_dir: str | Path) -> Vault:
    root = Path(vault_dir)
    if not root.is_dir():
        raise FileNotFoundError(f"vault directory not found: {root}")
    load_errors: list[str] = []
    meta_path = root / "_meta" / "huaren-vault.yml"
    meta: dict = {}
    if meta_path.exists():
        try:
            loaded = load_yaml(meta_path)
            meta = loaded if isinstance(loaded, dict) else {}
            if not isinstance(loaded, dict):
                load_errors.append(f"{meta_path}: vault metadata must be a mapping")
        except FrontmatterError as exc:
            load_errors.append(str(exc))
    else:
        load_errors.append(f"missing vault metadata file: {meta_path}")

    vault = Vault(root=root, meta=meta, load_errors=load_errors)
    for folder in sorted(p.name for p in root.iterdir() if p.is_dir()):
        etype = ENTITY_BY_FOLDER.get(folder)
        if not etype:
            continue
        for path in sorted((root / folder).glob("*.md")):
            if path.name.lower() == "readme.md" or path.name.startswith("_"):
                continue
            rel = str(path.relative_to(root))
            try:
                m, body = load_markdown(path)
            except FrontmatterError as exc:
                load_errors.append(f"{rel}: {exc}")
                continue
            eid = m.get("id")
            if not isinstance(eid, str):
                load_errors.append(f"{rel}: frontmatter id is missing or not a string")
                continue
            if eid in vault.entities:
                load_errors.append(f"{rel}: duplicate id {eid} (also in {vault.entities[eid].relpath})")
                continue
            vault.entities[eid] = Entity(
                id=eid,
                entity_type=str(m.get("entity_type", "")),
                meta=m,
                body=body,
                path=path,
                relpath=rel,
            )
    vault.load_errors = load_errors
    return vault


def _walk_refs(value: Any, path: str, refs: list[tuple[str, str, str, str]]):
    """Collect (field_path, ref_type, ref_value, source_entity_type) tuples."""
    if isinstance(value, dict):
        for key, val in value.items():
            child = f"{path}.{key}" if path else str(key)
            if key in REF_FIELD_TYPES and isinstance(val, (str, list)):
                ref_type = REF_FIELD_TYPES[key]
                items = [val] if isinstance(val, str) else val
                for idx, item in enumerate(items):
                    if isinstance(item, str) and item:
                        refs.append((f"{child}[{idx}]" if isinstance(val, list) else child, ref_type, item, ""))
            _walk_refs(val, child, refs)
    elif isinstance(value, list):
        for idx, item in enumerate(value):
            _walk_refs(item, f"{path}[{idx}]", refs)


def validate_vault(vault: str | Vault | Path) -> Result:
    res = Result()
    v = vault if isinstance(vault, Vault) else load_vault(vault)
    for err in v.load_errors:
        res.err(f"load: {err}")

    meta = v.meta
    if not meta:
        res.err("_meta/huaren-vault.yml: missing or empty")
    else:
        for key in ("schema_version", "vault_id", "title"):
            if not isinstance(meta.get(key), str) or not meta.get(key, "").strip():
                res.err(f"_meta: {key} must be a non-empty string")
        if meta.get("schema_version") != "1.0":
            res.err("_meta.schema_version: expected '1.0'")
        if not isinstance(meta.get("fictional"), bool):
            res.err("_meta.fictional: boolean required (true only for synthetic fixtures)")
        privacy = meta.get("privacy")
        if not isinstance(privacy, dict):
            res.err("_meta.privacy: mapping required")
        else:
            if privacy.get("default_export") not in ("living_excluded", "private_full"):
                res.err("_meta.privacy.default_export: living_excluded|private_full required")
            cutoff = privacy.get("living_cutoff_years")
            if not _is_int(cutoff) or not (0 < cutoff <= 150):
                res.err("_meta.privacy.living_cutoff_years: integer 1..150 required")
        if meta.get("fictional") is True:
            if not isinstance(meta.get("synthetic_marker"), str) or not meta.get("synthetic_marker", "").strip():
                res.err("_meta.synthetic_marker: fictional vaults must state a synthetic marker")

    counts = {t: 0 for t in ENTITY_TYPES}
    for eid, ent in v.entities.items():
        m = ent.meta
        etype = m.get("entity_type")
        label = ent.relpath
        if etype not in ENTITY_TYPE_ENUM:
            res.err(f"{label}: entity_type must be one of {ENTITY_TYPES}")
            continue
        counts[etype] += 1
        if etype != ent.entity_type:
            res.err(
                f"{label}: entity_type {etype!r} does not match folder {FOLDER_BY_ENTITY[ent.entity_type]!r}"
            )
        if not id_matches(etype, eid):
            res.err(f"{label}: id {eid!r} does not match {etype} pattern (expected {etype} prefix)")
        if not re.match(rf"^{re.escape(eid)}(?:-[^/]+)?\.md$", ent.path.name):
            res.err(f"{label}: filename must start with the stable id {eid} (e.g. {eid}-name.md)")
        if not isinstance(m.get("title"), str) or not m.get("title", "").strip():
            res.err(f"{label}.title: non-empty text required")
        if m.get("status") not in STATUSES:
            res.err(f"{label}.status: must be one of {STATUSES}")
        if m.get("evidence_tier") not in EVIDENCE_TIERS:
            res.err(f"{label}.evidence_tier: must be one of {EVIDENCE_TIERS}")
        if not _check_iso_date_field(m.get("created"), f"{label}.created", res, required=True):
            pass
        _check_iso_date_field(m.get("updated"), f"{label}.updated", res, required=True)
        if iso_date(m.get("created")) and iso_date(m.get("updated")) and iso_date(m.get("updated")) < iso_date(m.get("created")):
            res.err(f"{label}.updated: cannot be earlier than created")
        _check_privacy(m, etype, label, res)
        if meta.get("fictional") is True and m.get("synthetic") is not True:
            res.err(f"{label}.synthetic: must be true in a fictional fixture vault")
        if "synthetic" in m and not isinstance(m["synthetic"], bool):
            res.err(f"{label}.synthetic: boolean required when present")

        # source_ids presence and source record exceptions
        if "source_ids" not in m:
            res.err(f"{label}.source_ids: required list (may be empty for source records/leads)")
        else:
            _check_string_list(m.get("source_ids"), f"{label}.source_ids", res, required=True)
            if etype == "source" and m.get("source_ids"):
                res.err(f"{label}.source_ids: a source record should not cite itself; leave empty")
        status, tier = m.get("status"), m.get("evidence_tier")
        if status == "verified" and tier != "strong_signal":
            res.err(f"{label}: status 'verified' requires evidence_tier 'strong_signal'")
        if status in ("corroborated", "verified") and tier == "speculative":
            res.err(f"{label}: status {status!r} cannot use speculative evidence")
        if (
            status in ("transcribed", "reviewed", "corroborated", "verified")
            and etype != "source"
            and not m.get("source_ids")
        ):
            res.err(f"{label}: status {status!r} requires at least one source_id")
        if m.get("evidence_tier") == "speculative" and status == "verified":
            res.err(f"{label}: speculative evidence cannot be verified")

        checker = TYPE_CHECKERS.get(etype)
        if checker:
            checker(m, label, res, v)

    # Resolve references generically.
    refs: list[tuple[str, str, str, str]] = []
    for eid, ent in v.entities.items():
        _walk_refs(ent.meta, ent.relpath, refs)
        # flag unknown *id/*ids keys
        def walk_keys(val: Any, base: str):
            if isinstance(val, dict):
                for k, item in val.items():
                    if isinstance(k, str) and re.search(r"_ids?$", k) and k not in REF_FIELD_TYPES:
                        res.warn(f"{base}.{k}: unreviewed reference-like field (typo or new schema field?)")
                    walk_keys(item, f"{base}.{k}")
            elif isinstance(val, list):
                for i, item in enumerate(val):
                    walk_keys(item, f"{base}[{i}]")

        walk_keys(ent.meta, ent.relpath)

    for path, ref_type, target, _ in refs:
        if target not in v.entities:
            res.err(f"{path}: unresolved {ref_type} reference {target!r}")
        elif v.entities[target].entity_type != ref_type:
            res.err(
                f"{path}: {target!r} is a {v.entities[target].entity_type}, expected {ref_type}"
            )

    # Family membership must be reciprocal between people and families.
    for fam in v.of_type("family"):
        fm = fam.meta
        members: dict[str, str] = {}
        for p in fm.get("partners") or []:
            if isinstance(p, dict) and isinstance(p.get("person_id"), str):
                members[p["person_id"]] = "partner"
        for c in fm.get("children") or []:
            if isinstance(c, dict) and isinstance(c.get("person_id"), str):
                members[c["person_id"]] = "child"
        for pid, role in members.items():
            person = v.entities.get(pid)
            if not person:
                continue  # already reported unresolved
            fam_ids = person.meta.get("family_ids") or []
            if fam.id not in fam_ids:
                res.err(
                    f"{person.relpath}.family_ids: missing {fam.id} (person is a {role} in {fam.relpath})"
                )
    for person in v.of_type("person"):
        for fid in person.meta.get("family_ids") or []:
            if not isinstance(fid, str):
                continue
            fam = v.entities.get(fid)
            if not fam or fam.entity_type != "family":
                continue
            partner_ids = {
                p.get("person_id") for p in fam.meta.get("partners") or [] if isinstance(p, dict)
            }
            child_ids = {
                c.get("person_id") for c in fam.meta.get("children") or [] if isinstance(c, dict)
            }
            if person.id not in partner_ids and person.id not in child_ids:
                res.err(
                    f"{person.relpath}.family_ids: lists {fid}, but {person.id} is neither partner nor child there"
                )

    # Extra semantic warnings/suggestions (not hard failures).
    for person in v.of_type("person"):
        m = person.meta
        if m.get("living_status") == "unknown":
            res.warn(
                f"{person.relpath}: living_status is 'unknown'; excluded from shareable GEDCOM by default"
            )

    res.stats = {
        "vault": str(v.root),
        "vault_id": meta.get("vault_id"),
        "fictional": meta.get("fictional"),
        "counts": counts,
        "total_entities": sum(counts.values()),
    }
    return res


def iter_entity_dicts(vault: Vault) -> list[dict]:
    """Serialise entities as plain dicts with ``_body`` and ``_path`` metadata."""
    out = []
    for eid in sorted(vault.entities):
        ent = vault.entities[eid]
        item = dict(ent.meta)
        item["_body"] = ent.body
        item["_path"] = ent.relpath
        out.append(item)
    return out

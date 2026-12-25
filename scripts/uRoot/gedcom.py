"""GEDCOM export, validation and completeness checks.

Supported export targets
------------------------
* FamilySearch GEDCOM 7.0.18 (UTF-8, LF line endings, SCHMA for extensions)
* GEDCOM 5.5.1 (UTF-8 with CHAR UTF-8, CRLF line endings)

Design choices
--------------
* Xrefs mirror the vault's stable IDs: @P000001@, @FAM000001@, @SRC0001@.
* Markdown/YAML stays the sole master data.  GEDCOM is an export, not a sync
  target; round-tripping is not attempted.
* Shareable exports exclude living people and people with unknown living status
  unless ``include_living=True`` (the CLI flag ``--include-living``).
* Primary Han names use surname-first slash semantics: ``/陈/永福`` with
  explicit GIVN/SURN.  Romanized variants keep their dialect/scheme in a NOTE
  or PHRASE.
* Non-biological child relationships are never exported as BIRTH.  Jisi (嗣子)
  and lineage-designated heirs use PEDI OTHER + PHRASE in GEDCOM 7 and an
  explicit _HRRL + NOTE in GEDCOM 5.5.1.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from . import __version__
from .constants import ROOT
from .dates import gedcom_date
from .vault import Entity, Vault, load_vault

SUPPORTED_7 = "7.0.18"
SUPPORTED_5 = "5.5.1"
EXPORT_DATE_DEFAULT = "24 DEC 2026"
SUBMITTER_XREF = "@U0001@"
CUSTOM_TAGS = ("_HRPL", "_HRRL", "_HRPT")

VERSION_ALIASES = {
    "7": SUPPORTED_7,
    "7.0": SUPPORTED_7,
    "7.0.18": SUPPORTED_7,
    "5": SUPPORTED_5,
    "5.5": SUPPORTED_5,
    "5.5.1": SUPPORTED_5,
}


def normalize_export_version(version: str) -> str:
    key = str(version).strip()
    if key not in VERSION_ALIASES:
        raise ValueError(
            f"unsupported GEDCOM version {version!r}; choose {SUPPORTED_7} or {SUPPORTED_5}"
        )
    return VERSION_ALIASES[key]


@dataclass
class GedcomReport:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    info: dict[str, Any] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return not self.errors

    def add_error(self, msg: str) -> None:
        self.errors.append(msg)

    def add_warning(self, msg: str) -> None:
        self.warnings.append(msg)


def _one_line(value: Any, limit: int | None = 220) -> str:
    text = "" if value is None else str(value)
    text = re.sub(r"[\r\n\t]+", " ", text).strip()
    text = re.sub(r" {2,}", " ", text)
    if limit is not None and len(text) > limit:
        text = text[: limit - 1].rstrip() + "…"
    return text


def _valid_url_short(url: Any) -> bool:
    return isinstance(url, str) and url.startswith(("http://", "https://"))


class _Writer:
    def __init__(self, version: str):
        self.version = version
        self.lines: list[str] = []

    @property
    def is_v7(self) -> bool:
        return self.version == SUPPORTED_7

    def add(self, level: int, tag: str, value: str | None = None) -> None:
        line = f"{level} {tag}"
        if value is not None and value != "":
            line += f" {value}"
        self.lines.append(line)

    def record(self, xref: str, tag: str) -> None:
        """Write a level-0 record with its xref before the tag."""
        self.lines.append(f"0 @{xref}@ {tag}")

    def text(self) -> str:
        eol = "\n" if self.is_v7 else "\r\n"
        return eol.join(self.lines) + eol


def _name_variants(person_meta: dict) -> list[tuple[str, dict]]:
    """Return (text, metadata) candidates preserving raw and structured forms."""
    name = person_meta.get("name") or {}
    primary = (name.get("primary") or "").strip()
    out: list[tuple[str, dict]] = []
    seen: set[str] = {primary}

    def add(text: Any, **meta: Any) -> None:
        if not isinstance(text, str):
            return
        t = text.strip()
        if not t or t in seen:
            return
        seen.add(t)
        out.append((t, meta))

    # Preserve the raw archival form, traditional/simplified forms and every
    # explicit variant.
    raw = name.get("raw")
    if isinstance(raw, str) and raw.strip() and raw.strip() != primary:
        add(raw, variant_type="raw_form", phrase="archival raw form")
    for key, vtype in (("traditional", "traditional"), ("simplified", "simplified")):
        val = name.get(key)
        if isinstance(val, str) and val.strip() and val.strip() != primary:
            add(val, variant_type=vtype, phrase=f"{vtype} Chinese form")
    for var in name.get("variants") or []:
        if not isinstance(var, dict):
            continue
        meta = {k: v for k, v in var.items() if k != "text"}
        add(var.get("text"), variant_type=var.get("type"), **meta)
    return out


def _variant_gedcom_type(vtype: str | None) -> str:
    mapping = {
        "married": "MARRIED",
        "maiden": "MAIDEN",
        "immigrant_name": "IMMIGRANT",
        "art_name": "PROFESSIONAL",
        "courtesy": "AKA",
        "alias": "AKA",
        "childhood": "AKA",
        "romanized": "AKA",
        "dialect": "AKA",
        "official": "AKA",
        "traditional": "AKA",
        "simplified": "AKA",
        "genealogical_form": "AKA",
        "raw_form": "OTHER",
        "other": "OTHER",
    }
    return mapping.get(vtype or "", "AKA")


def _variant_lang(text: str, meta: dict) -> str | None:
    if re.search(r"[\u3400-\u9fff]", text):
        return "zh-Hans" if meta.get("variant_type") == "simplified" else "zh-Hant"
    dialect = (meta.get("dialect") or "").lower()
    if any(k in dialect for k in ("hokkien", "minnan", "min nan", "teochew", "闽南", "潮州")):
        return "nan"
    if any(k in dialect for k in ("cantonese", "yue", "粤", "粤语", "廣府", "广府")):
        return "yue"
    if any(k in dialect for k in ("hakka", "客家")):
        return "hak"
    if any(k in dialect for k in ("mandarin", "官话", "普通话")):
        return "cmn"
    if any(k in dialect for k in ("vietnamese", "越南")):
        return "vi"
    return None


def _write_name(w: _Writer, text: str, *, name_type: str | None = None, givn: str | None = None,
                surn: str | None = None, phrase: str | None = None, lang: str | None = None,
                note: str | None = None) -> None:
    w.add(1, "NAME", text)
    if w.is_v7:
        if name_type:
            w.add(2, "TYPE", name_type)
            if phrase and (name_type == "OTHER" or phrase):
                w.add(3, "PHRASE", _one_line(phrase, 120))
        if lang:
            w.add(2, "LANG", lang)
    elif phrase or note:
        w.add(2, "NOTE", _one_line(phrase or note, 200))
    if givn is not None:
        w.add(2, "GIVN", _one_line(givn, 80))
    if surn is not None:
        w.add(2, "SURN", _one_line(surn, 80))


def _write_date_and_place(
    w: _Writer,
    *,
    event_tag: str,
    date_obj: dict | None,
    place_ref: dict | None,
    place_titles: dict[str, str],
    fallback_note: str | None = None,
) -> None:
    w.add(1, event_tag)
    notes: list[str] = []
    if isinstance(date_obj, dict):
        gdate, raw_note = gedcom_date(date_obj)
        if gdate:
            w.add(2, "DATE", gdate)
        if raw_note:
            notes.append(raw_note)
    if isinstance(place_ref, dict) and (place_ref.get("raw") or place_ref.get("place_id")):
        raw = place_ref.get("raw")
        pid = place_ref.get("place_id")
        place_text = raw or (place_titles.get(pid) if pid else None)
        w.add(2, "PLAC", _one_line(place_text, 160))
        if pid:
            w.add(3, "_HRPL", pid)
        if raw:
            notes.append(f"原文地点：{_one_line(raw, 100)}")
    if fallback_note:
        notes.append(fallback_note)
    if notes:
        w.add(2, "NOTE", _one_line("；".join(notes), 230))


def _write_sources(w: _Writer, source_ids: list[str]) -> None:
    for sid in source_ids or []:
        if isinstance(sid, str) and sid:
            w.add(1, "SOUR", f"@{sid}@")


def _relation_pedi(rel: str) -> tuple[str | None, str, str | None]:
    """Return (gedcom7_pedi, gedcom5_pedi, phrase)."""
    if rel == "biological":
        return "BIRTH", "birth", None
    if rel == "adopted":
        return "ADOPTED", "adopted", "adopted child (收养)"
    if rel == "foster":
        return "FOSTER", "foster", "foster child (抚养/寄养)"
    if rel == "step":
        return "OTHER", "", "stepchild (继子女)"
    if rel == "jisi":
        return "OTHER", "", "jisi, ritual heir (嗣子)"
    if rel == "lineage_designated":
        return "OTHER", "", "lineage-designated heir (承祧/指定继承)"
    if rel == "unknown":
        return None, "", "relationship type unknown in vault"
    return "OTHER", "", f"relationship type: {rel}"


def _partner_slots(family_meta: dict, people: dict[str, dict]) -> tuple[list[str], list[str], list[str]]:
    """Assign partners to HUSB/WIFE slots; leftovers use _HRPT."""
    husb: list[str] = []
    wife: list[str] = []
    extra: list[str] = []
    partners = [p for p in family_meta.get("partners") or [] if isinstance(p, dict)]
    # explicit roles first, then gender
    for p in partners:
        pid = p.get("person_id")
        if pid not in people:
            continue
        role = p.get("role")
        gender = people[pid].get("gender")
        if role == "husband" and not husb:
            husb.append(pid)
        elif role == "wife" and not wife:
            wife.append(pid)
    assigned = set(husb) | set(wife)
    for p in partners:
        pid = p.get("person_id")
        if pid not in people or pid in assigned:
            continue
        role = p.get("role")
        gender = people[pid].get("gender")
        if gender == "male" and not husb:
            husb.append(pid)
            assigned.add(pid)
        elif gender == "female" and not wife:
            wife.append(pid)
            assigned.add(pid)
        elif role in (None, "spouse", "partner", "unknown") and gender == "unknown":
            if not husb:
                husb.append(pid)
                assigned.add(pid)
            elif not wife:
                wife.append(pid)
                assigned.add(pid)
    for p in partners:
        pid = p.get("person_id")
        if pid in people and pid not in assigned:
            extra.append(pid)
            assigned.add(pid)
    return husb, wife, extra


def _write_source_record(w: _Writer, src: Entity, version: str) -> None:
    m = src.meta
    w.record(src.id, "SOUR")
    title = _one_line(m.get("title") or m.get("citation") or src.id, 180)
    w.add(1, "TITL", title)
    if m.get("creator"):
        w.add(1, "AUTH", _one_line(m.get("creator"), 160))
    publ_parts = []
    if m.get("repository"):
        publ_parts.append(_one_line(m.get("repository"), 90))
    if m.get("publication_date"):
        publ_parts.append(_one_line(m.get("publication_date"), 40))
    if publ_parts:
        w.add(1, "PUBL", "；".join(publ_parts))
    note_parts = []
    if m.get("citation"):
        note_parts.append(_one_line(m.get("citation"), 150))
    if m.get("source_type"):
        note_parts.append(f"类型：{m.get('source_type')}")
    if m.get("reliability"):
        note_parts.append(f"史料层级：{m.get('reliability')}")
    if m.get("call_number"):
        note_parts.append(f"档号/索书号：{_one_line(m.get('call_number'), 40)}")
    if _valid_url_short(m.get("url")):
        note_parts.append(f"URL：{m.get('url')}")
    if m.get("accessed_date"):
        note_parts.append(f"访问日期：{m.get('accessed_date')}")
    if note_parts:
        w.add(1, "NOTE", _one_line("；".join(note_parts), 240))
    w.add(1, "NOTE", f"[uRoot:{src.id}] status={m.get('status')}; tier={m.get('evidence_tier')}")


def export_gedcom(
    vault: str | Vault | Path,
    version: str = SUPPORTED_7,
    *,
    include_living: bool = False,
    export_date: str = EXPORT_DATE_DEFAULT,
) -> tuple[str, GedcomReport]:
    """Export a vault to GEDCOM text and a report."""
    version = normalize_export_version(version)
    v = vault if isinstance(vault, Vault) else load_vault(vault)
    report = GedcomReport()
    for err in v.load_errors:
        report.add_error(f"vault load: {err}")

    people: dict[str, dict] = {e.id: e.meta for e in v.of_type("person")}
    families: dict[str, dict] = {e.id: e.meta for e in v.of_type("family")}
    source_map: dict[str, Entity] = {e.id: e for e in v.of_type("source")}
    place_titles = {e.id: (e.meta.get("title") or "") for e in v.of_type("place")}

    def is_exportable_person(pid: str) -> bool:
        p = people[pid]
        if include_living:
            return True
        return p.get("living_status") == "deceased" and p.get("privacy", {}).get("living") is False

    person_included = {pid for pid in people if is_exportable_person(pid)}
    excluded_people = sorted(set(people) - person_included)

    fam_included: dict[str, dict] = {}
    for fid, fm in families.items():
        inc_partners = [
            p.get("person_id")
            for p in fm.get("partners") or []
            if isinstance(p, dict) and p.get("person_id") in person_included
        ]
        if not inc_partners:
            continue
        fam_included[fid] = {
            "partners": [p for p in fm.get("partners") or [] if isinstance(p, dict) and p.get("person_id") in person_included],
            "children": [c for c in fm.get("children") or [] if isinstance(c, dict) and c.get("person_id") in person_included],
        }

    w = _Writer(version)
    synthetic = bool(v.meta.get("fictional") is True)
    # Header
    w.add(0, "HEAD")
    w.add(1, "GEDC")
    w.add(2, "VERS", version)
    w.add(2, "FORM", "LINEAGE-LINKED")
    if not w.is_v7:
        w.add(1, "CHAR", "UTF-8")
    w.add(1, "SOUR", "HUAREN_ROOTS")
    w.add(2, "NAME", "全球寻根 Global Genealogy & Family History Research")
    w.add(2, "VERS", __version__)
    w.add(1, "SUBM", SUBMITTER_XREF)
    w.add(1, "DATE", export_date)
    if w.is_v7:
        w.add(1, "LANG", "zh-Hans")
    w.add(1, "PLAC")
    w.add(2, "FORM", "City, County, State, Country")
    if synthetic:
        w.add(1, "NOTE", "SYNTHETIC FIXTURE — 虚构数据，仅用于测试与教学，不对应真实人物或档案。")
    if w.is_v7:
        w.add(1, "SCHMA")
        for tag in CUSTOM_TAGS:
            w.add(2, "TAG", f"{tag} https://uRoot.example/gedcom/{tag.lstrip('_')}")
    w.record(SUBMITTER_XREF.strip("@"), "SUBM")
    w.add(1, "NAME", "全球寻根 uRoot")

    # Sources (all sources are bibliographic records; no living-person data)
    # Privacy guard: source titles/citations can mention excluded living relatives.
    # When living persons are excluded, redact their name tokens in source text fields
    # while preserving source record count/xrefs (never drop structural references).
    hidden_tokens: set[str] = set()
    if not include_living:
        for pid in excluded_people:
            nm = people[pid].get("name") or {}
            for k in ("raw", "primary", "simplified", "traditional"):
                v = nm.get(k)
                if isinstance(v, str) and len(v.strip()) >= 2:
                    hidden_tokens.add(v.strip())
            for var in nm.get("variants") or []:
                if isinstance(var, dict) and isinstance(var.get("text"), str) and len(var["text"].strip()) >= 4:
                    hidden_tokens.add(var["text"].strip())
        hidden_tokens_list = sorted(hidden_tokens, key=len, reverse=True)
    else:
        hidden_tokens_list = []

    def _scrub_src(val):
        if not isinstance(val, str):
            return val
        out_v = val
        for tok in hidden_tokens_list:
            out_v = out_v.replace(tok, "【在世者信息已隐藏】")
        return out_v

    import copy as _copy
    for sid in sorted(source_map):
        ent = source_map[sid]
        if hidden_tokens_list:
            ent_meta = dict(ent.meta)
            for k in ("title", "citation", "call_number"):
                if isinstance(ent_meta.get(k), str):
                    ent_meta[k] = _scrub_src(ent_meta[k])
            if isinstance(ent_meta.get("url"), str) and _scrub_src(ent_meta["url"]) != ent_meta["url"]:
                ent_meta["url"] = None
            ent = _copy.copy(ent)
            ent.meta = ent_meta
        _write_source_record(w, ent, version)

    # Individuals
    fam_child_lookup: dict[str, list[tuple[str, dict]]] = {}
    fam_partner_lookup: dict[str, list[str]] = {}
    for fid, fm in fam_included.items():
        for c in fm["children"]:
            fam_child_lookup.setdefault(c["person_id"], []).append((fid, c))
        for p in fm["partners"]:
            fam_partner_lookup.setdefault(p["person_id"], []).append(fid)

    for pid in sorted(person_included):
        p = people[pid]
        w.record(pid, "INDI")
        name = p.get("name") or {}
        primary = _one_line(name.get("primary") or name.get("raw") or pid, 100)
        surname = name.get("surname")
        given = name.get("given")
        if not surname and primary:
            # Derive the display split only for slash formatting, not as data.
            han = re.sub(r"[^\u3400-\u9fff]", "", primary)
            if han:
                surname, given = han[0], han[1:]
        if surname and given:
            han_primary = f"/{surname}/{given}"
            _write_name(w, han_primary, name_type="BIRTH", givn=given, surn=surname, lang="zh-Hans")
        else:
            _write_name(w, primary, name_type="BIRTH", lang="zh-Hans")
        # Raw / traditional / simplified / variant names
        for text, vmeta in _name_variants(p):
            vtype = vmeta.get("variant_type") or vmeta.get("type")
            gtype = _variant_gedcom_type(vtype)
            has_han = bool(re.search(r"[\u3400-\u9fff]", text))
            # GEDCOM surname slashes take the surname inside slashes; if a
            # romanized variant does not have a reliable split, preserve the
            # full name text without inventing a surname boundary.
            rendered = text
            bits = []
            if vtype == "romanized" or vmeta.get("type") == "romanized":
                label = "romanized"
                if vmeta.get("dialect"):
                    label += f", dialect={vmeta.get('dialect')}"
                if vmeta.get("romanization_scheme"):
                    label += f", scheme={vmeta.get('romanization_scheme')}"
                bits.append(label)
            elif vtype:
                bits.append(str(vtype))
            if vmeta.get("note"):
                bits.append(_one_line(vmeta.get("note"), 60))
            phrase = "; ".join(bits) if bits else "name variant"
            lang = _variant_lang(text, {**vmeta, "variant_type": vtype})
            _write_name(
                w,
                _one_line(rendered, 120),
                name_type=gtype,
                phrase=phrase,
                lang=lang if w.is_v7 else None,
                note=f"variant ({phrase})",
            )
        # Sex
        sex = {"male": "M", "female": "F", "other": "X" if w.is_v7 else None, "unknown": "U" if w.is_v7 else None}.get(p.get("gender"))
        if sex:
            w.add(1, "SEX", sex)
        # Birth / death
        if p.get("birth_date") or p.get("birth_place"):
            _write_date_and_place(
                w, event_tag="BIRT", date_obj=p.get("birth_date"), place_ref=p.get("birth_place"),
                place_titles=place_titles,
            )
        if p.get("death_date") or p.get("death_place"):
            _write_date_and_place(
                w, event_tag="DEAT", date_obj=p.get("death_date"), place_ref=p.get("death_place"),
                place_titles=place_titles,
            )
        if p.get("occupation"):
            occ = p["occupation"]
            if isinstance(occ, list):
                occ = "; ".join(str(x) for x in occ)
            w.add(1, "OCCU", _one_line(occ, 120))
        # Family links
        for fid, c in sorted(fam_child_lookup.get(pid, []), key=lambda item: item[0]):
            w.add(1, "FAMC", f"@{fid}@")
            rtype = c.get("relation_type", "unknown")
            pedi7, pedi5, phrase = _relation_pedi(rtype)
            if w.is_v7:
                if pedi7:
                    w.add(2, "PEDI", pedi7)
                    if pedi7 == "OTHER" and phrase:
                        w.add(3, "PHRASE", _one_line(phrase, 100))
                if rtype not in ("biological", "adopted", "foster"):
                    w.add(2, "_HRRL", rtype)
            else:
                if pedi5:
                    w.add(2, "PEDI", pedi5)
                if rtype not in ("biological", "adopted", "foster"):
                    w.add(2, "_HRRL", rtype)
            fam_note = _one_line(c.get("note") or phrase or "", 160)
            if fam_note and rtype != "biological":
                w.add(2, "NOTE", f"关系类型：{rtype}；{fam_note}")
        for fid in sorted(set(fam_partner_lookup.get(pid, []))):
            w.add(1, "FAMS", f"@{fid}@")
        # Sources attached to the person
        _write_sources(w, p.get("source_ids") or [])
        w.add(1, "NOTE", f"[uRoot:{pid}] status={p.get('status')}; tier={p.get('evidence_tier')}")

    # Families
    for fid in sorted(fam_included):
        fm = families[fid]
        sub = fam_included[fid]
        w.record(fid, "FAM")
        slot_fm = {**fm, "partners": sub["partners"]}
        husb, wife, extra = _partner_slots(slot_fm, people)
        for pid in husb:
            w.add(1, "HUSB", f"@{pid}@")
        for pid in wife:
            w.add(1, "WIFE", f"@{pid}@")
        for pid in extra:
            w.add(1, "_HRPT", f"@{pid}@")
        for c in sub["children"]:
            w.add(1, "CHIL", f"@{c['person_id']}@")
        if fm.get("marriage_date") or fm.get("marriage_place"):
            _write_date_and_place(
                w, event_tag="MARR", date_obj=fm.get("marriage_date"), place_ref=fm.get("marriage_place"),
                place_titles=place_titles,
            )
        note_bits = []
        if fm.get("relationship_type"):
            note_bits.append(f"关系类型：{fm.get('relationship_type')}")
        if fm.get("residence_type"):
            note_bits.append(f"居住类型：{fm.get('residence_type')}")
        partner_notes = [p.get("note") for p in fm.get("partners") or [] if isinstance(p, dict) and p.get("note")]
        if partner_notes:
            note_bits.append("；".join(_one_line(n, 80) for n in partner_notes))
        if extra:
            note_bits.append("额外伴侣经 _HRPT 关联：" + "、".join(extra))
        if note_bits:
            w.add(1, "NOTE", _one_line("；".join(note_bits), 240))
        nonbio = [c for c in sub["children"] if c.get("relation_type") != "biological"]
        for c in nonbio:
            w.add(
                1,
                "NOTE",
                _one_line(
                    f"{c.get('person_id')} 与家庭 {fid} 的关系为 {c.get('relation_type')}（非现代收养/非默认亲生）：{c.get('note', '')}",
                    220,
                ),
            )
        _write_sources(w, fm.get("source_ids") or [])
        w.add(1, "NOTE", f"[uRoot:{fid}] status={fm.get('status')}; tier={fm.get('evidence_tier')}")

    w.add(0, "TRLR")

    report.info = {
        "version": version,
        "include_living": include_living,
        "individuals_exported": len(person_included),
        "families_exported": len(fam_included),
        "sources_exported": len(source_map),
        "excluded_people": excluded_people,
        "excluded_living_or_unknown": [
            pid for pid in excluded_people if people[pid].get("living_status") != "deceased"
        ],
    }
    return w.text(), report


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------

LINE_RE = re.compile(
    r"^(?P<level>\d+)(?: (?P<xref>@[^@]+@))? (?P<tag>[A-Za-z0-9_]+)(?: (?P<value>.*))?$"
)
DATE_VALUE_RE = re.compile(
    r"^(?:(?:ABT|BEF|AFT) )?(?:(?:\d{1,2}) )?(?:(?:JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC) )?\d{3,4}$"
)
V7_PEDI = {"BIRTH", "ADOPTED", "FOSTER", "SEALING", "OTHER"}
V5_PEDI = {"birth", "adopted", "foster", "sealing"}
V7_NAME_TYPES = {"AKA", "BIRTH", "IMMIGRANT", "MAIDEN", "MARRIED", "PROFESSIONAL", "OTHER"}

INDI_CHILDREN = {
    "NAME", "SEX", "BIRT", "DEAT", "BURI", "OCCU", "RESI", "FAMC", "FAMS", "SOUR", "NOTE",
    "OBJE", "ASSO", "ALIA", "ANCI", "DESI", "SUBM", "RESN", "CREA", "CHAN", "EMAIL", "FAX",
    "WWW", "CHR", "BAPM", "CONF", "ADOP", "CENS", "EDUC", "GRAD", "RETI", "EMIG", "IMMI",
    "NATU", "PROB", "WILL", "TITL", "RELI", "IDNO", "SSN", "NICK", "DSCR", "HEIG", "WEIG",
}
FAM_CHILDREN = {
    "HUSB", "WIFE", "CHIL", "MARR", "DIV", "ENGA", "MARB", "MARC", "MARL", "MARS", "ANUL",
    "CENS", "EVEN", "NOTE", "SOUR", "OBJE", "ASSO", "SUBM", "RESN", "CREA", "CHAN", "ENGL",
    "RELI", "NCHI", "DIVF",
}


def _parse_gedcom(text: str) -> tuple[list[dict], GedcomReport]:
    """Parse lines; returns list of dicts {level,xref,tag,value,lineno,raw}."""
    report = GedcomReport()
    if text.startswith("\ufeff"):
        report.add_error("UTF-8 BOM is not allowed")
        text = text[1:]
    if not text:
        report.add_error("empty GEDCOM document")
        return [], report
    # Normalise line terminators for parsing, preserving message line numbers.
    raw_lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    if raw_lines and raw_lines[-1] == "":
        raw_lines.pop()
    lines: list[dict] = []
    prev_level = -1
    for idx, raw in enumerate(raw_lines, start=1):
        if raw == "":
            report.add_error(f"line {idx}: blank lines are not allowed in GEDCOM")
            continue
        if "\t" in raw:
            report.add_error(f"line {idx}: tab characters are not allowed as separators")
        # xref records: "0 @X@ TAG" is matched by LINE_RE because xref has leading space.
        m = LINE_RE.match(raw)
        if not m:
            report.add_error(f"line {idx}: malformed GEDCOM line: {raw[:60]!r}")
            continue
        level = int(m.group("level"))
        xref = m.group("xref")
        tag = m.group("tag")
        value = m.group("value")
        if level > 99:
            report.add_error(f"line {idx}: level {level} exceeds 99")
        if xref and level != 0:
            report.add_error(f"line {idx}: cross-reference id only allowed at level 0")
        if xref == "@VOID@":
            report.add_error(f"line {idx}: @VOID@ cannot be a cross-reference id")
        if prev_level >= 0 and level > prev_level + 1:
            report.add_error(f"line {idx}: level jumps from {prev_level} to {level}")
        item = {"level": level, "xref": xref, "tag": tag, "value": value, "lineno": idx, "raw": raw, "children": []}
        lines.append(item)
        prev_level = level
    # Attach parent references using a simple stack
    stack: list[dict] = []
    for item in lines:
        while stack and stack[-1]["level"] >= item["level"]:
            stack.pop()
        item["parent"] = stack[-1] if stack else None
        if stack:
            stack[-1]["children"].append(item)
        stack.append(item)
    return lines, report


def validate_gedcom(text: str, version: str | None = None) -> GedcomReport:
    """Validate GEDCOM text and return errors/warnings plus summary info."""
    lines, report = _parse_gedcom(text)
    if not lines:
        return report
    if version is not None:
        version = normalize_export_version(version)

    roots = [ln for ln in lines if ln["level"] == 0]
    if not roots:
        report.add_error("no level-0 records found")
        return report
    if roots[0]["tag"] != "HEAD" or roots[0]["xref"]:
        report.add_error("document must begin with '0 HEAD'")
    if roots[-1]["tag"] != "TRLR" or roots[-1]["xref"]:
        report.add_error("document must end with '0 TRLR'")
    for ln in roots[1:-1]:
        if ln["tag"] in ("HEAD", "TRLR"):
            report.add_error(f"line {ln['lineno']}: {ln['tag']} must appear exactly once at the start/end")
    trlr_children = [ln for ln in lines if ln["tag"] == "TRLR" and ln["level"] != 0]
    if trlr_children:
        report.add_error("TRLR must not have substructures")

    records: dict[str, dict] = {}
    record_list: list[dict] = []
    for ln in roots:
        if ln["tag"] in ("HEAD", "TRLR"):
            continue
        if ln["xref"]:
            if ln["xref"] in records:
                report.add_error(f"line {ln['lineno']}: duplicate xref {ln['xref']}")
            else:
                records[ln["xref"]] = ln
        record_list.append(ln)

    # Header extraction
    head = roots[0] if roots[0]["tag"] == "HEAD" else None
    detected_version = None
    gedc = None
    schema_tags: set[str] = set()
    if head:
        for child in head["children"]:
            if child["tag"] == "GEDC":
                gedc = child
                for gc in child["children"]:
                    if gc["tag"] == "VERS":
                        detected_version = (gc["value"] or "").strip()
            if child["tag"] == "SCHMA":
                for sc in child["children"]:
                    if sc["tag"] == "TAG" and sc["value"]:
                        schema_tags.add(sc["value"].split()[0])

    if detected_version is None:
        report.add_error("HEAD.GEDC.VERS is missing")
    else:
        if detected_version.startswith("7.0"):
            file_version = "7"
        elif detected_version == "5.5.1":
            file_version = "5.5.1"
        else:
            report.add_error(f"unsupported GEDC.VERS {detected_version!r}; expected 7.0.18 or 5.5.1")
            file_version = None
        if version:
            wanted = "7" if version == SUPPORTED_7 else "5.5.1"
            if file_version and wanted != file_version:
                report.add_error(
                    f"GEDC.VERS {detected_version!r} does not match requested version {version!r}"
                )
        if file_version == "7" and detected_version != SUPPORTED_7:
            report.add_warning(f"GEDCOM 7 patch version is {detected_version}; kit exports {SUPPORTED_7}")
        if gedc is not None:
            forms = [c["value"] for c in gedc["children"] if c["tag"] == "FORM"]
            if forms and "LINEAGE-LINKED" not in forms:
                report.add_error("GEDC.FORM should be LINEAGE-LINKED")
            if not forms:
                report.add_warning("GEDC.FORM is missing")
    is_v7 = detected_version is not None and detected_version.startswith("7.0")
    is_v5 = detected_version == "5.5.1"

    if head:
        header_child_tags = {c["tag"]: c for c in head["children"]}
        if "CHAR" in header_child_tags:
            if is_v7:
                report.add_error("HEAD.CHAR must not appear in GEDCOM 7 (UTF-8 is implicit)")
            else:
                char = (header_child_tags["CHAR"]["value"] or "").strip().upper()
                if char not in ("UTF-8", "UTF8"):
                    report.add_error(f"HEAD.CHAR is {char!r}; this kit exports/validates UTF-8 only")
        elif is_v5:
            report.add_error("GEDCOM 5.5.1 header must declare '1 CHAR UTF-8'")
        if "SUBM" not in header_child_tags:
            report.add_error("HEAD.SUBM submitter pointer is required")
        elif (header_child_tags["SUBM"]["value"] or "") not in records:
            report.add_error("HEAD.SUBM pointer does not resolve to a SUBM record")
        if is_v7 and "SCHMA" not in header_child_tags:
            report.add_warning("GEDCOM 7 header has no SCHMA extension schema")
        if is_v5 and "SCHMA" in header_child_tags:
            report.add_error("HEAD.SCHMA is a GEDCOM 7 structure and is not valid in 5.5.1")
        for child in head["children"]:
            if child["tag"] == "NOTE" and (child["value"] or "") != "":
                pass

    # All custom tags must be declared in SCHMA for 7.0.
    custom_tags_used: set[str] = set()
    for ln in lines:
        if ln["tag"].startswith("_"):
            custom_tags_used.add(ln["tag"])
            if is_v7 and ln["tag"] not in schema_tags:
                report.add_error(f"line {ln['lineno']}: extension tag {ln['tag']} is not declared in HEAD.SCHMA")
            if ln["tag"] == "_HRPT" and not (isinstance(ln["value"], str) and re.fullmatch(r"@[^@]+@", ln["value"])):
                report.add_error(f"line {ln['lineno']}: _HRPT must point to an individual")
    if is_v5 and "_HRPT" in custom_tags_used:
        report.add_warning("GEDCOM 5.5.1 _HRPT is a kit extension tag; other software may ignore it")

    # Validate all records and pointers
    def resolve_pointer(ln: dict, expected_tag: str | None = None) -> None:
        val = ln.get("value") or ""
        if not (val.startswith("@") and val.endswith("@")):
            return
        if val == "@VOID@":
            return  # allowed in citations only; treated as no target
        target = records.get(val)
        if target is None:
            report.add_error(f"line {ln['lineno']}: unresolved pointer {val} on {ln['tag']}")
            return
        if expected_tag and target["tag"] not in expected_tag.split("|"):
            report.add_error(
                f"line {ln['lineno']}: {ln['tag']} points to {val} ({target['tag']}), expected {expected_tag}"
            )

    for ln in lines:
        tag, value = ln["tag"], ln.get("value")
        if is_v7 and tag in ("CONT", "CONC"):
            report.add_error(f"line {ln['lineno']}: {tag} was removed in GEDCOM 7")
        if tag == "SUBM":
            resolve_pointer(ln, "SUBM")
        elif tag in ("FAMC", "FAMS"):
            resolve_pointer(ln, "FAM")
        elif tag in ("HUSB", "WIFE", "CHIL", "_HRPT"):
            resolve_pointer(ln, "INDI")
        elif tag == "SOUR" and isinstance(value, str) and value.startswith("@"):
            resolve_pointer(ln, "SOUR")
        elif tag == "REPO" and isinstance(value, str) and value.startswith("@"):
            resolve_pointer(ln, "REPO")
        elif tag in ("NOTE", "SNOTE") and isinstance(value, str) and value.startswith("@"):
            resolve_pointer(ln, "SNOTE|NOTE")
        elif tag == "OBJE" and isinstance(value, str) and value.startswith("@"):
            resolve_pointer(ln, "OBJE")

    # Top-level record types, duplicate IDs and line lengths
    valid_record_tags = {"INDI", "FAM", "SOUR", "SUBM", "REPO", "NOTE", "SNOTE", "OBJE", "META", "TEXT"}
    for rec in record_list:
        if rec["tag"] not in valid_record_tags:
            report.add_error(f"line {rec['lineno']}: unknown top-level record tag {rec['tag']}")
    if is_v5:
        for ln in lines:
            if len(ln["raw"]) > 255:
                report.add_warning(
                    f"line {ln['lineno']}: line has {len(ln['raw'])} characters; GEDCOM 5.5.1 limit is 255"
                )

    # Walk individual records
    individuals: set[str] = set()
    families: set[str] = set()
    for rec in record_list:
        if rec["tag"] == "INDI":
            individuals.add(rec["xref"])
            names = [c for c in rec["children"] if c["tag"] == "NAME"]
            if not names:
                report.add_error(f"line {rec['lineno']}: INDI {rec['xref']} has no NAME")
            for c in rec["children"]:
                if not c["tag"].startswith("_") and c["tag"] not in INDI_CHILDREN:
                    report.add_warning(f"line {c['lineno']}: unexpected INDI substructure {c['tag']}")
            for nm in names:
                if (nm["value"] or "").count("/") not in (0, 2):
                    report.add_error(f"line {nm['lineno']}: NAME must contain zero or two '/' delimiters")
                if "/" in (nm["value"] or "") and "  " in (nm["value"] or ""):
                    report.add_warning(f"line {nm['lineno']}: double spaces in NAME")
                for nc in nm["children"]:
                    if nc["tag"] == "TYPE":
                        if is_v5:
                            report.add_error(f"line {nc['lineno']}: NAME.TYPE is not valid in GEDCOM 5.5.1")
                        elif (nc["value"] or "") not in V7_NAME_TYPES:
                            report.add_error(f"line {nc['lineno']}: invalid NAME.TYPE {(nc['value'] or '')!r}")
                        elif nc["value"] == "OTHER" and not any(x["tag"] == "PHRASE" for x in nc["children"]):
                            report.add_error(f"line {nc['lineno']}: NAME.TYPE OTHER requires PHRASE")
                if is_v5 and any(nc["tag"] == "LANG" for nc in nm["children"]):
                    report.add_error(f"line {nm['lineno']}: LANG is not valid under NAME in 5.5.1")
            for c in rec["children"]:
                if c["tag"] == "SEX":
                    allowed = {"M", "F", "X", "U"} if is_v7 else {"M", "F"}
                    if (c["value"] or "") not in allowed:
                        report.add_error(f"line {c['lineno']}: invalid SEX value {c['value']!r} for this version")
                if c["tag"] in ("BIRT", "DEAT", "BURI", "MARR", "DIV", "EVEN", "CHR", "ADOP", "CENS"):
                    _validate_date_node(c, report)
                if c["tag"] == "FAMC":
                    for sub in c["children"]:
                        if sub["tag"] == "PEDI":
                            val = (sub["value"] or "").strip()
                            if is_v7:
                                if val not in V7_PEDI:
                                    report.add_error(f"line {sub['lineno']}: invalid GEDCOM 7 PEDI {val!r}")
                                if val == "OTHER" and not any(x["tag"] == "PHRASE" for x in sub["children"]):
                                    report.add_error(f"line {sub['lineno']}: PEDI OTHER requires PHRASE")
                            elif val not in V5_PEDI:
                                report.add_error(f"line {sub['lineno']}: invalid GEDCOM 5.5.1 PEDI {val!r}")
        elif rec["tag"] == "FAM":
            families.add(rec["xref"])
            for c in rec["children"]:
                if not c["tag"].startswith("_") and c["tag"] not in FAM_CHILDREN:
                    report.add_warning(f"line {c['lineno']}: unexpected FAM substructure {c['tag']}")
                if c["tag"] in ("MARR", "DIV", "ENGA", "MARB", "MARC", "MARL", "MARS", "ANUL", "EVEN", "CENS"):
                    _validate_date_node(c, report)
            for tag, limit in (("HUSB", 1), ("WIFE", 1)):
                found = [c for c in rec["children"] if c["tag"] == tag]
                if len(found) > limit:
                    report.add_error(
                        f"line {rec['lineno']}: FAM {rec['xref']} has {len(found)} {tag} entries; at most {limit} is allowed"
                    )
            partner_tags = {"HUSB", "WIFE", "_HRPT"}
            if not any(c["tag"] in partner_tags for c in rec["children"]):
                report.add_error(f"line {rec['lineno']}: FAM {rec['xref']} has no partner")
            seen_children: set[str] = set()
            partner_refs = {c["value"] for c in rec["children"] if c["tag"] in partner_tags}
            for c in rec["children"]:
                if c["tag"] == "CHIL":
                    val = c["value"]
                    if not isinstance(val, str) or not val.startswith("@"):
                        report.add_error(f"line {c['lineno']}: CHIL must be a pointer")
                        continue
                    if val in seen_children:
                        report.add_error(f"line {c['lineno']}: duplicate CHIL {val}")
                    seen_children.add(val)
                    if val in partner_refs:
                        report.add_error(f"line {c['lineno']}: {val} is both partner and child in {rec['xref']}")
        elif rec["tag"] == "SOUR":
            if is_v7 and any(c["tag"] == "TITL" for c in rec["children"]) is False:
                report.add_warning(f"line {rec['lineno']}: SOUR {rec['xref']} has no TITL")
        elif rec["tag"] == "SUBM":
            if not any(c["tag"] == "NAME" for c in rec["children"]):
                report.add_error(f"line {rec['lineno']}: SUBM record requires NAME")

    # Reciprocal family links
    for rec in record_list:
        if rec["tag"] == "INDI":
            famc = {c["value"] for c in rec["children"] if c["tag"] == "FAMC"}
            fams = {c["value"] for c in rec["children"] if c["tag"] == "FAMS"}
            for f in famc:
                fam = records.get(f)
                if fam and fam["tag"] == "FAM":
                    if not any(c["tag"] == "CHIL" and c["value"] == rec["xref"] for c in fam["children"]):
                        report.add_error(f"INDI {rec['xref']} has FAMC {f} but {f} has no matching CHIL")
            for f in fams:
                fam = records.get(f)
                if fam and fam["tag"] == "FAM":
                    if not any(c["tag"] in ("HUSB", "WIFE", "_HRPT") and c["value"] == rec["xref"] for c in fam["children"]):
                        report.add_error(f"INDI {rec['xref']} has FAMS {f} but {f} does not list {rec['xref']} as partner")
        elif rec["tag"] == "FAM":
            partner_tags = {"HUSB", "WIFE", "_HRPT"}
            for c in rec["children"]:
                if c["tag"] in partner_tags and c["value"] in individuals:
                    indi = records[c["value"]]
                    if not any(x["tag"] == "FAMS" and x["value"] == rec["xref"] for x in indi["children"]):
                        report.add_error(f"{c['tag']} {c['value']} in {rec['xref']} lacks reciprocal FAMS")
                if c["tag"] == "CHIL" and c["value"] in individuals:
                    indi = records[c["value"]]
                    if not any(x["tag"] == "FAMC" and x["value"] == rec["xref"] for x in indi["children"]):
                        report.add_error(f"CHIL {c['value']} in {rec['xref']} lacks reciprocal FAMC")

    report.info = {
        "detected_version": detected_version,
        "individuals": len(individuals),
        "families": len(families),
        "sources": len([r for r in record_list if r["tag"] == "SOUR"]),
        "schema_tags": sorted(schema_tags),
        "lines": len(lines),
    }
    return report


def _validate_date_node(node: dict, report: GedcomReport) -> None:
    for sub in node["children"]:
        if sub["tag"] == "DATE":
            val = (sub["value"] or "").strip()
            if val and not DATE_VALUE_RE.match(val):
                report.add_error(f"line {sub['lineno']}: invalid GEDCOM DATE value {val!r}")


# ---------------------------------------------------------------------------
# Completeness
# ---------------------------------------------------------------------------

def completeness_report(
    vault: str | Vault | Path,
    *,
    version: str = SUPPORTED_7,
    include_living: bool = False,
) -> dict:
    """Summarise gaps and relationship fidelity for export and research review."""
    version = normalize_export_version(version)
    v = vault if isinstance(vault, Vault) else load_vault(vault)
    people = {e.id: e.meta for e in v.of_type("person")}
    families = {e.id: e.meta for e in v.of_type("family")}

    def exportable(pid: str) -> bool:
        p = people[pid]
        return include_living or (p.get("living_status") == "deceased" and p.get("privacy", {}).get("living") is False)

    included = {pid for pid in people if exportable(pid)}
    excluded_living = sorted(
        pid for pid in people if pid not in included and people[pid].get("living_status") != "deceased"
    )
    linked: set[str] = set()
    for fm in families.values():
        for c in fm.get("children") or []:
            if isinstance(c, dict) and c.get("person_id") in included:
                linked.add(c["person_id"])
        for p in fm.get("partners") or []:
            if isinstance(p, dict) and p.get("person_id") in included:
                linked.add(p["person_id"])

    missing_birth_date = sorted(pid for pid in included if not people[pid].get("birth_date"))
    missing_death_date = sorted(
        pid for pid in included if people[pid].get("living_status") == "deceased" and not people[pid].get("death_date")
    )
    missing_birth_place = sorted(pid for pid in included if not people[pid].get("birth_place"))
    missing_sources = sorted(
        pid for pid in included if not (people[pid].get("source_ids") or [])
    )
    no_family_links = sorted(pid for pid in included if pid not in linked)
    nonbio_children = []
    for fid, fm in families.items():
        for c in fm.get("children") or []:
            if isinstance(c, dict) and c.get("person_id") in included and c.get("relation_type") != "biological":
                nonbio_children.append(
                    {"family_id": fid, "person_id": c["person_id"], "relation_type": c.get("relation_type")}
                )
    status_counts: dict[str, int] = {}
    tier_counts: dict[str, int] = {}
    for pid in included:
        s = str(people[pid].get("status"))
        t = str(people[pid].get("evidence_tier"))
        status_counts[s] = status_counts.get(s, 0) + 1
        tier_counts[t] = tier_counts.get(t, 0) + 1
    name_variant_people = sum(
        1
        for pid in included
        if isinstance(people[pid].get("name"), dict)
        and any(
            isinstance(people[pid]["name"].get(k), str) and people[pid]["name"].get(k).strip()
            for k in ("raw", "primary", "traditional", "simplified")
        )
    )
    family_residence_types: dict[str, int] = {}
    for fm in families.values():
        rt = str(fm.get("residence_type"))
        family_residence_types[rt] = family_residence_types.get(rt, 0) + 1

    return {
        "version": version,
        "include_living": include_living,
        "counts": {
            "people_total": len(people),
            "people_exported": len(included),
            "families_total": len(families),
            "sources_total": len([e for e in v.of_type("source")]),
        },
        "living_or_unknown_excluded": excluded_living,
        "missing": {
            "birth_date": missing_birth_date,
            "death_date_for_deceased": missing_death_date,
            "birth_place": missing_birth_place,
            "source_ids": missing_sources,
            "family_links": no_family_links,
        },
        "non_biological_children": sorted(nonbio_children, key=lambda x: (x["family_id"], x["person_id"])),
        "status_counts": dict(sorted(status_counts.items())),
        "evidence_tier_counts": dict(sorted(tier_counts.items())),
        "residence_type_counts": dict(sorted(family_residence_types.items())),
        "people_with_names": name_variant_people,
    }

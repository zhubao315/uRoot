"""Builder for 100% synthetic Obsidian vaults used in tests, evals and E2E runs.

Every generated vault passes scripts/validate-vault rules:
- schema_version stays "1.0", fictional: true, synthetic_marker present
- reciprocal family_ids between people and families
- non-biological child relations always carry explanatory note
- privacy.living consistent with living_status
"""
from __future__ import annotations

import datetime as dt
from pathlib import Path
from typing import Any

import yaml

from ..frontmatter import dump_frontmatter
from ..vault import load_vault, validate_vault

TODAY = dt.date.today().isoformat()


def write_synthetic_vault(
    root: str | Path,
    *,
    vault_id: str,
    title: str,
    persons: list[dict[str, Any]],
    families: list[dict[str, Any]] | None = None,
    sources: list[dict[str, Any]] | None = None,
    migrations: list[dict[str, Any]] | None = None,
    living_cutoff_years: int = 100,
) -> Path:
    """Create a synthetic vault on disk and assert it passes validate_vault.

    persons items: id, raw, primary(optional), surname(optional), given(optional),
      traditional(optional), simplified(optional), romanized(list[str] or None),
      birth_raw, birth_year, death_raw, death_year, birth_place_raw, living_status
      ('deceased'|'living'|'unknown'), gender, relation via family_ids computed.
    families items: id, title, partners(list of {person_id, role, note}),
      children(list of {person_id, relation_type, note, birth_order}), source_ids.
    sources items: id, title, citation, source_type (default archive_record),
      reliability (default primary).
    """
    r = Path(root)
    for sub in ("_meta", "people", "families", "sources", "migrations"):
        (r / sub).mkdir(parents=True, exist_ok=True)
    meta_doc = {
        "schema_version": "1.0",
        "vault_id": vault_id,
        "title": title,
        "fictional": True,
        "synthetic_marker": f"SYNTHETIC FICTIONAL VAULT — {vault_id} 纯虚构测试数据，不对应任何真实人物。",
        "created": TODAY,
        "updated": TODAY,
        "privacy": {"default_export": "living_excluded", "living_cutoff_years": living_cutoff_years},
    }
    (r / "_meta" / "uRoot-vault.yml").write_text(
        yaml.safe_dump(meta_doc, allow_unicode=True, sort_keys=False), encoding="utf-8"
    )

    # Sources
    if not sources:
        sources = [
            {"id": "SRC0001", "title": "虚构原始族谱扫描件", "citation": f"{title} 虚构族谱卷一扫描件（合成测试材料）", "source_type": "jiapu_scan", "reliability": "primary"},
            {"id": "SRC0002", "title": "虚构碑刻或档案原件", "citation": f"{title} 虚构独立档案原件记录（合成测试材料）", "source_type": "archive_record", "reliability": "primary"},
            {"id": "SRC0003", "title": "虚构检索索引", "citation": f"{title} 虚构目录检索索引（非原件，合成测试材料）", "source_type": "database", "reliability": "secondary"},
        ]
    for s in sources:
        sm = {
            "synthetic": True, "id": s["id"], "entity_type": "source",
            "title": s.get("title", s["id"]), "status": "lead", "evidence_tier": "speculative",
            "created": TODAY, "updated": TODAY, "source_ids": [],
            "privacy": {"level": "private", "living": "unknown", "sensitive": False},
            "source_type": s.get("source_type", "archive_record"),
            "citation": s.get("citation", "虚构来源（合成测试）"),
            "reliability": s.get("reliability", "primary"),
            "url": None, "accessed_date": None,
        }
        (r / "sources" / f"{s['id']}-synthetic.md").write_text(
            dump_frontmatter(sm, f"# {sm['title']}\n\n纯虚构合成来源，仅用于测试。\n"), encoding="utf-8"
        )

    # Families & reciprocal person family_ids
    fams = list(families or [])
    person_fams: dict[str, list[str]] = {}
    for f in fams:
        for p in f.get("partners") or []:
            person_fams.setdefault(p["person_id"], []).append(f["id"])
        for c in f.get("children") or []:
            person_fams.setdefault(c["person_id"], []).append(f["id"])

    for p in persons:
        raw = p["raw"]
        prim = p.get("primary") or raw
        ls = p.get("living_status", "deceased")
        pliv = False if ls == "deceased" else (True if ls == "living" else "unknown")
        by = p.get("birth_year")
        dy = p.get("death_year")
        bdate = p.get("birth_date") or (
            {"raw": p.get("birth_raw") or f"{by}年（虚构）", "calendar": "gregorian", "precision": "year", "gregorian": {"year": by, "month": None, "day": None, "certainty": "inferred"}}
            if by else {"raw": p.get("birth_raw") or "生年待考（虚构）", "calendar": "unknown", "precision": "unknown", "gregorian": None}
        )
        ddate = p.get("death_date") or (
            {"raw": p.get("death_raw") or f"{dy}年（虚构）", "calendar": "gregorian", "precision": "year", "gregorian": {"year": dy, "month": None, "day": None, "certainty": "inferred"}}
            if dy else None
        )
        variants = []
        for rv in (p.get("romanized") or []):
            variants.append({"text": rv, "type": "romanized", "dialect": p.get("dialect", "普通话/通用罗马字"), "note": "仅作检索线索，不作自动合并依据"})
        surname = p.get("surname") or (raw[0] if any("\u4e00" <= ch <= "\u9fff" for ch in raw[:1]) else raw.split()[0] if " " in raw else raw[:3])
        given = p.get("given") if p.get("given") is not None else (raw[1:] if raw.startswith(surname) and any("\u4e00" <= ch <= "\u9fff" for ch in surname) else "")
        pm = {
            "status": "reviewed" if (p.get("source_ids") or ["SRC0001"]) else "lead",
            "evidence_tier": p.get("evidence_tier", "moderate_signal"),
            "created": TODAY, "updated": TODAY,
            "source_ids": p.get("source_ids") or ["SRC0001"],
            "privacy": {"level": "private", "living": pliv, "sensitive": False},
            "synthetic": True,
            "id": p["id"], "entity_type": "person",
            "title": f"虚构人物：{prim}（合成测试）",
            "name": {
                "raw": raw, "primary": prim, "simplified": p.get("simplified") or prim,
                "traditional": p.get("traditional") or raw, "surname": surname, "given": given,
                "variants": variants,
            },
            "gender": p.get("gender", "unknown"),
            "birth_date": bdate, "death_date": ddate,
            "birth_place": {"raw": p.get("birth_place_raw") or "虚构祖籍地", "place_id": None},
            "death_place": None, "residence_places": [],
            "occupation": p.get("occupation"), "living_status": ls,
            "family_ids": sorted(set(person_fams.get(p["id"], []))),
            "clan_ids": [],
        }
        (r / "people" / f"{p['id']}-synthetic.md").write_text(
            dump_frontmatter(pm, f"# 虚构人物：{prim}\n\n本记录为 synthetic 合成测试人物，不对应真实个人。\n"), encoding="utf-8"
        )

    for f in fams:
        fm = {
            "status": "reviewed", "evidence_tier": "moderate_signal",
            "created": TODAY, "updated": TODAY, "source_ids": f.get("source_ids") or ["SRC0001"],
            "privacy": {"level": "private", "living": "unknown", "sensitive": False},
            "synthetic": True, "id": f["id"], "entity_type": "family",
            "title": f.get("title") or f"虚构家庭 {f['id']}",
            "partners": [{"person_id": p["person_id"], "role": p.get("role", "unknown"), "note": p.get("note", "")} for p in f.get("partners") or []],
            "relationship_type": f.get("relationship_type", "unknown"),
            "residence_type": f.get("residence_type", "unknown"),
            "marriage_date": None, "marriage_place": None,
            "children": [
                {
                    "person_id": c["person_id"],
                    "relation_type": c.get("relation_type", "unknown"),
                    "birth_order": c.get("birth_order"),
                    "note": c.get("note") or ("非亲生或关系待考说明（合成测试）" if c.get("relation_type", "unknown") != "biological" else ""),
                }
                for c in f.get("children") or []
            ],
        }
        (r / "families" / f"{f['id']}-synthetic.md").write_text(
            dump_frontmatter(fm, f"# {fm['title']}\n\n纯虚构合成家庭记录，仅用于测试。\n"), encoding="utf-8"
        )

    for i, mg in enumerate(migrations or []):
        mid = mg.get("id") or f"MIG{i + 1:04d}"
        mm = {
            "status": "lead", "evidence_tier": "speculative",
            "created": TODAY, "updated": TODAY, "source_ids": mg.get("source_ids") or ["SRC0001"],
            "privacy": {"level": "private", "living": "unknown", "sensitive": False},
            "synthetic": True, "id": mid, "entity_type": "migration",
            "title": mg.get("title", "虚构迁徙记录"),
            "migration_type": mg.get("migration_type", "unknown"),
            "person_ids": mg.get("person_ids") or [persons[0]["id"]],
            "date": {"raw": mg.get("date_raw") or "迁徙年代待考（虚构）", "calendar": "unknown", "precision": "unknown", "gregorian": None},
            "from_place": {"raw": mg.get("origin_raw", "虚构原居地"), "place_id": None},
            "to_place": {"raw": mg.get("dest_raw", "虚构迁居地"), "place_id": None},
            "summary": mg.get("summary", "合成测试迁徙摘要"),
        }
        # Check migration allowed fields via validate below; extra non-ref keys tolerated by validator.
        (r / "migrations" / f"{mid}-synthetic.md").write_text(
            dump_frontmatter(mm, f"# {mm['title']}\n\n纯虚构迁徙记录。\n"), encoding="utf-8"
        )

    vr = validate_vault(r)
    if not vr.ok:
        raise AssertionError(f"synthetic vault failed validate_vault: {vr.errors}")
    return r

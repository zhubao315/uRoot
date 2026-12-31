# -*- coding: utf-8 -*-
"""Generate data/ancestry/migration/*.yml and data/ancestry/places/*.yml (Prompt 07, 1.0).

Single deterministic source of truth derived strictly from existing repository assets:
- HistoricalPlace (HPL-*): 1:1 from data/places/historical-places.yml (23 entries).
- MigrationEvent (MIG-*): 1:1 from the 10 first-batch surname `migration` origin claims
  in data/ancestry/claims/SURN-*.yml (陈 林 黄 王 李 张 刘 吴 杨 郭).

Hard boundaries (Prompt 07 Guard + roadmap 06_PRIVACY_AND_RIGHTS_PLAN §2.5):
- NO invented ship names, ports, dates, routes, travel companions, causes or coordinates.
- Direction-only: direction_only=true, destination_confirmed=false, migration_type=unknown.
- Historical place mapping never fabricates coordinates/era; coordinates is always null.
- Modern administrative divisions and historical names are shown with era-caveat notes.
- First-batch surnames are cultural/historical clues only; 同姓≠同宗, no personal lineage.
"""
from __future__ import annotations

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CREATED = "2026-12-30"
RIGHTS = "public_derived_reference"
VER = "desk_checked"
PLACE_SOURCE = "data/places/historical-places.yml"
MIG_CAVEAT = "迁徙方向≠已证到达地"
PLACE_CAVEAT = "历史地名≠唯一现代区划"
BOUNDARIES = [
    "同姓≠同宗：同一姓氏的人不必然出自同一祖先或同一宗族。",
    "同宗说法≠已证血缘：迁徙传说与口述方向均不是血缘证明。",
    "史实确凿≠世系已证：历史地名与迁徙脉络均不构成任何个人世系或家系结论。",
]
CAUSE_NOTE = "不推断迁徙原因；经济、战乱、宗族繁衍等仅为常见讨论角度，须以一手档案与原始地名核证。"
ERA_NOTE = "年代口径待考；历史行政区划沿革复杂，现代地名与历史地名并列须核对地方志与档案原文。"
MIG_NOTE = "仅群体/方向层面的历史迁徙线索，不指向任何具体个人或家族；不编造具体日期、船名、港口、路线、同行人或原因。"

# First-batch 10 surnames aligned with Prompt 04 / 05 (slug, SURN-* id)
FIRST_BATCH = [
    ("CHEN", "SURN-CHEN"),
    ("LIN", "SURN-LIN"),
    ("HUANG", "SURN-HUANG"),
    ("WANG", "SURN-WANG"),
    ("LI", "SURN-LI"),
    ("ZHANG", "SURN-ZHANG"),
    ("LIU", "SURN-LIU"),
    ("WU", "SURN-WU"),
    ("YANG", "SURN-YANG"),
    ("GUO", "SURN-GUO"),
]


def dump_yaml(obj, header: str) -> str:
    return header + yaml.safe_dump(obj, allow_unicode=True, sort_keys=False, default_flow_style=False)


def _slug_id(key: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", key.upper())


def _split_direction(place_text: str) -> tuple[str, str]:
    """Split an existing claim's umbrella `place` string into direction-only from/to.

    Never invents a port or destination: uses only the claim's own wording, preserving
    generic/umbrella terms verbatim and flagging both sides as direction-only.
    """
    parts = [p.strip() for p in re.split(r"[、,，]", place_text) if p.strip()]
    if not parts:
        return "待考", "待考"
    if len(parts) == 1:
        if "及海外" in parts[0]:
            return parts[0].replace("及海外", "").strip() or "全国（泛称）", "海外（泛称）"
        return parts[0], "待考"
    return "、".join(parts[:-1]), parts[-1]


def main() -> None:
    places_dir = ROOT / "data/ancestry/places"
    mig_dir = ROOT / "data/ancestry/migration"
    for d in (places_dir, mig_dir):
        d.mkdir(parents=True, exist_ok=True)
        for f in d.glob("*.yml"):
            f.unlink()

    # 1) HistoricalPlace — 1:1 from data/places/historical-places.yml
    place_source = yaml.safe_load((ROOT / PLACE_SOURCE).read_text(encoding="utf-8"))
    place_rows = []
    for p in place_source.get("places", []):
        key = p["key"]
        pid = f"HPL-{_slug_id(key)}"
        modern_mapping = [str(x) for x in (p.get("modern_mapping") or [])]
        aliases = [str(x) for x in (p.get("aliases") or [])]
        record = {
            "entity_id": pid,
            "place_id": pid,
            "entity_type": "HistoricalPlace",
            "source_key": key,
            "historical_name": str(p.get("historical_name", key)),
            "modern_name": modern_mapping[0] if modern_mapping else "待考",
            "modern_names": modern_mapping,
            "historical_names": aliases,
            "era_range": ERA_NOTE,
            "historical_hierarchy": [str(x) for x in (p.get("historical_hierarchy") or [])],
            "coordinates": None,
            "mapping_type": p.get("mapping_type"),
            "certainty": p.get("certainty"),
            "requires_verification": True,
            "source_refs": [PLACE_SOURCE],
            "caveat": PLACE_CAVEAT,
            "rights_status": RIGHTS,
            "verification_status": VER,
            "candidate_identity": False,
            "lineage_auto_completed": False,
            "living_person_excluded": True,
            "concept_boundaries": BOUNDARIES,
            "note": str(p.get("note", "")),
            "created_at": CREATED,
            "updated_at": CREATED,
        }
        header = (
            f"# 历史地名公开参考实体 · HistoricalPlace（{pid}，Prompt 07 / 1.0）\n"
            f"# 一对一派生自 {PLACE_SOURCE}；不编造坐标、沿革或年代；coordinates 恒为 null。\n"
            "# caveat 固定「历史地名≠唯一现代区划」；年代口径须核对地方志与档案原文。\n"
            "# 字段遵循 schema/ancestry/historical-place.schema.json。\n"
        )
        (places_dir / f"{pid}.yml").write_text(dump_yaml(record, header), encoding="utf-8")
        place_rows.append({
            "place_id": pid,
            "historical_name": record["historical_name"],
            "modern_name": record["modern_name"],
            "certainty": record["certainty"],
            "record_path": f"data/ancestry/places/{pid}.yml",
        })

    places_index = {
        "schema": "uRoot-historical-places-index/1.0",
        "version": "1.0.0",
        "generated_by": "scripts/build_migration.py",
        "notice": f"{len(place_rows)} 条历史地名公开参考实体，一对一派生自 {PLACE_SOURCE}；不编造坐标或沿革。",
        "total_places": len(place_rows),
        "caveat": PLACE_CAVEAT,
        "concept_boundaries": BOUNDARIES,
        "places": place_rows,
    }
    (ROOT / "data/ancestry/places-index.yml").write_text(
        dump_yaml(places_index, "# 历史地名公开参考索引（Prompt 07 / 1.0）\n"), encoding="utf-8"
    )

    # 2) MigrationEvent — 1:1 from 10 first-batch surname `migration` claims
    mig_rows = []
    for slug, sid in FIRST_BATCH:
        claim_path = f"data/ancestry/claims/{sid}.yml"
        claim_doc = yaml.safe_load((ROOT / claim_path).read_text(encoding="utf-8"))
        claim = next(
            (c for c in claim_doc.get("claims", []) if c.get("claim_type") == "migration"),
            None,
        )
        if claim is None:
            raise ValueError(f"missing migration claim in {claim_path}")
        eid = f"MIG-{slug}"
        from_place, to_place = _split_direction(str(claim.get("place", "")))
        sources = [claim_path, PLACE_SOURCE]
        record = {
            "entity_id": eid,
            "event_id": eid,
            "entity_type": "MigrationEvent",
            "surname_id": sid,
            "claim_ref": claim["claim_id"],
            "era": str(claim.get("era", "")),
            "date_precision": "imprecise",
            "from_place": from_place,
            "to_place": to_place,
            "direction_only": True,
            "destination_confirmed": False,
            "migration_type": "unknown",
            "cause_note": CAUSE_NOTE,
            "sources": sources,
            "evidence_level": claim.get("evidence_level", "speculative"),
            "caveat": MIG_CAVEAT,
            "ship_name": None,
            "port_of_departure": None,
            "travel_companions": [],
            "rights_status": RIGHTS,
            "verification_status": VER,
            "candidate_identity": False,
            "lineage_auto_completed": False,
            "living_person_excluded": True,
            "concept_boundaries": BOUNDARIES,
            "statement_note": MIG_NOTE,
            "claim_statement": str(claim.get("statement", "")),
            "created_at": CREATED,
            "updated_at": CREATED,
        }
        header = (
            f"# 迁徙脉络公开参考条目 · MigrationEvent（{eid}，Prompt 07 / 1.0）\n"
            f"# 一对一派生自 {claim_path} 的 {claim['claim_id']}（migration 源流说法）；\n"
            "# 仅泛称方向，不指向任何具体个人或家族；不编造日期/船名/港口/路线/同行人/原因。\n"
            "# caveat 固定「迁徙方向≠已证到达地」；字段遵循 schema/ancestry/migration-event.schema.json。\n"
        )
        (mig_dir / f"{eid}.yml").write_text(dump_yaml(record, header), encoding="utf-8")
        mig_rows.append({
            "event_id": eid,
            "surname_id": sid,
            "claim_ref": claim["claim_id"],
            "era": record["era"],
            "from_place": from_place,
            "to_place": to_place,
            "record_path": f"data/ancestry/migration/{eid}.yml",
        })

    mig_index = {
        "schema": "uRoot-migration-events-index/1.0",
        "version": "1.0.0",
        "generated_by": "scripts/build_migration.py",
        "notice": f"{len(mig_rows)} 条迁徙脉络方向性参考，一对一派生自既有姓氏 migration 源流说法；不指向个人，不编造具体事件细节。",
        "total_events": len(mig_rows),
        "caveat": MIG_CAVEAT,
        "concept_boundaries": BOUNDARIES,
        "events": mig_rows,
    }
    (ROOT / "data/ancestry/migration-index.yml").write_text(
        dump_yaml(mig_index, "# 迁徙脉络公开参考索引（Prompt 07 / 1.0）\n"), encoding="utf-8"
    )
    print(f"wrote {len(place_rows)} historical places, {len(mig_rows)} migration events")


if __name__ == "__main__":
    main()

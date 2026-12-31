# -*- coding: utf-8 -*-
"""Generate data/ancestry/jiapu/*.yml (Prompt 05, 1.0).

JiapuCatalog = catalog-level entry only (title / holding_institution / catalog_ref).
JiapuEdition = edition entry (publish_era / format / volume_count / digitization_status).
JiapuVolume  = volume placeholder (no page images, no invented evidence fragments).

Hard rules: no page-image publication unless rights_verified, no living-person data,
catalog_ref / publish_era / page_range stay "待考" when not verified.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUB = "public_derived_reference"
VER = "desk_checked"
BOUNDARIES = [
    "同姓≠同宗：同一姓氏的人不必然出自同一祖先或同一宗族。",
    "同宗说法≠已证血缘：堂号、郡望与口传源流是文化标签与说法，不是血缘证明。",
    "史实确凿≠世系已证：朝代与人物史实可以确凿，但没有原始谱页时不构成世系证据。",
]
SOURCE_REFS = [
    "archives/chinese/mainland/02-jiapu.md",
    "data/ancestry/surnames-index.yml",
]

# (slug, surname_id, clan_id, character, title, holding_institution, catalog_ref, region,
#  edition_label, publish_era, format, digitization_status)
JIApu = [
    ("CHEN", "SURN-CHEN", "CLAN-CHEN", "陈", "陈氏族谱（馆藏目录，待核）",
     "馆藏目录待核（见 archives/chinese/mainland/02-jiapu.md）", "待核", "中国大陆",
     "版本待考", "待考", "unknown", "metadata_only"),
    ("LIN", "SURN-LIN", "CLAN-LIN", "林", "林氏族谱（馆藏目录，待核）",
     "馆藏目录待核（见 archives/chinese/mainland/02-jiapu.md）", "待核", "中国大陆",
     "版本待考", "待考", "unknown", "metadata_only"),
    ("HUANG", "SURN-HUANG", "CLAN-HUANG", "黄", "黄氏族谱（馆藏目录，待核）",
     "馆藏目录待核（见 archives/chinese/mainland/02-jiapu.md）", "待核", "中国大陆",
     "版本待考", "待考", "unknown", "metadata_only"),
    ("WANG", "SURN-WANG", "CLAN-WANG", "王", "王氏族谱（馆藏目录，待核）",
     "馆藏目录待核（见 archives/chinese/mainland/02-jiapu.md）", "待核", "中国大陆",
     "版本待考", "待考", "unknown", "metadata_only"),
    ("LI", "SURN-LI", "CLAN-LI", "李", "李氏族谱（馆藏目录，待核）",
     "馆藏目录待核（见 archives/chinese/mainland/02-jiapu.md）", "待核", "中国大陆",
     "版本待考", "待考", "unknown", "metadata_only"),
    ("ZHANG", "SURN-ZHANG", "CLAN-ZHANG", "张", "张氏族谱（馆藏目录，待核）",
     "馆藏目录待核（见 archives/chinese/mainland/02-jiapu.md）", "待核", "中国大陆",
     "版本待考", "待考", "unknown", "metadata_only"),
    ("LIU", "SURN-LIU", "CLAN-LIU", "刘", "刘氏族谱（馆藏目录，待核）",
     "馆藏目录待核（见 archives/chinese/mainland/02-jiapu.md）", "待核", "中国大陆",
     "版本待考", "待考", "unknown", "metadata_only"),
    ("WU", "SURN-WU", "CLAN-WU", "吴", "吴氏族谱（馆藏目录，待核）",
     "馆藏目录待核（见 archives/chinese/mainland/02-jiapu.md）", "待核", "中国大陆",
     "版本待考", "待考", "unknown", "metadata_only"),
    ("YANG", "SURN-YANG", "CLAN-YANG", "杨", "杨氏族谱（馆藏目录，待核）",
     "馆藏目录待核（见 archives/chinese/mainland/02-jiapu.md）", "待核", "中国大陆",
     "版本待考", "待考", "unknown", "metadata_only"),
    ("GUO", "SURN-GUO", "CLAN-GUO", "郭", "郭氏族谱（馆藏目录，待核）",
     "馆藏目录待核（见 archives/chinese/mainland/02-jiapu.md）", "待核", "中国大陆",
     "版本待考", "待考", "unknown", "metadata_only"),
]


def dump_yaml(obj, header: str) -> str:
    import yaml

    return header + yaml.safe_dump(obj, allow_unicode=True, sort_keys=False, default_flow_style=False)


def main() -> None:
    out_dir = ROOT / "data/ancestry/jiapu"
    out_dir.mkdir(parents=True, exist_ok=True)
    for f in out_dir.glob("*.yml"):
        f.unlink()

    created = "2026-12-30"
    index_rows = []
    edition_total = 0
    volume_total = 0
    for (slug, sid, cid, char, title, holding, catalog_ref, region,
         edition_label, publish_era, fmt, digitization) in JIApu:
        catalog_id = f"JIC-{slug}"
        edition_id = f"JIE-{slug}-E01"
        volume_id = f"JIV-{slug}-V01"
        edition_total += 1
        volume_total += 1

        catalog = {
            "entity_id": catalog_id,
            "entity_type": "JiapuCatalog",
            "catalog_id": catalog_id,
            "title": title,
            "surname_id": sid,
            "clan_id": cid,
            "holding_institution": holding,
            "catalog_ref": catalog_ref,
            "edition_count": 1,
            "editions": [edition_id],
            "region": region,
            "sources": SOURCE_REFS,
            "rights_status": PUB,
            "verification_status": VER,
            "living_person_excluded": True,
            "lineage_auto_completed": False,
            "concept_boundaries": BOUNDARIES,
            "catalog_note": "仅登记馆藏目录级信息；目录号/索书号与具体卷次核验前一律「待核」，不编造馆藏细节。",
            "created_at": created,
            "updated_at": created,
        }
        header = (
            "# 家谱目录 · JiapuCatalog（Prompt 05 / 1.0）\n"
            "# 只登记馆藏目录级信息：题名/藏所/目录号/版本数。目录号与索书号未核实前为「待核」。\n"
            "# 不发布谱页影像、不采集活人族谱、不含在世者姓名。三条概念边界不可遗漏。\n"
            "# 字段遵循 schema/ancestry/jiapu-catalog.schema.json。\n"
        )
        (out_dir / f"{catalog_id}.yml").write_text(dump_yaml(catalog, header), encoding="utf-8")

        edition = {
            "entity_id": edition_id,
            "entity_type": "JiapuEdition",
            "edition_id": edition_id,
            "catalog_id": catalog_id,
            "surname_id": sid,
            "clan_id": cid,
            "edition_label": edition_label,
            "publish_era": publish_era,
            "format": fmt,
            "volume_count": 1,
            "volumes": [volume_id],
            "digitization_status": digitization,
            "rights_status": PUB,
            "image_publication_allowed": False,
            "external_link": None,
            "sources": SOURCE_REFS,
            "verification_status": VER,
            "living_person_excluded": True,
            "lineage_auto_completed": False,
            "concept_boundaries": BOUNDARIES,
            "edition_note": "版本信息为目录级，刊刻年代与版式待考；未 rights_verified 前不发布任何谱页影像。",
            "created_at": created,
            "updated_at": created,
        }
        eheader = (
            f"# 家谱版本 · JiapuEdition（{catalog_id}，Prompt 05 / 1.0）\n"
            "# digitization_status / rights_status 必填；未核实时不写 rights_verified，不发布谱页影像。\n"
            "# 字段遵循 schema/ancestry/jiapu-edition.schema.json。\n"
        )
        (out_dir / f"{edition_id}.yml").write_text(dump_yaml(edition, eheader), encoding="utf-8")

        volume = {
            "entity_id": volume_id,
            "entity_type": "JiapuVolume",
            "volume_id": volume_id,
            "edition_id": edition_id,
            "surname_id": sid,
            "clan_id": cid,
            "volume_no": 1,
            "page_range": "待考",
            "digitized_url": None,
            "evidence_fragment_ids": [],
            "sources": SOURCE_REFS,
            "rights_status": PUB,
            "verification_status": VER,
            "caveat": "同姓≠同宗",
            "living_person_excluded": True,
            "lineage_auto_completed": False,
            "volume_note": "卷册占位：页码级证据片段留空，不编造；谱页影像仅在 rights_verified 后发布。",
            "created_at": created,
            "updated_at": created,
        }
        vheader = (
            f"# 家谱卷册 · JiapuVolume（{edition_id}，Prompt 05 / 1.0）\n"
            "# 卷册为目录级占位；digitized_url 未 rights_verified 一律 null。caveat 固定 同姓≠同宗。\n"
            "# 字段遵循 schema/ancestry/jiapu-volume.schema.json。\n"
        )
        (out_dir / f"{volume_id}.yml").write_text(dump_yaml(volume, vheader), encoding="utf-8")

        index_rows.append({
            "catalog_id": catalog_id,
            "surname_id": sid,
            "clan_id": cid,
            "character": char,
            "title": title,
            "holding_institution": holding,
            "catalog_ref": catalog_ref,
            "edition_count": 1,
            "record_path": f"data/ancestry/jiapu/{catalog_id}.yml",
            "editions_path": f"data/ancestry/jiapu/{edition_id}.yml",
        })

    index = {
        "schema": "uRoot-jiapu-index/1.0",
        "version": "1.0.0",
        "generated_by": "scripts/build_jiapu.py",
        "notice": "首批 10 个常见姓氏的家谱馆藏目录级条目（目录/版本/卷册）；仅登记目录级，不发布谱页影像，不采集活人族谱。",
        "total_jiapu_catalogs": len(JIApu),
        "total_jiapu_editions": edition_total,
        "total_jiapu_volumes": volume_total,
        "concept_boundaries": BOUNDARIES,
        "catalogs": index_rows,
    }
    header = (
        "# 家谱目录索引（Prompt 05 / 1.0）\n"
        "# 同姓≠同宗；同宗说法≠已证血缘；史实确凿≠世系已证。\n"
        "# 仅登记馆藏目录级信息，不发布谱页影像。\n"
    )
    (ROOT / "data/ancestry/jiapu-index.yml").write_text(dump_yaml(index, header), encoding="utf-8")
    print(f"wrote {len(JIApu)} catalogs, {edition_total} editions, {volume_total} volumes")


if __name__ == "__main__":
    main()

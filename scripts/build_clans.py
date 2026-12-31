# -*- coding: utf-8 -*-
"""Generate data/ancestry/clans/*.yml (Prompt 04, 1.0).

ClanRecord = surname-anchored cultural labels (hall_name / prefecture / zibei).
ClanBranch = branch entries whose ancestor_note stays "待考" unless a public
published genealogy says otherwise. No living-person names, no invented lineages.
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
# Cultural labels only: traditional 郡望 / 堂号 commonly recorded in surname books and
# published genealogies. Marked as cultural labels, never as proven blood lineage.
SOURCE_REFS = [
    "reference/chinese-naming-and-romanization.md",
    "data/ancestry/surnames-index.yml",
]

# (clan_slug, surname_id, character, clan_name, hall_name, prefecture, zibei_note, region, main_branch, branches)
CLANS = [
    ("CHEN", "SURN-CHEN", "陈", "陈氏（颍川郡望文化标签）", "颍川堂",
     "颍川（今河南境内）", "字辈多为各支派自定，此处仅记常见「字辈有序」的传统做法，不录具体支派字辈序列。",
     "华南、东南沿海、东南亚", "颍川系（文化标签，非血缘结论）",
     [("南迁支派（待考）", "迁祖名讳与迁入年代待考，不编造。", "闽南、粤东")]),
    ("LIN", "SURN-LIN", "林", "林氏（西河郡望文化标签）", "西河堂",
     "西河（今山西境内）", "字辈多为各支派自定，此处仅记传统做法，不录具体支派字辈序列。",
     "福建、台湾、东南亚", "西河系（文化标签，非血缘结论）",
     [("闽南支派（待考）", "迁祖名讳与迁入年代待考，不编造。", "福建、台湾")]),
    ("HUANG", "SURN-HUANG", "黄", "黄氏（江夏郡望文化标签）", "江夏堂",
     "江夏（今湖北境内）", "字辈多为各支派自定，此处仅记传统做法，不录具体支派字辈序列。",
     "华南、东南亚", "江夏系（文化标签，非血缘结论）",
     [("粤东支派（待考）", "迁祖名讳与迁入年代待考，不编造。", "广东、东南亚")]),
    ("WANG", "SURN-WANG", "王", "王氏（太原郡望文化标签）", "太原堂",
     "太原（今山西境内）", "字辈多为各支派自定，此处仅记传统做法，不录具体支派字辈序列。",
     "华北、华东、海外", "太原系（文化标签，非血缘结论）",
     [("北方支派（待考）", "迁祖名讳与迁入年代待考，不编造。", "华北")]),
    ("LI", "SURN-LI", "李", "李氏（陇西郡望文化标签）", "陇西堂",
     "陇西（今甘肃境内）", "字辈多为各支派自定，此处仅记传统做法，不录具体支派字辈序列。",
     "全国、海外", "陇西系（文化标签，非血缘结论）",
     [("南方支派（待考）", "迁祖名讳与迁入年代待考，不编造。", "华南、海外")]),
    ("ZHANG", "SURN-ZHANG", "张", "张氏（清河郡望文化标签）", "清河堂",
     "清河（今河北境内）", "字辈多为各支派自定，此处仅记传统做法，不录具体支派字辈序列。",
     "华北、全国、海外", "清河系（文化标签，非血缘结论）",
     [("北方支派（待考）", "迁祖名讳与迁入年代待考，不编造。", "华北")]),
    ("LIU", "SURN-LIU", "刘", "刘氏（彭城郡望文化标签）", "彭城堂",
     "彭城（今江苏境内）", "字辈多为各支派自定，此处仅记传统做法，不录具体支派字辈序列。",
     "华东、华南、海外", "彭城系（文化标签，非血缘结论）",
     [("江淮支派（待考）", "迁祖名讳与迁入年代待考，不编造。", "江苏、安徽")]),
    ("WU", "SURN-WU", "吴", "吴氏（延陵郡望文化标签）", "延陵堂",
     "延陵（今江苏常州一带）", "字辈多为各支派自定，此处仅记传统做法，不录具体支派字辈序列。",
     "江南、东南沿海、东南亚", "延陵系（文化标签，非血缘结论）",
     [("江南支派（待考）", "迁祖名讳与迁入年代待考，不编造。", "江南")]),
    ("YANG", "SURN-YANG", "杨", "杨氏（弘农郡望文化标签）", "弘农堂",
     "弘农（今河南灵宝一带）", "字辈多为各支派自定，此处仅记传统做法，不录具体支派字辈序列。",
     "华北、西南、华南", "弘农系（文化标签，非血缘结论）",
     [("西南支派（待考）", "迁祖名讳与迁入年代待考，不编造。", "西南")]),
    ("GUO", "SURN-GUO", "郭", "郭氏（太原郡望文化标签）", "太原堂",
     "太原（今山西境内）", "字辈多为各支派自定，此处仅记传统做法，不录具体支派字辈序列。",
     "华北、华南、东南亚", "太原系（文化标签，非血缘结论）",
     [("华南支派（待考）", "迁祖名讳与迁入年代待考，不编造。", "华南、东南亚")]),
]


def dump_yaml(obj, header: str) -> str:
    import yaml

    return header + yaml.safe_dump(obj, allow_unicode=True, sort_keys=False, default_flow_style=False)


def main() -> None:
    out_dir = ROOT / "data/ancestry/clans"
    out_dir.mkdir(parents=True, exist_ok=True)
    for f in out_dir.glob("*.yml"):
        f.unlink()

    created = "2026-12-30"
    index_rows = []
    branch_total = 0
    for slug, sid, char, cname, hall, pref, zibei, region, main_branch, branches in CLANS:
        clan_id = f"CLAN-{slug}"
        branch_ids = []
        branch_docs = []
        for i, (bname, ancestor_note, bregion) in enumerate(branches, start=1):
            bid = f"{clan_id}-B{i:02d}"
            branch_ids.append(bid)
            branch_total += 1
            branch_docs.append({
                "entity_id": bid,
                "branch_id": bid,
                "entity_type": "ClanBranch",
                "clan_id": clan_id,
                "branch_name": bname,
                "ancestor_note": ancestor_note,
                "region": bregion,
                "zibei_sequence": [],
                "sources": SOURCE_REFS,
                "rights_status": PUB,
                "verification_status": VER,
                "caveat": "同姓≠同宗",
                "lineage_auto_completed": False,
                "created_at": created,
                "updated_at": created,
                "scientific_boundary_note": "支派说明仅为文化标签/待考提示，不虚构迁祖名讳、生卒或世系。",
            })

        record = {
            "entity_id": clan_id,
            "entity_type": "ClanRecord",
            "clan_id": clan_id,
            "surname_id": sid,
            "clan_name": cname,
            "hall_name": hall,
            "hall_name_is_cultural_label": True,
            "prefecture": pref,
            "prefecture_is_cultural_label": True,
            "zibei": [],
            "zibei_note": zibei,
            "main_branch": main_branch,
            "branches": branch_ids,
            "region": region,
            "sources": SOURCE_REFS,
            "rights_status": PUB,
            "verification_status": VER,
            "living_person_excluded": True,
            "lineage_auto_completed": False,
            "concept_boundaries": BOUNDARIES,
            "created_at": created,
            "updated_at": created,
        }
        header = (
            "# 宗族文化标签 · ClanRecord（Prompt 04 / 1.0）\n"
            "# 郡望/堂号是文化标签，不是血缘事实；只记公开出版资料可考的标签，不采集活人族谱。\n"
            "# 三条概念边界：同姓≠同宗；同宗说法≠已证血缘；史实确凿≠世系已证。\n"
            "# 字段遵循 schema/ancestry/clan-record.schema.json。\n"
        )
        (out_dir / f"{clan_id}.yml").write_text(dump_yaml(record, header), encoding="utf-8")

        bheader = (
            f"# 宗族支派 · ClanBranch（{clan_id}，Prompt 04 / 1.0）\n"
            "# 支派说明为待考/文化标签；不虚构迁祖名讳、生卒或世系。caveat 固定 同姓≠同宗。\n"
            "# 字段遵循 schema/ancestry/clan-branch.schema.json。\n"
        )
        bundle = {
            "schema": "uRoot-clan-branches/1.0",
            "clan_id": clan_id,
            "surname_id": sid,
            "character": char,
            "generated_by": "scripts/build_clans.py",
            "caveat_notice": "同姓≠同宗；支派说明为文化标签/待考提示，不构成血缘结论。",
            "branches": branch_docs,
        }
        (out_dir / f"{clan_id}.branches.yml").write_text(dump_yaml(bundle, bheader), encoding="utf-8")

        index_rows.append({
            "clan_id": clan_id,
            "surname_id": sid,
            "character": char,
            "clan_name": cname,
            "hall_name": hall,
            "prefecture": pref,
            "record_path": f"data/ancestry/clans/{clan_id}.yml",
            "branches_path": f"data/ancestry/clans/{clan_id}.branches.yml",
            "branch_count": len(branch_ids),
        })

    index = {
        "schema": "uRoot-clan-index/1.0",
        "version": "1.0.0",
        "generated_by": "scripts/build_clans.py",
        "notice": "首批 10 个常见姓氏的宗族文化标签（堂号/郡望）与支派待考条目；文化标签不是血缘事实，不含任何在世者姓名。",
        "total_clan_records": len(CLANS),
        "total_clan_branches": branch_total,
        "concept_boundaries": BOUNDARIES,
        "clans": index_rows,
    }
    header = (
        "# 宗族文化标签索引（Prompt 04 / 1.0）\n"
        "# 同姓≠同宗；同宗说法≠已证血缘；史实确凿≠世系已证。\n"
    )
    (ROOT / "data/ancestry/clans-index.yml").write_text(dump_yaml(index, header), encoding="utf-8")
    print(f"wrote {len(CLANS)} clan records, {branch_total} branches")


if __name__ == "__main__":
    main()

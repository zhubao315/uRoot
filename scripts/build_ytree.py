# -*- coding: utf-8 -*-
"""Generate data/ancestry/ytree/*.yml (Prompt 06, 1.0).

YTreeNode / YTreeBranch = population-genetics-level reference tree of major
Y-DNA haplogroup backbone clades. NO personal DNA results, NO family-lineage
claims, NO invented defining SNPs, divergence dates or precise coordinates.
All classification details defer to the ISOGG external link; defining_markers_note
never fabricates markers. caveat is fixed "群体遗传≠个人家系".
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAVEAT = "群体遗传≠个人家系"
RIGHTS = "metadata_only"
VER = "desk_checked"
SOURCE_REFS = ["ISOGG-Y-DNA", "AADR"]
BOUNDARIES = [
    "同姓≠同宗：同一姓氏的人不必然出自同一祖先或同一宗族。",
    "同宗说法≠已证血缘：群体遗传单倍群与口传源流均不是血缘证明。",
    "史实确凿≠世系已证：单倍群是群体层面的分类，不构成任何个人世系或家系结论。",
]
MARKER_NOTE = "定义 SNP 标记与现行分类以 ISOGG 官网现行树为准（外链，禁止镜像）；本库不转录或编造定义标记。"
GEO_NOTE = "群体层面的概略分布提示，非任何个人归属；具体分布与频率须查 ISOGG / AADR 元数据。"

# (node_slug, haplogroup, parent_slug, name, evidence_level)
NODES = [
    ("A", "A", None, "单倍群 A（主干）", "moderate_signal"),
    ("BT", "BT", None, "单倍群 BT（主干）", "moderate_signal"),
    ("B", "B", "BT", "单倍群 B", "moderate_signal"),
    ("CT", "CT", "BT", "单倍群 CT", "moderate_signal"),
    ("C", "C", "CT", "单倍群 C", "moderate_signal"),
    ("D", "D", "CT", "单倍群 D", "moderate_signal"),
    ("E", "E", "CT", "单倍群 E", "moderate_signal"),
    ("F", "F", "CT", "单倍群 F", "moderate_signal"),
    ("IJK", "IJK", "F", "单倍群 IJK", "moderate_signal"),
    ("K", "K", "IJK", "单倍群 K", "moderate_signal"),
    ("NO", "NO", "K", "单倍群 NO", "moderate_signal"),
    ("N", "N", "NO", "单倍群 N", "moderate_signal"),
    ("O", "O", "NO", "单倍群 O", "moderate_signal"),
    ("P", "P", "K", "单倍群 P", "moderate_signal"),
    ("Q", "Q", "P", "单倍群 Q", "moderate_signal"),
    ("R", "R", "P", "单倍群 R", "moderate_signal"),
]


def dump_yaml(obj, header: str) -> str:
    import yaml

    return header + yaml.safe_dump(obj, allow_unicode=True, sort_keys=False, default_flow_style=False)


def main() -> None:
    out_dir = ROOT / "data/ancestry/ytree"
    out_dir.mkdir(parents=True, exist_ok=True)
    for f in out_dir.glob("*.yml"):
        f.unlink()

    created = "2026-12-30"
    node_id_by_slug = {slug: f"YT-{slug}" for slug, *_ in NODES}
    descendants: dict[str, list[str]] = {slug: [] for slug, *_ in NODES}
    for slug, _, parent_slug, _, _ in NODES:
        if parent_slug:
            descendants[parent_slug].append(node_id_by_slug[slug])

    index_rows = []
    branch_docs = []
    for slug, haplo, parent_slug, name, evidence in NODES:
        nid = node_id_by_slug[slug]
        parent_id = node_id_by_slug[parent_slug] if parent_slug else None
        node = {
            "entity_id": nid,
            "node_id": nid,
            "entity_type": "YTreeNode",
            "haplogroup": haplo,
            "parent_id": parent_id,
            "name": name,
            "geographic_note": GEO_NOTE,
            "source_refs": SOURCE_REFS,
            "evidence_level": evidence,
            "caveat": CAVEAT,
            "rights_status": RIGHTS,
            "verification_status": VER,
            "candidate_identity": False,
            "lineage_auto_completed": False,
            "concept_boundaries": BOUNDARIES,
            "created_at": created,
            "updated_at": created,
        }
        header = (
            f"# Y-DNA 树参考节点 · YTreeNode（{nid}，Prompt 06 / 1.0）\n"
            "# 仅群体遗传学主干分类；不展示任何个人 DNA 结果，不输出家系血缘结论。\n"
            "# caveat 固定「群体遗传≠个人家系」；定义标记与现行分类以 ISOGG 外链为准。\n"
            "# 字段遵循 schema/ancestry/y-tree-node.schema.json。\n"
        )
        (out_dir / f"{nid}.yml").write_text(dump_yaml(node, header), encoding="utf-8")

        bid = f"YTB-{slug}"
        branch = {
            "entity_id": bid,
            "branch_id": bid,
            "entity_type": "YTreeBranch",
            "node_id": nid,
            "descendant_nodes": descendants[slug],
            "defining_markers_note": MARKER_NOTE,
            "source_refs": SOURCE_REFS,
            "caveat": CAVEAT,
            "rights_status": RIGHTS,
            "verification_status": VER,
            "candidate_identity": False,
            "lineage_auto_completed": False,
            "created_at": created,
            "updated_at": created,
        }
        branch_docs.append(branch)
        index_rows.append({
            "node_id": nid,
            "branch_id": bid,
            "haplogroup": haplo,
            "parent_id": parent_id,
            "name": name,
            "descendant_count": len(descendants[slug]),
            "record_path": f"data/ancestry/ytree/{nid}.yml",
        })

    branches_bundle = {
        "schema": "uRoot-ytree-branches/1.0",
        "generated_by": "scripts/build_ytree.py",
        "caveat_notice": "群体遗传≠个人家系；仅群体遗传学主干分类，不展示个人 DNA 结果或家系血缘结论。",
        "branches": branch_docs,
    }
    bheader = (
        "# Y-DNA 树参考分支包（Prompt 06 / 1.0）\n"
        "# 定义标记与现行分类以 ISOGG 外链为准，本库不镜像；caveat 固定「群体遗传≠个人家系」。\n"
        "# 字段遵循 schema/ancestry/y-tree-branch.schema.json。\n"
    )
    (out_dir / "ytree.branches.yml").write_text(dump_yaml(branches_bundle, bheader), encoding="utf-8")

    index = {
        "schema": "uRoot-ytree-index/1.0",
        "version": "1.0.0",
        "generated_by": "scripts/build_ytree.py",
        "notice": "16 个 Y-DNA 单倍群主干参考节点（群体遗传学层面）；不展示任何个人 DNA 结果或家系结论，定义标记以 ISOGG 外链为准。",
        "total_nodes": len(NODES),
        "total_branches": len(branch_docs),
        "caveat": CAVEAT,
        "concept_boundaries": BOUNDARIES,
        "external_reference": "https://isogg.org/tree/",
        "nodes": index_rows,
    }
    iheader = (
        "# Y-DNA 树参考索引（Prompt 06 / 1.0）\n"
        "# 群体遗传≠个人家系；同姓≠同宗；史实确凿≠世系已证。\n"
    )
    (ROOT / "data/ancestry/ytree-index.yml").write_text(dump_yaml(index, iheader), encoding="utf-8")
    print(f"wrote {len(NODES)} nodes, {len(branch_docs)} branches")


if __name__ == "__main__":
    main()

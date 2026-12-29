"""Deterministic genetic-genealogy algorithms.

All calculations here are deterministic and versioned.  They never claim a
unique relationship from cM alone, never compare coordinates across genome
builds without conversion, and never treat shared-match clustering as segment
triangulation.
"""
from __future__ import annotations

import itertools
from collections import defaultdict
from typing import Any, Iterable

from .constants import (
    GENOME_BUILDS,
    RELATIONSHIP_DISCLAIMER,
    RELATIONSHIP_REFERENCE,
    RELATIONSHIP_REFERENCE_PROVENANCE,
    RELATIONSHIP_REFERENCE_SOURCE,
    RELATIONSHIP_REFERENCE_VERSION,
)
from .models import (
    DNACluster,
    DNAMatch,
    DNASegment,
    DNATriangulation,
    HaplogroupObservation,
)

ALGORITHM_VERSION = "1.0"


def relationship_ranges(total_cm: float) -> dict[str, Any]:
    """Return coarse overlapping relationship envelopes for a shared-cM value.

    This is a screening aid, not a probability or a unique answer.
    """
    cm = float(total_cm)
    candidates = []
    for entry in RELATIONSHIP_REFERENCE:
        if entry["min_cm"] <= cm <= entry["max_cm"]:
            candidates.append(
                {
                    "relationship": entry["relationship"],
                    "label_zh": entry["label_zh"],
                    "degree": entry["degree"],
                    "min_cm": entry["min_cm"],
                    "max_cm": entry["max_cm"],
                    "typical_cm": entry["typical_cm"],
                    "contains_typical": entry["min_cm"] <= entry["typical_cm"] <= entry["max_cm"],
                }
            )
    return {
        "total_shared_cm": round(cm, 2),
        "candidates": candidates,
        "unique": False,
        "disclaimer": RELATIONSHIP_DISCLAIMER,
        "reference": {
            "version": RELATIONSHIP_REFERENCE_VERSION,
            "source": RELATIONSHIP_REFERENCE_SOURCE,
            "provenance": RELATIONSHIP_REFERENCE_PROVENANCE,
        },
    }


def match_statistics(matches: list[DNAMatch]) -> dict[str, Any]:
    cms = [float(m.total_shared_cm) for m in matches]
    largest = [float(m.largest_segment_cm) for m in matches]
    seg_counts = [int(m.segment_count) for m in matches]
    return {
        "match_count": len(matches),
        "total_shared_cm_sum": round(sum(cms), 2),
        "mean_shared_cm": round(sum(cms) / len(cms), 2) if cms else 0.0,
        "max_shared_cm": round(max(cms), 2) if cms else 0.0,
        "min_shared_cm": round(min(cms), 2) if cms else 0.0,
        "mean_largest_segment_cm": round(sum(largest) / len(largest), 2) if largest else 0.0,
        "mean_segment_count": round(sum(seg_counts) / len(seg_counts), 2) if seg_counts else 0.0,
        "linked_person_count": sum(1 for m in matches if m.linked_person_ref),
    }


class _UnionFind:
    def __init__(self, items: Iterable[str]) -> None:
        self.parent = {item: item for item in items}

    def find(self, item: str) -> str:
        root = item
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[item] != root:
            nxt = self.parent[item]
            self.parent[item] = root
            item = nxt
        return root

    def union(self, a: str, b: str) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return
        if ra < rb:
            self.parent[rb] = ra
        else:
            self.parent[ra] = rb


def cluster_matches(
    profile_id: str,
    matches: list[DNAMatch],
    shared_edges: list[dict[str, str]] | None = None,
    *,
    include_singletons: bool = False,
    created_at: str = "",
) -> list[DNACluster]:
    """Cluster matches via connected components of shared-match relationships.

    Edges come from explicit shared-match rows and from ``shared_match_refs``
    on matches.  This is *shared-match clustering*, NOT segment triangulation.
    A connected component is a "shared match relationship group" (共享匹配关系群组),
    NOT an identified common-ancestor branch: indirect connections, endogamy and
    pedigree collapse can merge distinct branches into one component.
    """
    match_ids = [m.match_id for m in matches]
    known = set(match_ids)
    alias_to_id: dict[str, str] = {}
    for m in matches:
        alias_to_id[m.match_id] = m.match_id
        alias_to_id[m.external_match_id] = m.match_id
    uf = _UnionFind(match_ids)
    edges: list[tuple[str, str]] = []
    for edge in shared_edges or []:
        a = alias_to_id.get(edge.get("match_id", ""), edge.get("match_id", ""))
        b = alias_to_id.get(edge.get("shared_match_id", ""), edge.get("shared_match_id", ""))
        if a in known and b in known and a != b:
            key = tuple(sorted((a, b)))
            if key not in edges:
                edges.append(key)
                uf.union(a, b)
    # Pairwise edges implied by shared_match_refs (two matches referencing the same shared match).
    by_shared_ref: dict[str, list[str]] = defaultdict(list)
    for m in matches:
        for ref in m.shared_match_refs:
            ref_id = alias_to_id.get(ref, ref)
            if ref_id in known and ref_id != m.match_id:
                by_shared_ref[ref_id].append(m.match_id)
        # A match referencing another known match also forms an edge.
        for ref in m.shared_match_refs:
            ref_id = alias_to_id.get(ref, ref)
            if ref_id in known and ref_id != m.match_id:
                key = tuple(sorted((m.match_id, ref_id)))
                if key not in edges:
                    edges.append(key)
                    uf.union(m.match_id, ref_id)
    for ref_id, members in by_shared_ref.items():
        for a, b in itertools.combinations(sorted(set(members)), 2):
            key = tuple(sorted((a, b)))
            if key not in edges:
                edges.append(key)
                uf.union(a, b)

    components: dict[str, list[str]] = defaultdict(list)
    for mid in match_ids:
        components[uf.find(mid)].append(mid)
    groups = sorted(
        (sorted(members) for members in components.values()),
        key=lambda g: (-len(g), g[0]),
    )
    clusters: list[DNACluster] = []
    index = 0
    for group in groups:
        if len(group) < 2 and not include_singletons:
            continue
        index += 1
        member_set = set(group)
        cluster_edges = [list(e) for e in sorted(edges) if e[0] in member_set and e[1] in member_set]
        clusters.append(
            DNACluster(
                cluster_id=f"CL-{profile_id}-{index:02d}",
                profile_id=profile_id,
                match_ids=group,
                algorithm="connected_components_shared_matches",
                algorithm_version=ALGORITHM_VERSION,
                shared_match_edges=cluster_edges,
                candidate_branch_label="",
                status="unreviewed",
                created_at=created_at,
            )
        )
    return clusters


def segment_overlap(a: DNASegment, b: DNASegment) -> dict[str, Any]:
    """Compare two segments; refuse direct comparison across genome builds."""
    if str(a.chromosome).upper() != str(b.chromosome).upper():
        return {"comparable": False, "reason": "different_chromosome", "overlap_bp": 0, "overlap_fraction": 0.0}
    if a.genome_build != b.genome_build:
        return {
            "comparable": False,
            "reason": "genome_build_mismatch",
            "overlap_bp": 0,
            "overlap_fraction": 0.0,
            "build_a": a.genome_build,
            "build_b": b.genome_build,
        }
    if a.genome_build not in GENOME_BUILDS or a.genome_build == "unknown":
        return {"comparable": False, "reason": "unknown_genome_build", "overlap_bp": 0, "overlap_fraction": 0.0}
    start = max(a.start_position, b.start_position)
    end = min(a.end_position, b.end_position)
    overlap = max(0, end - start)
    shortest = max(1, min(a.end_position - a.start_position, b.end_position - b.start_position))
    return {
        "comparable": True,
        "reason": "",
        "overlap_start": start,
        "overlap_end": end,
        "overlap_bp": overlap,
        "overlap_fraction": round(overlap / shortest, 4),
        "genome_build": a.genome_build,
        "chromosome": str(a.chromosome).upper(),
    }


def _pair_snp_ok(a: DNASegment, b: DNASegment, min_snp: int) -> bool:
    if min_snp <= 0:
        return True
    values = [v for v in (a.snp_count, b.snp_count) if v is not None]
    if not values:
        return False
    return min(values) >= min_snp


def find_triangulations(
    profile_id: str,
    segments_by_match: dict[str, list[DNASegment]],
    *,
    min_overlap_bp: int = 1_000_000,
    min_snp: int = 0,
    created_at: str = "",
    max_group_matches: int = 40,
) -> list[DNATriangulation]:
    """Find candidate 3-way overlapping segments (same chromosome and build).

    Requires real coordinates and identical genome build for every participant.
    Results are candidates only; phase, pedigree and shared matches still need
    human review.  Fewer than 3 participants never yields a triangulation.
    """
    results: list[DNATriangulation] = []
    groups: dict[tuple[str, str], dict[str, list[DNASegment]]] = defaultdict(lambda: defaultdict(list))
    for match_id, segs in segments_by_match.items():
        for seg in segs:
            if seg.genome_build == "unknown" or str(seg.chromosome).upper() in {"Y", "MT"}:
                continue
            groups[(str(seg.chromosome).upper(), seg.genome_build)][match_id].append(seg)
    counter = 0
    for (chrom, build), by_match in sorted(groups.items()):
        match_ids = sorted(by_match)
        if len(match_ids) < 3:
            continue
        match_ids = match_ids[:max_group_matches]
        for triple in itertools.combinations(match_ids, 3):
            # Find any triple of segments (one per match) that pairwise overlap.
            found_for_triple = False
            for sa in by_match[triple[0]]:
                for sb in by_match[triple[1]]:
                    ab = segment_overlap(sa, sb)
                    if not ab["comparable"] or ab["overlap_bp"] < min_overlap_bp or not _pair_snp_ok(sa, sb, min_snp):
                        continue
                    for sc in by_match[triple[2]]:
                        ac = segment_overlap(sa, sc)
                        bc = segment_overlap(sb, sc)
                        if not ac["comparable"] or not bc["comparable"]:
                            continue
                        if ac["overlap_bp"] < min_overlap_bp or bc["overlap_bp"] < min_overlap_bp:
                            continue
                        if not (_pair_snp_ok(sa, sc, min_snp) and _pair_snp_ok(sb, sc, min_snp)):
                            continue
                        start = max(sa.start_position, sb.start_position, sc.start_position)
                        end = min(sa.end_position, sb.end_position, sc.end_position)
                        if end <= start:
                            continue
                        counter += 1
                        pair_checks = [
                            {"match_a": triple[0], "match_b": triple[1], **ab},
                            {"match_a": triple[0], "match_b": triple[2], **ac},
                            {"match_a": triple[1], "match_b": triple[2], **bc},
                        ]
                        tri = DNATriangulation(
                            triangulation_id=f"TRI-{profile_id}-{counter:03d}",
                            profile_id=profile_id,
                            participants=list(triple),
                            chromosome=chrom,
                            genome_build=build,
                            overlap_start=start,
                            overlap_end=end,
                            overlap_bp=end - start,
                            pair_checks=pair_checks,
                            status="candidate",
                            notes=(
                                "Shared segment overlap is a candidate observation only. "
                                "Phase, pedigree paths and shared matches require human review; "
                                "this is not a confirmed common ancestor."
                            ),
                            created_at=created_at,
                        )
                        results.append(tri)
                        found_for_triple = True
                        break
                    if found_for_triple:
                        break
                if found_for_triple:
                    break
    return results


def haplogroup_summary(observations: list[HaplogroupObservation]) -> dict[str, Any]:
    """Group Y-DNA and mtDNA observations without claiming deep origins identify a specific ancestor."""
    out: dict[str, Any] = {"y_dna": [], "mt_dna": []}
    for lineage in ("y_dna", "mt_dna"):
        rows = [o for o in observations if o.lineage_type == lineage]
        hap_counts: dict[str, int] = defaultdict(int)
        for o in rows:
            hap_counts[o.haplogroup] += 1
        out[lineage] = {
            "count": len(rows),
            "haplogroups": [
                {
                    "haplogroup": hap,
                    "count": count,
                    "terminal_snps": sorted({o.terminal_snp for o in rows if o.haplogroup == hap and o.terminal_snp}),
                    "resolutions": sorted({o.resolution for o in rows if o.haplogroup == hap}),
                    "providers": sorted({o.provider for o in rows if o.haplogroup == hap}),
                }
                for hap, count in sorted(hap_counts.items())
            ],
            "note": (
                "单倍群深层历史起源不等于用户家族中特定祖先的身份；"
                "Y-DNA 只沿父系传递，mtDNA 只沿母系传递，不能互相替代。"
            ),
        }
    return out


def quality_flags(
    matches: list[DNAMatch],
    segments: list[DNASegment],
    shared_edges: list[dict[str, str]] | None = None,
    observations: list[HaplogroupObservation] | None = None,
    genealogical_relations: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Deterministic quality/risk checks.  Returns advisory flags, never silent edits."""
    flags: list[dict[str, Any]] = []

    def add(code: str, severity: str, message: str, refs: list[str] | None = None) -> None:
        flags.append({"code": code, "severity": severity, "message": message, "refs": refs or []})

    ids = [m.match_id for m in matches]
    if len(ids) != len(set(ids)):
        add("duplicate_match_ids", "error", "存在重复 match_id，需要人工清理后再分析。")
    ext_keys = [(m.profile_id, m.external_match_id) for m in matches]
    if len(ext_keys) != len(set(ext_keys)):
        add("duplicate_external_matches", "error", "同一测试档案中存在重复的外部匹配 ID。")

    seg_keys = [(s.match_id, s.chromosome, s.start_position, s.end_position, s.genome_build) for s in segments]
    if len(seg_keys) != len(set(seg_keys)):
        add("duplicate_segments", "warning", "存在完全重复的片段记录，已保留原始导入记录，请在分析前确认。")
    builds = sorted({s.genome_build for s in segments})
    if len(builds) > 1:
        add("mixed_genome_builds", "warning", f"片段数据包含多个参考基因组版本 {builds}；跨版本坐标禁止直接比较。")
    if any(b == "unknown" for b in builds):
        add("unknown_genome_build", "warning", "部分片段缺少参考基因组版本，无法参与坐标重叠比较。")
    if any(not s.source_row_ref for s in segments):
        add("missing_segment_provenance", "warning", "部分片段缺少原始行引用。")
    if segments:
        known_matches = set(ids)
        orphans = sorted({s.match_id for s in segments if s.match_id not in known_matches})
        if orphans:
            add("orphan_segments", "warning", "部分片段引用了未知匹配 ID。", orphans[:10])
    if matches and not segments:
        add("no_segment_data", "info", "当前只有匹配摘要，没有染色体片段坐标；不能执行片段重叠或三角验证。")
    if matches:
        no_shared = [m.match_id for m in matches if not m.shared_match_refs]
        if shared_edges:
            edge_ids = {e.get("match_id") for e in shared_edges} | {e.get("shared_match_id") for e in shared_edges}
            no_shared = [mid for mid in no_shared if mid not in edge_ids]
        if len(no_shared) == len(matches):
            add("missing_shared_matches", "info", "尚未导入任何共享匹配关系；聚类只能依赖匹配摘要。")

    # Endogamy / pedigree collapse screening heuristics (advisory only).
    suspicious = []
    for m in matches:
        rel = (m.provider_relationship_raw or "").lower()
        distant_markers = ("2nd", "3rd", "4th", "distant", "remote", "二代表亲", "三代表亲", "远亲")
        if any(marker in rel for marker in distant_markers) and m.total_shared_cm >= 400:
            suspicious.append(m.match_id)
    if suspicious:
        add(
            "endogamy_or_pedigree_collapse_suspected",
            "warning",
            "部分远亲匹配的共享 cM 高于简单亲属预测；可能存在内婚制或家谱坍缩，不能按单一关系解释。",
            suspicious[:10],
        )
    if genealogical_relations:
        pair_counts: dict[tuple[str, str], int] = defaultdict(int)
        for rel in genealogical_relations:
            a = str(rel.get("person_a", ""))
            b = str(rel.get("person_b", ""))
            if a and b:
                pair_counts[tuple(sorted((a, b)))] += 1
        duplicates = [f"{a}-{b}" for (a, b), count in pair_counts.items() if count > 1]
        if duplicates:
            add("multiple_genealogical_paths", "warning", "同一对人物存在多条家谱路径；可能涉及家谱坍缩，需人工核查。", duplicates[:10])
        # Pedigree collapse: same ancestor repeated across a person's ancestor list.
        ancestors: dict[str, list[str]] = defaultdict(list)
        for rel in genealogical_relations:
            child = str(rel.get("person_b", ""))
            parent = str(rel.get("person_a", ""))
            if child and parent:
                ancestors[child].append(parent)
        collapsed = [child for child, parents in ancestors.items() if len(parents) != len(set(parents))]
        if collapsed:
            add("pedigree_collapse_suspected", "warning", "同一人物出现重复祖先记录，可能存在家谱坍缩。", collapsed[:10])

    if observations:
        for obs in observations:
            if obs.resolution in ("", "unknown"):
                add("low_resolution_haplogroup", "info", f"单倍群观察 {obs.observation_id} 分辨率未知，不宜作深层结论。", [obs.observation_id])
    return flags


def lineage_evidence_scope(lineage_type: str, relation_type: str) -> dict[str, Any]:
    """Return whether a uniparental lineage test can even speak to a relation.

    Y-DNA follows the paternal line only; mtDNA follows the maternal line only.
    Neither can confirm an autosomal relationship, and mtDNA can never support a
    paternal-line claim.
    """
    relation = (relation_type or "").lower()
    paternal = any(token in relation for token in ("paternal", "father", "父系", "父子", "父女", "y_line"))
    maternal = any(token in relation for token in ("maternal", "mother", "母系", "母子", "母女", "mt_line"))
    if lineage_type == "y_dna":
        if maternal and not paternal:
            return {"supports": False, "reason": "y_dna_only_tracks_paternal_line", "scope": "paternal"}
        return {"supports": paternal, "reason": "y_dna_tracks_paternal_line" if paternal else "relation_not_paternal", "scope": "paternal"}
    if lineage_type == "mt_dna":
        if paternal and not maternal:
            return {"supports": False, "reason": "mt_dna_only_tracks_maternal_line", "scope": "maternal"}
        return {"supports": maternal, "reason": "mt_dna_tracks_maternal_line" if maternal else "relation_not_maternal", "scope": "maternal"}
    return {"supports": False, "reason": "lineage_type_not_uniparental", "scope": "unknown"}


def haplogroup_lineage_conflicts(
    y_haplogroups_by_person: dict[str, str],
    paternal_pairs: list[tuple[str, str]],
) -> list[dict[str, Any]]:
    """Flag pairs recorded as same paternal line whose Y haplogroups disagree.

    Haplogroup differences can also reflect resolution or testing provider
    differences, so results are conflict flags requiring review, never proof.
    """
    conflicts: list[dict[str, Any]] = []
    for a, b in paternal_pairs:
        ha = y_haplogroups_by_person.get(a)
        hb = y_haplogroups_by_person.get(b)
        if not ha or not hb:
            continue
        if ha.split("-")[0].upper() != hb.split("-")[0].upper():
            conflicts.append(
                {
                    "type": "y_haplogroup_lineage_conflict",
                    "person_a": a,
                    "person_b": b,
                    "haplogroup_a": ha,
                    "haplogroup_b": hb,
                    "message": "家谱记录为同一父系，但 Y 单倍群观察不一致；需核对检测分辨率、样本与父系路径。",
                }
            )
    return conflicts


def analyze_profile(
    profile_id: str,
    matches: list[DNAMatch],
    segments: list[DNASegment],
    shared_edges: list[dict[str, str]] | None = None,
    observations: list[HaplogroupObservation] | None = None,
    *,
    created_at: str = "",
    genealogical_relations: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Full deterministic analysis bundle for one DNA profile."""
    pm = [m for m in matches if m.profile_id == profile_id]
    segments_by_match: dict[str, list[DNASegment]] = defaultdict(list)
    for seg in segments:
        segments_by_match[seg.match_id].append(seg)
    clusters = cluster_matches(profile_id, pm, shared_edges or [], created_at=created_at)
    triangulations = find_triangulations(profile_id, dict(segments_by_match), created_at=created_at)
    flags = quality_flags(pm, segments, shared_edges, observations, genealogical_relations)
    relationship_candidates = {
        m.match_id: relationship_ranges(m.total_shared_cm) for m in sorted(pm, key=lambda x: (-x.total_shared_cm, x.match_id))
    }
    return {
        "profile_id": profile_id,
        "engine_version": "0.0.8",
        "algorithm_version": ALGORITHM_VERSION,
        "stats": match_statistics(pm),
        "clusters": [c.to_dict() for c in clusters],
        "triangulations": [t.to_dict() for t in triangulations],
        "relationship_candidates": relationship_candidates,
        "haplogroups": haplogroup_summary(observations or []),
        "quality_flags": flags,
        "disclaimer": RELATIONSHIP_DISCLAIMER,
    }

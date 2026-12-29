"""Unified evidence network: dual-track genealogy + DNA observations + archives.

DNA observations can support a *biological* research claim but never overwrite
genealogical, legal or social relationship records.  Conflicts are emitted as
unresolved research claims for human review.
"""
from __future__ import annotations

import hashlib
import re
from collections import defaultdict
from typing import Any

from .analysis import quality_flags, relationship_ranges
from .constants import (
    GENEALOGICAL_RELATION_TYPES,
    GENETIC_OBSERVATION_TYPES,
    RELATIONSHIP_DISCLAIMER,
)

RELATION_STYLES = {
    "biological": "solid",
    "adopted": "dashed",
    "foster": "dotted",
    "step": "dashdot",
    "jisi": "double",
    "lineage_designated": "double",
    "unknown": "dotted",
    "spouse": "thin_solid",
}


def _now() -> str:
    return "2026-12-28T00:00:00+00:00"


def _year(value: str) -> int | None:
    match = re.search(r"(?:1[0-9]{3}|20[0-9]{2})", value or "")
    return int(match.group(0)) if match else None


def _node(node_id: str, node_type: str, label: str, *, track: str = "genealogical", meta: dict[str, Any] | None = None) -> dict[str, Any]:
    return {"id": node_id, "type": node_type, "label": label, "track": track, "meta": meta or {}}


def _edge(
    edge_id: str,
    edge_type: str,
    source: str,
    target: str,
    label: str,
    *,
    track: str,
    style: str = "solid",
    status: str = "recorded",
    evidence_refs: list[str] | None = None,
    meta: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return {
        "id": edge_id,
        "type": edge_type,
        "from": source,
        "to": target,
        "label": label,
        "track": track,
        "line_style": style,
        "status": status,
        "evidence_refs": evidence_refs or [],
        "meta": meta or {},
    }


def build_evidence_network(atlas: dict[str, Any], dna_data: dict[str, Any] | None = None) -> dict[str, Any]:
    """Build a unified, ID-linked evidence graph from genealogy, DNA and archives."""
    dna = dna_data or {}
    nodes: dict[str, dict[str, Any]] = {}
    edges: list[dict[str, Any]] = []

    people = {str(p.get("id")): p for p in atlas.get("people", []) if isinstance(p, dict) and p.get("id")}
    families = [f for f in atlas.get("families", []) if isinstance(f, dict)]
    sources = {str(s.get("id")): s for s in atlas.get("sources", []) if isinstance(s, dict) and s.get("id")}

    for pid, person in people.items():
        nodes[f"person:{pid}"] = _node(
            f"person:{pid}",
            "Person",
            str(person.get("name", pid)),
            track="genealogical",
            meta={"living_status": person.get("living_status", "unknown"), "xref": person.get("xref", "")},
        )

    # Archive sources and places/migrations
    for sid, source in sources.items():
        nodes[f"source:{sid}"] = _node(f"source:{sid}", "ArchiveSource", str(source.get("title", sid)), track="archive", meta={"note": source.get("note", "")})
    for place in atlas.get("places", []) or []:
        if isinstance(place, dict) and place.get("id"):
            nodes[f"place:{place['id']}"] = _node(f"place:{place['id']}", "Place", str(place.get("title", place["id"])), track="archive")
    for mig in atlas.get("migrations", []) or []:
        if not isinstance(mig, dict) or not mig.get("id"):
            continue
        nid = f"event:{mig['id']}"
        nodes[nid] = _node(nid, "HistoricalEvent", str(mig.get("title", mig["id"])), track="archive", meta={"date": mig.get("date", ""), "type": "migration"})
        for pid in mig.get("personIds", []) or []:
            if f"person:{pid}" in nodes:
                edges.append(
                    _edge(
                        f"EVT-PERSON-{mig['id']}-{pid}",
                        "person_migration",
                        f"person:{pid}",
                        nid,
                        "迁徙记录",
                        track="archive",
                        style="solid",
                        evidence_refs=list(mig.get("sourceIds", []) or []),
                        meta={"from": mig.get("fromPlace", ""), "to": mig.get("toPlace", ""), "date": mig.get("date", "")},
                    )
                )

    genealogical_relationships: list[dict[str, Any]] = []
    # Family relationships: partners + children with original relation types preserved.
    for family in families:
        fid = str(family.get("id", ""))
        partners = [str(p) for p in family.get("partners", []) or []]
        for i in range(len(partners)):
            for j in range(i + 1, len(partners)):
                a, b = partners[i], partners[j]
                if f"person:{a}" in nodes and f"person:{b}" in nodes:
                    eid = f"GENE-SPOUSE-{fid}-{a}-{b}"
                    edges.append(
                        _edge(
                            eid,
                            "genealogical_relationship",
                            f"person:{a}",
                            f"person:{b}",
                            "配偶/伴侣记录",
                            track="genealogical",
                            style=RELATION_STYLES["spouse"],
                            evidence_refs=list(family.get("sourceIds", []) or []),
                            meta={"family_id": fid, "relation": "spouse"},
                        )
                    )
                    genealogical_relationships.append({"edge_id": eid, "person_a": a, "person_b": b, "relation": "spouse", "family_id": fid, "source_ids": list(family.get("sourceIds", []) or [])})
        for child in family.get("children", []) or []:
            cid = str(child.get("personId", ""))
            relation = str(child.get("relation", "unknown"))
            if relation not in GENEALOGICAL_RELATION_TYPES:
                relation = "unknown"
            for parent in partners:
                if f"person:{parent}" not in nodes or f"person:{cid}" not in nodes:
                    continue
                eid = f"GENE-PARENT-{fid}-{parent}-{cid}"
                edges.append(
                    _edge(
                        eid,
                        "genealogical_relationship",
                        f"person:{parent}",
                        f"person:{cid}",
                        f"家谱记录关系（{relation}）",
                        track="genealogical",
                        style=RELATION_STYLES[relation],
                        evidence_refs=list(child.get("sourceIds", []) or family.get("sourceIds", []) or []),
                        meta={"family_id": fid, "relation": relation, "note": child.get("note", "")},
                    )
                )
                genealogical_relationships.append(
                    {"edge_id": eid, "person_a": parent, "person_b": cid, "relation": relation, "family_id": fid, "source_ids": list(child.get("sourceIds", []) or [])}
                )

    # Person -> source archive links.
    for pid, person in people.items():
        for sid in person.get("sourceIds", []) or []:
            if f"source:{sid}" in nodes:
                edges.append(
                    _edge(
                        f"ARCH-PERSON-{pid}-{sid}",
                        "archive_support",
                        f"person:{pid}",
                        f"source:{sid}",
                        "人物档案来源",
                        track="archive",
                        style="solid",
                        evidence_refs=[sid],
                    )
                )
        for parentage in person.get("parentages", []) or []:
            for sid in parentage.get("sourceIds", []) or []:
                if f"source:{sid}" in nodes:
                    edges.append(
                        _edge(
                            f"ARCH-PARENTAGE-{pid}-{parentage.get('familyId', '')}-{sid}",
                            "archive_support",
                            f"person:{pid}",
                            f"source:{sid}",
                            "关系来源",
                            track="archive",
                            style="solid",
                            evidence_refs=[sid],
                        )
                    )

    genetic_observations: list[dict[str, Any]] = []
    # DNA profiles / matches / segments / clusters / triangulations / haplogroups.
    profiles = [p for p in dna.get("profiles", []) if isinstance(p, dict)]
    matches = [m for m in dna.get("matches", []) if isinstance(m, dict)]
    segments = [s for s in dna.get("segments", []) if isinstance(s, dict)]
    clusters = [c for c in dna.get("clusters", []) if isinstance(c, dict)]
    triangulations = [t for t in dna.get("triangulations", []) if isinstance(t, dict)]
    haplogroups = [h for h in dna.get("haplogroups", []) if isinstance(h, dict)]
    claims = [c for c in dna.get("claims", []) if isinstance(c, dict)]

    for profile in profiles:
        pid = str(profile.get("profile_id", ""))
        if not pid:
            continue
        nid = f"dna_profile:{pid}"
        nodes[nid] = _node(nid, "DNAProfile", str(profile.get("pseudonymous_kit_id", pid)), track="genetic", meta={"provider": profile.get("provider", ""), "test_type": profile.get("test_type", ""), "genome_build": profile.get("genome_build", "unknown")})
        owner = profile.get("owner_person_ref")
        if owner and f"person:{owner}" in nodes:
            edges.append(
                _edge(
                    f"DNA-OWNER-{pid}-{owner}",
                    "dna_profile_owner",
                    f"person:{owner}",
                    nid,
                    "测试档案所属人物（待核验）",
                    track="genetic",
                    style="dotted",
                    status="candidate",
                    evidence_refs=[pid],
                )
            )
            genetic_observations.append({"edge_id": f"DNA-OWNER-{pid}-{owner}", "type": "dna_profile_owner", "profile_id": pid, "person_ref": owner})

    for match in matches:
        mid = str(match.get("match_id", ""))
        if not mid:
            continue
        nid = f"dna_match:{mid}"
        nodes[nid] = _node(nid, "DNAMatch", str(match.get("display_alias") or match.get("external_match_id") or mid), track="genetic", meta={"total_shared_cm": match.get("total_shared_cm", 0), "segment_count": match.get("segment_count", 0), "largest_segment_cm": match.get("largest_segment_cm", 0), "provider_relationship_raw": match.get("provider_relationship_raw", "")})
        profile_id = str(match.get("profile_id", ""))
        if f"dna_profile:{profile_id}" in nodes:
            edges.append(
                _edge(
                    f"DNA-PROFILE-MATCH-{mid}",
                    "profile_match",
                    f"dna_profile:{profile_id}",
                    nid,
                    f"DNA 匹配 · {match.get('total_shared_cm', 0)} cM",
                    track="genetic",
                    style="dotted",
                    status="observed",
                    evidence_refs=[mid, profile_id],
                )
            )
        linked = match.get("linked_person_ref")
        if linked and f"person:{linked}" in nodes:
            edges.append(
                _edge(
                    f"DNA-MATCH-PERSON-{mid}-{linked}",
                    "candidate_biological_relationship",
                    f"dna_match:{mid}",
                    f"person:{linked}",
                    "匹配者关联人物（待核验）",
                    track="genetic",
                    style="dotted",
                    status="candidate",
                    evidence_refs=[mid],
                    meta={"total_shared_cm": match.get("total_shared_cm", 0)},
                )
            )
            genetic_observations.append({"edge_id": f"DNA-MATCH-PERSON-{mid}-{linked}", "type": "candidate_biological_relationship", "match_id": mid, "person_ref": linked, "total_shared_cm": match.get("total_shared_cm", 0)})

    for seg in segments:
        sid = str(seg.get("segment_id", ""))
        if not sid:
            continue
        nid = f"dna_segment:{sid}"
        nodes[nid] = _node(nid, "DNASegment", f"chr{seg.get('chromosome', '?')}:{seg.get('start_position', 0)}-{seg.get('end_position', 0)}", track="genetic", meta={"genome_build": seg.get("genome_build", "unknown"), "match_id": seg.get("match_id", "")})
        mid = str(seg.get("match_id", ""))
        if f"dna_match:{mid}" in nodes:
            edges.append(
                _edge(
                    f"DNA-MATCH-SEG-{sid}",
                    "shared_segment",
                    f"dna_match:{mid}",
                    nid,
                    f"共享片段 chr{seg.get('chromosome', '?')}",
                    track="genetic",
                    style="dotted",
                    status="observed",
                    evidence_refs=[sid, mid],
                    meta={"genome_build": seg.get("genome_build", "unknown")},
                )
            )
            genetic_observations.append({"edge_id": f"DNA-MATCH-SEG-{sid}", "type": "shared_segment", "segment_id": sid, "match_id": mid})

    for cluster in clusters:
        cid = str(cluster.get("cluster_id", ""))
        if not cid:
            continue
        nid = f"dna_cluster:{cid}"
        nodes[nid] = _node(nid, "DNACluster", str(cluster.get("candidate_branch_label") or cid), track="genetic", meta={"size": len(cluster.get("match_ids", []) or []), "algorithm": cluster.get("algorithm", "")})
        for mid in cluster.get("match_ids", []) or []:
            if f"dna_match:{mid}" in nodes:
                edges.append(
                    _edge(
                        f"DNA-CLUSTER-{cid}-{mid}",
                        "shared_match_cluster",
                        nid,
                        f"dna_match:{mid}",
                        "共享匹配聚类成员",
                        track="genetic",
                        style="dashed",
                        status="candidate",
                        evidence_refs=[cid, mid],
                    )
                )

    for tri in triangulations:
        tid = str(tri.get("triangulation_id", ""))
        if not tid:
            continue
        nid = f"dna_triangulation:{tid}"
        nodes[nid] = _node(nid, "DNATriangulation", tid, track="genetic", meta={"chromosome": tri.get("chromosome", ""), "genome_build": tri.get("genome_build", "unknown"), "overlap_bp": tri.get("overlap_bp", 0), "status": tri.get("status", "candidate")})
        for mid in tri.get("participants", []) or []:
            if f"dna_match:{mid}" in nodes:
                edges.append(
                    _edge(
                        f"DNA-TRI-{tid}-{mid}",
                        "triangulation_observation",
                        nid,
                        f"dna_match:{mid}",
                        "候选片段三角验证参与者",
                        track="genetic",
                        style="dashdot",
                        status="candidate",
                        evidence_refs=[tid, mid],
                    )
                )
                genetic_observations.append({"edge_id": f"DNA-TRI-{tid}-{mid}", "type": "triangulation_observation", "triangulation_id": tid, "match_id": mid})

    for obs in haplogroups:
        oid = str(obs.get("observation_id", ""))
        if not oid:
            continue
        nid = f"haplogroup:{oid}"
        lineage = obs.get("lineage_type", "")
        nodes[nid] = _node(nid, "HaplogroupObservation", f"{lineage} · {obs.get('haplogroup', '')}", track="genetic", meta=dict(obs))
        pid = str(obs.get("profile_id", ""))
        if f"dna_profile:{pid}" in nodes:
            edge_type = "y_dna_lineage_match" if lineage == "y_dna" else "mt_dna_lineage_match"
            edges.append(
                _edge(
                    f"DNA-HAPLO-{oid}",
                    edge_type,
                    f"dna_profile:{pid}",
                    nid,
                    f"{'父系' if lineage == 'y_dna' else '母系'}单倍群观察",
                    track="genetic",
                    style="dotted",
                    status="observed",
                    evidence_refs=[oid],
                )
            )
            genetic_observations.append({"edge_id": f"DNA-HAPLO-{oid}", "type": edge_type, "observation_id": oid, "profile_id": pid})

    for claim in claims:
        cid = str(claim.get("claim_id", ""))
        if not cid:
            continue
        nid = f"claim:{cid}"
        nodes[nid] = _node(nid, "ResearchClaim", str(claim.get("hypothesis", cid))[:80], track="ai_hypothesis" if claim.get("created_by", "").startswith("ai") else "claim", meta=dict(claim))
        for ref in claim.get("subject_refs", []) or []:
            for prefix in ("person:", "dna_match:", "dna_profile:", "source:"):
                if f"{prefix}{ref}" in nodes:
                    edges.append(
                        _edge(
                            f"CLAIM-SUBJ-{cid}-{prefix}{ref}",
                            "claim_subject",
                            nid,
                            f"{prefix}{ref}",
                            "研究命题涉及对象",
                            track="ai_hypothesis",
                            style="dashed",
                            status=claim.get("status", "unresolved"),
                            evidence_refs=list(claim.get("supporting_evidence", []) or []) + list(claim.get("opposing_evidence", []) or []),
                        )
                    )

    network = {
        "schema_version": "1.0",
        "nodes": list(nodes.values()),
        "edges": edges,
        "genealogical_relationships": genealogical_relationships,
        "genetic_observations": genetic_observations,
        "dual_track_note": (
            "GenealogicalRelationship 与 Biological/DNA Observation 保持双轨："
            "DNA 只能支持生物学亲缘研究命题，不能覆盖或自动改写家谱、法律、收养、继亲或嗣承关系。"
        ),
        "relationship_disclaimer": RELATIONSHIP_DISCLAIMER,
    }
    conflicts = detect_conflicts(network, atlas, dna)
    network["conflicts"] = conflicts
    for conflict in conflicts:
        cid = conflict["claim_id"]
        nid = f"claim:{cid}"
        if nid not in nodes:
            nodes[nid] = _node(nid, "ResearchClaim", conflict["hypothesis"][:80], track="conflict", meta=conflict)
            edges.append(
                _edge(
                    f"CONFLICT-ROOT-{cid}",
                    "conflict_flag",
                    nid,
                    "person:" + (conflict["subject_refs"][0] if conflict["subject_refs"] else ""),
                    "待研究冲突",
                    track="conflict",
                    style="wavy",
                    status="unresolved",
                    evidence_refs=conflict["subject_refs"],
                )
            )
    network["nodes"] = list(nodes.values())
    network["edges"] = edges
    return network


def _ancestors_and_parents(atlas: dict[str, Any]) -> tuple[dict[str, set[str]], dict[str, set[str]]]:
    """Return (parents_by_child, children_by_parent)."""
    parents: dict[str, set[str]] = defaultdict(set)
    children: dict[str, set[str]] = defaultdict(set)
    for family in atlas.get("families", []) or []:
        if not isinstance(family, dict):
            continue
        partners = [str(p) for p in family.get("partners", []) or []]
        for child in family.get("children", []) or []:
            cid = str(child.get("personId", ""))
            if not cid:
                continue
            for parent in partners:
                parents[cid].add(parent)
                children[parent].add(cid)
    return parents, children


def _genealogical_relation_between(atlas: dict[str, Any], a: str, b: str) -> str:
    parents, children = _ancestors_and_parents(atlas)
    if a in parents.get(b, set()) or b in parents.get(a, set()):
        return "parent_child"
    shared = parents.get(a, set()) & parents.get(b, set())
    if shared:
        if len(shared) >= 2:
            return "full_sibling"
        return "half_sibling"
    # grandparents
    grandparents_a = {gp for p in parents.get(a, set()) for gp in parents.get(p, set())}
    grandparents_b = {gp for p in parents.get(b, set()) for gp in parents.get(p, set())}
    if grandparents_a & grandparents_b:
        return "first_cousin_or_avuncular"

    def _ancestors(person: str, depth: int = 4) -> set[str]:
        seen: set[str] = set()
        frontier = {person}
        for _ in range(depth):
            nxt: set[str] = set()
            for p in frontier:
                nxt |= parents.get(p, set())
            nxt -= seen
            seen |= nxt
            frontier = nxt
            if not frontier:
                break
        return seen

    if _ancestors(a) & _ancestors(b):
        return "first_cousin_or_avuncular"
    return "related_or_unknown"


def detect_conflicts(network: dict[str, Any], atlas: dict[str, Any], dna_data: dict[str, Any]) -> list[dict[str, Any]]:
    """Detect conflicts/risks and emit unresolved research claims (never edits)."""
    conflicts: list[dict[str, Any]] = []
    created_at = _now()
    people = {str(p.get("id")): p for p in atlas.get("people", []) if isinstance(p, dict) and p.get("id")}
    matches = [m for m in dna_data.get("matches", []) if isinstance(m, dict)]
    profiles = {str(p.get("profile_id")): p for p in dna_data.get("profiles", []) if isinstance(p, dict)}
    segments = [s for s in dna_data.get("segments", []) if isinstance(s, dict)]

    def add(claim_id: str, subjects: list[str], hypothesis: str, support: list[str], oppose: list[str], notes: str = "") -> None:
        conflicts.append(
            {
                "claim_id": claim_id,
                "claim_type": "conflict",
                "subject_refs": subjects,
                "hypothesis": hypothesis,
                "supporting_evidence": support,
                "opposing_evidence": oppose,
                "status": "unresolved",
                "gps_status": "unresolved",
                "created_by": "deterministic_conflict_detector",
                "reviewed_by": "",
                "notes": notes or "自动识别的冲突/风险，仅作为待研究命题，不修改家谱关系。",
                "created_at": created_at,
            }
        )

    # 1. DNA match cM range vs recorded genealogical relation for linked people.
    for m in matches:
        linked = m.get("linked_person_ref")
        profile = profiles.get(str(m.get("profile_id", "")), {})
        owner = profile.get("owner_person_ref")
        if not linked or not owner or linked not in people or owner not in people:
            continue
        relation = _genealogical_relation_between(atlas, str(owner), str(linked))
        ranges = relationship_ranges(float(m.get("total_shared_cm", 0)))
        candidate_rels = {c["relationship"] for c in ranges["candidates"]}
        expected_map = {
            "parent_child": {"parent_child"},
            "full_sibling": {"full_sibling"},
            "half_sibling": {"half_sibling"},
            "first_cousin_or_avuncular": {"first_cousin", "avuncular", "first_cousin_once_removed", "half_first_cousin"},
        }
        if relation in expected_map and not (expected_map[relation] & candidate_rels):
            add(
                f"CONF-DNA-GENE-{m.get('match_id')}",
                [str(m.get("match_id")), str(owner), str(linked)],
                f"DNA 共享 {m.get('total_shared_cm')} cM 与家谱记录的「{relation}」关系不一致，需要人工核查是否为同一人、关系类型或数据错误。",
                [f"dna_match:{m.get('match_id')}", f"profile:{m.get('profile_id')}"],
                [f"genealogical_relation:{owner}->{linked}:{relation}"],
            )
        elif relation == "related_or_unknown" and float(m.get("total_shared_cm", 0)) >= 400:
            add(
                f"CONF-DNA-UNLINKED-{m.get('match_id')}",
                [str(m.get("match_id")), str(owner), str(linked)],
                "高共享 cM 的匹配者已关联人物，但家谱中未发现对应关系路径，需检查关联是否正确或补充档案。",
                [f"dna_match:{m.get('match_id')}"],
                [f"genealogy:no_path_between:{owner}:{linked}"],
            )

    # 2. Chronology / age plausibility for parent-child edges.
    for edge in network.get("genealogical_relationships", []):
        if edge.get("relation") == "spouse":
            continue
        pa = people.get(edge.get("person_a", ""))
        ch = people.get(edge.get("person_b", ""))
        if not pa or not ch:
            continue
        pa_birth = next((_year(e.get("date", "")) for e in pa.get("events", []) if e.get("type") == "birth"), None)
        ch_birth = next((_year(e.get("date", "")) for e in ch.get("events", []) if e.get("type") == "birth"), None)
        if pa_birth and ch_birth:
            gap = ch_birth - pa_birth
            if gap < 12 or gap > 70:
                add(
                    f"CONF-AGE-{edge.get('edge_id')}",
                    [str(pa.get("id")), str(ch.get("id"))],
                    f"亲代与子代出生年相差 {gap} 年，超出常见可生育年龄范围，需要核查日期或关系记录。",
                    [f"genealogical_edge:{edge.get('edge_id')}"],
                    [f"birth_years:{pa_birth}:{ch_birth}"],
                )

    # 3. Migration chronology vs person lifespan.
    for mig in atlas.get("migrations", []) or []:
        if not isinstance(mig, dict):
            continue
        my = _year(mig.get("date", ""))
        if not my:
            continue
        for pid in mig.get("personIds", []) or []:
            person = people.get(str(pid))
            if not person:
                continue
            birth = next((_year(e.get("date", "")) for e in person.get("events", []) if e.get("type") == "birth"), None)
            death = next((_year(e.get("date", "")) for e in person.get("events", []) if e.get("type") == "death"), None)
            if (birth and my < birth) or (death and my > death + 1):
                add(
                    f"CONF-MIG-{mig.get('id')}-{pid}",
                    [str(pid), str(mig.get("id"))],
                    "迁徙记录年代与人物生卒年代冲突，需要核对日期原文。",
                    [f"migration:{mig.get('id')}"],
                    [f"person_lifespan:{pid}:{birth or '?'}-{death or '?'}"],
                )

    # 4. Duplicate archive sources (possible same origin).
    title_groups: dict[str, list[str]] = defaultdict(list)
    for source in atlas.get("sources", []) or []:
        if isinstance(source, dict) and source.get("title"):
            title_groups[str(source["title"]).strip()].append(str(source.get("id", "")))
    for title, ids in title_groups.items():
        if len(ids) > 1:
            add(
                f"CONF-SRC-DUP-{hashlib.sha256(title.encode('utf-8')).hexdigest()[:8]}",
                ids,
                f"来源「{title}」存在 {len(ids)} 条同名记录，可能同源；不能重复计为独立来源。",
                [f"source:{sid}" for sid in ids],
                [],
            )

    # 5. Endogamy / pedigree collapse / segment build flags from deterministic quality checks.
    from .models import DNAMatch as _DNAMatch, DNASegment as _DNASegment

    model_matches = []
    for m in matches:
        try:
            model_matches.append(_DNAMatch.from_dict(m))
        except Exception:
            continue
    model_segments = []
    for s in segments:
        try:
            model_segments.append(_DNASegment.from_dict(s))
        except Exception:
            continue
    flags = quality_flags(model_matches, model_segments, dna_data.get("shared_matches"), [], network.get("genealogical_relationships"))
    for flag in flags:
        if flag["code"] in {
            "mixed_genome_builds",
            "unknown_genome_build",
            "duplicate_segments",
            "orphan_segments",
            "endogamy_or_pedigree_collapse_suspected",
            "multiple_genealogical_paths",
            "pedigree_collapse_suspected",
        }:
            add(
                f"CONF-QA-{flag['code'].upper()}",
                list(flag.get("refs", []) or [])[:5] or ["dna_dataset"],
                flag["message"],
                [],
                list(flag.get("refs", []) or [])[:5],
                notes=f"quality_flag:{flag['code']} ({flag['severity']})",
            )

    # 6. Cluster with >=3 matches but no triangulation data.
    tri_participants = {tuple(sorted(t.get("participants", []) or [])) for t in dna_data.get("triangulations", []) or [] if isinstance(t, dict)}
    for cluster in dna_data.get("clusters", []) or []:
        if not isinstance(cluster, dict):
            continue
        mids = cluster.get("match_ids", []) or []
        if len(mids) >= 3:
            covered = any(set(t) & set(mids) for t in tri_participants)
            if not covered:
                add(
                    f"CONF-CLUSTER-NOTRI-{cluster.get('cluster_id')}",
                    [str(cluster.get("cluster_id"))] + [str(x) for x in mids[:4]],
                    "该共享匹配聚类有 3 个以上匹配者，但缺少有效片段三角验证；共享匹配聚类不等于三角验证。",
                    [f"cluster:{cluster.get('cluster_id')}"],
                    ["no_segment_triangulation"],
                )
    return conflicts


def relationship_evidence_detail(network: dict[str, Any], edge_id: str) -> dict[str, Any] | None:
    edge = next((e for e in network.get("edges", []) if e.get("id") == edge_id), None)
    if not edge:
        return None
    node_map = {n["id"]: n for n in network.get("nodes", [])}
    related_claims = [
        c
        for c in (network.get("conflicts", []) + [n.get("meta", {}) for n in network.get("nodes", []) if n.get("type") == "ResearchClaim"])
        if isinstance(c, dict) and (set(c.get("subject_refs", []) or []) & {edge["from"].split(":", 1)[-1], edge["to"].split(":", 1)[-1]})
    ]
    return {
        "edge": edge,
        "from_node": node_map.get(edge["from"]),
        "to_node": node_map.get(edge["to"]),
        "evidence_refs": edge.get("evidence_refs", []),
        "related_claims": related_claims,
        "dual_track": "genealogical" if edge.get("track") == "genealogical" else "genetic/archive/claim",
        "disclaimer": RELATIONSHIP_DISCLAIMER,
    }


def generate_evidence_report(network: dict[str, Any], title: str = "uRoot 联合证据研究报告") -> str:
    """Generate a markdown report separating facts, observations, hypotheses and unknown/conflicts."""
    nodes = network.get("nodes", [])
    edges = network.get("edges", [])
    conflicts = network.get("conflicts", [])
    count = defaultdict(int)
    for n in nodes:
        count[n.get("type", "?")] += 1
    lines: list[str] = []
    lines.append(f"# {title}")
    lines.append("")
    lines.append("> 本报告由确定性证据网络生成，严格区分：档案/家谱记录、DNA 观察、研究假说与未解决冲突。所有结论均附 ID，可回到原始来源；不自动写入正式家谱。")
    lines.append("")
    lines.append("## 1. 已记录的档案与家谱事实（来源记录，不等于已证结论）")
    for edge in edges:
        if edge.get("track") == "genealogical" and edge.get("type") == "genealogical_relationship":
            lines.append(f"- `{edge['id']}` {edge['from']} → {edge['to']}：{edge['label']}（来源：{', '.join(edge.get('evidence_refs', [])) or '未附来源'}）")
    archive_edges = [e for e in edges if e.get("track") == "archive"]
    if not archive_edges:
        lines.append("- 暂无档案来源关联。")
    for edge in archive_edges[:20]:
        lines.append(f"- `{edge['id']}` {edge['from']} → {edge['to']}：{edge['label']}（来源：{', '.join(edge.get('evidence_refs', [])) or '—'}）")
    lines.append("")
    lines.append("## 2. DNA 观察（仅遗传观察，不自动改写关系）")
    genetic_edges = [e for e in edges if e.get("track") == "genetic"]
    if not genetic_edges:
        lines.append("- 尚未导入 DNA 数据。")
    for edge in genetic_edges[:30]:
        lines.append(f"- `{edge['id']}` {edge['label']}（{edge['type']}，状态：{edge['status']}）")
    lines.append("")
    lines.append("## 3. 研究假说（待人工复核）")
    claim_nodes = [n for n in nodes if n.get("type") == "ResearchClaim" and n.get("track") != "conflict"]
    if not claim_nodes:
        lines.append("- 暂无研究假说。")
    for n in claim_nodes[:30]:
        meta = n.get("meta", {})
        lines.append(f"- `{n['id']}` {meta.get('hypothesis', n['label'])}（GPS：{meta.get('gps_status', 'unresolved')}；审核：{meta.get('reviewed_by') or '未审核'}）")
    lines.append("")
    lines.append("## 4. 冲突与未知事项（必须人工调查）")
    if not conflicts:
        lines.append("- 当前未发现确定性冲突；这不等于所有关系已证实。")
    for c in conflicts:
        lines.append(f"- `{c['claim_id']}` {c['hypothesis']}（涉及：{', '.join(c.get('subject_refs', []))}）")
    lines.append("")
    lines.append("## 5. 数据统计与边界")
    lines.append(f"- 节点：{dict(sorted(count.items()))}")
    lines.append(f"- 关系边：{len(edges)}；冲突/风险命题：{len(conflicts)}")
    lines.append(f"- {RELATIONSHIP_DISCLAIMER}")
    lines.append("- 本报告不提供医疗诊断、疾病风险预测、健康筛查或执法取证结论。")
    lines.append("")
    return "\n".join(lines)

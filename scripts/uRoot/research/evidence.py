"""GPS Evidence Engine and source independence analysis.

Ratings are computed per Claim or per RelationshipClaim — never an overall score
for a person. A caller-supplied ``requested_status`` is recorded for transparency
but never overrides the computed rating.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any

from .constants import (
    DIRECTNESS_TYPES,
    GPS_STATUSES,
    INFORMATION_TYPES,
    ORIGINALITY_TYPES,
    ORIGINAL_BACKED_ORIGINALITY,
    RESEARCH_VERSION,
    SOURCE_FIELDS,
    VERIFICATION_STATUSES,
)


class SourceValidationError(ValueError):
    pass


def normalize_source(record: dict[str, Any]) -> dict[str, Any]:
    """Validate and normalize a source record to the 12-field blueprint contract."""
    if not isinstance(record, dict):
        raise SourceValidationError("source record must be a mapping")
    if not record.get("source_id"):
        raise SourceValidationError("source_id is required")
    out = {k: record.get(k) for k in SOURCE_FIELDS}
    out["source_id"] = str(out["source_id"])
    out["artifact_id"] = out.get("artifact_id") or f"ART-{out['source_id']}"
    out["originality"] = out.get("originality") if out.get("originality") in ORIGINALITY_TYPES else "unknown"
    out["information_type"] = out.get("information_type") if out.get("information_type") in INFORMATION_TYPES else "unknown"
    out["directness"] = out.get("directness") if out.get("directness") in DIRECTNESS_TYPES else "unknown"
    out["informant"] = out.get("informant")
    out["independence_group"] = str(out.get("independence_group") or f"GROUP-{out['source_id']}")
    out["locator"] = out.get("locator")
    out["repository"] = out.get("repository")
    out["sha256"] = out.get("sha256")
    out["transcription_status"] = out.get("transcription_status") or "not_applicable"
    out["verification_status"] = (
        out.get("verification_status") if out.get("verification_status") in VERIFICATION_STATUSES else "unverified"
    )
    out["derived_from"] = list(record.get("derived_from") or [])
    out["citation"] = record.get("citation") or ""
    if record.get("source_kind") or record.get("provenance_kind"):
        out["source_kind"] = record.get("source_kind") or record.get("provenance_kind")
    return out


def build_independence_map(sources: list[dict[str, Any]]) -> dict[str, Any]:
    """Group sources by independence_group, derived_from lineage and identical sha256.

    Uses a union-find over all source IDs; identical binary hashes or shared
    independence_group or explicit derivation ancestry collapse to one independent root.
    Cycles in ``derived_from`` are reported and conservatively collapsed into one group.
    """
    norm = [normalize_source(s) for s in sources]
    by_id = {s["source_id"]: s for s in norm}
    parent = {s["source_id"]: s["source_id"] for s in norm}

    def find(x: str) -> str:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: str, b: str) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            if ra < rb:
                parent[rb] = ra
            else:
                parent[ra] = rb

    # 1. Explicit independence_group (non-empty group IDs group derivative renderings).
    group_first: dict[str, str] = {}
    for s in norm:
        grp = s["independence_group"]
        if grp in group_first:
            union(group_first[grp], s["source_id"])
        else:
            group_first[grp] = s["source_id"]

    # 2. Exact same artifact hash = same underlying copy, never an independent witness.
    sha_first: dict[str, str] = {}
    for s in norm:
        if s["sha256"]:
            if s["sha256"] in sha_first:
                union(sha_first[s["sha256"]], s["source_id"])
            else:
                sha_first[s["sha256"]] = s["source_id"]

    # 3. derived_from chain (links to source_id or artifact_id).
    art_to_sources: dict[str, list[str]] = defaultdict(list)
    for s in norm:
        art_to_sources[s["artifact_id"]].append(s["source_id"])

    edges: dict[str, set[str]] = defaultdict(set)
    for s in norm:
        for dep in s["derived_from"]:
            targets = []
            if dep in by_id:
                targets = [dep]
            elif dep in art_to_sources:
                targets = art_to_sources[dep]
            for t in targets:
                if t != s["source_id"]:
                    edges[s["source_id"]].add(t)
                    union(s["source_id"], t)

    # Cycle detection on the derivation graph.
    cycles: list[list[str]] = []
    state: dict[str, int] = {}
    stack: list[str] = []

    def dfs(node: str) -> None:
        state[node] = 1
        stack.append(node)
        for nxt in sorted(edges.get(node, ())):
            if state.get(nxt, 0) == 0:
                dfs(nxt)
            elif state.get(nxt) == 1 and nxt in stack:
                cyc = stack[stack.index(nxt):]
                if cyc not in cycles:
                    cycles.append(cyc)
        stack.pop()
        state[node] = 2

    for sid in sorted(by_id):
        if state.get(sid, 0) == 0:
            dfs(sid)

    roots: dict[str, str] = {}
    groups: dict[str, list[str]] = defaultdict(list)
    for sid in sorted(by_id):
        r = find(sid)
        roots[sid] = r
        groups[r].append(sid)
    grouped = [sorted(v) for k, v in sorted(groups.items())]
    return {
        "roots": roots,
        "groups": grouped,
        "group_count": len(grouped),
        "cycles": cycles,
        "sources": {s["source_id"]: s for s in norm},
    }


def source_ids_for(source_map: dict[str, dict], refs: list[str]) -> list[str]:
    """Resolve source IDs or artifact IDs to canonical source IDs."""
    art_map: dict[str, str] = {}
    for sid, s in source_map.items():
        art_map.setdefault(s["artifact_id"], sid)
    out: list[str] = []
    for r in refs or []:
        if r in source_map:
            out.append(r)
        elif r in art_map:
            out.append(art_map[r])
    return sorted(set(out))


def _citation_list(claim: dict[str, Any]) -> list[dict[str, Any]]:
    cits = claim.get("citations")
    if isinstance(cits, list):
        return [c for c in cits if isinstance(c, dict)]
    return []


def evaluate_claim(claim: dict[str, Any], sources: list[dict[str, Any]], *, claim_kind: str = "claim") -> dict[str, Any]:
    """Evaluate one Claim or RelationshipClaim against GPS five elements.

    Returns status in Proven/Probable/Possible/Unresolved/Disproven (lower-case keys).
    """
    imap = build_independence_map(sources)
    smap = imap["sources"]
    cid = claim.get("claim_id") or claim.get("relationship_id") or claim.get("id") or "<unlabeled>"
    cited_raw = list(claim.get("source_ids") or [])
    cited_ids = source_ids_for(smap, cited_raw)
    unknown_refs = sorted(set(r for r in cited_raw if r not in cited_ids and not any(
        smap[sid]["artifact_id"] == r for sid in cited_ids
    )))
    # Also catch refs that are artifact IDs matching a source's artifact_id.
    for r in cited_raw:
        if r not in cited_ids and not any(smap[sid]["artifact_id"] == r for sid in smap):
            if r not in unknown_refs:
                unknown_refs.append(r)

    cits = _citation_list(claim)
    cit_by_source: dict[str, list[dict]] = defaultdict(list)
    for c in cits:
        sids = []
        if c.get("source_id") in smap:
            sids.append(c["source_id"])
        elif c.get("source_id"):
            for sid, s in smap.items():
                if s["artifact_id"] == c.get("source_id"):
                    sids.append(sid)
        for sid in sids:
            cit_by_source[sid].append(c)

    missing_locator = []
    missing_citation = []
    unverified_sources = []
    for sid in cited_ids:
        s = smap[sid]
        clist = cit_by_source.get(sid, [])
        has_loc = bool(s.get("locator")) or any(str(c.get("locator") or "").strip() for c in clist)
        if not has_loc:
            missing_locator.append(sid)
        has_text = any(
            str(c.get("citation") or c.get("quotation") or c.get("source_citation") or s.get("citation") or "").strip()
            for c in clist
        ) or bool(str(s.get("citation") or "").strip())
        if not clist or not has_text:
            missing_citation.append(sid)
        if s.get("verification_status") != "verified":
            unverified_sources.append(sid)

    indep_roots = sorted({imap["roots"][sid] for sid in cited_ids}) if cited_ids else []
    indep_count = len(indep_roots)

    # Coverage of reasonably exhaustive search (element 1).
    coverage = claim.get("search_coverage") or {}
    search_log = claim.get("search_log") or coverage.get("search_log") or []
    repos_from_log = []
    scopes_from_log = set()
    for entry in search_log:
        if isinstance(entry, dict) and entry.get("repository") and entry.get("scope"):
            repos_from_log.append(entry["repository"])
            scopes_from_log.add(str(entry["scope"]))
    declared_repos = coverage.get("repositories_searched") or []
    named_declared = []
    for item in declared_repos:
        if isinstance(item, dict) and item.get("name") and item.get("scope"):
            named_declared.append(item["name"])
        elif isinstance(item, str) and item.strip():
            named_declared.append(item.strip())
    coverage_status = coverage.get("status")
    exhaustive_ok = (
        coverage_status == "reasonably_exhaustive"
        and (len(set(named_declared)) >= 1 or len(set(repos_from_log)) >= 2)
    ) or (coverage_status != "limited" and len(set(repos_from_log)) >= 2 and len(scopes_from_log) >= 2)
    exhaustive_detail = (
        f"声明检索范围={coverage_status or '未声明'}，具名馆藏/检索范围 {sorted(set(named_declared) | set(repos_from_log))}"
    )

    # Element 2: complete citations (and source verification + locator).
    complete_citations = bool(cited_ids) and not missing_locator and not missing_citation and not unverified_sources and not unknown_refs
    cit_reasons = []
    if not cited_ids:
        cit_reasons.append("无有效来源")
    if missing_citation:
        cit_reasons.append(f"缺引用文本: {missing_citation}")
    if missing_locator:
        cit_reasons.append(f"缺精确页/卷/定位 locator: {missing_locator}")
    if unverified_sources:
        cit_reasons.append(f"来源未完成核验: {unverified_sources}")
    if unknown_refs:
        cit_reasons.append(f"引用来源不在证据库（疑似不存在）: {unknown_refs}")

    # Element 3: analysis & correlation across independent sources.
    analysis_note = str(claim.get("analysis_note") or claim.get("analysis") or "").strip()
    analysis_ok = len(analysis_note) >= 20 and indep_count >= 2
    analysis_detail = f"analysis_note 长度={len(analysis_note)}（要求>=20），独立来源组={indep_count}（要求>=2）"

    # Element 4: resolution of conflicts (and Red Team / contradictory records).
    conflicts = claim.get("conflicts") or []
    unresolved_conflicts = []
    for cf in conflicts:
        if isinstance(cf, dict):
            disp = cf.get("disposition") or cf.get("status") or "open"
            if disp not in ("resolved", "explained"):
                unresolved_conflicts.append(cf.get("conflict_id") or str(cf)[:40])
        else:
            unresolved_conflicts.append(str(cf)[:40])
    red = claim.get("red_team") or {}
    red_assess = red.get("assessment") if isinstance(red, dict) else None
    conflict_ok = not unresolved_conflicts and red_assess not in ("disproved", "downgrade_recommended")

    # Element 5: sound conclusion (well-formed claim, no unknown refs, not contradicted).
    subj = claim.get("subject_id") or claim.get("from_person")
    pred = claim.get("predicate")
    val = claim.get("value", claim.get("to_person"))
    sound_ok = bool(subj and pred and (val is not None and val != "")) and not unknown_refs
    if claim_kind == "relationship" or claim.get("claim_type") == "relationship":
        sound_ok = sound_ok and claim.get("to_person") is not None and claim.get("from_person") is not None and bool(claim.get("relation_type"))

    # Disproven requires AFFIRMATIVE counter-evidence, never absence of records.
    disproven_by = claim.get("disproven_by") or []
    explicit_disproven = claim.get("conflict_disposition") == "disproved" or (
        red_assess == "disproved" and isinstance(red.get("counter_evidence"), list) and len(red["counter_evidence"]) > 0
    )
    if disproven_by:
        disproven_ok = True
    else:
        disproven_ok = bool(explicit_disproven)
    # Guard: an assertion of disproof that cites only missing/unfound records is rejected.
    basis = str(claim.get("disproven_basis") or "")
    if claim.get("disproven_only_from_missing_records") or "仅因未查到" in basis or "absence_only" in basis:
        disproven_ok = False

    elements = {
        "reasonably_exhaustive": {"passed": exhaustive_ok, "detail": exhaustive_detail},
        "complete_citations": {"passed": complete_citations, "detail": "; ".join(cit_reasons) or "引用与 locator 完整，来源均已核验"},
        "analysis_correlation": {"passed": analysis_ok, "detail": analysis_detail},
        "conflict_resolution": {
            "passed": conflict_ok,
            "detail": ("未解决冲突: " + ", ".join(unresolved_conflicts)) if unresolved_conflicts else (
                f"红队评估={red_assess}" if red_assess and red_assess != "supported" else "无未决冲突"
            ),
        },
        "sound_conclusion": {"passed": sound_ok, "detail": "主体/谓词/值与关系类型完整" if sound_ok else "命题结构不完整或引用未知来源"},
    }

    reasons: list[str] = []
    # Proven also requires at least one original/image-of-original source (index-only never Proven).
    has_original_backing = any(
        smap[sid]["originality"] in ORIGINAL_BACKED_ORIGINALITY and smap[sid]["verification_status"] == "verified"
        for sid in cited_ids
    )
    index_only = bool(cited_ids) and all(smap[sid]["originality"] in ("index", "transcript") for sid in cited_ids)
    if index_only and not has_original_backing:
        elements["sound_conclusion"]["detail"] += "；仅索引/转录而无原件或原件影像支撑，封顶 Possible"

    if disproven_ok and sound_ok:
        status = "disproven"
        reasons.append("存在明确反证或已核验的直接矛盾证据，支持 Disproven")
    elif all(v["passed"] for v in elements.values()) and has_original_backing:
        status = "proven"
        reasons.append("GPS 五要素全部满足且有原件/原件影像支撑，评为 Proven")
    else:
        if not all(v["passed"] for v in elements.values()):
            failed = [k for k, v in elements.items() if not v["passed"]]
            reasons.append(f"未满足 Proven 要素: {', '.join(failed)}")
        if not has_original_backing and cited_ids:
            reasons.append("缺已核验原件/影像证据支撑")
        if red_assess == "downgrade_recommended":
            status = "unresolved" if (unresolved_conflicts or not complete_citations) else "possible"
            reasons.append("红队建议降级，封顶不超过 Possible")
        elif not sound_ok or unknown_refs:
            status = "unresolved"
        elif complete_citations and indep_count >= 2 and not index_only:
            # Probable: verified citations and >=2 independent witnesses, but coverage/analysis/conflict gap remains.
            if len(analysis_note) >= 10 and not disproven_ok:
                status = "probable"
                reasons.append("具备完整引用与至少两组独立来源，但穷尽检索/分析/冲突处理尚未全部闭合，评 Probable")
            else:
                status = "possible"
        elif cited_ids and indep_count >= 1 and any(
            (s.get("locator") or cit_by_source.get(sid)) for sid in cited_ids for s in [smap[sid]]
        ):
            status = "possible"
            reasons.append("有具定位的线索但独立来源或验证不足，封顶 Possible")
        else:
            status = "unresolved"
            reasons.append("缺可核验来源与定位，评 Unresolved")
        if index_only and status in ("probable", "proven"):
            status = "possible"
            reasons.append("纯索引/转录不得直接作 Proven/Probable 依据，降为 Possible")

    return {
        "claim_id": str(cid),
        "kind": "relationship" if (claim_kind == "relationship" or claim.get("claim_type") == "relationship") else "claim",
        "status": status,
        "gps_elements": elements,
        "independence_roots": indep_roots,
        "independent_count": indep_count,
        "source_ids": cited_ids,
        "index_only": index_only,
        "requested_status": claim.get("requested_status"),
        "requested_status_ignored": claim.get("requested_status") is not None and claim.get("requested_status") != status,
        "reasons": reasons,
        "engine_version": RESEARCH_VERSION,
    }


def evaluate_relationship(rel: dict[str, Any], sources: list[dict[str, Any]]) -> dict[str, Any]:
    """Rate a relationship claim; non-biological types are never converted to biological."""
    merged = dict(rel)
    merged["claim_type"] = "relationship"
    merged.setdefault("predicate", "family_relation")
    if merged.get("from_person") is not None:
        merged.setdefault("subject_id", merged["from_person"])
    if merged.get("to_person") is not None:
        merged.setdefault("value", merged["to_person"])
    if not merged.get("analysis_note") and merged.get("analysis"):
        merged["analysis_note"] = merged["analysis"]
    res = evaluate_claim(merged, sources, claim_kind="relationship")
    rtype = rel.get("relation_type") or "unknown"
    res["relation_type"] = rtype
    res["non_biological"] = rtype not in ("biological", "unknown")
    if rtype == "biological" and rel.get("explicit_biological_evidence") is False and res["status"] == "proven":
        res["status"] = "possible"
        res["reasons"].append("生物亲生关系无直接证据，降级为 Possible")
    return res


def audit_evidence(claims: list[dict[str, Any]], relationships: list[dict[str, Any]], sources: list[dict[str, Any]]) -> dict[str, Any]:
    """Audit a collection of claims/relationships and return ratings + warnings."""
    imap = build_independence_map(sources)
    cres = [evaluate_claim(c, sources) for c in claims]
    rres = [evaluate_relationship(r, sources) for r in relationships]
    counts = Counter(r["status"] for r in cres + rres)
    warnings: list[str] = []
    if imap["cycles"]:
        warnings.append(f"检测到 derived_from 循环依赖（已保守并组）: {imap['cycles']}")
    # Detect duplicate citations claiming independent status while sharing independence_group.
    for item, raw in zip(cres + rres, list(claims) + list(relationships)):
        if raw.get("asserted_independent_count") is not None and raw["asserted_independent_count"] != item["independent_count"]:
            warnings.append(f"{item['claim_id']}: 声称独立来源数 {raw['asserted_independent_count']} 与实际 {item['independent_count']} 不符")
    return {
        "engine_version": RESEARCH_VERSION,
        "independence": {"groups": imap["groups"], "group_count": imap["group_count"], "cycles": imap["cycles"]},
        "claim_ratings": cres,
        "relationship_ratings": rres,
        "status_counts": {k: counts.get(k, 0) for k in GPS_STATUSES},
        "warnings": warnings,
        "ok": not imap["cycles"],
    }

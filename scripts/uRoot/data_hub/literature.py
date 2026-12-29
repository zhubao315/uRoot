"""Literature discovery, deduplication, quality grading and Obsidian export.

No network call happens by default.  ``build_query_plan`` produces an offline,
auditable plan; real connectors require explicit ``allow_network=True`` and a
registered API key supplied by the caller (never hard-coded or committed).
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any, Iterable

from ..frontmatter import dump_frontmatter
from .constants import (
    DISCOVERY_QUERIES,
    LITERATURE_QUALITY_LEVELS,
    LITERATURE_TOPICS,
    OFFLINE_SIMULATION_LABEL,
)


def normalize_doi(doi: str | None) -> str:
    if not doi:
        return ""
    d = str(doi).strip().lower()
    d = re.sub(r"^https?://(dx\.)?doi\.org/", "", d)
    d = re.sub(r"^doi:\s*", "", d)
    return d.strip()


def dedupe_literature(records: Iterable[dict[str, Any]]) -> dict[str, Any]:
    """Dedupe by DOI, PMID, PMCID, then title+year; keep first, report duplicates."""
    seen_doi: dict[str, str] = {}
    seen_pmid: dict[str, str] = {}
    seen_pmcid: dict[str, str] = {}
    seen_title: dict[str, str] = {}
    unique: list[dict[str, Any]] = []
    duplicates: list[dict[str, str]] = []
    for rec in records:
        doi = normalize_doi(rec.get("doi"))
        pmid = str(rec.get("pmid") or "").strip()
        pmcid = str(rec.get("pmcid") or "").strip().upper()
        title = re.sub(r"\s+", " ", str(rec.get("title") or "").strip().lower())
        year = str(rec.get("publication_date") or "")[:4]
        key = str(rec.get("literature_id") or rec.get("id") or title)
        dup_reason = None
        if doi and doi in seen_doi:
            dup_reason = f"doi:{doi} (first={seen_doi[doi]})"
        elif pmid and pmid in seen_pmid:
            dup_reason = f"pmid:{pmid} (first={seen_pmid[pmid]})"
        elif pmcid and pmcid in seen_pmcid:
            dup_reason = f"pmcid:{pmcid} (first={seen_pmcid[pmcid]})"
        elif title and year and f"{title}|{year}" in seen_title:
            dup_reason = f"title_year:{title}|{year} (first={seen_title[f'{title}|{year}']})"
        if dup_reason:
            duplicates.append({"id": key, "reason": dup_reason})
            continue
        if doi:
            seen_doi[doi] = key
        if pmid:
            seen_pmid[pmid] = key
        if pmcid:
            seen_pmcid[pmcid] = key
        if title and year:
            seen_title[f"{title}|{year}"] = key
        unique.append(rec)
    return {"unique": unique, "duplicates": duplicates, "unique_count": len(unique), "duplicate_count": len(duplicates)}


def classify_quality_level(entry: dict[str, Any]) -> str:
    raw = str(entry.get("quality_level") or "").strip()
    if raw in LITERATURE_QUALITY_LEVELS:
        return raw
    pub_type = " ".join(str(x) for x in (entry.get("publication_types") or [])).lower()
    if "review" in pub_type:
        return "Review"
    if "preprint" in pub_type or str(entry.get("source") or "").lower() == "biorxiv":
        return "Preprint"
    if "dataset" in pub_type:
        return "Dataset Descriptor"
    if "book" in pub_type or "monograph" in pub_type:
        return "Book / Monograph"
    if "dissertation" in pub_type or "thesis" in pub_type:
        return "Thesis / Dissertation"
    if "finding aid" in pub_type:
        return "Archive Finding Aid"
    if "government" in pub_type:
        return "Government Report"
    return "Peer-reviewed Article"


@dataclass
class LiteratureConnector:
    """Base connector.  Offline by default; never embeds an API key."""

    name: str
    official_url: str
    license: str
    rate_limit_note: str = ""

    def _fetch_impl(
        self,
        query: str,
        *,
        limit: int,
        since: str | None,
        api_key: str | None,
    ) -> list[dict[str, Any]]:
        raise NotImplementedError(f"{self.name} live connector is not implemented in this offline build")

    def fetch(
        self,
        query: str,
        *,
        limit: int = 25,
        since: str | None = None,
        api_key: str | None = None,
        allow_network: bool = False,
        dry_run: bool = True,
    ) -> dict[str, Any]:
        plan = {
            "connector": self.name,
            "official_url": self.official_url,
            "license": self.license,
            "query": query,
            "limit": limit,
            "since": since,
            "rate_limit_note": self.rate_limit_note,
            "dry_run": dry_run,
            "execution_mode": OFFLINE_SIMULATION_LABEL,
            "authentication_supplied": bool(api_key),
        }
        if dry_run or not allow_network:
            plan["records"] = []
            plan["status"] = "planned_offline_no_network"
            return plan
        try:
            rows = self._fetch_impl(query, limit=limit, since=since, api_key=api_key)
        except NotImplementedError as exc:
            plan["records"] = []
            plan["status"] = "not_implemented"
            plan["error"] = str(exc)
            return plan
        plan["records"] = rows
        plan["status"] = "fetched"
        plan["execution_mode"] = "live_connector_explicitly_enabled"
        return plan


CONNECTORS: dict[str, LiteratureConnector] = {
    "openalex": LiteratureConnector(
        "openalex", "https://openalex.org/", "CC0",
        "Filter by topic/year/region; do not download full quarterly snapshots.",
    ),
    "crossref": LiteratureConnector(
        "crossref", "https://www.crossref.org/", "Metadata reusable",
        "DOI metadata; abstracts may remain copyrighted.",
    ),
    "pubmed": LiteratureConnector(
        "pubmed", "https://pubmed.ncbi.nlm.nih.gov/", "NLM metadata",
        "E-utilities with polite rate limiting.",
    ),
    "europepmc": LiteratureConnector(
        "europepmc", "https://europepmc.org/", "Metadata / OA by license",
        "REST API; full text only where open license allows.",
    ),
    "pmc_oai": LiteratureConnector(
        "pmc_oai", "https://pmc.ncbi.nlm.nih.gov/", "OA by license",
        "OAI-PMH via designated API only; not all articles allow text mining.",
    ),
    "datacite": LiteratureConnector(
        "datacite", "https://datacite.org/", "Metadata reusable",
        "Dataset DOI metadata.",
    ),
}


def build_query_plan(
    *,
    queries: Iterable[str] = DISCOVERY_QUERIES,
    connectors: Iterable[str] = ("openalex", "crossref", "pubmed", "europepmc", "datacite"),
    since: str | None = None,
    limit: int = 25,
) -> dict[str, Any]:
    """Offline, incremental discovery plan.  No remote requests are issued."""
    plan = []
    for q in queries:
        for cname in connectors:
            if cname not in CONNECTORS:
                raise ValueError(f"unknown connector: {cname}")
            plan.append(CONNECTORS[cname].fetch(q, limit=limit, since=since, dry_run=True))
    return {
        "ok": True,
        "execution_mode": OFFLINE_SIMULATION_LABEL,
        "ci_default_fetch": False,
        "query_count": len(list(queries)),
        "connector_count": len(list(connectors)),
        "planned_requests": len(plan),
        "requests": plan,
    }


def check_citation_integrity(records: Iterable[dict[str, Any]]) -> dict[str, Any]:
    issues: list[str] = []
    checked = 0
    for rec in records:
        checked += 1
        rid = rec.get("literature_id") or rec.get("record_id") or "UNKNOWN"
        if not rec.get("citation") and not rec.get("doi"):
            issues.append(f"{rid}: missing citation and doi")
        if rec.get("abstract") and rec.get("abstract_rights") in ("", "not_reproduced", None):
            issues.append(f"{rid}: abstract stored without rights declaration")
        if rec.get("license") in ("not_assumed", None) and rec.get("open_access_status") == "open_access":
            issues.append(f"{rid}: open_access without explicit license")
        if rec.get("synthetic") and not any(m in json.dumps(rec, ensure_ascii=False) for m in ("虚构", "fictional", "synthetic")):
            issues.append(f"{rid}: synthetic record missing marker")
    return {"ok": not issues, "checked": checked, "issues": issues}


def export_obsidian_markdown(rec: dict[str, Any]) -> str:
    """Export one literature record as Markdown + YAML with stable ID and links.

    Only metadata is written; PDF binaries are never embedded or copied.
    """
    norm = rec.get("normalized") or {}
    raw = rec.get("raw") or {}
    lid = rec.get("record_id") or rec.get("literature_id") or "LIT0000"
    meta: dict[str, Any] = {
        "id": lid,
        "entity_type": "literature_record",
        "record_type": "LiteratureRecord",
        "title": raw.get("title") or rec.get("title") or "",
        "doi": normalize_doi(raw.get("doi") or rec.get("doi")),
        "pmid": raw.get("pmid") or rec.get("pmid") or "",
        "pmcid": raw.get("pmcid") or rec.get("pmcid") or "",
        "source_id": rec.get("source_id") or "",
        "dataset_id": rec.get("dataset_id") or "",
        "license": norm.get("license") or rec.get("license") or "not_assumed",
        "abstract_rights": norm.get("abstract_rights") or "not_reproduced",
        "open_access_status": norm.get("open_access_status") or "unknown",
        "metadata_provider": norm.get("metadata_provider") or "",
        "retrieved_at": norm.get("retrieved_at") or "",
        "quality_level": norm.get("quality_level") or "Peer-reviewed Article",
        "topic_ids": norm.get("topic_ids") or [],
        "source_url": rec.get("source_url") or "",
        "full_text_url": norm.get("full_text_url") or "",
        "citation": raw.get("citation") or rec.get("citation") or "",
        "synthetic": bool(rec.get("synthetic")),
        "population_result_applied_to_modern_family": False,
    }
    lines = [
        f"# {meta['title'] or lid}",
        "",
        "> 文献元数据记录；摘要与全文按各自版权处理，不内嵌 PDF 二进制。",
        "> 群体遗传结果不得直接写进现代个人家谱关系。",
        "",
        "## 书目信息",
        "",
        f"- 作者：{', '.join(raw.get('authors') or []) or '待核验'}",
        f"- 期刊/出处：{raw.get('journal') or '待核验'}",
        f"- 日期：{raw.get('publication_date') or '待核验'}",
        f"- DOI：{meta['doi'] or '无'}",
        f"- 引用：{meta['citation'] or '待核验'}",
        "",
        "## 研究摘要（受版权约束，默认不转载）",
        "",
        f"- 摘要权利：{meta['abstract_rights']}",
        f"- 研究范围：{norm.get('geographic_scope') or '待核验'} / {norm.get('temporal_scope') or '待核验'}",
        f"- 样本量：{norm.get('sample_count') if norm.get('sample_count') is not None else '待核验'}",
        "",
        "## 外链",
        "",
        f"- 官方/DOI：{meta['source_url'] or '无'}",
        f"- 开放全文：{meta['full_text_url'] or '无'}",
        "",
    ]
    return dump_frontmatter(meta, "\n".join(lines))


def topic_coverage(records: Iterable[dict[str, Any]]) -> dict[str, Any]:
    """Map records onto the 14 unified topics (plus uncovered topics)."""
    counts = {t["id"]: 0 for t in LITERATURE_TOPICS}
    for rec in records:
        norm = rec.get("normalized") or {}
        for tid in norm.get("topic_ids") or []:
            if tid in counts:
                counts[tid] += 1
    return {
        "topics": LITERATURE_TOPICS,
        "counts": counts,
        "covered": sum(1 for v in counts.values() if v > 0),
        "total": len(LITERATURE_TOPICS),
    }

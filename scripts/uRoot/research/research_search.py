"""Unified cross-source research search service (1.0.0 / Prompt 09).

Combines the 1.0.0 static public site index, local case records and the unified
evidence network into one deterministic, offline-first search surface. Browser
clients continue to use the static JSON directly; this service provides the Python
side for case tooling, automated study plans and report generation.

Hard boundaries:
- No network call, no API key, no server-side secret.
- Private research data, living-person records, raw genotype files and
  credentials are filtered out of public results.
- Query expansion mirrors ``docs/library.js`` and
  ``apps/family-atlas/src/public-research.ts``: OR within a query token,
  AND across tokens; ambiguous romanizations are OR alternatives flagged as
  ``pinyin_ambiguous_surnames`` (never AND-ed together).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ..data_hub.site_index import normalize_zh
from .entity_link import (
    FORBIDDEN_TOKENS,
    PROMPT09_SCHEMA,
    PROMPT09_VERSION,
    ExternalResourceRef,
    is_safe_public_ref,
    make_external_resource_ref,
)

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_INDEX = REPO_ROOT / "docs/data/research-index.json"
DEFAULT_STATS = REPO_ROOT / "docs/data/research-stats.json"

BASIS_LABELS = {
    "chinese_zh_hans_hant": "简繁匹配",
    "pinyin_candidate": "拼音候选",
    "pinyin_ambiguous_surnames": "同拼写多姓（须复核）",
    "historical_place_alias": "历史地名别名",
    "doi_exact": "DOI 精确",
}

SEARCH_SOURCES = ("public_index", "case_record", "evidence_network")


def expand_query(raw: str, vocab: dict[str, Any]) -> tuple[list[list[str]], list[str]]:
    """Expand a query into per-token OR option sets and transparent basis keys."""
    norm = lambda t: normalize_zh(str(t)).replace(" ", "")
    tokens = [t for t in str(raw).strip().lower().split() if t]
    options: list[list[str]] = []
    basis: set[str] = set()
    for token in tokens:
        nt = norm(token)
        opts = [nt] if nt else []
        if nt and nt != token.replace(" ", ""):
            basis.add("chinese_zh_hans_hant")
        surname_hits = 0
        for group in vocab.get("romanization_groups") or []:
            hit = nt == norm(group.get("pinyin", "")) or any(
                nt == norm(h.get("text", "")) for h in group.get("hints") or [] if h.get("text")
            )
            if hit:
                basis.add("pinyin_candidate")
                surname_hits += 1
                if group.get("han"):
                    opts.append(norm(group["han"]))
                if group.get("traditional"):
                    opts.append(norm(group["traditional"]))
        if surname_hits > 1:
            basis.add("pinyin_ambiguous_surnames")
        for place in vocab.get("historical_place_aliases") or []:
            names = [
                place.get("historical_name"),
                *(place.get("aliases") or []),
                *(place.get("modern_mapping") or []),
            ]
            names = [n for n in names if n]
            if any(nt in norm(n) or norm(n) in nt for n in names):
                basis.add("historical_place_alias")
                opts.extend(norm(n) for n in names)
        if token.startswith("10.") or "doi.org" in token:
            basis.add("doi_exact")
        options.append(list(dict.fromkeys(o for o in opts if o)))
    return options, sorted(basis)


class ResearchSearchService:
    """Deterministic unified search over static public index and optional local inputs."""

    def __init__(
        self,
        index: dict[str, Any] | None = None,
        *,
        case_records: list[dict[str, Any]] | None = None,
        evidence_network: dict[str, Any] | None = None,
    ) -> None:
        if index is None:
            index = json.loads(DEFAULT_INDEX.read_text(encoding="utf-8"))
        self.index = index
        self.vocab = index.get("match_vocab") or {}
        self.case_records = list(case_records or [])
        self.evidence_network = evidence_network or {}
        self._norm = lambda t: normalize_zh(str(t)).replace(" ", "")

    @classmethod
    def from_files(
        cls,
        index_path: str | Path = DEFAULT_INDEX,
        *,
        case_records: list[dict[str, Any]] | None = None,
        evidence_network: dict[str, Any] | None = None,
    ) -> "ResearchSearchService":
        return cls(
            json.loads(Path(index_path).read_text(encoding="utf-8")),
            case_records=case_records,
            evidence_network=evidence_network,
        )

    def _safe(self, obj: dict[str, Any]) -> bool:
        return is_safe_public_ref(obj)

    def _matches(self, options: list[list[str]], haystacks: list[str]) -> bool:
        if not options:
            return True
        norm_hay = [self._norm(h) for h in haystacks]
        for or_set in options:
            if not or_set:
                return False
            if not any(any(opt in h for h in norm_hay) for opt in or_set):
                return False
        return True

    def search(
        self,
        query: str = "",
        *,
        category: str | None = None,
        authorization: str | None = None,
        include_synthetic: bool = False,
        include_case_records: bool = False,
        include_evidence_network: bool = False,
        limit: int = 80,
    ) -> dict[str, Any]:
        """Return unified, transparently-labelled results; never fabricate records."""
        options, basis = expand_query(query, self.vocab)
        show_synthetic = include_synthetic or category == "synthetic_fixture"
        results: list[dict[str, Any]] = []

        for item in self.index.get("items") or []:
            if not self._safe(item):
                continue
            if item.get("synthetic") and not show_synthetic:
                continue
            if category and category != "all" and item.get("category") != category:
                continue
            if authorization and item.get("authorization_status") != authorization:
                continue
            hay = [
                item.get("title", ""),
                item.get("subtitle", ""),
                item.get("summary", ""),
                item.get("source_id", ""),
                item.get("dataset_id", ""),
                *(item.get("search_terms") or []),
                *(item.get("match_basis") or []),
            ]
            if not self._matches(options, hay):
                continue
            entry = dict(item)
            entry["origin"] = "public_index"
            entry["basis"] = sorted(set(list(item.get("match_basis") or []) + basis))
            results.append(entry)

        if include_case_records:
            for rec in self.case_records:
                if not self._safe(rec):
                    continue
                hay = [str(rec.get(k, "")) for k in ("title", "id", "name", "note", "source_id")]
                if self._matches(options, hay):
                    entry = dict(rec)
                    entry.setdefault("synthetic", False)
                    entry.setdefault("candidate_identity", True)
                    entry["origin"] = "case_record"
                    entry["basis"] = list(basis)
                    results.append(entry)

        if include_evidence_network:
            for node in (self.evidence_network.get("nodes") or {}).values():
                if not isinstance(node, dict) or not self._safe(node):
                    continue
                hay = [str(node.get(k, "")) for k in ("id", "label", "track", "node_type")]
                if self._matches(options, hay):
                    entry = dict(node)
                    entry["origin"] = "evidence_network"
                    entry["basis"] = list(basis)
                    results.append(entry)

        results = results[: max(0, limit)]
        refs = [make_external_resource_ref(r).to_dict() for r in results if r.get("origin") == "public_index"]
        return {
            "schema": PROMPT09_SCHEMA,
            "version": PROMPT09_VERSION,
            "query": query,
            "sources": list(SEARCH_SOURCES),
            "basis": basis,
            "basis_labels": {k: BASIS_LABELS.get(k, k) for k in basis},
            "results": results,
            "external_refs": refs,
            "total_matched": len(results),
            "real_external_dataset_records": 0,
            "honesty_notes": [
                "公开资料仅作候选与参考，不得自动写入正式 Vault 或生成亲属关系。",
                "拼音候选与历史地名别名仅作检索线索，不作为身份认定证据。",
                "真实外部数据集记录数为 0；虚构结构样本默认隐藏且单独标记。",
            ],
        }

    def ref_for(self, item_id: str) -> ExternalResourceRef | None:
        for item in self.index.get("items") or []:
            if item.get("id") == item_id and self._safe(item):
                return make_external_resource_ref(item)
        return None


def search_unified(query: str = "", **kwargs: Any) -> dict[str, Any]:
    return ResearchSearchService().search(query, **kwargs)

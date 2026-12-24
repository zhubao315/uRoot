"""Historical place hints.

The place table is intentionally conservative.  It never rewrites a raw place
name; it returns possible modern mappings plus verification warnings.
"""
from __future__ import annotations

import re
import unicodedata
from functools import lru_cache
from pathlib import Path

from .constants import ROOT
from .frontmatter import load_yaml

DATA_FILE = ROOT / "data" / "places" / "historical-places.yml"
_SPACE_RE = re.compile(r"\s+")


@lru_cache(maxsize=1)
def load_place_table() -> dict:
    return load_yaml(DATA_FILE)


def normalize_place_query(text: str) -> str:
    text = unicodedata.normalize("NFKC", text or "")
    text = re.sub(r"[\s·•,，。;；()（）\[\]【】]", "", text)
    return text.casefold()


@lru_cache(maxsize=1)
def _index() -> dict[str, list[dict]]:
    idx: dict[str, list[dict]] = {}
    for entry in load_place_table().get("places", []):
        names = [entry["historical_name"], *entry.get("aliases", [])]
        for name in names:
            key = normalize_place_query(name)
            if key:
                idx.setdefault(key, []).append(entry)
    return idx


def _public(entry: dict) -> dict:
    return {
        "historical_name": entry["historical_name"],
        "aliases": list(entry.get("aliases", [])),
        "historical_hierarchy": list(entry.get("historical_hierarchy", [])),
        "modern_mapping": list(entry.get("modern_mapping", [])),
        "mapping_type": entry.get("mapping_type"),
        "certainty": entry.get("certainty"),
        "note": entry.get("note", ""),
        "requires_verification": True,
    }


def resolve_place(raw: str, *, table: dict | None = None) -> dict:
    """Resolve a raw place string against exact aliases and cautious substrings."""
    raw = (raw or "").strip()
    result: dict = {
        "query": raw,
        "normalized": normalize_place_query(raw),
        "matches": [],
        "substring_matches": [],
        "requires_verification": True,
        "warning": None,
        "raw_preserved": raw,
    }
    if not raw:
        result["warning"] = "empty place query"
        return result

    idx = _index() if table is None else None
    q = normalize_place_query(raw)

    if idx is not None:
        direct = idx.get(q, [])
    else:  # explicit table injection for tests
        direct = []
        for entry in table.get("places", []):
            names = [entry["historical_name"], *entry.get("aliases", [])]
            if any(normalize_place_query(n) == q for n in names):
                direct.append(entry)

    seen: set[str] = set()
    for entry in direct:
        if entry["historical_name"] not in seen:
            seen.add(entry["historical_name"])
            result["matches"].append(_public(entry))

    # substring hints are never treated as exact matches
    sub_seen: set[str] = set()
    entries = load_place_table().get("places", []) if table is None else table.get("places", [])
    for entry in entries:
        if entry["historical_name"] in seen or entry["historical_name"] in sub_seen:
            continue
        names = [entry["historical_name"], *entry.get("aliases", [])]
        for name in names:
            n = normalize_place_query(name)
            if len(n) >= 2 and n in q:
                item = _public(entry)
                item["matched_alias"] = name
                result["substring_matches"].append(item)
                sub_seen.add(entry["historical_name"])
                break

    if not result["matches"]:
        if result["substring_matches"]:
            result["warning"] = (
                "未找到完整同名的地名条目；以下仅为子串检索线索，必须核对原始地名与行政区划沿革。"
            )
        else:
            result["warning"] = (
                "未在历史地名提示表中找到匹配；请保留原文，并核对地方志、历史地图集或档案馆目录。"
            )
    elif len(result["matches"]) > 1:
        result["warning"] = "一个写法对应多个历史语境，请结合年份、府县与村落进一步限定。"
    else:
        m = result["matches"][0]
        if m["certainty"] in ("split", "umbrella"):
            result["warning"] = "该地名属于拆分或泛称类条目，不能自动定位为单一现代地点。"
        else:
            result["warning"] = "匹配为检索提示；正式引用前请核对地方志与现行区划资料。"

    return result


def vault_place_ids(vault_dir: Path) -> list[str]:
    """List PLACE ids present in a vault (used by CLI helpers)."""
    ids: list[str] = []
    places_dir = Path(vault_dir) / "places"
    if places_dir.is_dir():
        for path in sorted(places_dir.glob("*.md")):
            m = re.match(r"(PLACE\d{4})", path.stem)
            if m:
                ids.append(m.group(1))
    return ids

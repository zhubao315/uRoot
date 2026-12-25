"""Chinese name normalisation and conservative name matching.

A name match is never an identity decision.  Romanized-only agreement is
always a lead that requires Han characters, dates, places and relatives to
corroborate.  No function in this module can merge two people.
"""
from __future__ import annotations

import re
import unicodedata
from functools import lru_cache
from typing import Any

from .constants import ROOT
from .frontmatter import load_yaml

DATA_FILE = ROOT / "data" / "names" / "dialect-romanizations.yml"

HAN_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
NON_HAN_RE = re.compile(r"[^\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")


@lru_cache(maxsize=1)
def _romanization_groups() -> list[dict]:
    data = load_yaml(DATA_FILE)
    return list(data.get("groups", []))


def has_han(text: str) -> bool:
    return bool(HAN_RE.search(text or ""))


def normalize_han(text: str) -> str:
    """NFKC + drop spaces and punctuation; preserves simplified/traditional."""
    return NON_HAN_RE.sub("", unicodedata.normalize("NFKC", text or ""))


def strip_diacritics(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text or "")
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def normalize_romanized(text: str) -> str:
    text = strip_diacritics(text or "").replace("’", "'").replace("`", "'")
    text = re.sub(r"['\-_.,/]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip().casefold()


def surname_han_from_full_name(name: str) -> str | None:
    """Return the first Han character of a full Han name as a surname hint.

    Compound surnames exist; this helper is only a retrieval hint, never proof.
    """
    han = normalize_han(name)
    return han[0] if han else None


def romanization_hints(surname_han: str) -> list[dict]:
    for group in _romanization_groups():
        if surname_han in (group["han"], group.get("traditional")):
            return [dict(h) for h in group["hints"]]
    return []


def _hints_for_han_token(token: str) -> tuple[str | None, list[dict]]:
    han = normalize_han(token)
    if not han:
        return None, []
    return han[0], romanization_hints(han[0])


def _romanized_tokens(text: str) -> list[str]:
    return normalize_romanized(text).split()


def _string_candidate(a: str, b: str) -> dict | None:
    """Compare two individual name strings.  Returns a candidate or None."""
    a, b = (a or "").strip(), (b or "").strip()
    if not a or not b:
        return None
    a_han, b_han = has_han(a), has_han(b)

    if a_han and b_han:
        na, nb = normalize_han(a), normalize_han(b)
        if na == nb:
            return {
                "verdict": "strong_candidate",
                "score": 1.0,
                "kind": "han_exact",
                "reasons": [
                    "汉字姓名完全一致；同名者可能为不同人，仍须以日期、地点、亲属与来源佐证。"
                ],
                "requires_human_review": True,
                "auto_merge_allowed": False,
            }
        # A Han-only name should not be fuzzy-matched by character overlap.
        return None

    if not a_han and not b_han:
        if normalize_romanized(a) == normalize_romanized(b):
            return {
                "verdict": "moderate_candidate",
                "score": 0.72,
                "kind": "romanized_exact",
                "reasons": [
                    "罗马字拼写完全一致；同一拼写可能对应多个汉字姓名与不同人物。",
                    "仅凭罗马字相同不得合并人物，必须找到汉字名、日期、地点或亲属关系佐证。",
                ],
                "requires_human_review": True,
                "auto_merge_allowed": False,
                "romanization_only": True,
            }
        ta, tb = set(_romanized_tokens(a)), set(_romanized_tokens(b))
        common = sorted(ta & tb)
        if len(common) >= 2:
            return {
                "verdict": "weak_candidate",
                "score": 0.4,
                "kind": "romanized_token_overlap",
                "reasons": [
                    f"仅共享罗马字词元：{', '.join(common)}；可能是同名、同名不同人或拼写差异。",
                    "不得据此合并人物。",
                ],
                "requires_human_review": True,
                "auto_merge_allowed": False,
                "romanization_only": True,
            }
        return None

    # Mixed script: only a surname-hint clue, never an identity match.
    han, latin = (a, b) if a_han else (b, a)
    surname, hints = _hints_for_han_token(han)
    tokens = set(_romanized_tokens(latin))
    matched = [
        h["text"]
        for h in hints
        if normalize_romanized(h["text"]) in tokens
    ]
    if matched:
        return {
            "verdict": "weak_candidate",
            "score": 0.35,
            "kind": "surname_romanization_hint",
            "reasons": [
                f"汉字姓“{surname}”的罗马字提示 {', '.join(sorted(set(matched)))} 出现在另一写法中；"
                "这只是检索线索，同拼写可能对应多个汉字姓。",
                "不得据此合并人物。",
            ],
            "requires_human_review": True,
            "auto_merge_allowed": False,
            "romanization_only": True,
            "surname_romanization_hits": sorted(set(matched)),
        }
    return None


def compare_names(a: str, b: str) -> dict:
    """Compare two name strings and return a conservative candidate report."""
    candidate = _string_candidate(a, b)
    if candidate is None:
        return {
            "input": {"a": a, "b": b},
            "verdict": "no_match",
            "score": 0.0,
            "reasons": ["没有足够的姓名证据建立候选关联；请补充汉字名、方言或档案别名。"],
            "requires_human_review": True,
            "auto_merge_allowed": False,
            "can_merge_people": False,
        }
    candidate = dict(candidate)
    candidate["input"] = {"a": a, "b": b}
    candidate["can_merge_people"] = False
    candidate.setdefault("requires_human_review", True)
    candidate.setdefault("auto_merge_allowed", False)
    candidate.setdefault("romanization_only", False)
    return candidate


def name_strings(name_obj: Any) -> list[str]:
    """Extract all written name strings from a person's ``name`` mapping."""
    out: list[str] = []
    if isinstance(name_obj, str):
        return [name_obj]
    if not isinstance(name_obj, dict):
        return out
    for key in ("raw", "primary", "simplified", "traditional"):
        val = name_obj.get(key)
        if isinstance(val, str) and val.strip():
            out.append(val.strip())
    for var in name_obj.get("variants") or []:
        if isinstance(var, dict) and isinstance(var.get("text"), str):
            out.append(var["text"].strip())
    # de-duplicate while preserving order
    seen: set[str] = set()
    unique = []
    for item in out:
        if item not in seen:
            seen.add(item)
            unique.append(item)
    return unique


def compare_person_names(person_a: dict, person_b: dict) -> dict:
    """Compare the full set of names/variants on two person records."""
    a_names = name_strings(person_a.get("name", person_a))
    b_names = name_strings(person_b.get("name", person_b))
    best: dict | None = None
    order = {"strong_candidate": 3, "moderate_candidate": 2, "weak_candidate": 1, "no_match": 0}
    for a in a_names:
        for b in b_names:
            c = compare_names(a, b)
            if best is None or (order[c["verdict"]], c["score"]) > (order[best["verdict"]], best["score"]):
                best = c
    return {
        "a_id": person_a.get("id"),
        "b_id": person_b.get("id"),
        "a_names": a_names,
        "b_names": b_names,
        "best_match": best,
        "can_merge_people": False,
        "note": "任何姓名比较结果都不能单独作为合并人物的依据；请核对日期、地点、亲属和来源。",
    }

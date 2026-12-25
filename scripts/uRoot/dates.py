"""Chinese calendar conversion helpers.

Design rules
------------
* The raw date is never overwritten or discarded.
* Era / Republic / Ganzhi year conversion is deterministic and dependency-free.
* Lunar month/day conversion is *optional*: it uses the ``lunardate`` package
  when installed (1900+ only).  Without it we return a year-level inference and
  an explicit warning rather than guessing a month or day.
* Ambiguous Ganzhi years return all candidates unless a context year is given.
"""
from __future__ import annotations

import datetime as dt
import importlib
import re
from pathlib import Path
from typing import Any

from .constants import ROOT
from .frontmatter import load_yaml

DATA_FILE = ROOT / "data" / "calendar" / "era-years.yml"

_CN_DIGITS = {
    "〇": 0,
    "零": 0,
    "○": 0,
    "一": 1,
    "二": 2,
    "三": 3,
    "四": 4,
    "五": 5,
    "六": 6,
    "七": 7,
    "八": 8,
    "九": 9,
}
_CN_UNITS = {"十": 10, "百": 100}
_FULLWIDTH = str.maketrans("０１２３４５６７８９", "0123456789")

_MONTHS_EN = [
    "JAN", "FEB", "MAR", "APR", "MAY", "JUN",
    "JUL", "AUG", "SEP", "OCT", "NOV", "DEC",
]


def _load_table() -> dict:
    return load_yaml(DATA_FILE)


def chinese_numeral_to_int(text: str) -> int:
    """Convert Chinese numerals up to 999 (e.g. 二十三, 元, 十五, 108)."""
    text = str(text).strip().translate(_FULLWIDTH)
    if not text:
        raise ValueError("empty numeral")
    if text.isdigit():
        return int(text)
    if text in ("元", "正", "初"):
        return 1
    total = 0
    current = 0
    for ch in text:
        if ch in _CN_DIGITS:
            current = _CN_DIGITS[ch]
        elif ch in _CN_UNITS:
            unit = _CN_UNITS[ch]
            if current == 0:
                current = 1
            total += current * unit
            current = 0
        else:
            raise ValueError(f"unsupported numeral character: {ch!r}")
    return total + current


def _era_index() -> dict[str, dict]:
    table = _load_table()
    index: dict[str, dict] = {}
    for era in table["eras"]:
        entry = dict(era)
        for name in [era["name"], *era.get("aliases", [])]:
            index[name] = entry
    return index


def _ganzhi_data() -> tuple[list[str], list[str], int]:
    gz = _load_table()["ganzhi"]
    return list(gz["stems"]), list(gz["branches"]), int(gz["anchor_year"])


def era_to_gregorian(era: str, era_year: int) -> dict:
    """Convert a Qing/Ming era year to the Gregorian year in which it begins.

    Returns a mapping with the mapped year and whether the year is outside the
    recorded era span.  A lunar era year beginning late in the Gregorian year
    may extend into the next Gregorian year; callers must not infer month/day
    from this year alone.
    """
    index = _era_index()
    entry = index.get(era)
    if not entry:
        raise ValueError(f"unknown era: {era!r}")
    if int(era_year) < 1:
        raise ValueError("era_year must be >= 1")
    gregorian = int(entry["start"]) + int(era_year) - 1
    return {
        "era": entry["name"],
        "dynasty": entry["dynasty"],
        "era_year": int(era_year),
        "gregorian_year": gregorian,
        "within_recorded_reign": int(era_year) <= int(entry["end"]) - int(entry["start"]) + 1,
        "calendar_kind": entry.get("calendar_kind", "lunar"),
        "note": (
            "该纪年按公历改元；此年份按元年所在公历年推算，改元当年交界月日仍需核对原文。"
            if entry.get("calendar_kind") == "gregorian"
            else "年号年按农历年计；此年份为农历年开始的公历年份，月日需另换算。"
        ),
    }


def republic_to_gregorian(republic_year: int) -> int:
    if int(republic_year) < 1:
        raise ValueError("republic_year must be >= 1")
    return 1911 + int(republic_year)


def gregorian_to_republic(year: int) -> int | None:
    if year < 1912:
        return None
    return year - 1911


def ganzhi_for_year(year: int) -> str:
    stems, branches, anchor = _ganzhi_data()
    offset = (int(year) - anchor) % 60
    return stems[offset % 10] + branches[offset % 12]


def ganzhi_year_candidates(ganzhi: str, start_year: int = 1644, end_year: int = 2100) -> list[int]:
    stems, branches, anchor = _ganzhi_data()
    if len(ganzhi) != 2 or ganzhi[0] not in stems or ganzhi[1] not in branches:
        raise ValueError(f"invalid ganzhi: {ganzhi!r}")
    # Validate that the stem/branch pair is a valid 60-cycle combination.
    if not any(ganzhi_for_year(anchor + i) == ganzhi for i in range(60)):
        raise ValueError(f"{ganzhi!r} is not a valid sexagenary combination")
    return [y for y in range(start_year, end_year + 1) if ganzhi_for_year(y) == ganzhi]


def lunar_to_gregorian(year: int, month: int, day: int, leap: bool = False) -> dt.date:
    """Convert a lunar date with the optional ``lunardate`` package.

    Raises ``RuntimeError`` if the optional dependency is not installed and
    ``ValueError`` when the package does not support the requested year.
    """
    try:
        mod = importlib.import_module("lunardate")
    except Exception as exc:  # pragma: no cover - depends on environment
        raise RuntimeError(
            "lunar month/day conversion requires the optional 'lunardate' package"
        ) from exc
    lunar_cls = getattr(mod, "LunarDate")
    obj = lunar_cls(int(year), int(month), int(day), bool(leap))
    if hasattr(obj, "to_solar_date"):
        return obj.to_solar_date()
    return obj.toSolarDate()


def parse_iso_date(value: str) -> dict:
    year, month, day = (int(x) for x in value.split("-"))
    dt.date(year, month, day)  # validate
    return {"year": year, "month": month, "day": day}


def _parse_raw(raw: str, near_year: int | None = None) -> dict:
    """Best-effort parse of a raw date string without discarding the original."""
    text = raw.strip().translate(_FULLWIDTH)
    result: dict[str, Any] = {"raw": text}

    # ISO Gregorian date
    m = re.match(r"^(\d{4})-(\d{1,2})-(\d{1,2})$", text)
    if m:
        y, mo, d = map(int, m.groups())
        result.update(calendar="gregorian", year=y, month=mo, day=d)
        return result

    # Era + Chinese numeral year
    era_names = sorted(_era_index(), key=len, reverse=True)
    era_pattern = "|".join(re.escape(n) for n in era_names)
    m = re.search(rf"({era_pattern})\s*([元〇零○一二三四五六七八九十百\d]+)\s*年", text)
    if m:
        result.update(
            calendar="regnal",
            era=m.group(1),
            era_year=chinese_numeral_to_int(m.group(2)),
        )
        return result

    # Republic + year
    m = re.search(r"(?:民國|民国)\s*([元〇零○一二三四五六七八九十百\d]+)\s*年", text)
    if m:
        result.update(
            calendar="republic",
            republic_year=chinese_numeral_to_int(m.group(1)),
        )
        return result

    # Ganzhi
    m = re.search(r"([甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥])\s*年?", text)
    if m:
        result.update(calendar="ganzhi", ganzhi_year=m.group(1))
        if near_year is not None:
            result["near_year"] = int(near_year)
        return result

    return result


def normalize_date(record: dict | None, *, near_year: int | None = None) -> dict:
    """Return a normalised Gregorian view for a vault date record.

    The input mapping is not modified.  ``record`` is expected to contain
    ``raw`` (required for vault records) plus optional calendar components and
    an optional pre-computed ``gregorian`` mapping.
    """
    warnings: list[str] = []
    notes: list[str] = []
    if record is None:
        return {"gregorian": None, "warnings": [], "notes": ["no date"]}
    if not isinstance(record, dict):
        return {"gregorian": None, "warnings": ["date record must be a mapping"], "notes": []}

    raw = record.get("raw")
    has_raw = isinstance(raw, str) and bool(raw.strip())

    # Trust a provided normalisation only after validation, and still show
    # conversion notes so users can audit it.
    provided = record.get("gregorian")
    if provided is not None:
        if isinstance(provided, dict):
            y, mo, d = provided.get("year"), provided.get("month"), provided.get("day")
            try:
                valid = isinstance(y, int) and 1 <= y <= 2200
                if valid and mo is not None:
                    valid = isinstance(mo, int) and 1 <= mo <= 12
                if valid and d is not None:
                    valid = isinstance(d, int) and 1 <= d <= 31
                if valid and mo is not None and d is not None:
                    dt.date(y, mo, d)
            except Exception:
                valid = False
            if valid:
                g = {"year": y, "month": mo, "day": d}
                certainty = "exact" if mo is not None and d is not None else "inferred"
                return {
                    "gregorian": {**g, "certainty": provided.get("certainty", certainty)},
                    "warnings": warnings,
                    "notes": ["使用了记录中已有的公历换算；工具未重新计算。"],
                    "source": "provided",
                }
            warnings.append("provided gregorian mapping is invalid; ignored")
        else:
            warnings.append("provided gregorian must be a mapping; ignored")

    if not has_raw and not any(
        record.get(k) is not None
        for k in ("calendar", "year", "republic_year", "era", "era_year", "ganzhi_year", "ganzhi")
    ):
        return {"gregorian": None, "warnings": ["empty date record"], "notes": []}

    info: dict[str, Any] = {}
    if has_raw:
        info = _parse_raw(raw, near_year=near_year)
    else:
        info = {}

    def pick(key: str, default: Any = None) -> Any:
        if record.get(key) is not None:
            return record[key]
        return info.get(key, default)

    calendar = pick("calendar")
    if calendar is None and has_raw and info.get("calendar"):
        calendar = info["calendar"]
    if calendar is None:
        calendar = "unknown"

    gregorian: dict[str, Any] | None = None

    if calendar == "gregorian":
        y = pick("year")
        mo = pick("month")
        d = pick("day")
        if has_raw and re.match(r"^\d{4}-\d{1,2}-\d{1,2}$", raw.strip()):
            parts = [int(x) for x in raw.strip().split("-")]
            y, mo, d = parts[0], parts[1], parts[2]
        if not isinstance(y, int):
            warnings.append("gregorian date needs a numeric year")
        else:
            try:
                if mo is not None and d is not None:
                    dt.date(y, int(mo), int(d))
                    gregorian = {"year": y, "month": int(mo), "day": int(d), "certainty": "exact"}
                elif mo is not None:
                    if not 1 <= int(mo) <= 12:
                        raise ValueError
                    gregorian = {"year": y, "month": int(mo), "day": None, "certainty": "inferred"}
                    notes.append("仅精确到月；日未补全。")
                else:
                    gregorian = {"year": y, "month": None, "day": None, "certainty": "inferred"}
                    notes.append("仅精确到年；月日未补全。")
            except Exception:
                warnings.append("gregorian date components are invalid")

    elif calendar == "republic":
        ry = pick("republic_year")
        if ry is None:
            # try raw parse fallback
            m = re.search(r"(?:民國|民国)\s*([元〇零○一二三四五六七八九十百\d]+)\s*年", raw or "")
            if m:
                ry = chinese_numeral_to_int(m.group(1))
        if ry is not None:
            try:
                y = republic_to_gregorian(int(ry))
                mo, d = record.get("month"), record.get("day")
                if mo is not None and d is not None:
                    dt.date(y, int(mo), int(d))
                    gregorian = {"year": y, "month": int(mo), "day": int(d), "certainty": "exact"}
                elif mo is not None:
                    gregorian = {"year": y, "month": int(mo), "day": None, "certainty": "inferred"}
                else:
                    gregorian = {"year": y, "month": None, "day": None, "certainty": "inferred"}
                notes.append(f"民國 {ry} 年 = 公曆 {y} 年（民國年份 + 1911）。")
            except Exception:
                warnings.append("republic year is invalid")

    elif calendar == "regnal":
        era = pick("era")
        ey = pick("era_year")
        if era is None and has_raw:
            m = re.search(
                r"(" + "|".join(sorted((re.escape(k) for k in _era_index()), key=len, reverse=True)) + r")\s*([元〇零○一二三四五六七八九十百\d]+)\s*年",
                raw or "",
            )
            if m:
                era, ey = m.group(1), chinese_numeral_to_int(m.group(2))
        if era is not None and ey is not None:
            try:
                conv = era_to_gregorian(str(era), int(ey))
                y = conv["gregorian_year"]
                if not conv["within_recorded_reign"]:
                    warnings.append(f"{era}{ey}年超出该年号常见纪年范围，请核对原文。")
                # Regnal dates in the Qing/Ming are lunar-calendar dates.  If a
                # full month/day is given and explicitly marked lunar, try the
                # optional converter; otherwise only infer the year.
                mo, d = record.get("month"), record.get("day")
                if mo is not None and d is not None and record.get("lunar_month_day") is True:
                    try:
                        solar = lunar_to_gregorian(y, int(mo), int(d), bool(record.get("leap_month", False)))
                        gregorian = {"year": solar.year, "month": solar.month, "day": solar.day, "certainty": "exact"}
                        notes.append("年号年 + 农历月日由可选 lunar 转换得到；请人工复核。")
                    except Exception as exc:
                        warnings.append(f"lunar month/day conversion unavailable: {exc}")
                        gregorian = {"year": y, "month": None, "day": None, "certainty": "inferred"}
                else:
                    gregorian = {"year": y, "month": None, "day": None, "certainty": "inferred"}
                    if conv.get("calendar_kind") == "gregorian":
                        notes.append(
                            f"{conv['era']}{ey}年 → 公曆 {y} 年（公曆紀年，元年 = {y - int(ey) + 1}）；"
                            "改元交界月日需核對原文。"
                        )
                    else:
                        notes.append(
                            f"{conv['era']}{ey}年 → 公曆 {y} 年（年號元年 = {y - int(ey) + 1}）；"
                            "年號年為農曆年，月日未補全。"
                        )
            except ValueError as exc:
                warnings.append(str(exc))

    elif calendar == "ganzhi":
        gz = pick("ganzhi_year") or pick("ganzhi")
        near = record.get("near_year", near_year)
        if gz is not None:
            try:
                candidates = ganzhi_year_candidates(str(gz))
                y = pick("year")
                if isinstance(y, int):
                    if ganzhi_for_year(y) != str(gz):
                        warnings.append(f"年份 {y} 與干支 {gz} 不一致。")
                    else:
                        gregorian = {"year": y, "month": None, "day": None, "certainty": "inferred"}
                        notes.append("以記錄中的年份與干支互相校驗。")
                elif near is not None:
                    nearest = min(candidates, key=lambda c: abs(c - int(near)))
                    if abs(nearest - int(near)) > 30:
                        warnings.append(f"context year {near} is more than 30 years from nearest {gz} year")
                    gregorian = {"year": nearest, "month": None, "day": None, "certainty": "inferred"}
                    notes.append(f"干支 {gz} 依据 context year {near} 选定候选年 {nearest}；请核对上下文。")
                else:
                    warnings.append(
                        f"干支 {gz} 对应多个候选年份（{candidates[:5]}...），未给出上下文年份，不自动选定。"
                    )
            except ValueError as exc:
                warnings.append(str(exc))

    elif calendar == "lunar":
        y = pick("year")
        mo = pick("month")
        d = pick("day")
        leap = bool(record.get("leap_month", False))
        if isinstance(y, int):
            if isinstance(mo, int) and isinstance(d, int):
                try:
                    solar = lunar_to_gregorian(y, mo, d, leap)
                    gregorian = {"year": solar.year, "month": solar.month, "day": solar.day, "certainty": "exact"}
                    notes.append("农历月日由可选 lunar 转换得到；请人工复核。")
                except Exception as exc:
                    gregorian = {"year": y, "month": None, "day": None, "certainty": "inferred"}
                    warnings.append(
                        f"lunar month/day conversion unavailable ({exc}); only lunar year start {y} retained"
                    )
            else:
                gregorian = {"year": y, "month": None, "day": None, "certainty": "inferred"}
                notes.append("仅精确到农历年；公历年份为农历年开始所在年，月日未补全。")
        else:
            warnings.append("lunar date needs a numeric year")

    elif calendar == "julian":
        warnings.append("Julian dates are preserved but not converted automatically.")
    else:
        if record.get("year") is not None and isinstance(record.get("year"), int):
            gregorian = {"year": record["year"], "month": None, "day": None, "certainty": "inferred"}
        else:
            warnings.append("unrecognised or missing calendar system; raw date retained only")

    result = {"gregorian": gregorian, "warnings": warnings, "notes": notes}
    if calendar:
        result["calendar"] = calendar
    return result


def gedcom_date(record: dict | None) -> tuple[str | None, str | None]:
    """Return ``(gedcom_date, note)`` for a vault date record.

    Only explicit or deterministically converted Gregorian values are emitted.
    The raw date is returned in the note so exporters can preserve it.
    """
    if not isinstance(record, dict):
        return None, None
    raw = record.get("raw")
    normalized = normalize_date(record)
    g = normalized.get("gregorian")
    note = f"原记日期：{raw}" if raw else None
    if isinstance(record.get("gregorian"), dict):
        g = {
            "year": record["gregorian"].get("year"),
            "month": record["gregorian"].get("month"),
            "day": record["gregorian"].get("day"),
            "certainty": record["gregorian"].get("certainty", "inferred"),
        }
    if not g or not isinstance(g.get("year"), int):
        return None, note
    y, m, d = g.get("year"), g.get("month"), g.get("day")
    certainty = g.get("certainty", "inferred")
    prefix = "ABT " if certainty in ("inferred", "range", "unknown") and not (m and d) else ""
    if certainty in ("inferred", "range") and (m or d):
        prefix = "ABT "
    if m and d:
        value = f"{d:02d} {_MONTHS_EN[m - 1]} {y}"
    elif m:
        value = f"{_MONTHS_EN[m - 1]} {y}"
    else:
        value = str(y)
    if prefix:
        # Only use ABT for inferred date granularity, not for a definitely
        # recorded year with month/day that came from an explicit conversion.
        if certainty in ("inferred", "range"):
            value = prefix + value
    return value, note

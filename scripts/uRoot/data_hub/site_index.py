"""Static search index and honest statistics generator for the uRoot Research Library (1.0.0).

GitHub Pages is a pure static site: no backend database, no server-side API key.
This module reads only real, public-or-documentation assets from the repository and
emits browser-loadable JSON so search, filtering and detail views run locally.

Hard boundaries:
- Only `public_allowed` datasets, documentation guides, indexes and explicitly marked
  synthetic structural fixtures are indexed.
- Private research data, living-person records, raw genotype files and restricted
  archival images are NEVER indexed.
- No API key, credential or network call appears here.
- Synthetic fixtures are tagged `synthetic: true` and are never counted as real records.
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from .constants import DATA_HUB_SCHEMA_VERSION

SITE_INDEX_SCHEMA = "uroot-research-site-index/1"
SITE_STATS_SCHEMA = "uroot-research-site-stats/1"
SITE_INDEX_VERSION = "1.0.0"
REPO_BLOB_URL = "https://github.com/zhubao315/uRoot/blob/main"

CATEGORIES = (
    "source",
    "dataset",
    "topic",
    "literature",
    "literature_topic",
    "literature_collection",
    "archive_guide",
    "reference",
    "hint_table",
    "surname",
    "clan",
    "jiapu",
    "ytree",
    "migration_event",
    "historical_place",
    "service_offering",
    "consultation_stage",
    "synthetic_fixture",
)

# Common traditional -> simplified character pairs for transparent zh-Hans/Hant matching.
# Not a full converter; sufficient for title-level matching and explicitly labelled as
# "chinese_zh_hans_hant" match basis.
_ZH_PAIRS = (
    ("顺", "順"), ("谱", "譜"), ("志", "誌"), ("县", "縣"), ("府", "府"),
    ("广", "廣"), ("东", "東"), ("福", "福"), ("建", "建"), ("厦", "廈"),
    ("门", "門"), ("潮", "潮"), ("州", "州"), ("澄", "澄"), ("海", "海"),
    ("宁", "寧"), ("台", "臺"), ("山", "山"), ("香", "香"), ("湾", "灣"),
    ("澳", "澳"), ("门", "門"), ("华", "華"), ("侨", "僑"), ("批", "批"),
    ("档", "檔"), ("案", "案"), ("馆", "館"), ("图", "圖"), ("书", "書"),
    ("血", "血"), ("缘", "緣"), ("亲", "親"), ("属", "屬"), ("关", "關"),
    ("系", "係"), ("族", "族"), ("氏", "氏"), ("姓", "姓"), ("名", "名"),
    ("人", "人"), ("物", "物"), ("历", "歷"), ("史", "史"), ("地", "地"),
    ("理", "理"), ("迁", "遷"), ("徙", "徙"), ("移", "移"), ("民", "民"),
    ("古", "古"), ("籍", "籍"), ("版", "版"), ("本", "本"), ("卷", "卷"),
    ("号", "號"), ("堂", "堂"), ("辈", "輩"), ("祠", "祠"), ("墓", "墓"),
    ("碑", "碑"), ("刻", "刻"), ("铭", "銘"), ("证", "證"), ("据", "據"),
    ("录", "錄"), ("记", "記"), ("载", "載"), ("释", "釋"), ("义", "義"),
    ("叠", "疊"), ("复", "複"), ("杂", "雜"), ("遗", "遺"), ("传", "傳"),
    ("统", "統"), ("研", "研"), ("究", "究"), ("资", "資"), ("料", "料"),
    ("库", "庫"), ("集", "集"), ("文", "文"), ("献", "獻"), ("论", "論"),
    ("语", "語"), ("词", "詞"), ("汇", "彙"), ("译", "譯"), ("读", "讀"),
    ("识", "識"), ("别", "別"), ("变", "變"), ("体", "體"), ("异", "異"),
    ("简", "簡"), ("繁", "繁"), ("历", "曆"), ("法", "法"), ("历", "歷"),
    ("国", "國"), ("际", "際"), ("亚", "亞"), ("欧", "歐"), ("美", "美"),
    ("澳", "澳"), ("陆", "陸"), ("岛", "島"), ("岭", "嶺"), ("南", "南"),
    ("北", "北"), ("乾", "乾"), ("隆", "隆"), ("嘉", "嘉"), ("庆", "慶"),
    ("绪", "緒"), ("统", "統"), ("祯", "禎"), ("乐", "樂"), ("历", "曆"),
    ("启", "啟"), ("国", "國"), ("宪", "憲"), ("验", "驗"), ("核", "核"),
    ("审", "審"), ("查", "查"), ("评", "評"), ("级", "級"), ("权", "權"),
    ("限", "限"), ("许", "許"), ("可", "可"), ("禁", "禁"), ("止", "止"),
    ("护", "護"), ("私", "私"), ("隐", "隱"), ("公", "公"), ("开", "開"),
)
ZH_TRAD_TO_SIMPLE = {trad: simp for simp, trad in _ZH_PAIRS}


def normalize_zh(text: str) -> str:
    """Fold traditional characters to simplified and lowercase for matching."""
    folded = "".join(ZH_TRAD_TO_SIMPLE.get(ch, ch) for ch in (text or ""))
    return re.sub(r"\s+", " ", folded).strip().lower()


def _load_yaml(path: Path) -> Any:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _read_frontmatter(path: Path) -> tuple[dict[str, Any], str]:
    """Return (frontmatter dict, first markdown H1 title)."""
    text = path.read_text(encoding="utf-8")
    fm: dict[str, Any] = {}
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            try:
                fm = yaml.safe_load(text[3:end]) or {}
            except yaml.YAMLError:
                fm = {}
    title = ""
    for line in text.splitlines():
        if line.startswith("# "):
            title = line[2:].strip()
            break
    return fm, title


def _blob_url(rel_path: str) -> str:
    return f"{REPO_BLOB_URL}/{rel_path.as_posix() if isinstance(rel_path, Path) else rel_path}"


def _build_match_vocab(root: Path) -> dict[str, Any]:
    """Collect real romanization hints and historical place aliases as search-only cues."""
    rom = _load_yaml(root / "data/names/dialect-romanizations.yml")
    romanization: list[dict[str, Any]] = []
    for group in rom.get("groups", []):
        hints = [
            {"text": h.get("text"), "variety": h.get("variety"), "caution": h.get("caution")}
            for h in group.get("hints", [])
            if h.get("text")
        ]
        romanization.append({
            "han": group.get("han"),
            "traditional": group.get("traditional"),
            "pinyin": group.get("pinyin"),
            "hints": hints,
        })
    places = _load_yaml(root / "data/places/historical-places.yml")
    place_aliases = [
        {
            "key": p.get("key"),
            "historical_name": p.get("historical_name"),
            "aliases": p.get("aliases", []),
            "modern_mapping": p.get("modern_mapping", []),
            "certainty": p.get("certainty"),
            "requires_verification": True,
        }
        for p in places.get("places", [])
    ]
    return {
        "notice": "拼音候选与历史地名别名仅作检索线索，不作为身份认定或亲属关系证据。",
        "zh_trad_to_simple": dict(ZH_TRAD_TO_SIMPLE),
        "romanization_groups": romanization,
        "historical_place_aliases": place_aliases,
    }


def _add_entry(items: list[dict[str, Any]], seen: set[str], entry: dict[str, Any]) -> None:
    key = f"{entry['category']}:{entry['id']}"
    if key in seen:
        raise ValueError(f"duplicate site index entry: {key}")
    seen.add(key)
    items.append(entry)


def _base_entry(
    *,
    category: str,
    entry_id: str,
    title: str,
    subtitle: str,
    url: str,
    summary: str,
    source_id: str = "",
    dataset_id: str = "",
    reuse_class: str = "",
    authorization_status: str = "",
    verification_status: str = "unknown",
    candidate_identity: bool = False,
    synthetic: bool = False,
    local: bool = False,
    tags: list[str] | None = None,
    match_basis: list[str] | None = None,
) -> dict[str, Any]:
    terms = [normalize_zh(title), normalize_zh(subtitle)]
    if tags:
        terms.extend(normalize_zh(t) for t in tags)
    return {
        "id": entry_id,
        "category": category,
        "title": title,
        "subtitle": subtitle,
        "summary": summary,
        "source_id": source_id,
        "dataset_id": dataset_id,
        "reuse_class": reuse_class,
        "authorization_status": authorization_status,
        "verification_status": verification_status,
        "candidate_identity": candidate_identity,
        "synthetic": synthetic,
        "local": local,
        "url": url,
        "match_basis": match_basis or ["chinese_zh_hans_hant"],
        "search_terms": [t for t in dict.fromkeys(terms) if t],
    }


def build_site_index(root: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    """Build (index, stats) strictly from real repository assets."""
    root = Path(root)
    items: list[dict[str, Any]] = []
    seen: set[str] = set()
    vocab = _build_match_vocab(root)

    registry = _load_yaml(root / "data/registry/sources.yml")
    sources = registry.get("sources", [])
    for src in sources:
        _add_entry(items, seen, _base_entry(
            category="source",
            entry_id=src["source_id"],
            title=src.get("source_name", src["source_id"]),
            subtitle=src.get("institution", ""),
            url=src.get("official_url") or _blob_url("data/registry/sources.yml"),
            summary=src.get("note", ""),
            source_id=src["source_id"],
            reuse_class=src.get("reuse_class", ""),
            authorization_status=src.get("status", ""),
            verification_status="verified_online" if src.get("last_verified") else "desk_checked",
            candidate_identity=False,
            tags=[*(src.get("region") or []), *(src.get("resource_type") or [])],
        ))

    datasets = _load_yaml(root / "data/catalog/datasets.yml").get("datasets", [])
    for ds in datasets:
        _add_entry(items, seen, _base_entry(
            category="dataset",
            entry_id=ds["dataset_id"],
            title=ds.get("title", ds["dataset_id"]),
            subtitle=ds.get("description", ""),
            url=_blob_url("data/catalog/datasets.yml"),
            summary=ds.get("description", ""),
            source_id=ds.get("source_id", ""),
            dataset_id=ds["dataset_id"],
            reuse_class="open_redistributable" if ds.get("redistribution_status") == "public_allowed" else "open_metadata_only" if ds.get("redistribution_status") == "metadata_only" else "not_allowed",
            authorization_status=ds.get("redistribution_status", ""),
            verification_status=ds.get("permission_status", ""),
            tags=[ds.get("license", "")],
        ))

    topics = _load_yaml(root / "data/catalog/topics/index.json")["topics"]
    for topic in topics:
        _add_entry(items, seen, _base_entry(
            category="topic",
            entry_id=topic["topic_id"],
            title=topic.get("title", topic["topic_id"]),
            subtitle=topic.get("topic_group", ""),
            url=_blob_url(topic["path"]),
            summary="；".join(topic.get("red_lines", [])),
            source_id=",".join(topic.get("source_ids", [])),
            dataset_id=",".join(topic.get("dataset_ids", [])),
            authorization_status=topic.get("status", ""),
            verification_status="needs_verification",
            tags=topic.get("entity_models", []),
        ))

    seeds = _load_yaml(root / "data/public/literature-seeds.json")
    for rec in seeds.get("records", []):
        doi = rec.get("doi", "")
        _add_entry(items, seen, _base_entry(
            category="literature",
            entry_id=rec["literature_id"],
            title=rec.get("title", rec["literature_id"]),
            subtitle=f"{rec.get('journal', '')} · {rec.get('publication_date', '')}",
            url=f"https://doi.org/{doi}" if doi else _blob_url("data/public/literature-seeds.json"),
            summary=f"书目事实记录；摘要权利：{rec.get('abstract_rights', 'not_reproduced')}；{rec.get('sample_count_note', '')}",
            source_id="UROOT-DERIVED-RESEARCH",
            dataset_id=seeds.get("dataset_id", ""),
            reuse_class="open_redistributable",
            authorization_status="public_allowed_bibliographic_facts_only",
            verification_status=rec.get("verification_status", "needs_verification"),
            tags=[*(rec.get("topic_ids") or []), doi],
            match_basis=["chinese_zh_hans_hant", "doi_exact"],
        ))

    for sub, category in (("research-topics", "literature_topic"), ("collections", "literature_collection")):
        for path in sorted((root / "literature" / sub).glob("*.md")):
            _, title = _read_frontmatter(path)
            entry_id = path.stem
            _add_entry(items, seen, _base_entry(
                category=category,
                entry_id=entry_id,
                title=title or entry_id,
                subtitle=sub,
                url=_blob_url(f"literature/{sub}/{path.name}"),
                summary="统一文献主题 / 专题集合索引；仅登记书目与外链，不内嵌受限全文。",
                authorization_status="planned_index_only",
                verification_status="needs_verification",
                tags=[entry_id],
            ))

    archive_files = sorted((root / "archives").rglob("*.md"))
    archive_files = [p for p in archive_files if p.name != "README.md"]
    for path in archive_files:
        _, title = _read_frontmatter(path)
        rel = path.relative_to(root / "archives").with_suffix("").as_posix()
        entry_id = re.sub(r"[^A-Za-z0-9]+", "-", rel).strip("-")
        _add_entry(items, seen, _base_entry(
            category="archive_guide",
            entry_id=f"ARCH-{entry_id}",
            title=title or entry_id,
            subtitle=path.relative_to(root / "archives").parent.as_posix(),
            url=_blob_url(path.relative_to(root).as_posix()),
            summary="档案检索指南；提供机构、馆藏与查档路径说明，不代表已在线核验或已入库记录。",
            authorization_status="guide_only",
            verification_status="needs_verification",
            local=True,
        ))

    for path in sorted((root / "reference").glob("*.md")):
        _, title = _read_frontmatter(path)
        entry_id = path.stem
        _add_entry(items, seen, _base_entry(
            category="reference",
            entry_id=f"REF-{entry_id}",
            title=title or entry_id,
            subtitle="reference",
            url=_blob_url(path.relative_to(root).as_posix()),
            summary="uRoot 研究方法与数据契约参考文档。",
            authorization_status="guide_only",
            verification_status="desk_checked",
            local=True,
        ))

    # Search-only hint tables (real public assets, never identity evidence).
    for p in vocab["historical_place_aliases"]:
        _add_entry(items, seen, _base_entry(
            category="hint_table",
            entry_id=f"PLACE-{p['key']}",
            title=p.get("historical_name") or p["key"],
            subtitle="历史地名检索提示",
            url=_blob_url("data/places/historical-places.yml"),
            summary="；".join([
                "别名：" + "、".join(p.get("aliases", [])),
                "今地映射：" + "、".join(p.get("modern_mapping", [])),
                f"映射确定性：{p.get('certainty')}；所有映射 requires_verification=true，不自动改写族谱原文地名。",
            ]),
            source_id="UROOT-DERIVED-RESEARCH",
            reuse_class="open_redistributable",
            authorization_status="search_hint_only",
            verification_status="needs_verification",
            tags=[*p.get("aliases", []), *p.get("modern_mapping", [])],
            match_basis=["chinese_zh_hans_hant", "historical_place_alias"],
        ))

    for g in vocab["romanization_groups"]:
        hints = "；".join(f"{h['text']}（{h.get('variety', '')}）" for h in g.get("hints", []))
        caution = "；".join(h["caution"] for h in g.get("hints", []) if h.get("caution"))
        _add_entry(items, seen, _base_entry(
            category="hint_table",
            entry_id=f"ROM-{normalize_zh(g.get('han', ''))}",
            title=f"{g.get('han', '')} / {g.get('traditional', '')}（{g.get('pinyin', '')}）",
            subtitle="姓氏方言罗马字检索提示",
            url=_blob_url("data/names/dialect-romanizations.yml"),
            summary=f"常见拼式：{hints}。仅作检索线索，不是同一人证据；{caution}",
            source_id="UROOT-DERIVED-RESEARCH",
            reuse_class="open_redistributable",
            authorization_status="search_hint_only",
            verification_status="desk_checked",
            tags=[g.get("pinyin", ""), *[h["text"] for h in g.get("hints", [])]],
            match_basis=["chinese_zh_hans_hant", "pinyin_candidate"],
        ))

    era_years = _load_yaml(root / "data/calendar/era-years.yml").get("eras", [])
    for era in era_years:
        _add_entry(items, seen, _base_entry(
            category="hint_table",
            entry_id=f"ERA-{normalize_zh(era['name'])}",
            title=f"{era['name']}（{era.get('dynasty', '')}）",
            subtitle=f"{era.get('start', '')}–{era.get('end', '')} · 年号纪年换算提示",
            url=_blob_url("data/calendar/era-years.yml"),
            summary="确定性年份换算线索；年号年对应农历年，月/日换算需农历库或人工核对，不替代原始日期。",
            source_id="UROOT-DERIVED-RESEARCH",
            reuse_class="open_redistributable",
            authorization_status="search_hint_only",
            verification_status="desk_checked",
            tags=[*era.get("aliases", [])],
            match_basis=["chinese_zh_hans_hant"],
        ))

    # Surname encyclopedia (Prompt 03 / 1.0): surname-level origin claims only,
    # never a clan/person link. 同姓≠同宗.
    surname_dir = root / "data/ancestry/surnames"
    surname_profiles: list[dict[str, Any]] = []
    for path in sorted(surname_dir.glob("*.yml")):
        profile = _load_yaml(path)
        if not isinstance(profile, dict) or not profile.get("surname_id"):
            continue
        surname_profiles.append(profile)
        sid = profile["surname_id"]
        roman = "、".join(
            str(r.get("text", "")) for r in (profile.get("romanizations") or []) if r.get("text")
        )
        _add_entry(items, seen, _base_entry(
            category="surname",
            entry_id=sid,
            title=f"{profile.get('character', '')}（{profile.get('pinyin', '')}）",
            subtitle=f"{sid} · 姓氏源流说法（不指向任何具体个人或家族）",
            url=_blob_url(path.relative_to(root).as_posix()),
            summary=(
                f"{profile.get('population_note', '')} 方言罗马字候选：{roman}。"
                "源流说法仅作检索线索，同姓≠同宗，不构成血缘结论。"
            ),
            source_id="UROOT-DERIVED-RESEARCH",
            reuse_class="open_redistributable",
            authorization_status=profile.get("rights_status", "public_derived_reference"),
            verification_status=profile.get("verification_status", "desk_checked"),
            candidate_identity=False,
            tags=[profile.get("character", ""), profile.get("traditional", ""),
                  profile.get("pinyin", ""), *[r.get("text", "") for r in (profile.get("romanizations") or [])]],
            match_basis=["chinese_zh_hans_hant", "pinyin_candidate"],
        ))

    # Clan cultural labels (Prompt 04 / 1.0): hall_name / prefecture are cultural
    # labels, never blood-lineage facts; no living-person names.
    clan_dir = root / "data/ancestry/clans"
    clan_records: list[dict[str, Any]] = []
    for path in sorted(clan_dir.glob("*.yml")):
        if path.name.endswith(".branches.yml"):
            continue
        record = _load_yaml(path)
        if not isinstance(record, dict) or not record.get("clan_id"):
            continue
        clan_records.append(record)
        cid = record["clan_id"]
        _add_entry(items, seen, _base_entry(
            category="clan",
            entry_id=cid,
            title=f"{record.get('clan_name', cid)}",
            subtitle=f"{record.get('surname_id', '')} · 宗族文化标签（堂号/郡望，非血缘事实）",
            url=_blob_url(path.relative_to(root).as_posix()),
            summary=(
                f"堂号：{record.get('hall_name', '')}；郡望：{record.get('prefecture', '')}；"
                f"地域：{record.get('region', '')}。郡望/堂号是文化标签，同姓≠同宗，不构成血缘结论。"
            ),
            source_id="UROOT-DERIVED-RESEARCH",
            reuse_class="open_redistributable",
            authorization_status=record.get("rights_status", "public_derived_reference"),
            verification_status=record.get("verification_status", "desk_checked"),
            candidate_identity=False,
            tags=[record.get("hall_name", ""), record.get("prefecture", ""),
                  record.get("surname_id", ""), record.get("region", "")],
            match_basis=["chinese_zh_hans_hant"],
        ))

    # Jiapu catalog / edition / volume (Prompt 05 / 1.0): catalog-level metadata only,
    # no page images, no living-person data, no invented catalog numbers.
    jiapu_dir = root / "data/ancestry/jiapu"
    jiapu_catalogs: list[dict[str, Any]] = []
    for path in sorted(jiapu_dir.glob("JIC-*.yml")):
        record = _load_yaml(path)
        if not isinstance(record, dict) or not record.get("catalog_id"):
            continue
        jiapu_catalogs.append(record)
        jcid = record["catalog_id"]
        _add_entry(items, seen, _base_entry(
            category="jiapu",
            entry_id=jcid,
            title=str(record.get("title", jcid)),
            subtitle=f"{record.get('surname_id', '')} · 家谱馆藏目录级条目（目录/版本/卷册，非谱页影像）",
            url=_blob_url(path.relative_to(root).as_posix()),
            summary=(
                f"藏所：{record.get('holding_institution', '')}；目录号：{record.get('catalog_ref', '')}；"
                f"版本数：{record.get('edition_count', '')}。仅登记目录级信息，不发布谱页影像，同姓≠同宗。"
            ),
            source_id="UROOT-DERIVED-RESEARCH",
            reuse_class="open_redistributable",
            authorization_status=record.get("rights_status", "public_derived_reference"),
            verification_status=record.get("verification_status", "desk_checked"),
            candidate_identity=False,
            tags=[record.get("surname_id", ""), str(record.get("catalog_ref", "")),
                  str(record.get("holding_institution", "")), str(record.get("region", ""))],
            match_basis=["chinese_zh_hans_hant"],
        ))

    # Y-DNA tree reference (Prompt 06 / 1.0): population-genetics backbone only,
    # no personal DNA results, no family-lineage conclusions.
    ytree_dir = root / "data/ancestry/ytree"
    ytree_nodes: list[dict[str, Any]] = []
    for path in sorted(ytree_dir.glob("YT-*.yml")):
        node = _load_yaml(path)
        if not isinstance(node, dict) or not node.get("node_id"):
            continue
        ytree_nodes.append(node)
        nid = node["node_id"]
        _add_entry(items, seen, _base_entry(
            category="ytree",
            entry_id=nid,
            title=str(node.get("name", nid)),
            subtitle=f"{node.get('haplogroup', '')} · 群体遗传学单倍群参考（群体遗传≠个人家系）",
            url=_blob_url(path.relative_to(root).as_posix()),
            summary=(
                f"父节点：{node.get('parent_id') or '根'}；{node.get('geographic_note', '')} "
                "定义标记以 ISOGG 外链为准，不展示任何个人 DNA 结果或家系结论。"
            ),
            source_id="ISOGG-Y-DNA",
            reuse_class="open_metadata_only",
            authorization_status="metadata_only",
            verification_status=node.get("verification_status", "desk_checked"),
            candidate_identity=False,
            tags=[str(node.get("haplogroup", "")), "Y-DNA", "群体遗传"],
            match_basis=["chinese_zh_hans_hant"],
        ))

    # Migration & historical places (Prompt 07 / 1.0): direction-only clues and
    # 1:1 place-name derivations; no invented routes, dates, ports or coordinates.
    migration_dir = root / "data/ancestry/migration"
    migration_events: list[dict[str, Any]] = []
    for path in sorted(migration_dir.glob("MIG-*.yml")):
        event = _load_yaml(path)
        if not isinstance(event, dict) or not event.get("event_id"):
            continue
        migration_events.append(event)
        eid = event["event_id"]
        _add_entry(items, seen, _base_entry(
            category="migration_event",
            entry_id=eid,
            title=f"{event.get('surname_id', '')} · 迁徙方向线索（{event.get('era', '')}）",
            subtitle=f"{event.get('from_place', '')} → {event.get('to_place', '')} · 仅方向性参考（迁徙方向≠已证到达地）",
            url=_blob_url(path.relative_to(root).as_posix()),
            summary=(
                f"派生自 {event.get('claim_ref', '')}；来源方向：{event.get('from_place', '')}，"
                f"方向：{event.get('to_place', '')}。不指向个人，不编造日期/船名/港口/路线/同行人/原因。"
            ),
            source_id="UROOT-DERIVED-RESEARCH",
            reuse_class="open_redistributable",
            authorization_status=event.get("rights_status", "public_derived_reference"),
            verification_status=event.get("verification_status", "desk_checked"),
            candidate_identity=False,
            tags=[str(event.get("surname_id", "")), str(event.get("era", "")),
                  str(event.get("from_place", "")), str(event.get("to_place", ""))],
            match_basis=["chinese_zh_hans_hant"],
        ))

    places_dir = root / "data/ancestry/places"
    historical_places: list[dict[str, Any]] = []
    for path in sorted(places_dir.glob("HPL-*.yml")):
        place = _load_yaml(path)
        if not isinstance(place, dict) or not place.get("place_id"):
            continue
        historical_places.append(place)
        pid = place["place_id"]
        _add_entry(items, seen, _base_entry(
            category="historical_place",
            entry_id=pid,
            title=str(place.get("historical_name", pid)),
            subtitle=f"今：{place.get('modern_name', '')} · 历史地名参考（历史地名≠唯一现代区划）",
            url=_blob_url(path.relative_to(root).as_posix()),
            summary=(
                f"别名：{'、'.join(place.get('historical_names', []))}；"
                f"今地映射：{'、'.join(place.get('modern_names', []))}；"
                f"映射确定性：{place.get('certainty')}。年代口径待考，coordinates=null，不编造坐标或沿革。"
            ),
            source_id="UROOT-DERIVED-RESEARCH",
            reuse_class="open_redistributable",
            authorization_status=place.get("rights_status", "public_derived_reference"),
            verification_status=place.get("verification_status", "desk_checked"),
            candidate_identity=False,
            tags=[str(place.get("historical_name", "")), str(place.get("modern_name", "")),
                  str(place.get("mapping_type", "")), *place.get("historical_names", [])],
            match_basis=["chinese_zh_hans_hant", "historical_place_alias"],
        ))

    # Ancestry services (Prompt 09 / 1.0): service offerings and consultation stages are
    # read-only reference; no promise to find ancestors, no sensitive fields, submissions
    # default private and require explicit opt-in before any publication.
    services_dir = root / "data/ancestry/services"
    service_offerings: list[dict[str, Any]] = []
    for path in sorted(services_dir.glob("SRV-*.yml")):
        svc = _load_yaml(path)
        if not isinstance(svc, dict) or not svc.get("service_id"):
            continue
        service_offerings.append(svc)
        sid = svc["service_id"]
        _add_entry(items, seen, _base_entry(
            category="service_offering",
            entry_id=sid,
            title=str(svc.get("title", sid)),
            subtitle=f"{sid} · 祖源服务参考（不保证找到祖先；提交材料默认私有）",
            url=_blob_url(path.relative_to(root).as_posix()),
            summary=(
                f"服务范围：{svc.get('service_scope', '')} 交付：{svc.get('deliverable', '')} "
                "不收集身份证件号/住址等敏感信息；公开前须显式授权；caveat「服务协助≠已证祖源」。"
            ),
            source_id="UROOT-DERIVED-RESEARCH",
            reuse_class="open_redistributable",
            authorization_status=svc.get("rights_status", "public_derived_reference"),
            verification_status=svc.get("verification_status", "desk_checked"),
            candidate_identity=False,
            tags=[str(svc.get("title", "")), sid, "祖源服务", "服务协助≠已证祖源"],
            match_basis=["chinese_zh_hans_hant"],
        ))

    consultation_stages: list[dict[str, Any]] = []
    for path in sorted(services_dir.glob("CST-*.yml")):
        stg = _load_yaml(path)
        if not isinstance(stg, dict) or not stg.get("stage_id"):
            continue
        consultation_stages.append(stg)
        stid = stg["stage_id"]
        _add_entry(items, seen, _base_entry(
            category="consultation_stage",
            entry_id=stid,
            title=f"第 {stg.get('stage_order', '')} 阶段 · {stg.get('title', stid)}",
            subtitle=f"{stid} · 咨询流程参考（默认私有；不收集敏感信息）",
            url=_blob_url(path.relative_to(root).as_posix()),
            summary=(
                f"目标：{stg.get('objective', '')} "
                f"隐私：{stg.get('privacy_rule', '')} 页码级证据引用既有 EvidenceFragment，不合并 schema。"
            ),
            source_id="UROOT-DERIVED-RESEARCH",
            reuse_class="open_redistributable",
            authorization_status=stg.get("rights_status", "public_derived_reference"),
            verification_status=stg.get("verification_status", "desk_checked"),
            candidate_identity=False,
            tags=[str(stg.get("title", "")), stid, "咨询流程"],
            match_basis=["chinese_zh_hans_hant"],
        ))

    synthetic_dir = root / "data/fixtures/synthetic"
    for path in sorted(synthetic_dir.rglob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        if not (data.get("synthetic") and data.get("fictional")):
            raise ValueError(f"synthetic fixture missing marker: {path}")
        entry_id = path.stem
        _add_entry(items, seen, _base_entry(
            category="synthetic_fixture",
            entry_id=entry_id,
            title=f"虚构结构样本 · {entry_id}",
            subtitle=data.get("dataset_id", ""),
            url=_blob_url(path.relative_to(root).as_posix()),
            summary="纯虚构结构测试样本（synthetic / fictional），仅用于验证字段与流程，绝不代表真实人物、家谱、迁徙或 DNA 记录。",
            source_id=data.get("source_id", ""),
            dataset_id=data.get("dataset_id", ""),
            reuse_class="open_redistributable",
            authorization_status="public_allowed_structural_fixture_only",
            verification_status="synthetic_not_real",
            synthetic=True,
            tags=[str(data.get("marker", "")), "synthetic", "fictional", "虚构"],
        ))

    # Recomputable, honest statistics — never fabricate real external record counts.
    public_datasets = [d for d in datasets if d.get("redistribution_status") == "public_allowed"]
    real_external_records = sum(
        int(d.get("record_count") or 0)
        for d in datasets
        if d.get("redistribution_status") != "public_allowed"
    )
    checksums = _load_yaml(root / "data/manifests/checksums.json")
    stats = {
        "schema": SITE_STATS_SCHEMA,
        "version": SITE_INDEX_VERSION,
        "counted_at": datetime.now(timezone.utc).date().isoformat(),
        "generated_by": "scripts/site-index-build",
        "recompute_command": "scripts/site-index-build",
        "generated_from": [
            "data/registry/sources.yml",
            "data/catalog/datasets.yml",
            "data/catalog/topics/index.json",
            "data/public/literature-seeds.json",
            "data/derived/normalized-places.yml",
            "data/fixtures/synthetic/**",
            "data/manifests/checksums.json",
            "data/calendar/era-years.yml",
            "data/names/dialect-romanizations.yml",
            "data/places/historical-places.yml",
            "data/ancestry/surnames/*.yml",
            "data/ancestry/claims/*.yml",
            "data/ancestry/clans/*.yml",
            "data/ancestry/jiapu/*.yml",
            "data/ancestry/ytree/*.yml",
            "data/ancestry/migration/*.yml",
            "data/ancestry/places/*.yml",
            "data/ancestry/services/*.yml",
            "literature/**",
            "archives/**",
            "reference/**",
        ],
        "counts": {
            "sources": len(sources),
            "sources_desk_checked": sum(1 for s in sources if s.get("operational_status") == "desk_checked"),
            "sources_ingested": sum(1 for s in sources if s.get("operational_status") == "ingested"),
            "datasets": len(datasets),
            "datasets_public_allowed": len(public_datasets),
            "topics": len(topics),
            "literature_topics": sum(1 for i in items if i["category"] == "literature_topic"),
            "literature_collections": sum(1 for i in items if i["category"] == "literature_collection"),
            "bibliography_cards": len(list((root / "literature/bibliography").glob("LIT-*.md"))),
            "seed_literature_records": len(seeds.get("records", [])),
            "archive_guides": len(archive_files),
            "reference_docs": len(list((root / "reference").glob("*.md"))),
            "checksum_files": len(checksums.get("files", [])),
            "era_year_entries": len(era_years),
            "romanization_groups": len(vocab["romanization_groups"]),
            "historical_place_entries": len(vocab["historical_place_aliases"]),
            "hint_table_entries": sum(1 for i in items if i["category"] == "hint_table"),
            "surname_profiles": len(surname_profiles),
            "surname_origin_claims": sum(
                len(_load_yaml(root / "data/ancestry/claims" / f"{p['surname_id']}.yml").get("claims", []))
                for p in surname_profiles
                if (root / "data/ancestry/claims" / f"{p['surname_id']}.yml").exists()
            ),
            "clan_records": len(clan_records),
            "clan_branches": sum(
                len(_load_yaml(root / "data/ancestry/clans" / f"{c['clan_id']}.branches.yml").get("branches", []))
                for c in clan_records
                if (root / "data/ancestry/clans" / f"{c['clan_id']}.branches.yml").exists()
            ),
            "jiapu_catalogs": len(jiapu_catalogs),
            "jiapu_editions": sum(
                1 for _ in (root / "data/ancestry/jiapu").glob("JIE-*.yml")
            ),
            "jiapu_volumes": sum(
                1 for _ in (root / "data/ancestry/jiapu").glob("JIV-*.yml")
            ),
            "ytree_nodes": len(ytree_nodes),
            "ytree_branches": (
                len(_load_yaml(root / "data/ancestry/ytree/ytree.branches.yml").get("branches", []))
                if (root / "data/ancestry/ytree/ytree.branches.yml").exists() else 0
            ),
            "migration_events": len(migration_events),
            "historical_places": len(historical_places),
            "service_offerings": len(service_offerings),
            "consultation_stages": len(consultation_stages),
            "synthetic_fixture_files": sum(1 for i in items if i["category"] == "synthetic_fixture"),
            "synthetic_fixture_records": sum(
                len(json.loads(p.read_text(encoding="utf-8")).get("records", []))
                for p in synthetic_dir.rglob("*.json")
            ),
            "real_external_dataset_records": real_external_records,
            "indexed_items": len(items),
            "indexed_by_category": {
                cat: sum(1 for i in items if i["category"] == cat) for cat in CATEGORIES
            },
        },
        "definitions": {
            "real_external_dataset_records": "已接入并授权记录级查询/再发布的外部数据集记录总数；当前为 0 表示尚未接入任何真实外部数据集。",
            "sources_desk_checked": "operational_status 为 desk_checked 的来源数（Prompt 02 运营状态枚举，29 来源全部为案头核对）。",
            "sources_ingested": "operational_status 为 ingested 的来源数（当前为 0，尚未接入任何真实外部记录）。",
            "seed_literature_records": "CC0 种子书目事实条目，仅 DOI/题名/期刊/年份，不含摘要或全文。",
            "synthetic_fixture_records": "纯虚构结构测试样本记录，仅供字段与流程测试，不计为真实研究数据。",
            "surname_profiles": "中国姓氏百科首批姓氏条目数（SurnameProfile，仅声称源流说法，同姓≠同宗）。",
            "surname_origin_claims": "姓氏源流说法条目数（SurnameOriginClaim，每条带 caveat=同姓≠同宗，不构成血缘结论）。",
            "clan_records": "宗族文化标签条目数（ClanRecord，堂号/郡望为文化标签，非血缘事实，不含在世者）。",
            "clan_branches": "宗族支派条目数（ClanBranch，ancestor_note 为待考提示，未编造迁祖名讳与世系）。",
            "jiapu_catalogs": "家谱馆藏目录级条目数（JiapuCatalog，仅目录级信息，不发布谱页影像）。",
            "jiapu_editions": "家谱版本条目数（JiapuEdition，digitization_status/rights_status 必填）。",
            "jiapu_volumes": "家谱卷册占位条目数（JiapuVolume，不编造页码级证据片段）。",
            "ytree_nodes": "Y-DNA 单倍群主干参考节点数（YTreeNode，群体遗传学层面，不展示任何个人 DNA 结果）。",
            "ytree_branches": "Y-DNA 树参考分支数（YTreeBranch，定义标记以 ISOGG 外链为准，不镜像）。",
            "migration_events": "迁徙脉络方向性参考数（MigrationEvent，caveat「迁徙方向≠已证到达地」，不指向个人，不编造日期/船名/港口/路线/同行人/原因）。",
            "historical_places": "历史地名公开参考实体数（HistoricalPlace，一对一派生自 data/places/historical-places.yml，caveat「历史地名≠唯一现代区划」，coordinates 恒为 null）。",
            "service_offerings": "祖源服务公开参考条目数（ServiceOffering，不保证找到祖先、不收集敏感信息、提交材料默认私有且公开须显式授权，caveat「服务协助≠已证祖源」）。",
            "consultation_stages": "祖源咨询流程公开参考阶段数（ConsultationStage，页码级证据引用既有 EvidenceFragment，不合并 schema）。",
            "indexed_items": "静态搜索索引中的可浏览条目数（含来源、数据集、专题、指南、文献索引、姓氏百科、宗族与支派、家谱目录、Y-DNA 树、迁徙脉络、历史地名、祖源服务、咨询流程与虚构结构样本）。",
        },
        "honesty_notes": [
            "本统计仅由仓库真实文件复算，不构造虚假馆藏量、人物量或迁徙记录量。",
            "14 个家谱/迁徙专题、14 文献主题与 12 专题集合均为 planned_index_only。",
            "外部真实数据集尚未接入；需要 API Key 或逐数据集授权的来源仅登记索引与外链。",
            "虚构结构样本单独标记，绝不与真实记录混算；外部历史人物一律 Candidate Identity。",
            "姓氏百科仅收录姓氏层面的源流说法与检索线索，同姓≠同宗，不指向具体家族世系（candidate_identity=false）；不构造族谱世系或人物。",
            "宗族文化标签（堂号/郡望）是文化标签而非血缘事实，living_person_excluded=true；不采集活人族谱，不含在世者姓名。",
            "家谱目录只登记馆藏目录级信息，不发布谱页影像；catalog_ref 等未核项一律「待核」，image_publication_allowed=false。",
            "Y-DNA 树仅展示群体遗传学主干分类，caveat「群体遗传≠个人家系」；不展示任何个人 DNA 结果或家系结论，定义标记以 ISOGG 外链为准。",
            "迁徙脉络只登记方向性线索，caveat「迁徙方向≠已证到达地」；不指向个人，不编造日期/船名/港口/路线/同行人/原因；历史地名一对一派生自既有检索提示表，coordinates 恒为 null，不编造坐标或沿革。",
            "祖源服务仅登记服务范围与咨询流程参考，不保证找到祖先、不编造价格/案例/成功率；不收集身份证件号、住址等敏感信息，用户提交材料默认私有、公开前须显式授权；页码级证据引用既有 EvidenceFragment，不合并 schema，永不自动写入正式 Obsidian Vault。",
            "GitHub Pages 为纯静态站点，无后端数据库与服务器 API Key；检索在浏览器本地完成。",
            "真实 AI Provider 网关、外部在线查档与盲评、真实 OCR/HTR 模型接入均标注待验证 / Planned。",
        ],
    }

    index = {
        "schema": SITE_INDEX_SCHEMA,
        "version": SITE_INDEX_VERSION,
        "data_hub_version": DATA_HUB_SCHEMA_VERSION,
        "categories": list(CATEGORIES),
        "match_vocab": vocab,
        "items": items,
    }
    return index, stats


def write_site_index(root: Path, out_dir: Path | None = None) -> tuple[Path, Path]:
    root = Path(root)
    out = Path(out_dir) if out_dir else root / "docs" / "data"
    out.mkdir(parents=True, exist_ok=True)
    index, stats = build_site_index(root)
    index_path = out / "research-index.json"
    stats_path = out / "research-stats.json"
    index_path.write_text(json.dumps(index, ensure_ascii=False, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    stats_path.write_text(json.dumps(stats, ensure_ascii=False, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    return index_path, stats_path


def check_site_index(root: Path, out_dir: Path | None = None) -> list[str]:
    """Return list of differences; empty means generated files are up to date."""
    root = Path(root)
    out = Path(out_dir) if out_dir else root / "docs" / "data"
    index, stats = build_site_index(root)
    diffs: list[str] = []
    for name, expected in (("research-index.json", index), ("research-stats.json", stats)):
        path = out / name
        if not path.exists():
            diffs.append(f"missing: {path}")
            continue
        actual = json.loads(path.read_text(encoding="utf-8"))
        if name == "research-stats.json":
            actual.pop("counted_at", None)
            expected = {k: v for k, v in expected.items() if k != "counted_at"}
        if actual != expected:
            diffs.append(f"out of date: {path} (run scripts/site-index-build)")
    return diffs

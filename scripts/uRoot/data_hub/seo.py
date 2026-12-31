"""Prompt 11 — deterministic SEO structured data, sitemap and search discovery.

Scope (roadmap 07_IMPLEMENTATION_PHASES.md, Phase D / Prompt 11):
  - 结构化数据 (schema.org JSON-LD via <script type="application/ld+json">)
  - sitemap (deterministic, covering every real public page + real index anchors)
  - 站内搜索 (browser-local discovery: ?q= deep link + real-index-derived suggestions)

Honesty boundaries (non-negotiable):
  - Only describe real, existing public pages and real index items.
  - No aggregateRating / review / offers / price / Person / personal DNA / fake
    Dataset distribution / invented contact details / invented statistics.
  - real_external_dataset_records stays 0; suggestions are derived from real items.
  - lastmod uses the real data snapshot date (research-stats.json counted_at),
    explicitly documented as such rather than pretending per-file edit times.
  - All generated JSON-LD is schema.org draft-safe, @graph shaped, inLanguage zh-CN.
"""
from __future__ import annotations

import html as _html
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
DOCS = ROOT / "docs"
DATA = DOCS / "data"
SITE_ORIGIN = "https://zhubao315.github.io/uRoot"
SCHEMA_CONTEXT = "https://schema.org"
LANGUAGE = "zh-CN"
LICENSE_URL = "https://opensource.org/licenses/MIT"
GITHUB_URL = "https://github.com/zhubao315/uRoot"

# Marker pair for idempotent JSON-LD injection into each static HTML page.
MARK_BEGIN = "<!-- uRoot:seo-jsonld:begin -->"
MARK_END = "<!-- uRoot:seo-jsonld:end -->"

# Forbidden JSON-LD keys: would assert facts uRoot does not hold or invent data.
FORBIDDEN_KEYS = (
    "aggregateRating",
    "review",
    "offers",
    "price",
    "priceCurrency",
    "foundingDate",
    "email",
    "telephone",
    "address",
    "numberOfItems",
)

# Page priority / changefreq — deterministic, honest, no fabricated freshness.
PAGE_META: dict[str, tuple[str, str, str]] = {
    "index.html": ("1.0", "weekly", "WebPage"),
    "atlas": ("0.9", "weekly", "WebApplication"),
    "research-center.html": ("0.8", "weekly", "WebPage"),
    "surnames.html": ("0.8", "weekly", "CollectionPage"),
    "clans.html": ("0.8", "weekly", "CollectionPage"),
    "jiapu.html": ("0.8", "weekly", "CollectionPage"),
    "ytree.html": ("0.8", "weekly", "CollectionPage"),
    "migration.html": ("0.8", "weekly", "CollectionPage"),
    "services.html": ("0.8", "weekly", "CollectionPage"),
}

# Content-domain pages that double as站内搜索 discovery entry points.
CONTENT_DOMAINS: tuple[tuple[str, str, str], ...] = (
    ("surnames.html", "surname", "姓氏百科"),
    ("clans.html", "clan", "宗族与支派"),
    ("jiapu.html", "jiapu", "家谱目录"),
    ("ytree.html", "ytree", "Y-DNA 树"),
    ("migration.html", "migration_event", "迁徙与历史地名"),
    ("services.html", "service_offering", "祖源服务"),
)

HONESTY_NOTES = (
    "结构化数据仅描述真实存在的公开页面、站内搜索入口与单一品牌组织；不含聚合评分、评论、报价、个人 DNA、真人世系或未核实联系方式。",
    "sitemap 覆盖全部真实静态页、/atlas/ 与首页真实锚点；lastmod 取 research-stats.json 的数据快照日期 counted_at，并非逐页面精确编辑时间。",
    "站内搜索为浏览器本地检索，SearchAction 指向 research-center.html?q=；检索建议全部一对一派生自真实静态索引条目，不编造词条。",
    "real_external_dataset_records 如实为 0；同姓≠同宗、同宗说法≠已证血缘、史实确凿≠世系已证三条概念边界适用于全部结构化描述。",
)

CONCEPTUAL_BOUNDARIES = (
    "同姓 ≠ 同宗",
    "同宗说法 ≠ 已证血缘",
    "史实确凿 ≠ 世系已证",
)


def _load_json(name: str) -> dict[str, Any]:
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def _read_html(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _line_ending(raw: bytes) -> str:
    return "\r\n" if raw.count(b"\r\n") else "\n"


def _page_head_meta(text: str) -> dict[str, str]:
    """Parse the real <title>, meta description, canonical and <h1> from a page."""
    title = re.search(r"<title>(.*?)</title>", text, re.S)
    desc = re.search(r'<meta name="description" content="(.*?)"', text, re.S)
    canonical = re.search(r'<link rel="canonical" href="(.*?)"', text, re.S)
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", text, re.S)
    return {
        "title": _html.unescape(title.group(1)).strip() if title else "",
        "description": _html.unescape(desc.group(1)).strip() if desc else "",
        "canonical": canonical.group(1).strip() if canonical else "",
        "h1": _html.unescape(re.sub(r"<[^>]+>", "", h1.group(1))).strip() if h1 else "",
    }


def _real_anchors() -> list[str]:
    """Return real id=\"...\" anchors on the landing page, in document order."""
    text = _read_html(DOCS / "index.html")
    return re.findall(r'\bid="([a-z][a-z0-9-]+)"', text)


def build_sitemap(counted_at: str) -> str:
    """Deterministically render sitemap.xml from real pages + real landing anchors."""
    lastmod = counted_at[:10]
    urls: list[tuple[str, str, str]] = []
    # 1. Real static pages (docs/*.html) plus the /atlas/ app entry.
    for name, (priority, freq, _) in PAGE_META.items():
        if name == "atlas":
            loc = f"{SITE_ORIGIN}/atlas/"
        elif name == "index.html":
            loc = f"{SITE_ORIGIN}/"
        else:
            assert (DOCS / name).is_file(), name
            loc = f"{SITE_ORIGIN}/{name}"
        urls.append((loc, freq, priority))
    # 2. Real landing-page anchors, derived from the actual HTML ids.
    anchors = [a for a in _real_anchors() if a in {
        "explore", "surnames", "clans", "y-dna", "migration", "services", "resources",
    }]
    anchor_priority = {
        "explore": "0.7", "surnames": "0.7", "clans": "0.7",
        "y-dna": "0.7", "migration": "0.7", "services": "0.6", "resources": "0.6",
    }
    for anchor in anchors:
        urls.append((f"{SITE_ORIGIN}/#{anchor}", "weekly", anchor_priority[anchor]))

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for loc, freq, priority in urls:
        lines.append(
            f"  <url><loc>{loc}</loc><lastmod>{lastmod}</lastmod>"
            f"<changefreq>{freq}</changefreq><priority>{priority}</priority></url>"
        )
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


def build_robots() -> str:
    return (
        "User-agent: *\n"
        "Allow: /\n"
        f"Sitemap: {SITE_ORIGIN}/sitemap.xml\n"
    )


def _organization_graph() -> dict[str, Any]:
    """Single-brand Organization; no invented contact/founding/address fields."""
    return {
        "@type": "Organization",
        "@id": f"{SITE_ORIGIN}/#organization",
        "name": "uRoot",
        "url": SITE_ORIGIN,
        "description": "全球华人祖源与家族历史研究平台：姓氏百科、宗族家谱、DNA 与 Y-DNA 树、迁徙与历史地名、公开研究资料库与本地优先研究工作台。",
        "logo": {
            "@type": "ImageObject",
            "url": f"{SITE_ORIGIN}/assets/brand/logo-symbol.svg",
        },
        "sameAs": [GITHUB_URL],
        "license": LICENSE_URL,
        "inLanguage": LANGUAGE,
    }


def _website_graph() -> dict[str, Any]:
    """WebSite with a real SearchAction targeting the browser-local library."""
    return {
        "@type": "WebSite",
        "@id": f"{SITE_ORIGIN}/#website",
        "name": "uRoot · 全球华人祖源与家族历史研究平台",
        "url": SITE_ORIGIN,
        "inLanguage": LANGUAGE,
        "license": LICENSE_URL,
        "publisher": {"@id": f"{SITE_ORIGIN}/#organization"},
        "potentialAction": {
            "@type": "SearchAction",
            "target": {
                "@type": "EntryPoint",
                "urlTemplate": f"{SITE_ORIGIN}/research-center.html?q={{search_term_string}}",
            },
            "query-input": "required name=search_term_string",
        },
    }


def _breadcrumb_graph(label: str, url: str) -> dict[str, Any]:
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": 1,
                "name": "首页",
                "item": SITE_ORIGIN + "/",
            },
            {
                "@type": "ListItem",
                "position": 2,
                "name": label,
                "item": url,
            },
        ],
    }


def build_structured_data() -> dict[str, Any]:
    """Single source of truth: per-page JSON-LD @graph plus site-level graph."""
    site_graph = [_organization_graph(), _website_graph()]
    pages: list[dict[str, Any]] = []
    for name, (_, _, page_type) in PAGE_META.items():
        if name == "atlas":
            url = f"{SITE_ORIGIN}/atlas/"
            meta = {
                "title": "uRoot · 家庭图谱工作台",
                "description": "本地优先的家族谱系研究工作台，支持公开资料只读查询与证据记录，不自动写入正式 Obsidian Vault。",
                "canonical": url,
                "h1": "家庭图谱工作台",
            }
            file_rel = None
        else:
            url = f"{SITE_ORIGIN}/" if name == "index.html" else f"{SITE_ORIGIN}/{name}"
            meta = _page_head_meta(_read_html(DOCS / name))
            assert meta["canonical"] == url, f"canonical mismatch for {name}: {meta['canonical']}"
            assert meta["title"] and meta["description"], name
            file_rel = f"docs/{name}"

        graph: list[dict[str, Any]] = [_organization_graph(), _website_graph()]
        web_page: dict[str, Any] = {
            "@type": page_type,
            "@id": url + "#webpage",
            "name": meta["title"],
            "description": meta["description"],
            "url": url,
            "inLanguage": LANGUAGE,
            "license": LICENSE_URL,
            "isPartOf": {"@id": f"{SITE_ORIGIN}/#website"},
            "publisher": {"@id": f"{SITE_ORIGIN}/#organization"},
        }
        if meta["h1"]:
            web_page["heading"] = meta["h1"]
        if name != "index.html":
            web_page["breadcrumb"] = {"@id": url + "#breadcrumb"}
            graph.append(_breadcrumb_graph(meta["h1"] or meta["title"], url))
        graph.append(web_page)
        _assert_honest(graph)
        pages.append({
            "file": file_rel,
            "url": url,
            "@context": SCHEMA_CONTEXT,
            "@graph": graph,
        })
    _assert_honest(site_graph)
    return {
        "schema": "uRoot/seo-structured-data/1.0",
        "site_origin": SITE_ORIGIN,
        "context": SCHEMA_CONTEXT,
        "language": LANGUAGE,
        "license": LICENSE_URL,
        "site_graph": site_graph,
        "pages": pages,
        "conceptual_boundaries": list(CONCEPTUAL_BOUNDARIES),
        "honesty_notes": list(HONESTY_NOTES),
        "forbidden_keys": list(FORBIDDEN_KEYS),
    }


def _assert_honest(graph: list[dict[str, Any]]) -> None:
    """Guard against any invented or privacy-violating structured-data field."""
    def walk(node: Any) -> None:
        if isinstance(node, dict):
            for key, val in node.items():
                assert key not in FORBIDDEN_KEYS, f"forbidden JSON-LD key: {key}"
                walk(val)
        elif isinstance(node, list):
            for item in node:
                walk(item)
    walk(graph)


def build_search_discovery() -> dict[str, Any]:
    """Derive real, browser-local search suggestions from the static index."""
    index = _load_json("research-index.json")
    stats = _load_json("research-stats.json")
    items = index["items"]
    counts: dict[str, int] = {}
    for it in items:
        counts[it["category"]] = counts.get(it["category"], 0) + 1

    # Suggested queries: real surname titles + a real historical place, all traceable to an item id.
    suggestions: list[dict[str, str]] = []
    seen: set[str] = set()
    for it in items:
        if len(suggestions) >= 12:
            break
        if it["category"] in {"surname", "historical_place"} and not it.get("synthetic"):
            term = str(it.get("title") or "").strip()
            if term and term not in seen:
                seen.add(term)
                suggestions.append({
                    "query": term,
                    "category": it["category"],
                    "item_id": it["id"],
                })
    # Content-domain entry points (real category counts from the real index).
    domains = []
    for page, category, label in CONTENT_DOMAINS:
        domains.append({
            "label": label,
            "url": page,
            "category": category,
            "count": counts.get(category, 0),
        })
    return {
        "schema": "uRoot/search-discovery/1.0",
        "generated_from": "docs/data/research-index.json",
        "search_url": f"{SITE_ORIGIN}/research-center.html",
        "indexed_items": stats["counts"]["indexed_items"],
        "real_external_dataset_records": stats["counts"]["real_external_dataset_records"],
        "suggested_queries": suggestions,
        "content_domains": domains,
        "honesty_notes": list(HONESTY_NOTES),
    }


def _strip_block(text: str) -> str:
    """Remove an existing marked JSON-LD block together with its trailing EOL."""
    pattern = re.compile(
        re.escape(MARK_BEGIN) + r".*?" + re.escape(MARK_END) + r"(?:\r?\n)?", re.S
    )
    return pattern.sub("", text)


def inject_jsonld(text: str, graph: list[dict[str, Any]], eol: str) -> str:
    """Idempotently replace the marked JSON-LD block right before </head>."""
    payload = (
        f"{MARK_BEGIN}{eol}"
        '<script type="application/ld+json">'
        + json.dumps({"@context": SCHEMA_CONTEXT, "@graph": graph}, ensure_ascii=False, separators=(",", ":"))
        + "</script>"
        f"{eol}{MARK_END}{eol}"
    )
    cleaned = _strip_block(text)
    assert "\n</head>" in cleaned or "\r\n</head>" in cleaned, "missing </head>"
    cleaned = re.sub(
        r"(?m)^(\s*)(</head>)",
        lambda m: f"{payload}{m.group(1)}{m.group(2)}",
        cleaned,
        count=1,
    )
    return cleaned


def build(root: Path = ROOT) -> dict[str, Any]:
    """Generate all Prompt 11 artifacts deterministically; returns a summary."""
    stats = _load_json("research-stats.json")
    counted_at = stats["counted_at"]
    structured = build_structured_data()
    discovery = build_search_discovery()
    sitemap = build_sitemap(counted_at)
    robots = build_robots()

    # Validate sitemap XML parses and every page URL is a real page.
    ET.fromstring(sitemap)

    written: list[str] = []
    def _write(rel: str, content: str) -> None:
        path = root / rel
        existing = path.read_bytes() if path.exists() else None
        data = content.encode("utf-8")
        if existing != data:
            path.write_bytes(data)
            written.append(rel)

    _write("docs/data/seo-structured-data.json", json.dumps(structured, ensure_ascii=False, indent=2) + "\n")
    _write("docs/data/search-discovery.json", json.dumps(discovery, ensure_ascii=False, indent=2) + "\n")
    _write("docs/sitemap.xml", sitemap)
    _write("docs/robots.txt", robots)

    by_file = {p["file"]: p for p in structured["pages"] if p["file"]}
    for rel, page in by_file.items():
        path = root / rel
        raw = path.read_bytes()
        eol = _line_ending(raw)
        updated = inject_jsonld(raw.decode("utf-8"), page["@graph"], eol)
        _write(rel, updated)

    return {
        "written": written,
        "pages": len(structured["pages"]),
        "sitemap_urls": sitemap.count("<loc>"),
        "suggestions": len(discovery["suggested_queries"]),
        "content_domains": len(discovery["content_domains"]),
        "indexed_items": stats["counts"]["indexed_items"],
        "real_external_dataset_records": stats["counts"]["real_external_dataset_records"],
    }


def verify(root: Path = ROOT) -> list[str]:
    """Return a list of drift errors; empty list means --check PASS."""
    errors: list[str] = []
    stats = _load_json("research-stats.json")
    structured = build_structured_data()
    discovery = build_search_discovery()
    sitemap = build_sitemap(stats["counted_at"])
    robots = build_robots()

    def _cmp(rel: str, expected: str) -> None:
        path = root / rel
        if not path.is_file():
            errors.append(f"missing: {rel}")
            return
        if path.read_text(encoding="utf-8") != expected:
            errors.append(f"out of date: {rel}")

    _cmp("docs/data/seo-structured-data.json", json.dumps(structured, ensure_ascii=False, indent=2) + "\n")
    _cmp("docs/data/search-discovery.json", json.dumps(discovery, ensure_ascii=False, indent=2) + "\n")
    _cmp("docs/sitemap.xml", sitemap)
    _cmp("docs/robots.txt", robots)
    try:
        ET.fromstring((root / "docs/sitemap.xml").read_text(encoding="utf-8"))
    except ET.ParseError as exc:  # pragma: no cover
        errors.append(f"sitemap XML invalid: {exc}")

    for page in structured["pages"]:
        if not page["file"]:
            continue
        path = root / page["file"]
        if not path.is_file():
            errors.append(f"missing: {page['file']}")
            continue
        raw = path.read_bytes()
        eol = _line_ending(raw)
        expected = inject_jsonld(raw.decode("utf-8"), page["@graph"], eol)
        if raw.decode("utf-8") != expected:
            errors.append(f"JSON-LD block out of date: {page['file']}")
    return errors

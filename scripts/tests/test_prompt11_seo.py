"""Prompt 11 tests: SEO structured data, sitemap and search discovery (1.0).

Verifies deterministic generation, idempotency, honesty boundaries and real-index
provenance:
- schema.org JSON-LD injected into every real public HTML page, forbidden keys absent
- sitemap covers every real page + real landing anchors, valid XML, honest lastmod
- robots.txt points to sitemap
- SearchAction deep link (?q=) and discovery suggestions derived from real items
- real_external_dataset_records stays 0; indexed_items stays 323
"""
from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from uRoot.data_hub.seo import (
    CONCEPTUAL_BOUNDARIES,
    FORBIDDEN_KEYS,
    HONESTY_NOTES,
    MARK_BEGIN,
    MARK_END,
    PAGE_META,
    SITE_ORIGIN,
    build,
    build_robots,
    build_search_discovery,
    build_sitemap,
    build_structured_data,
    verify,
)

ROOT = SCRIPTS.parent
DOCS = ROOT / "docs"


def test_seo_artifacts_match_generated_and_idempotent():
    assert verify(ROOT) == []
    structured = build_structured_data()
    discovery = build_search_discovery()
    assert (DOCS / "data/seo-structured-data.json").read_text(encoding="utf-8") == (
        json.dumps(structured, ensure_ascii=False, indent=2) + "\n"
    )
    assert (DOCS / "data/search-discovery.json").read_text(encoding="utf-8") == (
        json.dumps(discovery, ensure_ascii=False, indent=2) + "\n"
    )
    summary = build(ROOT)
    assert summary["written"] == []


def test_structured_data_covers_real_pages_with_honest_schema():
    structured = build_structured_data()
    assert structured["schema"] == "uRoot/seo-structured-data/1.0"
    assert structured["context"] == "https://schema.org"
    assert structured["language"] == "zh-CN"
    assert structured["conceptual_boundaries"] == list(CONCEPTUAL_BOUNDARIES)
    assert structured["forbidden_keys"] == list(FORBIDDEN_KEYS)
    assert "aggregateRating" in structured["forbidden_keys"]
    assert "offers" in structured["forbidden_keys"]
    assert "Person" not in json.dumps(structured, ensure_ascii=False)
    assert len(structured["pages"]) == len(PAGE_META)
    # Each real HTML page has a marked, parseable JSON-LD block matching generated data.
    by_file = {p["file"]: p for p in structured["pages"] if p["file"]}
    html_files = sorted(p.name for p in DOCS.glob("*.html"))
    assert set(by_file) == {f"docs/{name}" for name in html_files}
    for rel, page in by_file.items():
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert MARK_BEGIN in text and MARK_END in text
        block = re.search(
            re.escape(MARK_BEGIN) + r"\s*<script type=\"application/ld\+json\">(.*?)</script>\s*" + re.escape(MARK_END),
            text, re.S,
        )
        assert block, rel
        parsed = json.loads(block.group(1))
        assert parsed["@context"] == "https://schema.org"
        assert parsed["@graph"] == page["@graph"]
        types = {node.get("@type") for node in parsed["@graph"]}
        assert "Organization" in types and "WebSite" in types
        # Real page description matches its <meta name="description">.
        web_page = [n for n in parsed["@graph"] if n.get("@type") in {"WebPage", "CollectionPage", "WebApplication"}][-1]
        meta = re.search(r'<meta name="description" content="(.*?)"', text, re.S)
        assert web_page["description"] == meta.group(1)
        assert web_page["url"] == page["url"]


def test_no_invented_or_privacy_violating_fields():
    structured = build_structured_data()
    # Check every actual JSON-LD graph node (not the forbidden_keys metadata list).
    def walk(node) -> None:
        if isinstance(node, dict):
            for key, val in node.items():
                assert key not in FORBIDDEN_KEYS, key
                walk(val)
        elif isinstance(node, list):
            for item in node:
                walk(item)
    walk(structured["site_graph"])
    for page in structured["pages"]:
        walk(page["@graph"])
    # Search discovery payload contains only real-index-derived fields.
    discovery = build_search_discovery()
    payload = {
        "suggested_queries": discovery["suggested_queries"],
        "content_domains": discovery["content_domains"],
    }
    walk(payload)
    for name in ("docs/data/seo-structured-data.json", "docs/data/search-discovery.json"):
        text = (ROOT / name).read_text(encoding="utf-8")
        for token in ("personal_dna", "dna_result", "aggregateRating\":", "review\":"):
            assert token not in text, (name, token)


def test_sitemap_and_robots_are_deterministic_and_complete():
    stats = json.loads((DOCS / "data/research-stats.json").read_text(encoding="utf-8"))
    counted_at = stats["counted_at"]
    expected = build_sitemap(counted_at)
    actual = (DOCS / "sitemap.xml").read_text(encoding="utf-8")
    assert actual == expected
    root = ET.fromstring(actual)
    ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    locs = [e.text for e in root.findall(f"{ns}url/{ns}loc")]
    assert len(locs) == len(set(locs))
    # Every canonical public page URL is present.
    structured = build_structured_data()
    for page in structured["pages"]:
        assert page["url"] in locs, page["url"]
    # Home anchors come from real ids in index.html.
    index_html = (DOCS / "index.html").read_text(encoding="utf-8")
    for anchor in ("explore", "surnames", "clans", "y-dna", "services", "resources"):
        assert f'id="{anchor}"' in index_html
        assert f"{SITE_ORIGIN}/#{anchor}" in locs
    # Honest lastmod = real data snapshot date, never a fabricated timestamp.
    assert all(e.text == counted_at[:10] for e in root.findall(f"{ns}url/{ns}lastmod"))
    assert (DOCS / "robots.txt").read_text(encoding="utf-8") == build_robots()
    assert f"Sitemap: {SITE_ORIGIN}/sitemap.xml" in (DOCS / "robots.txt").read_text(encoding="utf-8")


def test_search_action_and_discovery_derived_from_real_index():
    structured = build_structured_data()
    site = structured["site_graph"]
    web_site = [n for n in site if n.get("@type") == "WebSite"][0]
    action = web_site["potentialAction"]
    assert action["@type"] == "SearchAction"
    assert "research-center.html?q={search_term_string}" in action["target"]["urlTemplate"]
    discovery = build_search_discovery()
    index = json.loads((DOCS / "data/research-index.json").read_text(encoding="utf-8"))
    by_id = {it["id"]: it for it in index["items"]}
    assert discovery["indexed_items"] == 323
    assert discovery["real_external_dataset_records"] == 0
    assert len(discovery["suggested_queries"]) == 12
    for s in discovery["suggested_queries"]:
        assert s["item_id"] in by_id
        assert by_id[s["item_id"]]["title"] == s["query"]
        assert s["category"] == by_id[s["item_id"]]["category"]
        assert not by_id[s["item_id"]].get("synthetic")
    assert len(discovery["content_domains"]) == 6
    for dom in discovery["content_domains"]:
        assert (DOCS / dom["url"]).is_file()
        expected_count = sum(1 for it in index["items"] if it["category"] == dom["category"])
        assert dom["count"] == expected_count


def test_front_end_supports_deep_link_and_discovery_and_brand_parity():
    js = (DOCS / "library.js").read_text(encoding="utf-8")
    page = (DOCS / "research-center.html").read_text(encoding="utf-8")
    assert "data/search-discovery.json" in js
    assert "URLSearchParams(window.location.search).get('q')" in js
    assert "renderDiscovery" in js
    assert 'id="lib-discovery"' in page
    assert 'id="lib-domain-links"' in page
    assert 'id="lib-suggested-queries"' in page
    assert "real_external_dataset_records" in js
    assert "honesty_notes" in (DOCS / "data/search-discovery.json").read_text(encoding="utf-8")
    # Brand parity: topbar and footer must remain identical to index.html.
    index = (DOCS / "index.html").read_text(encoding="utf-8")
    def _block(text: str, tag: str) -> str:
        m = re.search(rf'<{tag} class="(?:topbar|footer)">.*?</{tag}>', text, re.S)
        assert m, tag
        return m.group(0)
    assert _block(index, "header").replace(' aria-current="page"', "") == _block(page, "header").replace(' aria-current="page"', "")
    assert _block(index, "footer").split('<div class="wrap footer-bottom">')[0] == _block(page, "footer").split('<div class="wrap footer-bottom">')[0]


def test_ci_includes_seo_build_check_and_honesty_notes():
    wf = (ROOT / ".github/workflows/validate.yml").read_text(encoding="utf-8")
    assert "scripts/seo-build --check" in wf
    assert "scripts/site-index-build --check" in wf
    assert len(HONESTY_NOTES) >= 3
    assert any("real_external_dataset_records" in n for n in HONESTY_NOTES)

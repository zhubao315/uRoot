"""Tests for single-source brand token sync (0.0.4)."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path as _Path
SCRIPTS = _Path(__file__).resolve().parents[1]
ROOT = SCRIPTS.parent

_spec = importlib.util.spec_from_file_location("sync_brand", SCRIPTS / "sync-brand.py")
_sync = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_sync)
render_tokens_css = _sync.render_tokens_css


def test_tokens_json_is_single_source():
    tok = json.loads((ROOT / "brand" / "tokens.json").read_text(encoding="utf-8"))
    assert tok["brand"]["version"] == "0.0.4"
    assert tok["color"]["primary"] == "#14243B"
    assert tok["color"]["interactive"] == "#3474B8"
    assert tok["color"]["verified"] == "#39816F"
    assert set(tok["gps"].keys()) == {"Proven", "Probable", "Possible", "Unresolved", "Disproven"}


def test_generated_css_matches_source():
    expected = render_tokens_css()
    for rel in ("brand/design-tokens.css", "docs/tokens.css", "apps/family-atlas/src/tokens.css"):
        assert (ROOT / rel).read_text(encoding="utf-8") == expected, rel


def test_brand_assets_present_and_synced():
    src = ROOT / "brand" / "assets" / "logo"
    docs_brand = ROOT / "docs" / "assets" / "brand"
    for name in ("logo-symbol.svg", "logo-horizontal.svg", "logo-stacked.svg", "logo-white.svg", "logo-dark.svg", "favicon.svg", "app-icon.svg"):
        assert (src / name).is_file(), name
        assert (docs_brand / name).read_text(encoding="utf-8") == (src / name).read_text(encoding="utf-8"), name
    assert (ROOT / "apps" / "family-atlas" / "public" / "favicon.svg").read_text(encoding="utf-8") == (src / "favicon.svg").read_text(encoding="utf-8")


def test_landing_page_version_and_seo():
    html = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
    assert "0.0.4" in html
    assert 'property="og:image"' in html
    assert 'name="twitter:card"' in html
    assert 'rel="canonical"' in html
    assert 'href="tokens.css"' in html
    assert (ROOT / "docs" / "sitemap.xml").is_file()
    assert (ROOT / "docs" / "robots.txt").is_file()

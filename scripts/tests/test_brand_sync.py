"""Tests for single-source brand assets: custom R Lettermark, tokens sync and PWA icons."""
from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import io
import json
import re
from pathlib import Path as _Path

import pytest

SCRIPTS = _Path(__file__).resolve().parents[1]
ROOT = SCRIPTS.parent

_spec = importlib.util.spec_from_file_location("sync_brand", SCRIPTS / "sync-brand.py")
_sync = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_sync)
render_tokens_css = _sync.render_tokens_css

# Path signatures of the R Lettermark glyph family (see brand/assets/logo/*.svg)
FULL_R_SIG = "M17.5 18 C17.5 12.5"
SMALL_R_SIG = "M17 10 L27 10 L24 54 L15 54 Z"
OLD_U_SIGS = ("M16 14 V36", "M32 52 V34")


def _product_version() -> str:
    text = (SCRIPTS / "uRoot" / "__init__.py").read_text(encoding="utf-8")
    m = re.search(r'__version__\s*=\s*"([^"]+)"', text)
    assert m, "package __version__ not found"
    return m.group(1)


def _sha256(path: _Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_tokens_json_is_single_source():
    tok = json.loads((ROOT / "brand" / "tokens.json").read_text(encoding="utf-8"))
    assert tok["brand"]["version"] == _product_version()
    assert tok["brand"]["name"] == "uRoot"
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
    for name in _sync.SYNCED_LOGOS:
        assert (src / name).is_file(), name
        assert (docs_brand / name).read_text(encoding="utf-8") == (src / name).read_text(encoding="utf-8"), name
    assert (ROOT / "apps" / "family-atlas" / "public" / "favicon.svg").read_text(encoding="utf-8") == (
        src / "favicon.svg"
    ).read_text(encoding="utf-8")
    for name in _sync.PUBLIC_LOGOS:
        assert (ROOT / "apps" / "family-atlas" / "public" / name).read_text(encoding="utf-8") == (
            src / name
        ).read_text(encoding="utf-8"), name
    og = ROOT / "brand" / "assets" / "social" / "og-image.svg"
    for rel in ("docs/assets/brand/og-image.svg", "apps/family-atlas/public/og-image.svg"):
        assert (ROOT / rel).read_text(encoding="utf-8") == og.read_text(encoding="utf-8"), rel
    assert (docs_brand / "logo-preview.png").is_file()


def test_logo_assets_are_r_lettermark():
    src = ROOT / "brand" / "assets" / "logo"
    full_only = (
        "logo-symbol.svg",
        "logo-symbol-white.svg",
        "logo-symbol-blue.svg",
        "logo-horizontal.svg",
        "logo-stacked.svg",
        "logo-white.svg",
        "logo-dark.svg",
        "logo-blue.svg",
        "logo-preview.svg",
    )
    small_only = (
        "logo-symbol-small.svg",
        "logo-symbol-small-white.svg",
        "logo-symbol-small-blue.svg",
        "favicon.svg",
        "app-icon.svg",
        "app-icon-maskable.svg",
    )
    for name in full_only:
        text = (src / name).read_text(encoding="utf-8")
        assert FULL_R_SIG in text, f"{name} must use the custom full R glyph"
        for sig in OLD_U_SIGS:
            assert sig not in text, f"{name} still contains old U mark: {sig}"
    for name in small_only:
        text = (src / name).read_text(encoding="utf-8")
        assert SMALL_R_SIG in text, f"{name} must use the optical simplified R glyph"
        for sig in OLD_U_SIGS:
            assert sig not in text, f"{name} still contains old U mark: {sig}"
    # og-image must use the R glyph as well
    og_text = (ROOT / "brand" / "assets" / "social" / "og-image.svg").read_text(encoding="utf-8")
    assert FULL_R_SIG in og_text
    for sig in OLD_U_SIGS:
        assert sig not in og_text


def test_ui_does_not_reference_old_u_mark():
    # All three entry points share the single-source R Lettermark asset,
    # the same brand subtitle, and no inline legacy U glyph paths.
    subtitle = "GLOBAL GENEALOGY &amp; GENETIC RESEARCH"
    for rel in ("docs/index.html", "docs/research-center.html"):
        html = (ROOT / rel).read_text(encoding="utf-8")
        assert 'src="assets/brand/logo-symbol.svg"' in html, rel
        assert 'src="assets/brand/logo-symbol-white.svg"' in html, rel
        assert subtitle in html, rel
        assert 'aria-current="page"' in html, rel
        for sig in OLD_U_SIGS + (SMALL_R_SIG,):
            assert sig not in html, f"{rel} still contains legacy glyph: {sig}"
    app = (ROOT / "apps" / "family-atlas" / "src" / "main.tsx").read_text(encoding="utf-8")
    assert 'src="./logo-symbol-white.svg"' in app
    assert subtitle in app
    assert 'href="../index.html"' in app
    assert 'href="../research-center.html"' in app
    for sig in OLD_U_SIGS + (SMALL_R_SIG,):
        assert sig not in app, f"main.tsx still contains legacy glyph: {sig}"


def test_main_site_topbar_and_footer_parity():
    """index.html and research-center.html share one brand lockup, nav and footer."""
    import re

    def _block(text: str, tag: str) -> str:
        m = re.search(rf'<{tag} class="(?:topbar|footer)">.*?</{tag}>', text, re.S)
        assert m, tag
        return m.group(0)

    index = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
    center = (ROOT / "docs" / "research-center.html").read_text(encoding="utf-8")
    top_index = _block(index, "header")
    top_center = _block(center, "header")
    # Only the aria-current="page" marker should differ between the two topbars.
    assert top_index.replace(' aria-current="page"', "") == top_center.replace(' aria-current="page"', "")
    assert top_index.count('aria-current="page"') == 1
    assert top_center.count('aria-current="page"') == 1
    assert top_index.count('<a href=') == top_center.count('<a href=')
    foot_index = _block(index, "footer")
    foot_center = _block(center, "footer")
    # Brand, tagline and 6 footer links must be identical; only the honest per-page bottom note differs.
    assert foot_index.split('<div class="wrap footer-bottom">')[0] == foot_center.split('<div class="wrap footer-bottom">')[0]
    for label in ("首页", "公开资源中心", "研究工作台", "GitHub", "更新日志", "MIT 许可"):
        assert f'>{label}</a>' in foot_center


def test_landing_page_1_0_information_architecture():
    """Prompt 01 (1.0): six top-level content navigation areas and content-led hero."""
    html = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
    # 六大纲航：祖源探索 / 姓氏 / 家族与家谱 / DNA 与 Y 树 / 祖源服务 / 研究资源
    for label in ("祖源探索", "姓氏", "家族与家谱", "DNA 与 Y 树", "祖源服务", "公开资源中心"):
        assert f">{label}</a>" in html, label
    for anchor in ("explore", "surnames", "clans", "y-dna", "services", "resources"):
        assert f'id="{anchor}"' in html, anchor
    # 首屏内容门户文案
    assert "寻根，" in html and "从认识自己的家族开始" in html
    # 三大不可逾越概念边界
    assert "同姓" in html
    assert "同宗" in html or "不等于" in html
    assert "群体遗传" in html
    # sitemap 覆盖新锚点
    sm = (ROOT / "docs" / "sitemap.xml").read_text(encoding="utf-8")
    for anchor in ("explore", "surnames", "clans", "y-dna", "services", "resources"):
        assert f"#{anchor}" in sm, anchor


def _require_resvg():
    try:
        import resvg_py  # noqa: F401
    except ImportError:
        pytest.skip("resvg-py unavailable; PNG raster parity checks skipped")
    import resvg_py
    return resvg_py


def _png_size(data: bytes) -> tuple[int, int]:
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    return int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")


def _assert_png_matches_svg(png_path: _Path, svg_path: _Path, size: int, resvg_py) -> None:
    data = png_path.read_bytes()
    assert _png_size(data) == (size, size), png_path.name
    rendered = bytes(resvg_py.svg_to_bytes(svg_string=svg_path.read_text(encoding="utf-8"), width=size, height=size))
    assert _png_size(rendered) == (size, size)
    from PIL import Image
    import io as _io

    got = Image.open(_io.BytesIO(data)).convert("RGBA")
    want = Image.open(_io.BytesIO(rendered)).convert("RGBA")
    assert got.size == want.size
    assert got.tobytes() == want.tobytes(), f"{png_path.name} pixels differ from {svg_path.name}"


def test_pwa_png_matches_svg_source():
    resvg_py = _require_resvg()
    src = ROOT / "brand" / "assets" / "logo"
    public = ROOT / "apps" / "family-atlas" / "public"
    for name, source, size in _sync.PWA_ICONS:
        _assert_png_matches_svg(public / name, src / source, size, resvg_py)
    for name, source, size in _sync.SIZE_EXPORTS:
        _assert_png_matches_svg(src / "png" / name, src / source, size, resvg_py)


def test_small_size_readability_not_blank_or_blob():
    resvg_py = _require_resvg()
    from PIL import Image
    import io as _io

    svg = (ROOT / "brand" / "assets" / "logo" / "logo-symbol-small.svg").read_text(encoding="utf-8")
    for size in (16, 24, 32, 48):
        png = bytes(resvg_py.svg_to_bytes(svg_string=svg, width=size, height=size))
        im = Image.open(_io.BytesIO(png)).convert("RGBA")
        hist = im.getchannel("A").histogram()
        opaque = sum(hist[41:])
        ratio = opaque / (im.width * im.height)
        # The glyph should stay legible at small sizes: neither empty nor a solid blob.
        assert 0.12 <= ratio <= 0.62, f"{size}px glyph coverage ratio {ratio:.2f} out of range"


def test_manifest_and_icons_consistent():
    manifest = json.loads(
        (ROOT / "apps" / "family-atlas" / "public" / "manifest.webmanifest").read_text(encoding="utf-8")
    )
    assert manifest["name"] == "uRoot · 全球家族谱系与基因溯源研究平台"
    assert manifest["short_name"] == "uRoot"
    assert manifest["id"] == "./" and manifest["start_url"] == "./" and manifest["scope"] == "./"
    public = ROOT / "apps" / "family-atlas" / "public"
    for icon in manifest["icons"]:
        assert (public / icon["src"].lstrip("./")).is_file(), icon["src"]
    assert (public / "apple-touch-icon.png").is_file()
    html = (ROOT / "apps" / "family-atlas" / "index.html").read_text(encoding="utf-8")
    assert "apple-mobile-web-app-title\" content=\"uRoot\"" in html
    assert "<title>uRoot · 全球家族谱系与基因溯源研究平台</title>" in html


def test_sync_is_idempotent():
    _require_resvg()
    tracked = []
    for name in _sync.SYNCED_LOGOS:
        tracked.append(ROOT / "docs" / "assets" / "brand" / name)
    tracked += [ROOT / "apps" / "family-atlas" / "public" / "favicon.svg"]
    tracked += [ROOT / "apps" / "family-atlas" / "public" / name for name in _sync.PUBLIC_LOGOS]
    tracked += [ROOT / "apps" / "family-atlas" / "public" / "og-image.svg"]
    tracked += [ROOT / "docs" / "assets" / "brand" / "og-image.svg"]
    tracked += [ROOT / "docs" / "assets" / "brand" / "logo-preview.png"]
    tracked += [ROOT / "apps" / "family-atlas" / "public" / name for name, _, _ in _sync.PWA_ICONS]
    tracked += [ROOT / "brand" / "assets" / "logo" / "png" / name for name, _, _ in _sync.SIZE_EXPORTS]
    # Idempotency means repeated runs on the same platform produce identical bytes.
    # (PNG output from resvg is not guaranteed byte-identical across OS/font stacks,
    # so compare run #1 vs run #2 rather than against the committed artifact.)
    with contextlib.redirect_stdout(io.StringIO()):
        _sync.main()
    first = {p: _sha256(p) for p in tracked}
    with contextlib.redirect_stdout(io.StringIO()):
        _sync.main()
    second = {p: _sha256(p) for p in tracked}
    assert first == second, "sync-brand.py is not idempotent"


def test_landing_page_version_and_seo():
    html = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
    assert _product_version() in html
    assert 'property="og:image"' in html
    assert 'name="twitter:card"' in html
    assert 'rel="canonical"' in html
    assert 'href="tokens.css"' in html
    assert (ROOT / "docs" / "sitemap.xml").is_file()
    assert (ROOT / "docs" / "robots.txt").is_file()

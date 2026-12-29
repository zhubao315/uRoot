#!/usr/bin/env python3
"""Sync uRoot brand assets from the single source of truth (brand/).

Reads brand/tokens.json and brand/assets/logo/*.svg (the custom R Lettermark
family: full calligraphic R + optical simplified R), then:
  - generates brand/design-tokens.css, docs/tokens.css, apps/family-atlas/src/tokens.css
  - copies logo SVGs to docs/assets/brand/ and favicon to apps/family-atlas/public/
  - rasterises PWA PNG icons and multi-size PNG exports from the SVG sources via resvg
  - verifies copied assets by SHA-256 and verifies PNG dimensions

PNG generation requires resvg-py. If it is unavailable this script FAILS loudly
instead of silently keeping stale icons (0.0.6 rule: one R source, no stale U mark).

No real personal data is used anywhere; all assets are geometric brand vectors.
"""
from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BRAND = ROOT / "brand"
LOGO_SRC = BRAND / "assets" / "logo"
SOCIAL_SRC = BRAND / "assets" / "social"
DOCS_BRAND = ROOT / "docs" / "assets" / "brand"
PUBLIC = ROOT / "apps" / "family-atlas" / "public"
TOKENS = json.loads((BRAND / "tokens.json").read_text(encoding="utf-8"))

# Single-source SVG assets copied verbatim to docs/assets/brand/
SYNCED_LOGOS = (
    "logo-symbol.svg",
    "logo-symbol-small.svg",
    "logo-symbol-white.svg",
    "logo-symbol-blue.svg",
    "logo-symbol-small-white.svg",
    "logo-symbol-small-blue.svg",
    "logo-horizontal.svg",
    "logo-stacked.svg",
    "logo-white.svg",
    "logo-dark.svg",
    "logo-blue.svg",
    "favicon.svg",
    "app-icon.svg",
    "app-icon-maskable.svg",
    "logo-preview.svg",
)

# Full calligraphic R white variant copied verbatim to apps/family-atlas/public/
# so the workbench brand lockup shares the exact same glyph as the main site.
PUBLIC_LOGOS = ("logo-symbol-white.svg",)

# PWA PNG icons: (output name, SVG source, pixel size)
PWA_ICONS = (
    ("icon-192.png", "app-icon.svg", 192),
    ("icon-512.png", "app-icon.svg", 512),
    ("icon-maskable-192.png", "app-icon-maskable.svg", 192),
    ("icon-maskable-512.png", "app-icon-maskable.svg", 512),
    ("apple-touch-icon.png", "app-icon-maskable.svg", 180),
)

# Multi-size PNG exports under brand/assets/logo/png/
# (output name, SVG source, pixel size)
SIZE_EXPORTS = (
    ("symbol-navy-16.png", "logo-symbol-small.svg", 16),
    ("symbol-navy-24.png", "logo-symbol-small.svg", 24),
    ("symbol-navy-32.png", "logo-symbol-small.svg", 32),
    ("symbol-navy-48.png", "logo-symbol-small.svg", 48),
    ("symbol-navy-64.png", "logo-symbol.svg", 64),
    ("symbol-navy-128.png", "logo-symbol.svg", 128),
    ("symbol-navy-192.png", "logo-symbol.svg", 192),
    ("symbol-navy-512.png", "logo-symbol.svg", 512),
    ("symbol-white-32.png", "logo-symbol-small-white.svg", 32),
    ("symbol-white-64.png", "logo-symbol-small-white.svg", 64),
    ("symbol-blue-32.png", "logo-symbol-small-blue.svg", 32),
    ("symbol-blue-64.png", "logo-symbol-small-blue.svg", 64),
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def render_tokens_css() -> str:
    c = TOKENS["color"]
    g = TOKENS["gps"]
    t = TOKENS["typography"]
    r = TOKENS["radius"]
    s = TOKENS["spacing"]
    m = TOKENS["motion"]
    lines = [
        "/* Generated from brand/tokens.json by scripts/sync-brand.py — DO NOT EDIT */",
        ":root {",
        f"  --ur-primary: {c['primary']};",
        f"  --ur-primary-soft: {c['primarySoft']};",
        f"  --ur-interactive: {c['interactive']};",
        f"  --ur-verified: {c['verified']};",
        f"  --ur-cool-white: {c['coolWhite']};",
        f"  --ur-white: {c['white']};",
        f"  --ur-slate: {c['slate']};",
        f"  --ur-ink: {c['ink']};",
        f"  --ur-line: {c['line']};",
        f"  --ur-amber: {c['signalAmber']};",
        f"  --ur-conflict: {c['signalConflict']};",
        f"  --ur-unknown: {c['signalUnknown']};",
        f"  --ur-on-dark: {c['onDark']};",
        f"  --ur-on-dark-muted: {c['onDarkMuted']};",
    ]
    for k, v in g.items():
        lines.append(f"  --ur-gps-{k.lower()}: {v['color']};")
    lines += [
        f"  --ur-font-sans: {t['sans']};",
        f"  --ur-font-mono: {t['mono']};",
    ]
    for k, v in r.items():
        lines.append(f"  --ur-radius-{k}: {v};")
    for k, v in s.items():
        lines.append(f"  --ur-space-{k}: {v};")
    lines.append(f"  --ur-motion-fast: {m['fast']};")
    lines.append(f"  --ur-motion-base: {m['base']};")
    lines.append("}")
    return "\n".join(lines) + "\n"


def sync_css() -> None:
    css = render_tokens_css()
    for target in (
        BRAND / "design-tokens.css",
        ROOT / "docs" / "tokens.css",
        ROOT / "apps" / "family-atlas" / "src" / "tokens.css",
    ):
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(css, encoding="utf-8")
        print("tokens ->", target.relative_to(ROOT))


def sync_logos() -> None:
    DOCS_BRAND.mkdir(parents=True, exist_ok=True)
    for name in SYNCED_LOGOS:
        src = LOGO_SRC / name
        if not src.is_file():
            raise FileNotFoundError(f"missing brand logo source: {src}")
        dst = DOCS_BRAND / name
        shutil.copy2(src, dst)
        if sha256(src) != sha256(dst):
            raise RuntimeError(f"copy hash mismatch for {name}")
    shutil.copy2(LOGO_SRC / "favicon.svg", PUBLIC / "favicon.svg")
    if sha256(LOGO_SRC / "favicon.svg") != sha256(PUBLIC / "favicon.svg"):
        raise RuntimeError("copy hash mismatch for atlas/public/favicon.svg")
    for name in PUBLIC_LOGOS:
        shutil.copy2(LOGO_SRC / name, PUBLIC / name)
        if sha256(LOGO_SRC / name) != sha256(PUBLIC / name):
            raise RuntimeError(f"copy hash mismatch for atlas/public/{name}")
    shutil.copy2(SOCIAL_SRC / "og-image.svg", DOCS_BRAND / "og-image.svg")
    if sha256(SOCIAL_SRC / "og-image.svg") != sha256(DOCS_BRAND / "og-image.svg"):
        raise RuntimeError("copy hash mismatch for og-image.svg")
    shutil.copy2(SOCIAL_SRC / "og-image.svg", PUBLIC / "og-image.svg")
    if sha256(SOCIAL_SRC / "og-image.svg") != sha256(PUBLIC / "og-image.svg"):
        raise RuntimeError("copy hash mismatch for atlas/public/og-image.svg")
    print(f"logos -> docs/assets/brand ({len(SYNCED_LOGOS)} svg) + atlas/public/favicon.svg + {', '.join(PUBLIC_LOGOS)} + og-image.svg")


def _require_resvg():
    try:
        import resvg_py
    except ImportError as exc:  # pragma: no cover - explicit failure path
        raise SystemExit(
            "ERROR: resvg-py is required to rasterise uRoot R logo assets. "
            "Install it with `pip install resvg-py`; refusing to keep stale icons."
        ) from exc
    return resvg_py


def _png_dimensions(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise RuntimeError(f"not a PNG: {path}")
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    return width, height


def rasterize_png(src: Path, dst: Path, size: int, resvg_py) -> None:
    svg = src.read_text(encoding="utf-8")
    png = bytes(resvg_py.svg_to_bytes(svg_string=svg, width=size, height=size))
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(png)
    w, h = _png_dimensions(dst)
    if (w, h) != (size, size):
        raise RuntimeError(f"unexpected PNG size for {dst.name}: {w}x{h} != {size}x{size}")
    if len(png) < 200:
        raise RuntimeError(f"rendered PNG looks empty: {dst}")


def draw_png_icons() -> None:
    resvg_py = _require_resvg()
    for name, source, size in PWA_ICONS:
        rasterize_png(LOGO_SRC / source, PUBLIC / name, size, resvg_py)
        print(f"icon -> {name} ({size}px, from {source}, sha256 {sha256(PUBLIC / name)[:10]})")
    png_dir = LOGO_SRC / "png"
    for name, source, size in SIZE_EXPORTS:
        rasterize_png(LOGO_SRC / source, png_dir / name, size, resvg_py)
    print(f"size exports -> brand/assets/logo/png ({len(SIZE_EXPORTS)} png)")
    # Preview sheet PNG derived from logo-preview.svg (1200x750)
    preview_svg = (LOGO_SRC / "logo-preview.svg").read_text(encoding="utf-8")
    preview_png = bytes(resvg_py.svg_to_bytes(svg_string=preview_svg, width=1200, height=750))
    (DOCS_BRAND / "logo-preview.png").write_bytes(preview_png)
    print("preview -> docs/assets/brand/logo-preview.png")


def main() -> int:
    sync_css()
    sync_logos()
    draw_png_icons()
    print("BRAND_SYNC_OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

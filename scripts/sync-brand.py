#!/usr/bin/env python3
"""Sync uRoot brand assets from the single source of truth (brand/).

Reads brand/tokens.json and brand/assets/logo/*.svg, then generates:
  - brand/design-tokens.css, docs/tokens.css, apps/family-atlas/src/tokens.css
  - docs/assets/brand/* (logo/favicon copies)
  - apps/family-atlas/public/favicon.svg (unified symbol)
  - PWA PNG icons (icon-192/512, maskable, apple-touch-icon) using the U-shaped root mark

Pillow is optional: if unavailable, PNG regeneration is skipped with a notice.
No real personal data is used anywhere; all assets are geometric brand vectors.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BRAND = ROOT / "brand"
TOKENS = json.loads((BRAND / "tokens.json").read_text(encoding="utf-8"))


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
    for target in (BRAND / "design-tokens.css", ROOT / "docs" / "tokens.css", ROOT / "apps" / "family-atlas" / "src" / "tokens.css"):
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(css, encoding="utf-8")
        print("tokens ->", target.relative_to(ROOT))


def sync_logos() -> None:
    src = BRAND / "assets" / "logo"
    docs_brand = ROOT / "docs" / "assets" / "brand"
    docs_brand.mkdir(parents=True, exist_ok=True)
    for name in ("logo-symbol.svg", "logo-horizontal.svg", "logo-stacked.svg", "logo-white.svg", "logo-dark.svg", "favicon.svg", "app-icon.svg"):
        shutil.copy2(src / name, docs_brand / name)
    shutil.copy2(src / "favicon.svg", ROOT / "apps" / "family-atlas" / "public" / "favicon.svg")
    shutil.copy2(BRAND / "assets" / "social" / "og-image.svg", docs_brand / "og-image.svg")
    print("logos -> docs/assets/brand + atlas/public/favicon.svg")


def hexrgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def draw_png_icons() -> None:
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        print("Pillow unavailable; skipping PNG icon regeneration")
        return
    c = TOKENS["color"]
    navy = hexrgb(c["primary"])
    blue = hexrgb(c["interactive"])
    green = hexrgb(c["verified"])
    white = hexrgb(c["coolWhite"])
    out = ROOT / "apps" / "family-atlas" / "public"

    def make(size: int, maskable: bool = False) -> Image.Image:
        img = Image.new("RGB", (size, size), navy)
        d = ImageDraw.Draw(img)
        s = size / 64.0
        scale = 0.78 if maskable else 1.0

        def p(x: float, y: float):
            return (size / 2 + (x - 32) * s * scale, size / 2 + (y - 32) * s * scale)

        def stroke(pts, fill, width):
            d.line([p(x, y) for x, y in pts], fill=fill, width=max(1, int(width * s * scale)), joint="curve")

        # U-shaped root trunk
        stroke([(16, 14), (16, 36)], white, 4.6)
        stroke([(48, 14), (48, 36)], white, 4.6)
        d.arc(
            (p(16, 36)[0], p(16, 36)[1], p(48, 52)[0], p(48, 52)[1]),
            start=0, end=180, fill=white, width=max(1, int(4.6 * s * scale)),
        )
        # Branching root + evidence nodes
        stroke([(32, 52), (32, 34)], blue, 2.8)
        stroke([(32, 42), (23, 33)], blue, 2.8)
        stroke([(32, 42), (41, 33)], blue, 2.8)
        for cx, cy, col, r in [
            (16, 14, blue, 3.6), (48, 14, blue, 3.6),
            (23, 33, green, 3), (41, 33, green, 3), (32, 34, green, 3.4),
        ]:
            x, y = p(cx, cy)
            rr = r * s * scale
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=col)
        return img

    for name, size, maskable in [
        ("icon-192.png", 192, False),
        ("icon-512.png", 512, False),
        ("icon-maskable-192.png", 192, True),
        ("icon-maskable-512.png", 512, True),
        ("apple-touch-icon.png", 180, True),
    ]:
        make(size, maskable).save(out / name, "PNG", optimize=True)
        print("icon ->", name)


def main() -> int:
    sync_css()
    sync_logos()
    draw_png_icons()
    print("BRAND_SYNC_OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

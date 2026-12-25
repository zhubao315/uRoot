"""Offline multi-page PDF rendering using Pillow (no network, no external API).

Pillow's built-in PDF encoder embeds rendered A4 pages into a genuine PDF file.
To make content machine-searchable as well, a UTF-8 ``*-text.txt`` companion with
the exact text content is written alongside every PDF (documented in spec).
"""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

_FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]

# 150 DPI A4 portrait
PAGE_W, PAGE_H = 1240, 1754
MARGIN = 80
LINE_H = 38
HEADING_GAP = 56


def _font(size: int):
    for fp in _FONT_CANDIDATES:
        if Path(fp).is_file():
            try:
                return ImageFont.truetype(fp, size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def _wrap_px(text: str, font: Any, max_width: int, draw: ImageDraw.ImageDraw) -> list[str]:
    text = str(text)
    if not text:
        return [""]
    out: list[str] = []
    line = ""
    for ch in text:
        if ch == "\n":
            out.append(line)
            line = ""
            continue
        trial = line + ch
        if draw.textlength(trial, font=font) > max_width and line:
            out.append(line)
            line = ch.lstrip() if ch == " " else ch
        else:
            line = trial
    if line or not out:
        out.append(line)
    return out


def build_pdf(
    pages: list[dict[str, Any]] | list[str],
    out_path: str | Path,
    *,
    title: str = "uRoot Family Heritage Report",
    footer_note: str = "Generated offline by uRoot 0.0.1 — no external API",
) -> dict[str, Any]:
    """Render structured pages (auto-flowing overflow lines to extra pages)."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    f_head = _font(32)
    f_body = _font(24)
    f_small = _font(18)
    body_max_w = PAGE_W - 2 * MARGIN

    # Measure and paginate deterministically into page line buckets.
    rendered_pages: list[tuple[str, list[str]]] = []
    probe = Image.new("RGB", (PAGE_W, PAGE_H), "white")
    dprobe = ImageDraw.Draw(probe)
    max_lines_per_page = (PAGE_H - 2 * MARGIN - HEADING_GAP - 60) // LINE_H

    for entry in pages:
        if isinstance(entry, str):
            heading, raw_lines = "", [entry]
        else:
            heading = str(entry.get("heading") or "")
            raw_lines = list(entry.get("lines") or [])
        wrapped: list[str] = []
        for ln in raw_lines:
            wrapped.extend(_wrap_px(str(ln), f_body, body_max_w, dprobe))
        cur: list[str] = []
        first_chunk = True
        for line in wrapped:
            if len(cur) >= max_lines_per_page:
                rendered_pages.append((heading if first_chunk else f"{heading}（续）" if heading else "", cur))
                cur = []
                first_chunk = False
            cur.append(line)
        rendered_pages.append((heading if first_chunk else f"{heading}（续）", cur))

    if not rendered_pages:
        rendered_pages = [(title, [""])]

    images: list[Image.Image] = []
    plain_text_chunks: list[str] = []
    total = len(rendered_pages)
    for idx, (heading, lines) in enumerate(rendered_pages, start=1):
        img = Image.new("RGB", (PAGE_W, PAGE_H), (255, 255, 255))
        draw = ImageDraw.Draw(img)
        draw.rectangle([0, 0, PAGE_W, 18], fill=(22, 56, 78))
        y = MARGIN
        if heading:
            for hl in _wrap_px(heading, f_head, body_max_w, draw):
                draw.text((MARGIN, y), hl, font=f_head, fill=(22, 56, 78))
                y += HEADING_GAP
            draw.line([(MARGIN, y - 14), (PAGE_W - MARGIN, y - 14)], fill=(176, 58, 46), width=2)
        for ln in lines:
            draw.text((MARGIN, y), ln, font=f_body, fill=(28, 32, 38))
            y += LINE_H
        draw.text((MARGIN, PAGE_H - 58), f"{idx} / {total}  ·  {footer_note}", font=f_small, fill=(95, 100, 110))
        images.append(img)
        plain_text_chunks.append((heading + "\n" if heading else "") + "\n".join(lines))

    first, rest = images[0], images[1:]
    first.save(out, "PDF", resolution=150.0, save_all=True, append_images=rest)
    data = out.read_bytes()
    if not data.startswith(b"%PDF") or b"%%EOF" not in data[-2048:]:
        raise RuntimeError("Pillow PDF encoder produced invalid PDF envelope")

    text_path = out.with_name(out.stem + "-text.txt")
    text_path.write_text(f"{title}\n\n" + "\n\n".join(plain_text_chunks) + "\n", encoding="utf-8")
    return {
        "path": str(out),
        "sha256": hashlib.sha256(data).hexdigest(),
        "size_bytes": len(data),
        "page_count": total,
        "pdf_magic_ok": data.startswith(b"%PDF"),
        "sidecar_text_path": str(text_path),
        "offline_generated": True,
        "external_api_used": False,
        "renderer": "Pillow built-in PDF encoder (A4 raster pages + UTF-8 text companion)",
    }

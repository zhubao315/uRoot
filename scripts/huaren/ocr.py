"""Review-first OCR pipeline.

The pipeline never edits the original scan and never confirms a relationship.
It stores the raw backend output, a second copy with ``[?]`` uncertainty
markers, a Markdown transcription draft (status ``lead``), and a manifest with
SHA-256 hashes for traceability.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .frontmatter import dump_frontmatter


class OCRBackendError(RuntimeError):
    pass


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


@dataclass
class OCRPage:
    page: int
    text: str
    image: str | None = None
    tokens: list[dict] | None = None
    confidence: float | None = None


class OCRBackend:
    name = "base"
    version = "0"

    def extract(self, input_path: Path) -> list[OCRPage]:
        raise NotImplementedError

    def backend_meta(self) -> dict:
        return {"name": self.name, "version": self.version}


class MockJSONBackend(OCRBackend):
    """Read page OCR text/tokens from a JSON fixture.

    Expected shape::

        {
          "synthetic": true,
          "engine": "mock-json",
          "engine_version": "fixture-1",
          "pages": [
            {"page": 1, "image": "p1.svg", "text": "……",
             "tokens": [{"text": "陈", "confidence": 0.99}, ...]}
          ]
        }
    """

    name = "mock"

    def __init__(self, input_path: Path):
        self.input_path = Path(input_path)

    def backend_meta(self) -> dict:
        data = self._load()
        return {
            "name": self.name,
            "version": str(data.get("engine_version", "fixture-1")),
            "engine": data.get("engine", "mock-json"),
            "synthetic": bool(data.get("synthetic")),
        }

    def _load(self) -> dict:
        try:
            data = json.loads(self.input_path.read_text(encoding="utf-8"))
        except Exception as exc:
            raise OCRBackendError(f"cannot read mock OCR JSON {self.input_path}: {exc}") from exc
        if not isinstance(data, dict) or not isinstance(data.get("pages"), list):
            raise OCRBackendError("mock OCR JSON must contain a 'pages' list")
        return data

    def extract(self, input_path: Path) -> list[OCRPage]:
        data = self._load()
        pages: list[OCRPage] = []
        for idx, raw in enumerate(data["pages"], start=1):
            if not isinstance(raw, dict):
                raise OCRBackendError(f"page entry {idx} must be an object")
            page_no = raw.get("page", idx)
            tokens = raw.get("tokens")
            if tokens is not None:
                if not isinstance(tokens, list) or not all(
                    isinstance(t, dict) and isinstance(t.get("text"), str) for t in tokens
                ):
                    raise OCRBackendError(f"page {page_no}: tokens must be objects with text")
                text = "".join(t["text"] for t in tokens)
            else:
                text = raw.get("text", "")
                if not isinstance(text, str):
                    raise OCRBackendError(f"page {page_no}: text must be a string")
            pages.append(
                OCRPage(
                    page=int(page_no),
                    text=text,
                    image=raw.get("image"),
                    tokens=tokens,
                    confidence=raw.get("confidence"),
                )
            )
        if not pages:
            raise OCRBackendError("mock OCR JSON has no pages")
        return pages


class TesseractBackend(OCRBackend):
    """Optional local Tesseract backend for image directories."""

    name = "tesseract"

    def __init__(self, lang: str = "chi_tra+eng"):
        self.lang = lang
        self.exe = shutil.which("tesseract")
        self._version = "unavailable"
        if self.exe:
            try:
                out = subprocess.run(
                    [self.exe, "--version"], capture_output=True, text=True, timeout=20, check=False
                )
                self._version = (out.stdout or out.stderr or "unknown").splitlines()[0]
            except Exception:
                self._version = "unknown"

    def backend_meta(self) -> dict:
        return {"name": self.name, "version": self._version, "lang": self.lang}

    def extract(self, input_path: Path) -> list[OCRPage]:
        if not self.exe:
            raise OCRBackendError(
                "tesseract executable not found; install Tesseract or use --backend mock"
            )
        if not input_path.is_dir():
            raise OCRBackendError("tesseract backend expects a directory of page images")
        exts = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp"}
        images = sorted(p for p in input_path.iterdir() if p.suffix.lower() in exts)
        if not images:
            raise OCRBackendError(f"no page images found in {input_path}")
        pages: list[OCRPage] = []
        for idx, img in enumerate(images, start=1):
            proc = subprocess.run(
                [self.exe, str(img), "stdout", "-l", self.lang],
                capture_output=True,
                text=True,
                timeout=300,
                check=False,
            )
            if proc.returncode != 0:
                raise OCRBackendError(
                    f"tesseract failed for {img.name}: {(proc.stderr or '').strip()[:200]}"
                )
            pages.append(
                OCRPage(page=idx, text=proc.stdout or "", image=img.name, tokens=None, confidence=None)
            )
        return pages


def mark_low_confidence_tokens(page: OCRPage, threshold: float) -> tuple[str, list[dict]]:
    """Return (marked_text, low_confidence_tokens).  Never drops tokens."""
    if not page.tokens:
        return page.text, []
    parts: list[str] = []
    low: list[dict] = []
    for tok in page.tokens:
        text = str(tok.get("text", ""))
        conf = tok.get("confidence")
        if isinstance(conf, (int, float)) and conf < threshold:
            parts.append(f"{text}[?]")
            low.append({"text": text, "confidence": conf})
        else:
            parts.append(text)
    return "".join(parts), low


def _yaml_escape_multiline(text: str) -> str:
    # yaml.safe_dump handles this; helper retained for readability of manifest.
    return text


def draft_transcription(
    *,
    transcription_id: str,
    document_id: str,
    page: OCRPage,
    marked_text: str,
    low_tokens: list[dict],
    date: str,
    source_ids: list[str] | None = None,
    synthetic: bool = False,
    privacy_level: str = "private",
    page_ref: str | None = None,
) -> str:
    markers = ["[?]"] if "[?]" in marked_text else []
    meta: dict[str, Any] = {
        "id": transcription_id,
        "entity_type": "transcription",
        "title": f"OCR 草稿：{document_id} 第 {page.page} 页",
        "status": "lead",
        "evidence_tier": "speculative",
        "created": date,
        "updated": date,
        "source_ids": source_ids or [],
        "privacy": {
            "level": privacy_level,
            "living": "unknown",
            "sensitive": False,
        },
        "synthetic": bool(synthetic),
        "document_id": document_id,
        "page_ref": str(page_ref or page.page),
        "raw_text": marked_text,
        "uncertainty_markers": markers,
        "ocr_generated": True,
        "reviewed_by": None,
        "ocr_backend": page.__dict__.get("_backend", "unknown"),
        "ocr_low_confidence_tokens": low_tokens,
    }
    body = (
        "\n# OCR 草稿\n\n"
        "> 这是未经人工核对的机器识别草稿，状态固定为 `lead` / `speculative`。\n"
        "> 不得据此自动确认人物关系、姓名用字、日期或地点；请在对照原图后逐项复核，\n"
        "> 将存疑处保留为 `[?]`，并在复核后手动更新状态。\n\n"
        "## 带不确定标记的 OCR 文本\n\n"
        f"{marked_text}\n\n"
        "## 复核清单\n\n"
        "- [ ] 对照原图检查姓名、世系、日期与地名\n"
        "- [ ] 所有 `[?]` 已人工判定或继续保留\n"
        "- [ ] 未把推测关系写入 family 记录\n"
        "- [ ] 复核人签名后再提升 status\n"
    )
    return dump_frontmatter(meta, body)


def run_ocr(
    input_path: str | Path,
    output_dir: str | Path,
    *,
    backend: str = "mock",
    document_id: str = "DOC0001",
    start_id: str = "TRN0001",
    threshold: float = 0.8,
    date: str | None = None,
    title: str = "OCR 草稿",
    tesseract_lang: str = "chi_tra+eng",
    source_ids: list[str] | None = None,
    synthetic: bool = False,
) -> dict:
    """Run OCR and write raw, marked and Markdown draft outputs."""
    input_path = Path(input_path)
    output_dir = Path(output_dir)
    date = date or dt.date.today().isoformat()
    if not isinstance(threshold, (int, float)) or not (0 <= threshold <= 1):
        raise ValueError("threshold must be between 0 and 1")

    if backend == "mock":
        be: OCRBackend = MockJSONBackend(input_path)
    elif backend == "tesseract":
        be = TesseractBackend(tesseract_lang)
    else:
        raise OCRBackendError(f"unknown OCR backend {backend!r}; choose mock or tesseract")

    meta = be.backend_meta()
    pages = be.extract(input_path)

    import re

    m = re.fullmatch(r"([A-Z]+)(\d+)", start_id)
    if not m:
        raise ValueError("start_id must look like TRN0001")
    prefix, number = m.group(1), int(m.group(2))

    raw_dir = output_dir / "raw"
    marked_dir = output_dir / "marked"
    tr_dir = output_dir / "transcriptions"
    for d in (raw_dir, marked_dir, tr_dir):
        d.mkdir(parents=True, exist_ok=True)

    manifest_pages = []
    warnings: list[str] = []
    for offset, page in enumerate(sorted(pages, key=lambda p: p.page)):
        tid = f"{prefix}{number + offset:04d}" if prefix == "TRN" else f"{prefix}{number + offset}"
        marked, low = mark_low_confidence_tokens(page, threshold)
        if low:
            warnings.append(f"page {page.page}: {len(low)} low-confidence token(s) marked with [?]")
        raw_filename = f"page-{page.page:04d}.txt"
        (raw_dir / raw_filename).write_text(page.text, encoding="utf-8")
        (marked_dir / raw_filename).write_text(marked, encoding="utf-8")
        page.__dict__["_backend"] = f"{meta.get('name')} {meta.get('version')}"
        md = draft_transcription(
            transcription_id=tid,
            document_id=document_id,
            page=page,
            marked_text=marked,
            low_tokens=low,
            date=date,
            source_ids=source_ids,
            synthetic=synthetic,
            page_ref=str(page.page),
        )
        tr_path = tr_dir / f"{tid}-page-{page.page:04d}.md"
        tr_path.write_text(md + ("" if md.endswith("\n") else "\n"), encoding="utf-8")
        manifest_pages.append(
            {
                "page": page.page,
                "image": page.image,
                "raw_file": f"raw/{raw_filename}",
                "marked_file": f"marked/{raw_filename}",
                "raw_sha256": sha256_text(page.text),
                "marked_sha256": sha256_text(marked),
                "low_confidence_tokens": low,
                "transcription_id": tid,
                "transcription_file": f"transcriptions/{tr_path.name}",
                "status": "lead",
            }
        )

    input_bytes = input_path.read_bytes() if input_path.is_file() else b""
    manifest = {
        "schema": "huaren-ocr-manifest/1",
        "synthetic": bool(synthetic or meta.get("synthetic")),
        "date": date,
        "document_id": document_id,
        "backend": meta,
        "threshold": threshold,
        "input": str(input_path.name),
        "input_sha256": hashlib.sha256(input_bytes).hexdigest() if input_bytes else None,
        "pages": manifest_pages,
        "warnings": warnings,
        "auto_confirmed_relationships": 0,
        "human_review_required": True,
        "note": "机器初稿；不得自动确认关系、姓名、日期或地点。",
    }
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return manifest

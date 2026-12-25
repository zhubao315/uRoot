"""Tests for Document Intelligence tools, Chinese HTR, PDF and GEDCOM privacy."""
from __future__ import annotations

import sys
from pathlib import Path as _Path
SCRIPTS = _Path(__file__).resolve().parents[1]
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import re
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

from uRoot.gedcom import export_gedcom
from uRoot.privacy import scan_text
from uRoot.research.docintel import (
    archive_request_draft,
    evidence_crop,
    gedcom_check,
    hash_artifact,
    htr_search,
    nine_layer_record,
    normalize_chinese_name,
    register_search,
    scan_log_update,
    scan_montage,
    vertical_order_sort,
    verify_artifact,
)
from uRoot.research.pdf_report import build_pdf
from uRoot.research.synthetic_vault import write_synthetic_vault


def _img(path: Path, color=(240, 235, 220)):
    im = Image.new("RGB", (600, 800), color)
    d = ImageDraw.Draw(im)
    for x in range(80, 560, 70):
        d.rectangle([x, 60, x + 28, 700], fill=(50, 45, 40))
    im.save(path)
    return path


def test_hash_crop_montage_and_scan_log(tmp_path):
    p1 = _img(tmp_path / "a.png")
    p2 = _img(tmp_path / "b.png", (230, 240, 230))
    h = hash_artifact(p1)
    assert verify_artifact(p1, h["sha256"])
    orig_bytes = p1.read_bytes()
    crop = evidence_crop(p1, [50, 50, 300, 400], tmp_path / "out", expected_source_sha256=h["sha256"])
    assert Path(crop["crop_path"]).is_file() and p1.read_bytes() == orig_bytes
    assert Path(crop["metadata_path"]).is_file()
    mont = scan_montage([p1, p2], tmp_path / "montage.png", labels=["a", "b"])
    assert Path(mont["montage_path"]).is_file() and mont["item_count"] == 2
    log1 = scan_log_update(tmp_path / "case", {"artifact_id": "A1", "sha256": h["sha256"], "locator": "叶1"})
    log2 = scan_log_update(tmp_path / "case", {"artifact_id": "A1", "sha256": h["sha256"], "locator": "叶1", "review_status": "reviewed"})
    assert log1["updated"] is False and log2["updated"] is True and log2["total_entries"] == 1


def test_chinese_htr_never_latin_fuzzy_and_vertical_order():
    assert normalize_chinese_name("陳錦燦") == "陈锦灿"
    texts = ["陳錦燦生於光緒戊寅", "刘德芳嗣子"]
    hits = htr_search("陈锦灿", texts)
    assert len(hits) == 1 and hits[0]["fuzzy_used"] is False and hits[0]["matched_by"] == "chinese_variant_normalized"
    # Single-character edit on Han must NOT produce fuzzy match.
    assert htr_search("陈锦耀", texts) == []
    # Latin diacritic folding and bounded fuzzy still work for non-Han records.
    lat = htr_search("Aberg", ["Åberg, Oskar 1842 (synthetic)"])
    assert len(lat) == 1 and lat[0]["fuzzy_used"] is False
    lat_fuzzy = htr_search("Oskar Lindqvist", ["Oscar Lindqvist (synthetic)"])
    assert len(lat_fuzzy) == 1 and lat_fuzzy[0]["fuzzy_used"] is True

    items = [
        {"text": "右一", "bbox": [500, 10, 530, 40]}, {"text": "右二", "bbox": [500, 50, 530, 80]},
        {"text": "左一", "bbox": [200, 10, 230, 40]},
    ]
    res = vertical_order_sort(items)
    assert res["ordered_texts"] == ["右一", "右二", "左一"]


def test_nine_layer_and_register_search(tmp_path):
    p = _img(tmp_path / "page.png")
    rec = nine_layer_record(raw_text="祖諱文[?]明", artifact_path=p, translation="祖名文?明", interpretation={"note": "待考"})
    assert rec["review_status"] == "draft" and rec["low_confidence_count"] == 1
    assert len(rec["sha256"]) == 64 and rec["script"] == "zh-Hant"
    hits = register_search("陈", [{"source_id": "S1", "citation": "陳氏宗譜卷首"}])
    assert len(hits) == 1


def test_archive_request_drafts_clean_and_honest():
    zh = archive_request_draft({"person_label": "虚构族人甲"}, "虚构档案馆", "户籍档案", language="zh")
    en = archive_request_draft("Fictional Person", "Fictional Archive", "parish book", language="en")
    assert zh["draft_only"] and en["draft_only"] and not zh["not_sent"] is False
    assert "@" not in (zh["body"] + en["body"])
    assert "待" in zh["call_number"] and "待" in en["call_number"]
    assert scan_text(zh["body"]) == [] and scan_text(en["body"]) == []
    assert set(zh["handoff_to_user"]) >= {"captcha", "payment"}


def test_build_pdf_multipage_and_searchable_companion(tmp_path):
    pages = [{"heading": f"第 {i} 章", "lines": [f"第 {i} 章第 {j} 条 史料核验说明与出处定位记录。" * 3 for j in range(15)]} for i in range(5)]
    info = build_pdf(pages, tmp_path / "out.pdf", title="多页PDF测试")
    raw = Path(info["path"]).read_bytes()
    assert raw.startswith(b"%PDF")
    assert info["page_count"] >= 5 and info["page_count"] == len(re.findall(rb"/Type\s*/Page\b", raw))
    txt = Path(info["sidecar_text_path"]).read_text(encoding="utf-8")
    assert "第 4 章" in txt and info["external_api_used"] is False


def test_gedcom_check_and_export_redacts_living_names_in_source_citations(tmp_path):
    secret = "在世孙林隐青"
    vp = write_synthetic_vault(
        tmp_path / "v", vault_id="ged-privacy", title="GEDCOM 隐私测试库",
        persons=[
            {"id": "P000001", "raw": "林故祖", "birth_year": 1850, "death_year": 1920, "living_status": "deceased"},
            {"id": "P000002", "raw": secret, "birth_year": 1992, "living_status": "living"},
        ],
        families=[{"id": "FAM000001", "partners": [{"person_id": "P000001"}], "children": [{"person_id": "P000002", "relation_type": "biological"}]}],
        sources=[{"id": "SRC0001", "citation": f"户籍誊本载{secret}出生年月（合成测试引文）", "reliability": "primary"}],
    )
    gtext, _ = export_gedcom(vp, "7.0.18")
    assert secret not in gtext
    assert gedcom_check(gtext, "7.0.18")["ok"] is True
    bad = gedcom_check("0 INDI\n1 NAME Broken\n3 LEVEL_JUMP\n")
    assert bad["ok"] is False

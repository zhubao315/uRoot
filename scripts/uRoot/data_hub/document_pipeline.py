"""Historical document digitization, OCR/HTR and evidence extraction pipeline.

This module implements the deterministic orchestration and page-level
traceability schema.  Real OCR/HTR models are NOT connected in 0.0.8: any
unconnected model is explicitly labelled ``Planned`` and evaluation metrics
report ``status: planned`` rather than fabricated scores.
"""
from __future__ import annotations

import hashlib
import re
from typing import Any, Iterable

from .catalog import evidence_fragment, provenance_chain
from .constants import (
    CHINESE_DOCUMENT_SPECIALTIES,
    DOCUMENT_PIPELINE_STAGES,
    OFFLINE_SIMULATION_LABEL,
)

# Models that are documented as future work, never claimed as connected.
PLANNED_OCR_HTR_MODELS = (
    "PaddleOCR (Chinese vertical / woodblock)",
    "PaddleHTR (handwritten Chinese)",
    "TrOCR / Chinese HTR fine-tune",
    "IIIFregion + human-in-the-loop transcription",
)

DOCUMENT_TYPES = (
    "jiapu",
    "local_gazetteer",
    "household_register",
    "civil_registration",
    "immigration_list",
    "passenger_list",
    "qiaopi_letter",
    "tombstone_epitaph",
    "deed_land_record",
    "historical_newspaper",
    "school_association_roster",
    "historical_map",
    "jiapu_preface_revision_note",
    "unknown",
)

_TYPE_HINTS = (
    ("jiapu", ("族谱", "宗谱", "家谱", "世系", "jiapu")),
    ("local_gazetteer", ("县志", "府志", "省志", "方志", "gazetteer")),
    ("household_register", ("户籍", "户口", "保甲")),
    ("passenger_list", ("passenger", "旅客名单", "ship manifest")),
    ("immigration_list", ("immigration", "入境", "移民")),
    ("qiaopi_letter", ("侨批", "家书", "汇款")),
    ("tombstone_epitaph", ("墓志", "碑文", "墓碑", "拓片")),
    ("deed_land_record", ("契约", "地契", "田契")),
    ("historical_newspaper", ("公报", "日报", "newspaper")),
    ("historical_map", ("舆图", "地图", "map")),
)

# Conservative Chinese genealogical chronology patterns (no Latin SSN-like digits).
_ERA_YEAR_RE = re.compile(
    r"(?:順治|康熙|雍正|乾隆|嘉慶|道光|咸豐|同治|光緒|宣統|洪武|永樂|萬曆|崇禎|"
    r"顺治|康熙|雍正|乾隆|嘉庆|道光|咸丰|同治|光绪|宣统|洪武|永乐|万历|崇祯|"
    r"明治|大正|昭和|民國|民国)[元一二三四五六七八九十百〇零]{1,6}年"
)
_KINSHIP_TERMS = ("父", "母", "子", "女", "嗣子", "養子", "继子", "配偶", "妻", "夫", "祖", "曾祖", "伯", "叔", "姑", "舅", "姨")
_TABOO_CHARS = ("玄", "弘", "寧", "宁", "胤", "禎", "祯")


def detect_document_type(filename_or_hint: str) -> str:
    low = (filename_or_hint or "").lower()
    for dtype, hints in _TYPE_HINTS:
        if any(h.lower() in low for h in hints):
            return dtype
    return "unknown"


def chinese_specialty_checks(raw_text: str) -> dict[str, Any]:
    """Report Chinese document features without rewriting raw_text."""
    text = raw_text or ""
    has_han = any("\u4e00" <= ch <= "\u9fff" for ch in text)
    has_trad = any(ch in "陳劉張黃吳鄭蘇葉羅許謝鄧蕭鍾馮楊呂嚴華韓齊魯晉陝遼閩粵臺灣縣鄉鎮莊園館廟譜冊頁號遷墳記載錄誌傳體學國書龍鳳寶繼紹啟顯揚聲遠鴻圖誠禮義賢靜聰師餘後裏裡隻鬆樑衆眾內戶戸眞歲歴曆舊見覺觀為爲馬門問聞開關閉閑間陽陰陸險隊階際隱難雙雲電霧賴賜贈費貴買賣貸資賞贊趙趕軍輝運進遊達邊郵鄰剛創別劃務動勞勢勝勳區醫參雜離雞韋韌風飄飛飯飲飾養餓駕騎騰驚驗鮮鳥鳴鶴鷹麗點黨龜廣慶異畢疊當盡監盤盧軒齋樓閣橋廳甯衛東孫錢蔣賈閻譚鄒顧萬喬賀龔興榮發財寬偉業豐澤潤愛憐懷憲憑應戰戲" for ch in text)
    vertical_markers = ("【豎排】", "【竖排】", "右起", "vertical")
    multi_column_markers = ("【多欄】", "【多栏】", "欄", "栏")
    return {
        "specialties_supported": list(CHINESE_DOCUMENT_SPECIALTIES),
        "detected": {
            "traditional_and_simplified": has_trad,
            "variant_characters": any(ch in "戸戸眞裏裡後餘眾衆" for ch in text),
            "taboo_characters": sorted({ch for ch in _TABOO_CHARS if ch in text}),
            "vertical_layout": any(m in text for m in vertical_markers),
            "multi_column_layout": any(m in text for m in multi_column_markers),
            "traditional_chronology": bool(_ERA_YEAR_RE.search(text)),
            "has_han": has_han,
        },
        "raw_text_never_overwritten": True,
        "note": "检测仅用于检索与人工复核提示，不自动改写原件文字。",
    }


def extract_candidate_entities(raw_text: str) -> dict[str, Any]:
    """Deterministic, conservative candidate extraction — never confirms kinship."""
    text = raw_text or ""
    eras = sorted(set(_ERA_YEAR_RE.findall(text)))
    kinship = sorted({t for t in _KINSHIP_TERMS if t in text})
    # Only surface clearly bracketed or quoted personal-name candidates.
    bracketed = re.findall(r"[【\[]([^】\]]{2,8})[】\]]", text)
    return {
        "era_year_candidates": eras,
        "kinship_term_candidates": kinship,
        "bracketed_name_candidates": bracketed,
        "relationships_confirmed": 0,
        "candidate_only": True,
        "requires_human_review": True,
        "rule": "AI/规则仅生成候选结构与引用，不自动认定真实关系、姓名用字、日期或地点。",
    }


def run_document_pipeline(
    *,
    source_id: str,
    dataset_id: str,
    document_id: str,
    artifact_sha256: str,
    document_type_hint: str,
    pages: Iterable[dict[str, Any]],
    rights_status: str = "needs_rights_review",
    ocr_model: str = "planned_not_connected",
    ocr_version: str = "",
    reviewer: str = "",
) -> dict[str, Any]:
    """Build page-level evidence fragments through the documented stage chain.

    This is a deterministic orchestrator: it does not run OCR/HTR inference.
    Callers supply page text/transcriptions from a registered, rights-cleared
    backend; unconnected models are reported as Planned.
    """
    if len(artifact_sha256) != 64 or not re.fullmatch(r"[0-9a-f]{64}", artifact_sha256):
        raise ValueError("artifact_sha256 must be a 64-hex lowercase SHA-256 digest")
    if ocr_model not in ("planned_not_connected", "mock", "tesseract"):
        raise ValueError("only mock/tesseract backends are implemented; other models are Planned")
    document_type = detect_document_type(document_type_hint)
    fragments: list[dict[str, Any]] = []
    for idx, page in enumerate(pages, start=1):
        pid = str(page.get("page_id") or f"{document_id}-p{idx}")
        original = str(page.get("original_text") or "")
        transcription = str(page.get("transcription_text") or original)
        frag = evidence_fragment(
            fragment_id=str(page.get("fragment_id") or f"{document_id}-f{idx:04d}"),
            source_id=source_id,
            document_id=document_id,
            artifact_sha256=artifact_sha256,
            page_id=pid,
            folio=str(page.get("folio") or ""),
            page_number=page.get("page_number"),
            bbox=page.get("bbox"),
            original_text=original,
            transcription_text=transcription,
            correction_history=list(page.get("correction_history") or []),
            ocr_model=ocr_model,
            ocr_version=ocr_version,
            confidence=page.get("confidence"),
            reviewer=reviewer,
            review_status=str(page.get("review_status") or "draft"),
            rights_status=rights_status,
            dataset_id=dataset_id,
        )
        frag["chinese_specialties"] = chinese_specialty_checks(original)
        frag["candidate_entities"] = extract_candidate_entities(original)
        fragments.append(frag)
    return {
        "ok": True,
        "execution_mode": OFFLINE_SIMULATION_LABEL,
        "stages": list(DOCUMENT_PIPELINE_STAGES),
        "document_type": document_type,
        "document_id": document_id,
        "artifact_sha256": artifact_sha256,
        "rights_status": rights_status,
        "ocr_model": ocr_model,
        "models_connected": [m for m in ("mock", "tesseract") if m == ocr_model],
        "planned_models": list(PLANNED_OCR_HTR_MODELS),
        "fragment_count": len(fragments),
        "fragments": fragments,
        "auto_confirmed_relationships": 0,
        "human_review_required": True,
        "traceability": provenance_chain(
            source_id=source_id,
            dataset_id=dataset_id,
            record_id=document_id,
            document_id=document_id,
            evidence_id=fragments[0]["fragment_id"] if fragments else None,
        ),
    }


def build_candidate_claim(
    *,
    claim_id: str,
    fragment: dict[str, Any],
    hypothesis_text: str,
    source_id: str,
    dataset_id: str,
) -> dict[str, Any]:
    """Attach a candidate research claim to a specific page/region fragment."""
    return {
        "claim_id": claim_id,
        "status": "unresolved",
        "evidence_tier": "speculative",
        "hypothesis_text": hypothesis_text,
        "supporting_fragments": [fragment["fragment_id"]],
        "opposing_evidence": [],
        "auto_confirmed": False,
        "requires_human_review": True,
        "provenance": provenance_chain(
            source_id=source_id,
            dataset_id=dataset_id,
            record_id=claim_id,
            document_id=fragment["document_id"],
            page_id=fragment["page_id"],
            evidence_id=fragment["fragment_id"],
            claim_id=claim_id,
        ),
    }


def ocr_evaluation_metrics() -> dict[str, Any]:
    """Honest evaluation plan — no fabricated CER or recall numbers."""
    return {
        "status": "planned",
        "models_connected": [],
        "planned_models": list(PLANNED_OCR_HTR_MODELS),
        "evaluation_set": "planned: licensed public documents + human-corrected samples",
        "metrics": (
            "character_error_rate",
            "proper_noun_recall",
            "page_locator_accuracy",
            "human_revision_rate",
        ),
        "scores": {},
        "note": "未接入真实 OCR/HTR 模型与评测集，不填写自造分数；不得用模型自生成文本评测。",
    }


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

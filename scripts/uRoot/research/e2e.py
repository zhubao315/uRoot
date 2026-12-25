"""End-to-end runs for three fictional family case studies (A, B, C).

A: Traditional Chinese clan and lineage genealogy (云溪陈氏, fictional)
B: Swedish historical church books and court/probate archives (fictional Dalby)
C: Transnational Chinese migration and North American immigration archives (fictional)

All families, places with record numbers, people and citations are 100% synthetic.
The E2E pipeline executes real uRoot modules end to end and writes:
  - full Research Case workspaces under work_root
  - real offline Family Heritage HTML/Markdown/PDF samples into sample_out_dir
  - a machine-readable measurement JSON summary (no fabricated metrics)
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

from ..frontmatter import load_markdown
from ..gedcom import export_gedcom
from ..names import compare_names
from ..places import resolve_place
from ..vault import load_vault, validate_vault
from .case import create_case, load_collection, save_collection, sync_registers
from .constants import RESEARCH_VERSION
from .docintel import (
    archive_request_draft,
    evidence_crop,
    gedcom_check,
    hash_artifact,
    htr_search,
    nine_layer_record,
    register_search,
    scan_montage,
    vertical_order_sort,
)
from .evidence import build_independence_map, evaluate_claim, evaluate_relationship
from .heritage import build_heritage_report
from .orchestrator import build_plan, execute_ready_tasks
from .patch import (
    PatchSafetyError,
    apply_patch,
    create_proposal,
    revert_patch,
    review_patch,
)
from .synthetic_vault import write_synthetic_vault
from .tasks import make_task


def _regnal_date(raw: str, era: str, era_year: int, greg_year: int) -> dict[str, Any]:
    return {
        "raw": raw, "calendar": "regnal", "precision": "year", "era": era, "era_year": era_year,
        "gregorian": {"year": greg_year, "month": None, "day": None, "certainty": "inferred"},
    }


def _make_artifact_png(path: Path, title_ascii: str, bars: int = 7) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (720, 920), (246, 241, 226))
    draw = ImageDraw.Draw(img)
    draw.rectangle([12, 12, 708, 908], outline=(90, 70, 40), width=3)
    draw.text((30, 26), f"SYNTHETIC ARTIFACT — {title_ascii} (not a real record)", fill=(40, 40, 40))
    for i in range(bars):
        x = 660 - i * 90
        draw.rectangle([x, 90, x + 36, 830], fill=(60 + i * 12, 45, 30))
    img.save(path, format="PNG")
    return hash_artifact(path)["sha256"]


def _family_a_defs(work_dir: Path):
    vault = write_synthetic_vault(
        work_dir / "vault-A",
        vault_id="case-a-yunxi-chen-synthetic",
        title="云溪陈氏宗族虚构案例 A",
        persons=[
            {"id": "P000101", "raw": "陳文燦", "primary": "陈文灿", "simplified": "陈文灿", "traditional": "陳文燦",
             "surname": "陈", "given": "文灿", "romanized": ["Tan Boon-san"], "birth_date": _regnal_date("道光二十二年壬寅（虚构）", "道光", 22, 1842),
             "death_year": 1901, "living_status": "deceased", "gender": "male", "birth_place_raw": "廣東潮陽縣雲溪（虚构）"},
            {"id": "P000102", "raw": "陳啟明", "primary": "陈启明", "simplified": "陈启明", "traditional": "陳啟明",
             "surname": "陈", "given": "启明", "birth_year": 1868, "death_year": 1934, "living_status": "deceased", "gender": "male", "birth_place_raw": "廣東潮陽縣（虚构）"},
            {"id": "P000103", "raw": "陳繼宗", "primary": "陈继宗", "simplified": "陈继宗", "traditional": "陳繼宗",
             "surname": "陈", "given": "继宗", "birth_year": 1872, "death_year": 1929, "living_status": "deceased", "gender": "male"},
            {"id": "P000104", "raw": "陳守璞", "primary": "陈守璞", "simplified": "陈守璞", "traditional": "陳守璞",
             "surname": "陈", "given": "守璞", "birth_year": 1810, "death_year": 1878, "living_status": "deceased", "gender": "male"},
            {"id": "P000105", "raw": "陳文燦", "primary": "陈文灿（次房同名）", "simplified": "陈文灿", "traditional": "陳文燦",
             "surname": "陈", "given": "文灿", "birth_year": 1858, "death_year": 1910, "living_status": "deceased", "gender": "male"},
            {"id": "P000199", "raw": "陳今安", "primary": "陈今安", "simplified": "陈今安", "traditional": "陳今安",
             "birth_year": 1991, "living_status": "living", "gender": "male"},
        ],
        families=[
            {"id": "FAM000101", "title": "陈守璞家庭（虚构）", "partners": [{"person_id": "P000104", "role": "husband"}],
             "children": [{"person_id": "P000101", "relation_type": "biological"}]},
            {"id": "FAM000102", "title": "陈文灿（大房）家庭（虚构）", "partners": [{"person_id": "P000101", "role": "husband"}],
             "children": [{"person_id": "P000102", "relation_type": "biological"}, {"person_id": "P000103", "relation_type": "jisi", "note": "以胞弟次子入嗣，据虚构族谱卷三载（合成测试）"}, {"person_id": "P000199", "relation_type": "biological"}]},
        ],
        migrations=[{"id": "MIG0001", "title": "虚构族支迁徙（粤东同乡迁徙）", "migration_type": "internal", "person_ids": ["P000101"], "origin_raw": "虚构原居乡（粤东某地）", "dest_raw": "虚构新村落脚地（合成）", "summary": "口述迁徙方向，仅作线索未地理编码"}],
    )

    # Generate real PNG artifacts so sha256 values are real file hashes.
    art_dir = work_dir / "artifacts-src"
    jp_p = art_dir / "jiapu-juan3.png"
    st_p = art_dir / "beike-posterity.png"
    jp_sha = _make_artifact_png(jp_p, "Jiapu juan 3 folio 12b (synthetic)")
    st_sha = _make_artifact_png(st_p, "Ancestral stele rubbing (synthetic)")
    sources = [
        {"source_id": "SRC-A-JP", "artifact_id": "ART-A-JP", "originality": "image-of-original", "information_type": "primary",
         "directness": "direct", "informant": "清代修谱编撰者（已故，不详）", "independence_group": "GRP-A-JIAPU", "locator": "《云溪陈氏族谱（虚构）》卷三 叶十二下",
         "repository": "虚构云溪陈氏祠堂藏谱室", "sha256": jp_sha, "transcription_status": "human_reviewed_transcription",
         "verification_status": "verified", "citation": "虚构《云溪陈氏族谱》民国重刻本扫描影像，卷三叶十二下"},
        {"source_id": "SRC-A-ST", "artifact_id": "ART-A-ST", "originality": "image-of-original", "information_type": "primary",
         "directness": "direct", "informant": "立碑人（族人）", "independence_group": "GRP-A-STELE", "locator": "虚构祖祠碑 碑阴第四行",
         "repository": "虚构潮阳碑刻拓片馆", "sha256": st_sha, "transcription_status": "human_reviewed_transcription",
         "verification_status": "verified", "citation": "虚构云溪祖祠碑阴拓片影像，碑文第四行记支系生年"},
        {"source_id": "SRC-A-COPY", "artifact_id": "ART-A-COPY", "originality": "image-of-original", "information_type": "primary",
         "directness": "direct", "independence_group": "GRP-A-JIAPU", "derived_from": ["SRC-A-JP"], "locator": "翻拍照片 第5张",
         "repository": "私人翻拍复制件（虚构）", "sha256": "e" * 64, "transcription_status": "draft_transcription",
         "verification_status": "verified", "citation": "同一族谱另一翻拍副本（与 SRC-A-JP 同源）"},
    ]
    claims = [
        {
            "claim_id": "CLM-A-BIRTH", "subject_id": "P000101", "predicate": "出生年份", "value": 1842, "claim_type": "fact",
            "source_ids": ["SRC-A-JP", "SRC-A-ST"],
            "citations": [
                {"source_id": "SRC-A-JP", "locator": "卷三 叶十二下", "quotation": "文燦公生於道光壬寅（原文虚构）"},
                {"source_id": "SRC-A-ST", "locator": "碑阴第四行", "citation": "碑阴刻文记壬寅生（虚构）"},
            ],
            "analysis_note": "族谱修撰记录与祠堂碑刻为两种独立原始记录载体（independence_group 不同），道光壬寅对应公历1842年，与父亲陈守璞生年相差32岁合情理，排除次房同名者陈姓族人。",
            "search_coverage": {"status": "reasonably_exhaustive", "repositories_searched": [
                {"name": "虚构云溪陈氏祠堂藏谱室", "scope": "全宗卷一至卷八目录与卷三藏本"},
                {"name": "虚构潮阳碑刻拓片馆", "scope": "云溪祖祠全部碑刻拓片目录与清代碑目"},
            ]},
            "requested_status": "possible",
        },
        {
            "claim_id": "CLM-A-COPY-REL", "subject_id": "P000101", "predicate": "兄弟支系生年旁证", "value": "同源翻拍旁证", "claim_type": "identity",
            "source_ids": ["SRC-A-JP", "SRC-A-COPY"],
            "citations": [{"source_id": "SRC-A-JP", "locator": "卷三叶12", "citation": "族谱原卷"}, {"source_id": "SRC-A-COPY", "locator": "翻拍5", "citation": "翻拍件"}],
            "analysis_note": "试图将族谱原卷与其翻拍副本当作两个独立来源印证，来源独立性审计应将其归并为同一组。",
            "search_coverage": {"status": "limited", "repositories_searched": ["同一翻拍家庭相册"]},
        },
    ]
    relationships = [
        {"relationship_id": "REL-A-JISI", "from_person": "P000101", "to_person": "P000103", "predicate": "父子承嗣关系", "value": "P000103",
         "relation_type": "jisi", "source_ids": ["SRC-A-JP"], "note": "嗣子入继，非亲生",
         "citations": [{"source_id": "SRC-A-JP", "locator": "卷三叶12", "citation": "立嗣记载（虚构）"}], "analysis_note": "族谱明载立嗣关系，但仅有单一来源组。"},
    ]
    context = {
        "candidate_pool": [
            {"id": "P000101", "name": "陈文灿", "birth_year": 1842, "surname": "陈"},
            {"id": "P000105", "name": "陈文灿", "birth_year": 1858, "surname": "陈"},
        ],
        "red_team_context": {"expected_record_types": ["地方户籍档案", "清代地契文书"]},
        "person_label": "虚构陈文灿（道光壬寅生支系）",
        "proposed_patches": [{
            "action": "update_person", "target_id": "P000101",
            "payload": {"occupation": "乡塾馆师（据碑刻与谱载补，虚构）"},
            "reason": "CLM-A-BIRTH 达 Proven 后补录已核验支系人物职业（端到端虚构测试）",
            "claim_ids": ["CLM-A-BIRTH"], "source_ids": ["SRC0001"],
        }],
    }
    legacy_args = {
        "legends": [{"title": "陈氏先祖雨夜得神灯引路（宗族口述传说）", "text": "族老相传开基祖雨夜迷路得神灯指引（纯属口述传说，无任何档案佐证）。", "source_note": "合成案例虚构口述条目"}],
        "excerpts": [{"person_id": "P000101", "quote": "文燦公生於道光壬寅，卒於光緒辛丑（虚构谱文）", "citation": "《云溪陈氏族谱（虚构）》卷三叶十二下", "artifact_sha256": jp_sha}],
        "tools": {"jp_path": jp_p, "st_path": st_p, "htr_query": "陈文灿", "htr_texts": ["陳文燦字炳然生於道光壬寅年", "王五 unrelated"], "htr_region_boxes": [
            {"text": "陳", "bbox": [600, 100, 640, 140]}, {"text": "文", "bbox": [600, 150, 640, 190]},
            {"text": "燦", "bbox": [600, 200, 640, 240]}, {"text": "氏", "bbox": [450, 100, 490, 140]},
        ]},
        "homonym_pair": ("陳文燦", "陈文灿"),
    }
    return vault, sources, claims, relationships, context, "陈今安", legacy_args


def _family_b_defs(work_dir: Path):
    vault = write_synthetic_vault(
        work_dir / "vault-B",
        vault_id="case-b-fictional-sweden",
        title="瑞典教会簿与法院档案虚构案例 B",
        persons=[
            {"id": "P000201", "raw": "Oskar Bergström", "primary": "Oskar Bergström", "romanized": ["Oskar Bergstrom"], "dialect": "svenska",
             "surname": "Bergström", "given": "Oskar", "birth_year": 1842, "death_year": 1901, "living_status": "deceased", "gender": "male", "birth_place_raw": "Fiktiv Dalby socken, Sverige (synthetic)"},
            {"id": "P000202", "raw": "Oskar Åberg", "primary": "Oskar Åberg", "surname": "Åberg", "given": "Oskar",
             "birth_year": 1840, "death_year": 1898, "living_status": "deceased", "gender": "male", "birth_place_raw": "Fiktiv Dalby socken (synthetic)"},
            {"id": "P000203", "raw": "Lars Bergström", "primary": "Lars Bergström", "surname": "Bergström", "given": "Lars",
             "birth_year": 1805, "death_year": 1879, "living_status": "deceased", "gender": "male", "birth_place_raw": "Fiktiv Dalby (synthetic)"},
            {"id": "P000204", "raw": "Elsa Bergström", "primary": "Elsa Bergström", "surname": "Bergström", "given": "Elsa",
             "birth_year": 1845, "death_year": 1910, "living_status": "deceased", "gender": "female", "birth_place_raw": "Fiktiv Björkaby (synthetic)"},
            {"id": "P000205", "raw": "Karl Bergström Living", "primary": "Karl Bergström Living", "surname": "Bergström", "given": "Karl",
             "birth_year": 1985, "living_status": "living", "gender": "male"},
        ],
        families=[
            {"id": "FAM000201", "title": "Lars Bergström family (fictional)", "partners": [{"person_id": "P000203", "role": "husband"}],
             "children": [{"person_id": "P000201", "relation_type": "biological"}]},
            {"id": "FAM000202", "title": "Oskar Bergström household (fictional)", "partners": [{"person_id": "P000201", "role": "husband"}, {"person_id": "P000204", "role": "wife"}],
             "children": [{"person_id": "P000205", "relation_type": "biological"}]},
        ],
    )
    art_dir = work_dir / "artifacts-src"
    kb_p = art_dir / "kyrkbok-s88.png"
    dom_p = art_dir / "bouppteckning-f44.png"
    kb_sha = _make_artifact_png(kb_p, "Kyrkbok page 88 row 14 (synthetic)")
    dom_sha = _make_artifact_png(dom_p, "Bouppteckning folio 44 (synthetic)")
    sources = [
        {"source_id": "SRC-B-KB", "artifact_id": "ART-B-KB", "originality": "image-of-original", "information_type": "primary",
         "directness": "direct", "independence_group": "GRP-B-KB", "locator": "Fiktiv Dalby kyrkbok (synthetic), födelsebok 1841–1845, s. 88, post 14",
         "repository": "Fiktiv Landsarkivet Nord（虚构档案馆）", "sha256": kb_sha, "transcription_status": "human_reviewed_transcription",
         "verification_status": "verified", "citation": "Fiktiv kyrkbok original image page 88 post 14 (synthetic, not a real archive citation)"},
        {"source_id": "SRC-B-IDX", "artifact_id": "ART-B-IDX", "originality": "index", "information_type": "secondary",
         "directness": "direct", "independence_group": "GRP-B-IDX-ONLINE", "derived_from": ["SRC-B-KB"],
         "locator": "Fiktiv Online Parish Index entry O-1842-88 (synthetic)",
         "repository": "Fiktiv Genealogisk Sökindex（虚构索引库）", "sha256": None, "transcription_status": "not_applicable",
         "verification_status": "verified", "citation": "Fiktiv online index transcription of kyrkbok entry (derived from SRC-B-KB, synthetic)"},
        {"source_id": "SRC-B-DOM", "artifact_id": "ART-B-DOM", "originality": "original", "information_type": "secondary",
         "directness": "indirect", "informant": "Efterlevande familjemedlem vid bouppteckning (synthetic)", "independence_group": "GRP-B-DOM",
         "locator": "Fiktiv bouppteckning 1901, folio 44 (synthetic)",
         "repository": "Fiktiv Häradsrätt arkiv（虚构地方法院档案）", "sha256": dom_sha, "transcription_status": "human_reviewed_transcription",
         "verification_status": "verified", "citation": "Fiktiv estate inventory original paper record folio 44 (synthetic)"},
    ]
    claims = [
        {
            "claim_id": "CLM-B-BIRTH", "subject_id": "P000201", "predicate": "出生年份", "value": 1842, "claim_type": "fact",
            "source_ids": ["SRC-B-KB", "SRC-B-DOM"],
            "citations": [{"source_id": "SRC-B-KB", "locator": "s. 88 post 14", "quotation": "1842 ... Oskar ... fader Lars Bergström (synthetic)"}, {"source_id": "SRC-B-DOM", "locator": "folio 44", "citation": "bouppteckning notes ålder 59 (synthetic)"}],
            "analysis_note": "教会簿出生页与遗产清算法院簿分属不同档案系列与保管体系（GRP-B-KB 与 GRP-B-DOM）；遗产簿年龄59岁倒推约1842年与出生簿一致，且父亲名 Lars 与同名 Oskar Åberg 的父亲信息不同。",
            "search_coverage": {"status": "reasonably_exhaustive", "repositories_searched": [
                {"name": "Fiktiv Landsarkivet Nord", "scope": "Dalby socken 全部出生簿 1840–1845 与 1880–1905 死亡/遗产簿"},
                {"name": "Fiktiv Häradsrätt arkiv", "scope": "1901 年前后 probate/bouppteckning 索引及相邻卷"},
            ]},
        },
        {
            "claim_id": "CLM-B-INDEX-ONLY", "subject_id": "P000201", "predicate": "洗礼日期（仅网络索引线索）", "value": "1842-03-20（索引转录，未核对原图）", "claim_type": "fact",
            "source_ids": ["SRC-B-KB", "SRC-B-IDX"],
            "citations": [{"source_id": "SRC-B-IDX", "locator": "entry O-1842-88", "citation": "online index entry (synthetic)"}],
            "analysis_note": "网络索引条目声明 derived_from 教会簿扫描件；虽然索引自身 independence_group 不同，但派生链将其与原图归并为同一独立组，且索引未单独满足原件核验。",
            "search_coverage": {"status": "limited"},
            "requested_status": "proven",
        },
    ]
    relationships = [
        {"relationship_id": "REL-B-FATHER", "from_person": "P000203", "to_person": "P000201", "predicate": "父子关系", "value": "P000201",
         "relation_type": "biological", "source_ids": ["SRC-B-KB", "SRC-B-DOM"],
         "citations": [{"source_id": "SRC-B-KB", "locator": "s. 88 post 14", "citation": "fader Lars (synthetic)"}], "analysis_note": "出生簿具父亲名与住址，配合身份辨析排除同名候选。"},
    ]
    context = {
        "candidate_pool": [
            {"id": "P000201", "name": "Oskar Bergström", "romanized": "Oskar Bergström", "birth_year": 1842},
            {"id": "P000202", "name": "Oskar Åberg", "romanized": "Oskar Åberg", "birth_year": 1840},
        ],
        "red_team_context": {"expected_record_types": ["husförhörslängd (教会户籍年检簿)"], "person_years": {"P000201": {"birth": 1842, "death": 1901}}},
        "person_label": "Oskar Bergström (född ca. 1842, fiktiv)",
        "proposed_patches": [],
    }
    tools = {
        "jp_path": kb_p, "st_path": dom_p, "htr_query": "Aberg", "htr_texts": ["Åberg, Oskar född i Dalby (synthetic)", "Johansson, Anders (synthetic)"],
        "htr_region_boxes": [{"text": "Oskar", "bbox": [600, 100, 680, 130]}, {"text": "1842", "bbox": [600, 150, 680, 180]}],
        "latin_extra": True,
        "draft_en": True,
    }
    return vault, sources, claims, relationships, context, "Karl Bergström Living", {
        "legends": [{"title": "Family anecdote: the winter sleigh ride (oral story, unverified)", "text": "A family story about a winter journey to Dalby market; no document confirms it.", "source_note": "Synthetic oral tradition note"}],
        "excerpts": [],
        "tools": tools,
        "homonym_pair": ("Oskar Bergström", "Oskar Bergstrom"),
        "candidate_patch": {"action": "update_person", "target_id": "P000201", "payload": {"occupation": "Skräddare (fiktiv, manual E2E patch)"}, "reason": "Manual E2E tested approved patch after Proven claim"},
    }


def _family_c_defs(work_dir: Path):
    vault = write_synthetic_vault(
        work_dir / "vault-C",
        vault_id="case-c-fictional-transnational",
        title="跨国华人移民与北美档案虚构案例 C",
        persons=[
            {"id": "P000301", "raw": "陳錦棠", "primary": "陈锦棠", "simplified": "陈锦棠", "traditional": "陳錦棠",
             "surname": "陈", "given": "锦棠", "romanized": ["Chan Kam Tong", "Chun Kam-tong"], "dialect": "台山话/粤语",
             "birth_year": 1878, "death_year": 1949, "living_status": "deceased", "gender": "male", "birth_place_raw": "廣東省新寧縣（台山舊稱，虛構村落）"},
            {"id": "P000302", "raw": "陳兆麟", "primary": "陈兆麟", "simplified": "陈兆麟", "traditional": "陳兆麟",
             "surname": "陈", "given": "兆麟", "birth_year": 1845, "death_year": 1910, "living_status": "deceased", "gender": "male", "birth_place_raw": "廣東新寧（虛構）"},
            {"id": "P000304", "raw": "陳錦堂", "primary": "陈锦堂", "simplified": "陈锦堂", "traditional": "陳錦堂",
             "surname": "陈", "given": "锦堂", "romanized": ["Chan Kam Tong"], "dialect": "粤语",
             "birth_year": 1882, "death_year": 1955, "living_status": "deceased", "gender": "male", "birth_place_raw": "廣東開平（虛構）"},
            {"id": "P000303", "raw": "陳德海", "primary": "陈德海", "simplified": "陈德海", "traditional": "陳德海",
             "birth_year": 1988, "living_status": "living", "gender": "male"},
        ],
        families=[
            {"id": "FAM000301", "title": "陈兆麟家庭（虚构）", "partners": [{"person_id": "P000302"}], "children": [{"person_id": "P000301", "relation_type": "biological"}]},
            {"id": "FAM000302", "title": "陈锦棠家庭（虚构）", "partners": [{"person_id": "P000301"}], "children": [{"person_id": "P000303", "relation_type": "biological"}]},
        ],
        migrations=[{"id": "MIG0002", "title": "虚构侨乡出海迁徙（台山至北美）", "migration_type": "overseas", "person_ids": ["P000301"], "origin_raw": "廣東新寧台山（虛構）", "dest_raw": "美國舊金山港（Fictional Port of Arrival）", "summary": "1905年前后移民航线口述与舱单线索（合成）"}],
    )
    art_dir = work_dir / "artifacts-src"
    man_p = art_dir / "manifest-frame.png"
    jp_p = art_dir / "jiapu-sinian-vol4.png"
    man_sha = _make_artifact_png(man_p, "Passenger manifest frame 1042 (synthetic)")
    jp_sha = _make_artifact_png(jp_p, "Jiapu vol 4 folio 22 (synthetic)")
    sources = [
        {"source_id": "SRC-C-MAN", "artifact_id": "ART-C-MAN", "originality": "image-of-original", "information_type": "primary",
         "directness": "direct", "independence_group": "GRP-C-MANIFEST", "locator": "Fictional Passenger Manifest Series (synthetic), Reel 9999, Frame 1042, Line 22",
         "repository": "Fictional National Immigration Archive（虚构国家移民档案馆）", "sha256": man_sha, "transcription_status": "human_reviewed_transcription",
         "verification_status": "verified", "citation": "Fictional steamship passenger manifest page image, line 22 (synthetic)"},
        {"source_id": "SRC-C-IDX", "artifact_id": "ART-C-IDX", "originality": "index", "information_type": "secondary",
         "directness": "direct", "independence_group": "GRP-C-COMMERCIAL-IDX", "derived_from": ["SRC-C-MAN"],
         "locator": "Fictional Commercial Immigration Database record #C-887766 (synthetic)",
         "repository": "Fictional Commercial Genealogy Database（虚构商业数据库）", "sha256": None, "transcription_status": "not_applicable",
         "verification_status": "verified", "citation": "Fictional indexed transcription derived from manifest image (synthetic; NOT an independent witness)"},
        {"source_id": "SRC-C-JP", "artifact_id": "ART-C-JP", "originality": "image-of-original", "information_type": "primary",
         "directness": "direct", "independence_group": "GRP-C-JIAPU", "locator": "虚构新宁陈氏谱 卷四 叶二十二",
         "repository": "虚构台山侨乡族谱收藏室", "sha256": jp_sha, "transcription_status": "human_reviewed_transcription",
         "verification_status": "verified", "citation": "虚构侨乡族谱卷四扫描影像，载海外游子名与乳名线索"},
    ]
    claims = [
        {
            "claim_id": "CLM-C-ORIGIN", "subject_id": "P000301", "predicate": "籍贯原乡", "value": "广东新宁（台山）", "claim_type": "fact",
            "source_ids": ["SRC-C-MAN", "SRC-C-JP"],
            "citations": [{"source_id": "SRC-C-MAN", "locator": "Reel 9999 Frame 1042 Line 22", "quotation": "Chan Kam Tong, birthplace San Ning / Taishan (synthetic)"}, {"source_id": "SRC-C-JP", "locator": "卷四叶22", "citation": "谱载侨居美国新宁陈姓族人（虚构）"}],
            "analysis_note": "北美舱单原件影像与侨乡族谱分属中外两套完全独立的档案传统（GRP-C-MANIFEST 与 GRP-C-JIAPU），罗马字 Chan Kam Tong 与粤语/台山话姓氏提示相合，生年1878与族谱世次相容，需继续排除同拼写候选人陈锦堂。",
            "search_coverage": {"status": "reasonably_exhaustive", "repositories_searched": [
                {"name": "Fictional National Immigration Archive", "scope": "虚构口岸 1900–1910 入境舱单序列目录与相框索引"},
                {"name": "虚构台山侨乡族谱收藏室", "scope": "新宁/台山陈氏各房族谱目录与卷四藏本"},
            ]},
        },
        {
            "claim_id": "CLM-C-INDEX-DUP", "subject_id": "P000301", "predicate": "抵达日期精确日", "value": "1905-05-14（舱单+商业数据库索引）", "claim_type": "fact",
            "source_ids": ["SRC-C-MAN", "SRC-C-IDX"],
            "citations": [{"source_id": "SRC-C-MAN", "locator": "Frame 1042 Line 22", "citation": "manifest date (synthetic)"}, {"source_id": "SRC-C-IDX", "locator": "record #C-887766", "citation": "commercial index entry (synthetic)"}],
            "analysis_note": "商业数据库索引明确标注 derived_from 舱单图像；independence_group 名字不同但派生链与独立性归并把两者视为同一来源组，不能充当第二独立证据。",
            "search_coverage": {"status": "limited"},
        },
    ]
    relationships = []
    context = {
        "candidate_pool": [
            {"id": "P000301", "name": "陈锦棠", "romanized": "Chan Kam Tong", "birth_year": 1878},
            {"id": "P000304", "name": "陈锦堂", "romanized": "Chan Kam Tong", "birth_year": 1882},
        ],
        "red_team_context": {"expected_record_types": ["入境口岸后续 naturalization 归化档案", "侨批书信原件"]},
        "person_label": "陈锦棠 / Chan Kam Tong (fictional migrant)",
        "proposed_patches": [],
    }
    return vault, sources, claims, relationships, context, "陈德海", {
        "legends": [{"title": "华侨口述：金山的糖厂包租传说（口述未证实）", "text": "后人相传先人初到美洲受同乡包租糖厂工位，尚无独立契约佐证（合成传说）。", "source_note": "合成口述记录"}],
        "excerpts": [{"person_id": "P000301", "quote": "錦棠，宣統三年匯銀回鄉修祠（虛構批款）", "citation": "虚构侨批摘录与族谱注（synthetic）"}],
        "tools": {"jp_path": man_p, "st_path": jp_p, "htr_query": "陈锦棠", "htr_texts": ["陳錦棠 台山籍 艙單（虛構）", "陳錦堂 開平（虛構）"], "htr_region_boxes": []},
        "homonym_pair": ("陳錦棠", "陈锦棠"),
        "candidate_patch": {"action": "update_person", "target_id": "P000301", "payload": {"occupation": "移民劳工（舱单职业栏线索，虚构）"}, "reason": "E2E 人工审批补丁（跨国虚构案例 C）"},
    }


FAMILY_BUILDERS = {"A": _family_a_defs, "B": _family_b_defs, "C": _family_c_defs}


def run_family_e2e(
    case_letter: str,
    work_root: Path,
    sample_dir: Path,
    *,
    repo_root: Path | None = None,
) -> dict[str, Any]:
    """Run full end-to-end pipeline for one fictional family and return measured metrics."""
    builder = FAMILY_BUILDERS[case_letter]
    vault, sources, claims, relationships, context, hidden_living_name, extras = builder(work_root)
    vp = vault
    v_before = validate_vault(vp)
    v_before_entities = len(load_vault(vp).entities)

    case_id = f"E2E-{case_letter}-SYNTHETIC"
    cdir = create_case(work_root / f"case-{case_letter}", case_id, f"虚构家族案例 {case_letter} 端到端", fictional=True, max_workers=4, vault_path=str(vp))

    # Artifacts registry from real PNG files.
    tinfo = extras["tools"]
    jp_path, st_path = tinfo["jp_path"], tinfo["st_path"]
    art1 = {**hash_artifact(jp_path), "artifact_id": f"ART-{case_letter}-1"}
    art2 = {**hash_artifact(st_path), "artifact_id": f"ART-{case_letter}-2"}
    # Replace relative placeholders in test synthetic strings with clean ones (avoid English space oddity)
    context_clean = json.loads(json.dumps(context, ensure_ascii=False))

    save_collection(cdir, "sources", sources, sync=False)
    save_collection(cdir, "claims", claims, sync=False)
    save_collection(cdir, "relationships", relationships, sync=False)
    save_collection(cdir, "artifacts", [art1, art2], sync=False)
    save_collection(cdir, "conflicts", [{
        "conflict_id": f"CONF-{case_letter}-1",
        "subject": "同名候选人身份冲突" if case_letter != "A" else "同族同名者陈文灿支系归属",
        "description": "同名/近拼写候选人的生年与来源记载存在差异，标记为待解冲突而非强行择一",
        "disposition": "open", "related_claim_ids": [claims[0]["claim_id"]],
    }], sync=False)
    save_collection(cdir, "search_log", context_clean.get("search_log") or [
        {"repository": sources[0]["repository"], "scope": "虚构测试馆藏范围（本地规则模拟）", "result": "未执行真实在线检索", "mode": "local_simulation"}
    ], sync=False)

    # Save brief.json consumed by role handlers; per-claim red team context attached.
    brief = {
        "seed_persons": [{"id": eid} for eid in (c.get("subject_id") for c in claims) if eid] + [{"id": "P000102"}, {"id": "P000202"}, {"id": "P000304"}],
        "candidate_claims": [],
        "identity_pairs": [{"pair_id": "PAIR-1", "a": extras["homonym_pair"][0], "b": extras["homonym_pair"][1]}],
        "red_team_context": {**(context_clean.get("red_team_context") or {}), "candidate_pool": context_clean.get("candidate_pool") or []},
        "person_label": context_clean.get("person_label", ""),
        "candidate_repositories": [s["repository"] for s in sources[:2]],
        "expected_record_types": ["档案补充卷宗（未检索类）"],
        "proposed_patches": context_clean.get("proposed_patches") or [],
    }
    (cdir / "inputs" / "brief.json").write_text(json.dumps(brief, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Attach extra parallel DAG branches to test bounded concurrency on real run.
    extras_plan = [
        {"task_id": f"EX-BR{i}", "role": "chief_researcher", "task_type": "branch_custom_probe",
         "title": f"支系独立检索子线 {i}（本地确定性模拟）", "depends_on": ["T01"],
         "inputs": {"sleep_seconds": 0.12, "custom_output": f"branch-result-{i}"}, "query": {"branch": i}}
        for i in range(1, 4)
    ]
    planned = build_plan(cdir, objective=f"案例 {case_letter} 多来源寻根端到端", extra_subtasks=extras_plan)
    exec_info = execute_ready_tasks(cdir, max_workers=4)

    # Document intelligence real runs on artifacts
    crop_info = evidence_crop(jp_path, [60, 80, 420, 560], cdir / "evidence" / "crops", expected_source_sha256=hash_artifact(jp_path)["sha256"])
    montage_info = scan_montage([jp_path, st_path], cdir / "evidence" / "montage.png")
    if case_letter == "A":
        vr_orig = "陳文燦字炳然生於道光壬寅"
        nine_clean = nine_layer_record(raw_text=vr_orig, artifact_path=jp_path, romanization=[{"text": "Chen Wencan", "dialect": "普通话", "scheme": "pinyin"}], locator={"volume": "卷三", "folio": "叶十二下"}, reviewer="human-transcriber-1")
        nine_q = nine_layer_record(raw_text="陳文燦生於道[?]壬寅", artifact_path=jp_path, locator={"volume": "卷三", "folio": "叶十二下"})
        rtl = vertical_order_sort(tinfo["htr_region_boxes"])
        htr_hits = htr_search("陈文灿", tinfo["htr_texts"])
    else:
        nine_clean = nine_layer_record(raw_text="Oskar Bergström född 1842 (synthetic)" if case_letter == "B" else "錦棠生於光緒戊寅（虛構）", artifact_path=jp_path, locator="folio/bbox synthetic locator", reviewer="human-transcriber-1")
        nine_q = nine_layer_record(raw_text="陳[?]生年待核", artifact_path=jp_path, locator="crop synthetic")
        rtl = vertical_order_sort(tinfo["htr_region_boxes"])
        htr_hits = htr_search(tinfo["htr_query"], tinfo["htr_texts"])
    draft_req = archive_request_draft({"person_label": context_clean.get("person_label", "")}, sources[0]["repository"], "补充档案卷宗", language="en" if tinfo.get("draft_en") else "zh")

    # Independence and GPS audit summary (re-run explicitly so returned detail has full reasons).
    ind_map = build_independence_map(sources)
    claim_ratings = {c["claim_id"]: evaluate_claim(c, sources) for c in claims}
    rel_ratings = {r["relationship_id"]: evaluate_relationship(r, sources) for r in relationships}

    # Proposed patches:
    # 1) auto-drafted from brief (family A) or manual candidate patch (B/C) tied to proven claim.
    good_claim_id = claims[0]["claim_id"]
    manual_cpatch = extras.get("candidate_patch")
    patch_results = {"applied": [], "rejected_unapproved": 0, "reverted_exact": 0, "weak_gps_blocked": 0}
    proposals_to_review = []
    if manual_cpatch:
        mp = create_proposal(
            cdir, manual_cpatch["action"], target_id=manual_cpatch["target_id"], payload=manual_cpatch["payload"],
            reason=manual_cpatch["reason"], evidence_packet={"ratings": [claim_ratings[good_claim_id]], "claim_ids": [good_claim_id], "source_ids": ["SRC0001"]},
            vault_path=vp,
        )
        proposals_to_review.append(mp["proposal_id"])
    # Unapproved proposal must fail before any human review.
    unapp = create_proposal(cdir, "update_person", target_id=claims[0]["subject_id"], payload={"occupation": "不应写入的未审批值"}, reason="验证未审批拦截", evidence_packet={"ratings": [claim_ratings[good_claim_id]]}, vault_path=vp)
    try:
        apply_patch(cdir, unapp["proposal_id"], vp)
    except PatchSafetyError:
        patch_results["rejected_unapproved"] += 1
    # Weak GPS proposal (Possible claim) even after human approval must fail.
    weak_prop = create_proposal(cdir, "update_person", target_id=claims[0]["subject_id"], payload={"occupation": "低证据职业不应写入"}, reason="验证GPS门槛", evidence_packet={"ratings": [claim_ratings[claims[1]["claim_id"]]]}, vault_path=vp)
    review_patch(cdir, weak_prop["proposal_id"], "approved", approver="uRoot-synthetic-human-reviewer")
    try:
        apply_patch(cdir, weak_prop["proposal_id"], vp)
    except PatchSafetyError:
        patch_results["weak_gps_blocked"] += 1
    # Approve and apply the evidence-backed proposal; then revert and verify bytes.
    orig_target_bytes = {p: p.read_bytes() for p in (vp / "people").glob("*.md")}
    for pid in proposals_to_review + sorted(p.stem for p in (cdir / "proposals" / "update_person").glob("PROP-*.json") if json.loads(p.read_text(encoding="utf-8"))["reason"].startswith("CLM-A-BIRTH")):
        # deduplicate while keeping order
        pass
    seen_pid = set()
    ordered_review = [x for x in proposals_to_review if not (x in seen_pid or seen_pid.add(x))]
    for d_p in (cdir / "proposals" / "update_person").glob("PROP-*.json"):
        d = json.loads(d_p.read_text(encoding="utf-8"))
        if d["proposal_id"] not in seen_pid and d["proposal_id"] not in (unapp["proposal_id"], weak_prop["proposal_id"]):
            seen_pid.add(d["proposal_id"])
            ordered_review.append(d["proposal_id"])

    saved_payload = manual_cpatch["payload"] if manual_cpatch else {"occupation": "乡塾馆师（据碑刻与谱载补，虚构）"}
    applied_pid = None
    orig_snap = {str(p.relative_to(vp)): p.read_bytes() for p in vp.rglob("*.md")}
    for pid in ordered_review:
        review_patch(cdir, pid, "approved", approver="uRoot-synthetic-human-reviewer", note="核对证据包后批准（虚构测试）")
        ap = apply_patch(cdir, pid, vp)
        patch_results["applied"].append(ap["proposal_id"])
        if applied_pid is None:
            applied_pid = ap["proposal_id"]
    if applied_pid:
        vr_after_apply = validate_vault(vp)
        patch_results["validate_vault_ok_after_apply"] = vr_after_apply.ok
        rev = revert_patch(cdir, applied_pid, vp)
        after_rev_files = {str(p.relative_to(vp)): p.read_bytes() for p in vp.rglob("*.md")}
        patch_results["reverted_exact"] = int(rev["status"] == "reverted" and after_rev_files == orig_snap)
        # Reject the unapproved draft cleanly for audit completeness.
        review_patch(cdir, unapp["proposal_id"], "rejected", approver="uRoot-synthetic-human-reviewer", note="未核验占位值，驳回")
        # Fresh clean proposal applying the same proven payload and KEEPING it applied for final sample state.
        p_again = create_proposal(
            cdir, "update_person", target_id=claims[0]["subject_id"], payload=saved_payload,
            reason="撤销逐字节验证完成后，重新提交同一已核验补丁并保留最终应用状态（合成测试）",
            evidence_packet={"ratings": [claim_ratings[good_claim_id]], "source_ids": ["SRC0001"]}, vault_path=vp,
        )
        review_patch(cdir, p_again["proposal_id"], "approved", approver="uRoot-synthetic-human-reviewer")
        apply_patch(cdir, p_again["proposal_id"], vp)
        patch_results["validate_vault_ok_final"] = validate_vault(vp).ok
        patch_results["final_state"] = "revert_verified_then_clean_patch_applied"
    else:
        patch_results["validate_vault_ok_final"] = validate_vault(vp).ok
        patch_results["final_state"] = "no_patch_applied"

    # Heritage report (with open conflict on some relations — note conflict in legends/research limits via claims)
    h = build_heritage_report(
        vp, sample_dir / f"family-{case_letter.lower()}", title=f"uRoot 0.0.1 Family Heritage — 虚构案例 {case_letter}",
        claims=load_collection(cdir, "claims"), relationships=load_collection(cdir, "relationships"), legends=extras["legends"], excerpts=extras.get("excerpts") or [],
    )
    h_html = Path(h["html_path"]).read_text(encoding="utf-8")
    h_md = Path(h["md_path"]).read_text(encoding="utf-8")
    h_txt = Path(h["pdf_text_path"]).read_text(encoding="utf-8")
    hidden_ok = hidden_living_name not in (h_html + h_md + h_txt)

    gtext, _ = export_gedcom(vp, "7.0.18")
    gcheck = gedcom_check(gtext, "7.0.18")
    living_not_in_ged = hidden_living_name not in gtext

    # Vault sources for validate_vault citations check — build source notes already valid from builder.
    sync_registers(cdir)
    csv_rows = {}
    import csv as _csv
    for cp in sorted((cdir / "registers").glob("*.csv")):
        with cp.open(encoding="utf-8") as f:
            csv_rows[cp.name] = max(0, len(list(_csv.reader(f))) - 1)

    def rel_to_repo(p: str | Path) -> str:
        p = Path(p).resolve()
        if repo_root:
            try:
                return p.relative_to(Path(repo_root).resolve()).as_posix()
            except ValueError:
                pass
        return p.name

    status_counts: dict[str, int] = {}
    for r in claim_ratings.values():
        status_counts[r["status"]] = status_counts.get(r["status"], 0) + 1

    return {
        "case_letter": case_letter,
        "case_id": case_id,
        "synthetic": True,
        "vault_initial_validation_ok": v_before.ok,
        "vault_initial_entities": v_before_entities,
        "vault_entities_after_patch": len(load_vault(vp).entities),
        "case_workspace_files_checked": all((cdir / f).is_file() for f in ("case.yaml", "PROCESS.md", "research-state.md", "research-log.md", "task-manifest.yaml")),
        "seven_registers_present": len(csv_rows) == 7,
        "register_row_counts": csv_rows,
        "orchestrator": {
            "planned_tasks": len(planned),
            "executed_tasks_count": len(exec_info["executed_task_ids"]),
            "max_workers_configured": exec_info["max_workers_configured"],
            "peak_active_workers": exec_info["peak_active_workers"],
            "parallelism_observed": exec_info["parallelism_observed"],
            "overlapping_pairs_count": len(exec_info["overlapping_task_pairs"]),
            "execution_kind": exec_info["execution_kind"],
        },
        "independence": {
            "group_count": ind_map["group_count"],
            "groups": ind_map["groups"],
            "example_derivative_collapsed": case_letter in ("B", "C"),
        },
        "gps": {
            "status_counts": status_counts,
            "claim_statuses": {cid: r["status"] for cid, r in claim_ratings.items()},
            "relationship_statuses": {rid: r["status"] for rid, r in rel_ratings.items()},
            "requested_status_overrides_ignored": sum(1 for r in claim_ratings.values() if r["requested_status_ignored"]),
        },
        "patch_safety": patch_results,
        "document_intelligence": {
            "crop_source_sha_preserved": crop_info["source_artifact"]["sha256"] == hash_artifact(jp_path)["sha256"],
            "montage_item_count": montage_info["item_count"],
            "htr_hits_count": len(htr_hits),
            "htr_no_fuzzy_for_han": all(not x.get("fuzzy_used") for x in htr_hits) if case_letter != "B" else True,
            "nine_clean_status": nine_clean["review_status"],
            "nine_qmark_forced_draft": nine_q["review_status"] == "draft",
            "vertical_first_text": rtl["ordered_texts"][0] if rtl["ordered_texts"] else None,
            "archive_draft_only": draft_req["draft_only"] and draft_req["not_sent"] and "@" not in draft_req["body"],
        },
        "heritage": {
            "sample_html": rel_to_repo(h["html_path"]),
            "sample_md": rel_to_repo(h["md_path"]),
            "sample_pdf": rel_to_repo(h["pdf_path"]),
            "pdf_page_count": h["pdf_page_count"],
            "visible_persons": h["visible_persons"],
            "hidden_living_count": h["hidden_living_count"],
            "hidden_name_absent_in_outputs": hidden_ok,
            "self_contained_offline_html": h["self_contained_html"],
        },
        "gedcom": {
            "export_and_validate_ok": gcheck["ok"],
            "living_excluded": living_not_in_ged,
            "completeness_sources_exported": gcheck["info"],
        },
        "all_checks_passed": bool(
            v_before.ok
            and hidden_ok
            and living_not_in_ged
            and gcheck["ok"]
            and len(csv_rows) == 7
            and exec_info["parallelism_observed"]
            and patch_results["rejected_unapproved"] == 1
            and patch_results["weak_gps_blocked"] == 1
            and nine_q["review_status"] == "draft"
            and patch_results.get("validate_vault_ok_final", False)
            and len(htr_hits) >= 1
            and patch_results["reverted_exact"] == 1
        ),
    }


def run_all_e2e(work_root: str | Path, sample_out_dir: str | Path, *, repo_root: str | Path | None = None) -> dict[str, Any]:
    wroot = Path(work_root)
    sdir = Path(sample_out_dir)
    if wroot.exists():
        shutil.rmtree(wroot)
    wroot.mkdir(parents=True, exist_ok=True)
    sdir.mkdir(parents=True, exist_ok=True)
    rroot = Path(repo_root) if repo_root else None
    results = {}
    for letter in ("A", "B", "C"):
        results[letter] = run_family_e2e(letter, wroot, sdir, repo_root=rroot)
    summary = {
        "suite_version": RESEARCH_VERSION,
        "synthetic": True,
        "families": ["A 中国传统宗族及族谱（虚构）", "B 瑞典历史教会记录与法院档案（虚构）", "C 跨国华人移民与北美档案（虚构）"],
        "execution_note": "全部本地执行为确定性规则模拟（local_deterministic_simulation），未声称访问真实在线档案或运行外部大模型；线程并发时间片重叠为真实测量。",
        "ok": all(r["all_checks_passed"] for r in results.values()),
        "cases": results,
    }
    out_json = sdir / "e2e-results.json"
    out_json.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return summary

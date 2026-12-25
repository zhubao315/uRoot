"""Document Intelligence tools for uRoot Research Engine (independently implemented).

Tools: hash_artifact, evidence_crop, scan_montage, scan_log_update, register_search,
htr_search (Han-aware: never applies Latin character edit-distance to Hanzi),
vertical_order_sort, nine_layer_record, gedcom_check, archive_request_draft.

Methods follow general genealogy document-audit practice; no upstream source code
is copied. Pillow is an optional runtime dependency for image/PDF helpers and is
declared in CI.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import unicodedata
from pathlib import Path
from typing import Any, Iterable

from ..gedcom import validate_gedcom
from .tasks import utc_now

# Traditional / variant -> Simplified pairs for Chinese genealogical text search.
# Original characters are NEVER overwritten in raw_text; this map is only for
# retrieval folding and explicitly labelled simplified interpretation.
# Traditional / variant -> Simplified pairs (only verified single-char Han pairs).
_CLEAN_PAIRS = (
    "陳陈 劉刘 張张 黃黄 吳吴 鄭郑 蘇苏 葉叶 羅罗 許许 謝谢 鄧邓 蕭萧 鍾钟 鐘钟 馮冯 楊杨 呂吕 嚴严 華华 "
    "韓韩 齊齐 魯鲁 晉晋 陝陕 遼辽 閩闽 粵粤 臺台 灣湾 島岛 縣县 鄉乡 鎮镇 莊庄 園园 館馆 廟庙 譜谱 冊册 頁页 號号 "
    "遷迁 墳坟 記记 載载 錄录 誌志 傳传 體体 學学 國国 書书 龍龙 鳳凤 寶宝 繼继 紹绍 啟启 顯显 揚扬 聲声 遠远 鴻鸿 "
    "圖图 誠诚 禮礼 義义 賢贤 靜静 聰聪 師师 餘余 後后 裏里 裡里 隻只 鬆松 樑梁 衆众 眾众 內内 戶户 戸户 眞真 歲岁 "
    "歴历 曆历 舊旧 見见 覺觉 觀观 為为 爲为 馬马 門门 問问 聞闻 開开 關关 閉闭 閑闲 間间 陽阳 陰阴 陸陆 險险 隊队 "
    "階阶 際际 隱隐 難难 雙双 雲云 電电 霧雾 賴赖 賜赐 贈赠 費费 貴贵 買买 賣卖 貸贷 資资 賞赏 贊赞 趙赵 趕赶 軍军 "
    "輝辉 運运 進进 遊游 達达 邊边 郵邮 鄰邻 剛刚 創创 別别 劃划 務务 動动 勞劳 勢势 勝胜 勳勋 區区 醫医 參参 雜杂 "
    "離离 雞鸡 韋韦 韌韧 風风 飄飘 飛飞 飯饭 飲饮 飾饰 養养 餓饿 駕驾 騎骑 騰腾 驚惊 驗验 鮮鲜 鳥鸟 鳴鸣 鶴鹤 鷹鹰 "
    "麗丽 點点 黨党 龜龟 廣广 慶庆 異异 畢毕 疊叠 當当 盡尽 監监 盤盘 盧卢 軒轩 齋斋 樓楼 閣阁 橋桥 廳厅 甯宁 寧宁 "
    "衛卫 東东 孫孙 錢钱 蔣蒋 賈贾 閻阎 譚谭 鄒邹 顧顾 萬万 喬乔 賀贺 龔龚 興兴 榮荣 發发 財财 寬宽 偉伟 業业 豐丰 "
    "澤泽 潤润 愛爱 憐怜 懷怀 憲宪 憑凭 應应 戰战 戲戏 戴? 房? 扁? 才? 承? 措?"
).split()
T2S_MAP: dict[str, str] = {}
for tok in _CLEAN_PAIRS:
    if len(tok) == 2 and "\u4e00" <= tok[0] <= "\u9fff" and "\u4e00" <= tok[1] <= "\u9fff" and tok[0] != tok[1]:
        T2S_MAP[tok[0]] = tok[1]
# Explicit non-contiguous surname/common pairs appended safely:
_EXTRA_PAIRS = [
    ("蔣", "蒋"), ("鄒", "邹"),
]
for t, s in _EXTRA_PAIRS + [("燦", "灿"), ("錦", "锦"), ("諱", "讳"), ("譜", "谱")]:
    if t != s:
        T2S_MAP[t] = s

S2T_MAP: dict[str, str] = {}
for t, s in T2S_MAP.items():
    S2T_MAP.setdefault(s, t)


def to_simplified(text: str) -> str:
    norm = unicodedata.normalize("NFKC", text or "")
    return "".join(T2S_MAP.get(ch, ch) for ch in norm)


def to_traditional(text: str) -> str:
    norm = unicodedata.normalize("NFKC", text or "")
    return "".join(S2T_MAP.get(ch, ch) for ch in norm)


def normalize_chinese_name(raw: str, target: str = "simplified") -> str:
    """Return normalized Chinese name string; caller's raw string is never modified."""
    if target == "traditional":
        return to_traditional(raw)
    if target == "primary":
        return to_simplified(raw)
    return to_simplified(raw)


def explain_chinese_name(raw: str) -> dict[str, Any]:
    simp = to_simplified(raw)
    trad = to_traditional(simp)
    return {
        "raw": raw,
        "simplified": simp,
        "traditional": trad,
        "changed_for_retrieval_only": simp != raw,
        "rule": "繁简/异体转换只用于检索与解释层，不覆盖原图原文",
    }


def hash_artifact(path: str | Path) -> dict[str, Any]:
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(f"artifact not found: {p}")
    h = hashlib.sha256()
    size = 0
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
            size += len(chunk)
    suffix = p.suffix.lower().lstrip(".")
    media_map = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png", "pdf": "application/pdf", "tif": "image/tiff", "tiff": "image/tiff"}
    return {
        "filename": p.name,
        "path": str(p),
        "sha256": h.hexdigest(),
        "size_bytes": size,
        "media_type": media_map.get(suffix, "application/octet-stream"),
    }


def verify_artifact(path: str | Path, expected_sha256: str) -> bool:
    return hash_artifact(path)["sha256"] == (expected_sha256 or "").lower()


def nine_layer_record(
    *,
    raw_text: str,
    artifact: dict[str, Any] | None = None,
    artifact_path: str | Path | None = None,
    script_system: str | None = None,
    romanization: list[dict[str, Any]] | None = None,
    translation: str = "",
    interpretation: dict[str, Any] | None = None,
    region: dict[str, Any] | None = None,
    locator: dict[str, Any] | str | None = None,
    reviewer: str | None = None,
) -> dict[str, Any]:
    """Build a Chinese nine-layer transcription record (原图/原文/文字体系/罗马化/翻译/解释/区域/页定位/SHA256)."""
    if artifact and artifact.get("sha256"):
        art_info = dict(artifact)
    elif artifact_path:
        art_info = hash_artifact(artifact_path)
    else:
        art_info = {
            "artifact_id": "NO-IMAGE-RECORD",
            "sha256": hashlib.sha256((raw_text or "").encode("utf-8")).hexdigest(),
            "note": "未提供图像文件，仅计算原文哈希（不得当作原图已核验）",
        }
    low_count = (raw_text or "").count("[?]")
    if script_system is None:
        has_han = any("\u4e00" <= ch <= "\u9fff" for ch in raw_text or "")
        if has_han:
            has_trad = any(ch in T2S_MAP for ch in raw_text)
            script_system = "zh-Hant" if has_trad else "zh-Hans"
        else:
            script_system = "latin-or-other"
    interp = dict(interpretation or {})
    interp.setdefault("note", "标准化解释为检索/理解辅助层，不替代 raw_text 原文")
    sha_binding = hashlib.sha256(f"{art_info['sha256']}\n{raw_text or ''}".encode("utf-8")).hexdigest()
    review_status = "reviewed" if (reviewer and low_count == 0 and art_info.get("path")) else "draft"
    return {
        "artifact": {
            "artifact_id": art_info.get("artifact_id") or art_info.get("filename") or "ART",
            "sha256": art_info["sha256"],
            "path": art_info.get("path"),
            "filename": art_info.get("filename"),
        },
        "raw_text": raw_text,
        "script": script_system,
        "romanization": list(romanization or []),
        "translation": translation,
        "interpretation": interp,
        "region": region or {"page_index": 1, "bbox": None, "reading_order": "vertical_rtl"},
        "locator": locator if isinstance(locator, dict) else {"page_locator": locator or "【页叶定位待填】"},
        "sha256": sha_binding,
        "transcription_sha256": hashlib.sha256((raw_text or "").encode("utf-8")).hexdigest(),
        "review_status": review_status,
        "reviewer": reviewer,
        "low_confidence_count": low_count,
        "vault_status": "lead" if review_status == "draft" else "reviewed",
        "warnings": (["含 [?] 低置信字，强制保持 draft 草稿，须人工逐字复核"] if low_count else []) + (
            [] if art_info.get("path") else ["未绑定原图文件路径"]
        ),
    }


def _edit_distance(a: str, b: str, limit: int = 2) -> int:
    if abs(len(a) - len(b)) > limit:
        return limit + 1
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cost = 0 if ca == cb else 1
            cur.append(min(cur[-1] + 1, prev[j] + 1, prev[j - 1] + cost))
        prev = cur
    return prev[-1]


def htr_search(query: str, texts: Iterable[Any], *, max_fuzzy_distance: int = 1) -> list[dict[str, Any]]:
    """Search transcriptions.

    Chinese queries: exact raw match or simplified/variant-folded match ONLY — never
    edit-distance fuzzy substitution across Han characters (Han characters are not
    interchangeable Latin letters; variant/radical differences must be deliberate).
    Latin queries: accent/case folded exact match plus bounded token edit distance.
    """
    q_raw = query or ""
    is_han_query = any("\u4e00" <= ch <= "\u9fff" for ch in q_raw)
    q_simp = to_simplified(unicodedata.normalize("NFKC", q_raw)).casefold()
    q_compact_simp = "".join(ch for ch in q_simp if not ch.isspace() and ch not in "，。、；：:,.")
    q_fold_latin = "".join(ch for ch in unicodedata.normalize("NFKD", q_raw.casefold()) if not unicodedata.combining(ch))
    hits: list[dict[str, Any]] = []

    for idx, item in enumerate(texts):
        if isinstance(item, dict):
            txt = str(item.get("text") or item.get("raw_text") or item.get("raw") or "")
            tid = item.get("id") or item.get("artifact_id") or idx
        else:
            txt = str(item)
            tid = idx
        if not q_raw.strip():
            continue
        if is_han_query:
            # 1) exact substring on original raw text
            pos = txt.find(q_raw)
            if pos >= 0:
                hits.append({"index": idx, "id": tid, "matched_by": "exact_raw", "score": 1.0, "fuzzy_used": False, "snippet": txt[max(0, pos - 10):pos + len(q_raw) + 10]})
                continue
            # 2) simplified/variant-normalized substring on compacted text (never edit distance)
            t_simp = to_simplified(unicodedata.normalize("NFKC", txt)).casefold()
            t_compact = "".join(ch for ch in t_simp if not ch.isspace() and ch not in "，。、；：:,.")
            if q_compact_simp and q_compact_simp in t_compact:
                hits.append({
                    "index": idx, "id": tid, "matched_by": "chinese_variant_normalized", "score": 0.98,
                    "fuzzy_used": False, "snippet": txt[:80],
                    "note": "通过繁简/异体归一命中；未使用拉丁式逐字编辑距离模糊替换",
                })
        else:
            def fold(s: str) -> str:
                return "".join(ch for ch in unicodedata.normalize("NFKD", s.casefold()) if not unicodedata.combining(ch))
            tf = fold(txt)
            if q_fold_latin.strip().casefold() in tf:
                hits.append({"index": idx, "id": tid, "matched_by": "latin_exact_folded", "score": 1.0, "fuzzy_used": False, "snippet": txt[:80]})
            else:
                q_tokens = [t for t in q_fold_latin.split() if len(t) >= 4]
                t_tokens = tf.split()
                best_ratio = 0.0
                for qt in q_tokens:
                    for tt in t_tokens:
                        dist = _edit_distance(qt, tt, max_fuzzy_distance)
                        if dist <= max_fuzzy_distance and dist > 0:
                            ratio = 1.0 - dist / max(len(qt), len(tt))
                            best_ratio = max(best_ratio, ratio)
                if best_ratio > 0:
                    hits.append({"index": idx, "id": tid, "matched_by": "latin_fuzzy_edit_distance", "score": round(best_ratio, 4), "fuzzy_used": True, "snippet": txt[:80]})
    hits.sort(key=lambda h: (-h["score"], h["index"]))
    return hits


def vertical_order_sort(items: list[dict[str, Any]], *, col_tolerance: float = 30.0) -> dict[str, Any]:
    """Sort vertical Chinese tokens: columns right-to-left, characters top-to-bottom."""
    norm = []
    for it in items:
        bbox = it.get("bbox")
        if bbox and len(bbox) == 4:
            x0, y0, x1, y1 = [float(v) for v in bbox]
        else:
            x0, y0, x1, y1 = float(it.get("x0", 0)), float(it.get("y0", 0)), float(it.get("x1", x0 + 20)), float(it.get("y1", y0 + 20))
        norm.append({"text": it.get("text", ""), "x_center": (x0 + x1) / 2.0, "y0": y0, "y1": y1, "bbox": [x0, y0, x1, y1]})
    # Seed columns from rightmost tokens.
    by_x_desc = sorted(norm, key=lambda d: -d["x_center"])
    cols: list[list[dict]] = []
    for item in by_x_desc:
        placed = False
        for col in cols:
            mean_x = sum(c["x_center"] for c in col) / len(col)
            if abs(item["x_center"] - mean_x) <= col_tolerance:
                col.append(item)
                placed = True
                break
        if not placed:
            cols.append([item])
    col_means = sorted(range(len(cols)), key=lambda i: -sum(c["x_center"] for c in cols[i]) / len(cols[i]))
    ordered_cols = []
    for ci in col_means:
        col_sorted = sorted(cols[ci], key=lambda d: (d["y0"], -d["x_center"]))
        ordered_cols.append([c["text"] for c in col_sorted])
    flat = [t for col in ordered_cols for t in col]
    return {
        "ordered_texts": flat,
        "joined_text": "".join(flat),
        "columns": ordered_cols,
        "reading_order": "vertical_right_to_left_columns_top_to_bottom",
        "column_count": len(ordered_cols),
    }


def evidence_crop(
    image_path: str | Path,
    bbox: list[int] | tuple[int, int, int, int],
    out_dir: str | Path,
    *,
    page_locator: str | dict | None = None,
    transcription_raw: str = "",
    expected_source_sha256: str | None = None,
    prefix: str | None = None,
) -> dict[str, Any]:
    """Crop an evidence region while permanently binding and preserving the source image."""
    from PIL import Image

    src = Path(image_path)
    src_info = hash_artifact(src)
    if expected_source_sha256 and src_info["sha256"] != expected_source_sha256:
        raise ValueError("source artifact sha256 mismatch — refusing crop binding (tampered or wrong image)")
    x0, y0, x1, y1 = [int(v) for v in bbox]
    with Image.open(src) as im:
        w, h = im.size
        cx0, cy0 = max(0, x0), max(0, y0)
        cx1, cy1 = min(w, x1), min(h, y1)
        if cx1 <= cx0 or cy1 <= cy0:
            raise ValueError(f"crop bbox {bbox} outside image bounds {(w, h)}")
        crop = im.crop((cx0, cy0, cx1, cy1))
        out = Path(out_dir)
        out.mkdir(parents=True, exist_ok=True)
        stem = prefix or src.stem
        crop_path = out / f"{stem}-crop.png"
        crop.save(crop_path, format="PNG")
    crop_info = hash_artifact(crop_path)
    # Re-verify source still intact and unchanged after cropping.
    src_after = hash_artifact(src)
    if src_after["sha256"] != src_info["sha256"]:
        raise RuntimeError("source image changed during crop operation")
    meta = {
        "tool": "evidence_crop",
        "crop_path": str(crop_path),
        "crop_sha256": crop_info["sha256"],
        "source_artifact": {
            "artifact_id": src.stem,
            "path": str(src),
            "filename": src.name,
            "sha256": src_info["sha256"],
            "size_bytes": src_info["size_bytes"],
        },
        "bbox": [cx0, cy0, cx1, cy1],
        "image_size": [w, h],
        "page_locator": page_locator or "【页叶定位待填】",
        "transcription_raw": transcription_raw,
        "source_preserved": True,
        "must_keep_source_image": True,
        "synthetic_fixture_safe": True,
        "created_at": utc_now(),
    }
    meta_path = out / f"{stem}-crop.json"
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    meta["metadata_path"] = str(meta_path)
    return meta


def scan_montage(
    image_paths: list[str | Path],
    out_path: str | Path,
    *,
    labels: list[str] | None = None,
    cols: int = 3,
    thumb_size: tuple[int, int] = (320, 400),
) -> dict[str, Any]:
    """Create a labeled contact sheet (montage) while recording each original hash."""
    from PIL import Image, ImageDraw

    paths = [Path(p) for p in image_paths]
    if not paths:
        raise ValueError("scan_montage requires at least one image")
    cols = max(1, min(int(cols), 6))
    tw, th = thumb_size
    label_h = 34
    pad = 16
    rows = (len(paths) + cols - 1) // cols
    canvas_w = cols * (tw + pad) + pad
    canvas_h = rows * (th + label_h + pad) + pad
    canvas = Image.new("RGB", (canvas_w, canvas_h), (248, 245, 238))
    draw = ImageDraw.Draw(canvas)
    items = []
    for i, p in enumerate(paths):
        info = hash_artifact(p)
        r, c = divmod(i, cols)
        x = pad + c * (tw + pad)
        y = pad + r * (th + label_h + pad)
        with Image.open(p) as im:
            im = im.convert("RGB")
            im.thumbnail((tw, th))
            ox = x + (tw - im.width) // 2
            oy = y + (th - im.height) // 2
            canvas.paste(im, (ox, oy))
        lbl = (labels[i] if labels and i < len(labels) else p.stem)[:36]
        draw.text((x, y + th + 6), f"{i + 1}. {lbl}", fill=(30, 40, 55))
        items.append({"position": i + 1, "source_path": str(p), "source_sha256": info["sha256"], "label": lbl})
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out, format="PNG")
    m_info = hash_artifact(out)
    manifest_path = out.with_suffix(".json")
    manifest = {
        "tool": "scan_montage",
        "montage_path": str(out),
        "montage_sha256": m_info["sha256"],
        "size_px": [canvas_w, canvas_h],
        "item_count": len(items),
        "items": items,
        "created_at": utc_now(),
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def scan_log_update(case_dir: str | Path, entry: dict[str, Any]) -> dict[str, Any]:
    """Append or update a scan/transcription log entry in Case evidence."""
    cdir = Path(case_dir)
    log_json = cdir / "evidence" / "scan-log.json"
    logs = json.loads(log_json.read_text(encoding="utf-8")) if log_json.is_file() else []
    row = dict(entry)
    if not row.get("artifact_id") or not row.get("sha256"):
        raise ValueError("scan_log entry requires artifact_id and sha256")
    row.setdefault("locator", row.get("page_locator") or "【页叶定位待填】")
    row.setdefault("logged_at", utc_now())
    key = (row["artifact_id"], str(row.get("locator")))
    replaced = False
    for i, old in enumerate(logs):
        if (old.get("artifact_id"), str(old.get("locator"))) == key:
            logs[i] = {**old, **row}
            replaced = True
            break
    if not replaced:
        logs.append(row)
    log_json.parent.mkdir(parents=True, exist_ok=True)
    log_json.write_text(json.dumps(logs, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    cols = ["artifact_id", "locator", "sha256", "review_status", "reviewer", "logged_at"]
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, lineterminator="\n")
    w.writeheader()
    for r in logs:
        w.writerow({k: r.get(k, "") for k in cols})
    (cdir / "evidence" / "scan-log.csv").write_text(buf.getvalue(), encoding="utf-8", newline="")
    return {"updated": replaced, "total_entries": len(logs), "entry": row}


def register_search(
    query: str,
    records: list[dict[str, Any]],
    fields: tuple[str, ...] = ("citation", "locator", "repository", "title"),
) -> list[dict[str, Any]]:
    """Search a source/artifact register using Han variant folding or accent folding."""
    q = (query or "").strip()
    if not q:
        return []
    is_han = any("\u4e00" <= ch <= "\u9fff" for ch in q)
    out = []
    for idx, rec in enumerate(records):
        matched_fields = []
        for f in fields:
            val = str(rec.get(f) or "")
            if not val:
                continue
            if is_han:
                if q in val:
                    matched_fields.append(f)
                elif to_simplified(q) in to_simplified(val):
                    matched_fields.append(f + "(繁简归一)")
            else:
                fq = "".join(ch for ch in unicodedata.normalize("NFKD", q.casefold()) if not unicodedata.combining(ch))
                fv = "".join(ch for ch in unicodedata.normalize("NFKD", val.casefold()) if not unicodedata.combining(ch))
                if fq in fv:
                    matched_fields.append(f)
        if matched_fields:
            out.append({"index": idx, "source_id": rec.get("source_id") or rec.get("artifact_id") or idx, "matched_fields": matched_fields, "record": rec})
    return out


def gedcom_check(text_or_path: str | Path, version: str | None = None) -> dict[str, Any]:
    p = Path(text_or_path) if not isinstance(text_or_path, str) or ("\n" not in text_or_path and len(text_or_path) < 300) else None
    if p is not None and p.is_file():
        text = p.read_text(encoding="utf-8")
    else:
        text = str(text_or_path)
    rep = validate_gedcom(text, version)
    return {
        "ok": rep.ok,
        "errors": list(rep.errors),
        "warnings": list(rep.warnings),
        "info": dict(getattr(rep, "info", {}) or {}),
    }


def archive_request_draft(
    person_info: dict[str, Any] | str,
    repository: str,
    record_type: str,
    *,
    language: str = "zh",
    call_number: str | None = None,
) -> dict[str, Any]:
    """Draft an archive inquiry — NEVER invents call numbers or email addresses."""
    label = person_info.get("person_label") if isinstance(person_info, dict) else str(person_info)
    label = label or "【填写研究对象称谓与年代】"
    cn = call_number or "【档号待向馆藏人工核实，草稿不预填】"
    handoff = ["captcha", "account_login", "payment", "final_send_button"]
    if language == "en":
        subject = f"Research inquiry — {label} — {record_type} (DRAFT)"
        body = (
            f"Dear {repository} Research Desk,\n\n"
            f"I am preparing a family history inquiry concerning {label}, focusing on {record_type}.\n"
            f"Reference/call number (to be confirmed against catalogue): {cn}\n\n"
            "Could you please confirm eligibility requirements, catalogue search procedure, copy fees and quotation rules? "
            "This message has been drafted by uRoot for human review only and has NOT been sent.\n\n"
            "Sincerely,\n[Your full name]\n[Your postal address]\n[Write your email address here before sending]\n"
        )
    else:
        subject = f"查档咨询草稿：{label}／{record_type}（待人工审核，未发送）"
        body = (
            f"{repository} 档案利用/查询部门：\n\n"
            f"您好！本人拟查询与「{label}」相关的「{record_type}」资料。\n"
            f"档号信息：{cn}\n\n"
            "烦请告知查询资格、预约与阅览方式、复制费用与引用规范，以及是否可协助按姓名/年份范围检索。\n"
            "说明：本函由 uRoot 生成的草稿，仅供人工审核修改；未经本人确认不会发送。\n\n"
            "此致\n【填写您的姓名】\n【填写通讯地址】\n【发送前在此填写您的电子邮箱】\n"
        )
    return {
        "draft_only": True,
        "status": "draft_only",
        "not_sent": True,
        "repository": repository,
        "record_type": record_type,
        "call_number": cn,
        "call_number_invented": False,
        "subject": subject,
        "body": body,
        "handoff_to_user": handoff,
        "handoff_reason": "CAPTCHA/验证码、登录、付费与最终点击发送均须真人完成，AI 不自动处理。",
    }

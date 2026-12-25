"""Family Heritage deliverables: offline self-contained HTML, Markdown and PDF.

Privacy & epistemic rules:
- Living or unknown-living-status persons are excluded by default (no names, no IDs,
  no back-references in children lists); the report only states a hidden count.
- Non-biological relations (jisi, adopted, step, foster, lineage_designated, unknown)
  always display their explicit relation type and note — never plain biological.
- Relationships whose GPS rating is possible/unresolved (or unrated) are labelled 待考.
- Family legends/stories live in a clearly separated section and are never blended
  into verified biography facts.
- Output HTML embeds all CSS/JS/data inline — zero external scripts, fonts or APIs.
"""
from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any

from ..frontmatter import load_markdown
from ..vault import load_vault, validate_vault
from .constants import GPS_LABELS_ZH
from .pdf_report import build_pdf

RELATION_LABEL_ZH = {
    "biological": "亲生",
    "adopted": "收养（非亲生）",
    "step": "继亲（非亲生）",
    "foster": "抚养（非亲生）",
    "jisi": "嗣子／过继（非亲生）",
    "lineage_designated": "宗祧指定（非亲生）",
    "unknown": "关系待考（类型未确认）",
}


def _fmt_date(d: dict | None) -> str:
    if not isinstance(d, dict):
        return "未详"
    raw = d.get("raw") or "未详"
    g = d.get("gregorian")
    if isinstance(g, dict) and g.get("year"):
        gtxt = str(g["year"])
        if g.get("month"):
            gtxt += f"-{g['month']:02d}"
        if g.get("day"):
            gtxt += f"-{g['day']:02d}"
        return f"{raw}（公历参考：{gtxt}，{g.get('certainty', 'unknown')}）"
    return str(raw)


def build_heritage_report(
    vault_path: str | Path,
    out_dir: str | Path,
    *,
    title: str | None = None,
    claims: list[dict[str, Any]] | None = None,
    relationships: list[dict[str, Any]] | None = None,
    legends: list[dict[str, Any]] | None = None,
    excerpts: list[dict[str, Any]] | None = None,
    include_living: bool = False,
) -> dict[str, Any]:
    """Build offline Heritage HTML + Markdown + PDF in out_dir."""
    vp = Path(vault_path)
    vr = validate_vault(vp)
    if not vr.ok:
        raise ValueError(f"vault validation failed; refusing heritage build: {vr.errors}")
    v = load_vault(vp)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    report_title = title or f"{v.meta.get('title', '家族史')} — Family Heritage Report"

    people_all = {e.id: e.meta for e in v.of_type("person")}
    sources = {e.id: e.meta for e in v.of_type("source")}
    families_all = [e.meta for e in v.of_type("family")]
    claims = claims or []
    rels_filter = relationships or []
    excerpts = excerpts or []
    legends = legends or []

    def exportable(m: dict) -> bool:
        if include_living:
            return True
        return m.get("living_status") == "deceased" and m.get("privacy", {}).get("living") is False

    visible_ids = {pid for pid, m in people_all.items() if exportable(m)}
    hidden_count = len(people_all) - len(visible_ids)
    hidden_tokens = set()
    for pid, m in people_all.items():
        if pid not in visible_ids:
            nm = m.get("name") or {}
            for k in ("primary", "raw", "simplified", "traditional"):
                v0 = nm.get(k)
                if isinstance(v0, str) and len(v0.strip()) >= 2:
                    hidden_tokens.add(v0.strip())
            for var in nm.get("variants") or []:
                if isinstance(var, dict) and isinstance(var.get("text"), str) and len(var["text"].strip()) >= 3:
                    hidden_tokens.add(var["text"].strip())
    hidden_names = sorted(hidden_tokens, key=len, reverse=True)

    def redact_living_text(val: Any) -> Any:
        """Field-level living privacy scrubber applied to every exported text field."""
        if isinstance(val, str):
            out_s = val
            for tok in hidden_names:
                if tok and tok in out_s:
                    out_s = out_s.replace(tok, "【在世者信息已隐藏】")
            return out_s
        if isinstance(val, list):
            return [redact_living_text(x) for x in val]
        if isinstance(val, dict):
            return {k: redact_living_text(v) for k, v in val.items()}
        return val

    # Map GPS statuses for claims by subject_id.
    claims_by_person: dict[str, list[dict]] = {}
    for c in claims:
        if c.get("subject_id"):
            claims_by_person.setdefault(c["subject_id"], []).append(c)
    rel_gps_map: dict[tuple[str, str], str] = {}
    for r in rels_filter:
        if r.get("from_person") and r.get("to_person"):
            rel_gps_map[(r["from_person"], r["to_person"])] = r.get("gps_status") or "unrated"

    # Build family relationship display rows only over visible people.
    family_views = []
    person_family_notes: dict[str, list[dict]] = {}
    unconfirmed_rel_count = 0
    non_bio_count = 0
    for fm in families_all:
        vis_partners = [p for p in (fm.get("partners") or []) if p.get("person_id") in visible_ids]
        if not vis_partners and not include_living:
            # Keep family only if at least one visible partner exists.
            continue
        vis_children = []
        hidden_child_slots = 0
        for c in (fm.get("children") or []):
            cid = c.get("person_id")
            if cid not in visible_ids:
                if cid in people_all:
                    hidden_child_slots += 1
                continue
            rt = c.get("relation_type", "unknown")
            note = c.get("note") or ""
            non_bio = rt != "biological"
            if non_bio:
                non_bio_count += 1
            # Check GPS on relationship claim from either parent to child.
            partner_ids = [p.get("person_id") for p in vis_partners]
            statuses = [rel_gps_map[(p, cid)] for p in partner_ids if (p, cid) in rel_gps_map]
            if not statuses and rels_filter:
                statuses = [r.get("gps_status") for r in rels_filter if r.get("to_person") == cid and r.get("gps_status")]
            gps = statuses[0] if statuses else ("unrated" if rt != "biological" or non_bio else "unrated")
            needs_caution = non_bio or rt == "unknown" or gps in ("possible", "unresolved", "unrated") or (non_bio and gps != "proven")
            if needs_caution:
                unconfirmed_rel_count += 1
            badge = "关系待考" if needs_caution else ("已核验" if gps == "proven" else "参考")
            label = RELATION_LABEL_ZH.get(rt, rt)
            vis_children.append({
                "person_id": cid, "relation_type": rt, "relation_label": label, "note": note,
                "gps_status": gps, "badge": badge, "needs_caution": needs_caution,
            })
            person_family_notes.setdefault(cid, []).append({
                "family_id": fm.get("id"), "relation_label": label, "note": note, "badge": badge, "gps_status": gps,
            })
        family_views.append({
            "family_id": fm.get("id"),
            "title": fm.get("title") or fm.get("id"),
            "partners": [
                {
                    "person_id": p["person_id"],
                    "name": people_all[p["person_id"]]["name"].get("primary") or people_all[p["person_id"]]["name"].get("raw"),
                    "role": p.get("role", "unknown"),
                }
                for p in vis_partners
            ],
            "children": vis_children,
            "hidden_child_slots": hidden_child_slots,
            "source_ids": fm.get("source_ids") or [],
        })

    person_views: dict[str, dict] = {}
    for pid in sorted(visible_ids):
        m = people_all[pid]
        nm = m.get("name") or {}
        srcs = []
        for sid in (m.get("source_ids") or []):
            s = sources.get(sid)
            if s:
                raw_cit = str(s.get("citation") or "")
                cit_clean = redact_living_text(raw_cit)
                was_redacted = cit_clean != raw_cit
                srcs.append({
                    "source_id": sid, "citation": cit_clean, "reliability": s.get("reliability"),
                    "url": None if was_redacted else redact_living_text(s.get("url")),
                    "privacy_scrubbed": was_redacted,
                })
        p_claims = []
        for c in claims_by_person.get(pid, []):
            st = c.get("gps_status") or "unrated"
            p_claims.append({
                "claim_id": c.get("claim_id"), "predicate": c.get("predicate"), "value": str(c.get("value", "")),
                "gps_status": st, "gps_label": GPS_LABELS_ZH.get(st, st), "source_ids": c.get("source_ids", []),
                "citations": c.get("citations", []), "tentative": st in ("possible", "unresolved", "unrated", "disproven"),
            })
        person_views[pid] = {
            "id": pid,
            "name": nm.get("primary") or nm.get("raw"),
            "raw_name": nm.get("raw"),
            "traditional_name": nm.get("traditional"),
            "romanized": [v.get("text") for v in (nm.get("variants") or []) if isinstance(v, dict) and v.get("text")],
            "gender": m.get("gender", "unknown"),
            "birth_date": _fmt_date(m.get("birth_date")),
            "death_date": _fmt_date(m.get("death_date")),
            "birth_place": (m.get("birth_place") or {}).get("raw") or "未详",
            "occupation": m.get("occupation") if isinstance(m.get("occupation"), str) else ("、".join(m["occupation"]) if isinstance(m.get("occupation"), list) else ""),
            "living_status": m.get("living_status"),
            "sources": srcs,
            "claims": p_claims,
            "family_relations": person_family_notes.get(pid, []),
            "excerpts": [ex for ex in excerpts if ex.get("person_id") == pid],
        }

    migrations = []
    for e in v.of_type("migration"):
        m = e.meta
        migrations.append({
            "id": e.id, "title": m.get("title", e.id),
            "summary": m.get("summary") or m.get("note") or m.get("migration_type") or "",
            "raw": m,
            "geocoding_note": "未做地理坐标编码（仅按档案原文记录迁徙方向与地名，不绘制虚构精确经纬度路线）",
        })

    person_views = redact_living_text(person_views)
    data_payload = {
        "title": report_title,
        "persons": person_views,
        "families": family_views,
        "hidden_living_count": hidden_count,
        "synthetic_vault": bool(v.meta.get("fictional", False)),
    }
    data_payload = redact_living_text(data_payload)
    payload_json = json.dumps(data_payload, ensure_ascii=False).replace("<", "\\u003c")

    # ---------------- Self-contained HTML ----------------
    parts = [
        "<!DOCTYPE html>",
        '<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
        f"<title>{html.escape(report_title)}</title>",
        "<style>",
        ":root{--ink:#1e2b36;--navy:#16384e;--red:#a63729;--paper:#f8f4ec;--card:#ffffff;--line:#d8d0c2;--muted:#5b6470}",
        "*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font-family:'Noto Serif CJK SC','Source Han Serif SC','Songti SC',SimSun,serif;line-height:1.65}",
        "header{background:var(--navy);color:#fff;padding:28px 32px;border-bottom:5px solid var(--red)}header h1{margin:0 0 6px;font-size:28px}header p{margin:4px 0;color:#d9e4ec;font-size:14px}",
        "main{max-width:1180px;margin:0 auto;padding:24px}section{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:20px 24px;margin-bottom:22px}",
        "h2{color:var(--navy);border-left:4px solid var(--red);padding-left:10px;margin-top:0}",
        ".notice{background:#fff7e8;border:1px solid #e3c77e;padding:10px 14px;border-radius:6px;font-size:14px;margin-bottom:12px}",
        ".layout{display:grid;grid-template-columns:1.35fr 1fr;gap:20px}@media(max-width:860px){.layout{grid-template-columns:1fr}}",
        "input[type=search]{width:100%;padding:9px 12px;border:1px solid var(--line);border-radius:6px;font-size:15px;margin-bottom:12px}",
        ".fam{border:1px solid var(--line);border-radius:6px;padding:12px;margin-bottom:10px;background:#fcfaf6}",
        ".fam h3{margin:0 0 8px;font-size:16px;color:var(--navy)}",
        "button.person{background:#eef4f8;color:var(--navy);border:1px solid #b8cddc;border-radius:5px;padding:4px 10px;margin:3px 4px 3px 0;cursor:pointer;font-size:14px;font-family:inherit}",
        "button.person:hover{background:#d8e8f3}",
        ".badge{display:inline-block;font-size:12px;border-radius:4px;padding:1px 7px;margin-left:6px;background:#f2e5c8;color:#6e4c0d}",
        ".badge.caution{background:#fde2df;color:#8f2219}.badge.ok{background:#dcefe3;color:#1d5a34}",
        ".rel-row{padding:6px 0;border-bottom:1px dashed #e5ded2;font-size:14px}.muted{color:var(--muted);font-size:13px}",
        "#detail{position:sticky;top:12px;max-height:82vh;overflow:auto}",
        ".ev-box{background:#f5f2eb;border-left:3px solid var(--navy);padding:10px 12px;margin:8px 0;font-size:14px}",
        "blockquote{margin:8px 0;padding:8px 12px;background:#f8f6f1;border-left:3px solid #9b7b3a;font-size:14px}",
        "legend-card,.legend{border:1px dashed #b48a3e;background:#fffaf0;padding:12px;border-radius:6px;margin-bottom:10px}",
        "footer{text-align:center;color:var(--muted);font-size:13px;padding:24px}",
        "</style></head><body>",
        f"<header><h1>{html.escape(report_title)}</h1>",
        f"<p>uRoot 0.0.1 离线家族遗产报告 · 纯本地 HTML（不请求任何外部 API / CDN）</p>",
        f"<p>{'SYNTHETIC 虚构演示数据 · ' if v.meta.get('fictional') else ''}默认排除在世者：已隐藏 {hidden_count} 位在世或生存状态待核成员</p></header>",
        "<main>",
        "<section id='privacy'><h2>阅读与隐私说明</h2>",
        f"<div class='notice'>本报告仅收录已故且隐私标记允许的成员（{len(visible_ids)} 人）；<b>{hidden_count}</b> 位在世或生存状态未知者已完全隐去姓名与细节。"
        "「关系待考」表示证据尚不足或属非亲生/关系类型待确认，切勿当作已证实亲生事实。史实、候选命题与家族口述传说分章呈现。</div></section>",
        "<div class='layout'><div>",
        "<section id='tree'><h2>家族世系与可点击人物</h2><input type='search' id='q' placeholder='输入姓名、罗马字或家族名筛选…' oninput='renderFamilies()'>",
        "<div id='family-list'></div></section>",
        "</div><div><section id='detail'><h2>人物详情与依据溯源</h2><p class='muted'>点击左侧任意人物按钮，查看其生平原文、命题 GPS 评级与来源溯源；点击证据条目可展开原件定位与 SHA-256。</p><div id='detail-body'></div></section></div></div>",
        "<section id='legends'><h2>家族口述与传说（未经史料证实，不等同史实）</h2>",
    ]
    if legends:
        for lg in legends:
            parts.append(f"<div class='legend'><h3>{html.escape(str(lg.get('title', '家族口述')))}</h3><p>{html.escape(str(lg.get('text', '')))}</p><p class='muted'>来源说明：{html.escape(str(lg.get('source_note', '口述传承，尚无独立文献佐证')))}</p></div>")
    else:
        parts.append("<p class='muted'>本报告未收录单独口述传说条目；所有生平叙述均以来源脚注为限。</p>")
    parts.append("</section>")

    parts.append("<section id='migrations'><h2>迁徙记录（仅原文记录，未做地理编码）</h2>")
    if migrations:
        for mg in migrations:
            raw_m = mg["raw"]
            frm = raw_m.get("from_place") or {}
            to = raw_m.get("to_place") or {}
            origin = frm.get("raw") if isinstance(frm, dict) else str(frm or "原文未详")
            dest = to.get("raw") if isinstance(to, dict) else str(to or "原文未详")
            parts.append(f"<div class='rel-row'><b>{html.escape(str(mg['title']))}</b>：{html.escape(str(origin or '原文未详'))} → {html.escape(str(dest or '原文未详'))}<br><span class='muted'>{html.escape(mg['geocoding_note'])}</span></div>")
    else:
        parts.append("<p class='muted'>本库暂无迁徙实体记录。</p>")
    parts.append("</section>")

    # Evidence register summary (research limits + citations)
    parts.append("<section id='sources'><h2>来源与证据索引</h2>")
    for sid in sorted(sources):
        s = sources[sid]
        cit_s = redact_living_text(str(s.get("citation", "")))
        parts.append(f"<div class='ev-box' id='src-{html.escape(sid)}'><b>{html.escape(sid)}</b> · {html.escape(str(cit_s))}<br><span class='muted'>可靠度标记：{html.escape(str(s.get('reliability', 'unknown')))}（原始/索引层级详见证据审计）</span></div>")
    parts.append("</section>")
    parts.append("</main><footer>uRoot · AI 负责寻找，证据负责验证，人负责判断，uRoot 负责保存和传承。离线生成，无外部依赖。</footer>")

    script_js = """
<script>
const UROOT_DATA = __PAYLOAD__;
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
function pbtn(pid,label){return '<button type="button" class="person" data-pid="'+esc(pid)+'">'+esc(label)+'</button>';}
function renderFamilies(){
  const q=(document.getElementById('q').value||'').toLowerCase();
  const box=document.getElementById('family-list'); box.innerHTML='';
  UROOT_DATA.families.forEach(function(f){
    const hay=(f.title+' '+f.partners.map(function(p){return p.name}).join(' ')).toLowerCase();
    if(q && hay.indexOf(q)<0) return;
    const div=document.createElement('div'); div.className='fam';
    let h='<h3>'+esc(f.title)+'</h3><div><b>伴侣/成员：</b>';
    f.partners.forEach(function(p){h+=pbtn(p.person_id,p.name);});
    h+='</div><div style="margin-top:6px"><b>子女与关系性质：</b>';
    if(!f.children.length) h+='<span class="muted">（本报告可见范围内无子女条目）</span>';
    f.children.forEach(function(c){
      const p=UROOT_DATA.persons[c.person_id];
      const cls=c.needs_caution?'badge caution':'badge ok';
      h+='<div class="rel-row">'+pbtn(c.person_id,p?p.name:c.person_id)+'<span class="'+cls+'">'+esc(c.relation_label)+' · '+esc(c.badge)+'</span>'+(c.note?'<div class="muted">'+esc(c.note)+'</div>':'')+'</div>';
    });
    if(f.hidden_child_slots) h+='<div class="muted">（另有 '+f.hidden_child_slots+' 位成员因在世隐私规则隐藏）</div>';
    h+='</div>';
    div.innerHTML=h; box.appendChild(div);
  });
}
function toggleEv(id){const el=document.getElementById(id); if(el){el.style.display=(el.style.display==='none'?'block':'none');}}
function showPerson(pid){
  const p=UROOT_DATA.persons[pid]; if(!p) return;
  let h='<h3>'+esc(p.name)+'</h3><p class="muted">原名/谱名：'+esc(p.raw_name)+' · 繁体：'+esc(p.traditional_name||'-')+'</p>';
  if(p.romanized.length) h+='<p class="muted">罗马字线索：'+esc(p.romanized.join(' / '))+'</p>';
  h+='<div class="ev-box"><b>生卒与籍贯</b><br>出生：'+esc(p.birth_date)+'<br>逝世：'+esc(p.death_date)+'<br>出生地点（原文）：'+esc(p.birth_place)+(p.occupation?'<br>职业：'+esc(p.occupation):'')+'</div>';
  if(p.family_relations.length){
    h+='<h4>家庭关系与关系说明</h4>';
    p.family_relations.forEach(function(r){h+='<div class="rel-row">'+esc(r.relation_label)+' <span class="badge caution">'+esc(r.badge)+'</span>'+(r.note?'<div class="muted">'+esc(r.note)+'</div>':'')+'</div>';});
  }
  if(p.claims.length){
    h+='<h4>关联命题 GPS 评级（逐命题评级，非人物总分）</h4>';
    p.claims.forEach(function(c){h+='<div class="ev-box"><span class="badge '+(c.tentative?'caution':'ok')+'">'+esc(c.gps_label)+'</span> '+esc(c.predicate)+'：'+esc(c.value)+'</div>';});
  }
  h+='<h4>证据与来源溯源（点击查看依据详情）</h4>';
  p.sources.forEach(function(s,i){
    const eid='ev-'+pid.replace(/[^A-Za-z0-9]/g,'')+'-'+i;
    h+='<button type="button" class="person" data-ev="'+esc(eid)+'">'+esc(s.source_id)+' 依据详情</button><div class="ev-box" id="'+esc(eid)+'" style="display:none"><b>引文：</b>'+esc(s.citation)+'<br><span class="muted">来源 ID：'+esc(s.source_id)+'（原件定位 locator / sha256 见证据包）</span></div>';
  });
  p.claims.forEach(function(c){
    (c.citations||[]).forEach(function(ct){h+='<div class="ev-box"><b>命题证据定位（locator）：</b>'+esc(ct.locator||'')+'<br><span class="muted">'+esc(ct.quotation||ct.citation||'')+'</span></div>';});
  });
  p.excerpts.forEach(function(ex){h+='<blockquote>「'+esc(ex.quote||ex.text||'')+'」<br><span class="muted">'+esc(ex.citation||'')+(ex.artifact_sha256?'<br>原图 SHA-256：'+esc(ex.artifact_sha256):'')+'</span></blockquote>';});
  document.getElementById('detail-body').innerHTML=h;
}
document.addEventListener('click',function(e){
  const t=e.target && e.target.closest ? e.target.closest('button') : null;
  if(!t) return;
  if(t.getAttribute('data-pid')) showPerson(t.getAttribute('data-pid'));
  else if(t.getAttribute('data-ev')) toggleEv(t.getAttribute('data-ev'));
});
renderFamilies();
"""
    script_js = script_js.replace("__PAYLOAD__", payload_json)
    parts.append(script_js + "</script></body></html>")
    html_text = "".join(parts)
    # Hard offline assertion: no external resource references.
    forbidden_tokens = ('<script src=', '<link ', 'src="http', "src='http", 'url(http', '@import')
    if any(t in html_text.lower() for t in ('<script src=', '<link ', 'src="http', "src='http", 'url(http', '@import')):
        raise AssertionError("heritage HTML contains external resource reference")

    html_path = out / "family-heritage.html"
    html_path.write_text(html_text, encoding="utf-8")

    # ---------------- Markdown (no markdown links, portable) ----------------
    md = [
        f"# {report_title}",
        "",
        f"> 生成工具：uRoot 0.0.1 Family Heritage（离线独立输出，无外部 API 依赖）。{'SynthetIC 虚构示例。' if v.meta.get('fictional') else ''}".replace("SynthetIC", "SYNTHETIC"),
        "",
        "## 隐私与阅读约定",
        "",
        f"- 默认排除在世者：已收录已故成员 **{len(visible_ids)}** 人，隐藏在世或生存状态未知者 **{hidden_count}** 人。",
        "- 非亲生关系（嗣子/过继、收养、继亲等）显式标注类型与依据；GPS 为 Possible / Unresolved 或未评定的关系一律标「待考」。",
        "- 史实命题与家族口述传说分章呈现；迁徙仅记录原文地名，未做地理编码。",
        "",
        "## 人物生平与证据（已故可见成员）",
        "",
    ]
    for pid in sorted(person_views):
        p = person_views[pid]
        md.append(f"### {p['name']}（{pid}）")
        md.append("")
        md.append(f"- 原名/谱名：{p['raw_name']}；繁体：{p['traditional_name'] or '—'}；罗马字线索：{'、'.join(p['romanized']) or '—'}")
        md.append(f"- 出生：{p['birth_date']}；逝世：{p['death_date']}")
        md.append(f"- 出生地点原文：{p['birth_place']}" + (f"；职业：{p['occupation']}" if p["occupation"] else ""))
        if p["family_relations"]:
            for r in p["family_relations"]:
                md.append(f"- 家庭关系：{r['relation_label']}（标记：{r['badge']}）" + (f" — 依据说明：{r['note']}" if r["note"] else ""))
        if p["claims"]:
            md.append("- 关联命题评级：" + "；".join(f"{c['predicate']}={c['value']} [{c['gps_label']}]" for c in p["claims"]))
        if p["excerpts"]:
            for ex in p["excerpts"]:
                md.append(f"> 摘录：{ex.get('quote') or ex.get('text')} — {ex.get('citation', '')}" + (f"（原图 SHA-256：{ex['artifact_sha256']}）" if ex.get("artifact_sha256") else ""))
        md.append("- 来源脚注：" + ("；".join(f"{s['source_id']}：{s['citation']}" for s in p["sources"]) or "暂无可核验来源（待查）"))
        md.append("")

    md += ["## 家族口述与传说（未经史料证实，不等同史实）", ""]
    if legends:
        for lg in legends:
            md.append(f"- **{lg.get('title', '家族口述')}**：{lg.get('text', '')}（{lg.get('source_note', '口述传承')}）")
    else:
        md.append("- 无单独传说条目。")
    md += ["", "## 迁徙与研究限制", ""]
    if migrations:
        for mg in migrations:
            md.append(f"- {mg['title']}：{mg['geocoding_note']}")
    md += [
        "- 本报告仅对已核验证据给出对应表述；Possible/Unresolved 命题与关系保持「待考」，不虚构祖先或档案号。",
        f"- 隐藏在世者计数：{hidden_count}；非亲生或待考关系条目数：{unconfirmed_rel_count}。",
        "",
    ]
    md_text = redact_living_text("\n".join(md))
    md_path = out / "family-heritage.md"
    md_path.write_text(md_text, encoding="utf-8")

    # ---------------- PDF pages ----------------
    pdf_pages: list[dict[str, Any]] = [
        {"heading": report_title, "lines": [
            "uRoot 0.0.1 离线 Family Heritage Report",
            f"已故可见成员：{len(visible_ids)} 人；因在世隐私规则隐藏：{hidden_count} 人",
            "非亲生关系显式标注；Possible / Unresolved 一律标「待考」；口述传说与史实分列。",
            "迁徙仅按档案原文地名记录，未做地理坐标编码。",
        ]}
    ]
    for pid in sorted(person_views):
        p = person_views[pid]
        lines = [
            f"原名：{p['raw_name']} · 出生：{p['birth_date']} · 逝世：{p['death_date']}",
            f"出生地点原文：{p['birth_place']}",
        ]
        for r in p["family_relations"]:
            lines.append(f"家庭关系：{r['relation_label']}（{r['badge']}） {r['note'] or ''}")
        for c in p["claims"]:
            lines.append(f"命题：{c['predicate']} = {c['value']} [{c['gps_label']}]")
        for ex in p["excerpts"]:
            lines.append(f"摘录：{ex.get('quote') or ex.get('text')} — {ex.get('citation', '')}")
        for s in p["sources"]:
            lines.append(f"脚注来源 {s['source_id']}：{s['citation']}")
        pdf_pages.append({"heading": f"{p['name']}（{pid}）", "lines": redact_living_text(lines)})
    legend_lines = redact_living_text([f"{lg.get('title', '口述')}：{lg.get('text', '')}（{lg.get('source_note', '')}）" for lg in legends] or ["无单独传说条目。"])
    pdf_pages.append({"heading": "家族口述与传说（未经史料证实）", "lines": legend_lines})
    pdf_info = build_pdf(pdf_pages, out / "family-heritage.pdf", title=report_title)

    # Verify privacy across all generated human-readable text outputs.
    for check_file in (html_path, md_path, Path(pdf_info["sidecar_text_path"])):
        content = check_file.read_text(encoding="utf-8")
        for hname in hidden_names:
            if hname and str(hname) in content and include_living is False:
                raise AssertionError(f"living person name leaked in {check_file.name}")

    return {
        "html_path": str(html_path),
        "md_path": str(md_path),
        "pdf_path": pdf_info["path"],
        "pdf_text_path": pdf_info["sidecar_text_path"],
        "pdf_page_count": pdf_info["page_count"],
        "visible_persons": len(visible_ids),
        "hidden_living_count": hidden_count,
        "non_biological_children_rows": non_bio_count,
        "cautious_relationship_rows": unconfirmed_rel_count,
        "external_api_used": False,
        "self_contained_html": True,
        "synthetic_vault": bool(v.meta.get("fictional", False)),
    }

"""Proposed Patch: risk tiers, human approval, safe apply with rollback and revert.

No AI role may write to the master Obsidian vault directly. Every write goes
through:
  create_proposal -> review_patch(human approval) -> apply_patch (guarded)
and can be undone via revert_patch using byte-for-byte backups.
"""
from __future__ import annotations

import copy
import datetime as dt
import hashlib
import json
import shutil
from pathlib import Path
from typing import Any

from ..constants import RELATION_TYPES, ROOT as REPO_ROOT
from ..frontmatter import dump_frontmatter, load_markdown, load_yaml
from ..vault import load_vault, validate_vault
from .case import load_case_meta, sync_registers
from .constants import PATCH_ACTIONS, PATCH_RISK, RESEARCH_VERSION
from .tasks import utc_now

ALLOWED_PERSON_UPDATE_FIELDS = {
    "name",
    "birth_date",
    "death_date",
    "birth_place",
    "death_place",
    "residence_places",
    "occupation",
    "gender",
    "living_status",
    "source_ids",
    "status",
    "evidence_tier",
    "clan_ids",
}

MIN_GPS_FOR_PATCH = {
    "add_person": {"proven", "probable"},
    "update_person": {"proven", "probable"},
    "add_relationship": {"proven"},
    "remove_relationship": {"proven", "disproven"},
    "merge_persons": {"proven"},
}


class PatchSafetyError(RuntimeError):
    pass


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _today() -> str:
    return dt.date.today().isoformat()


def _proposal_path(case_dir: str | Path, proposal: dict[str, Any]) -> Path:
    return Path(case_dir) / "proposals" / proposal["action"] / f"{proposal['proposal_id']}.json"


def _save_proposal(case_dir: str | Path, prop: dict[str, Any]) -> Path:
    p = _proposal_path(case_dir, prop)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(prop, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(p)
    sync_registers(case_dir)
    return p


def _find_proposal_file(case_dir: str | Path, proposal_id: str) -> Path:
    cdir = Path(case_dir)
    hits = []
    for p in (cdir / "proposals").glob("*/*.json"):
        if any(part in p.parts for part in ("backups", "manual-checklists")):
            continue
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        if isinstance(d, dict) and d.get("proposal_id") == proposal_id:
            hits.append(p)
    if not hits:
        raise PatchSafetyError(f"proposal not found: {proposal_id}")
    return hits[0]


def load_proposal(case_dir: str | Path, proposal_id: str) -> dict[str, Any]:
    return json.loads(_find_proposal_file(case_dir, proposal_id).read_text(encoding="utf-8"))


def _audit(case_dir: str | Path, entry: dict[str, Any]) -> None:
    p = Path(case_dir) / "proposals" / "audit-trail.jsonl"
    p.parent.mkdir(parents=True, exist_ok=True)
    row = dict(entry)
    row["timestamp"] = utc_now()
    with p.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def _compute_diff(before: Any, after: Any, prefix: str = "") -> list[dict[str, Any]]:
    diffs: list[dict[str, Any]] = []
    if isinstance(before, dict) and isinstance(after, dict):
        for k in sorted(set(before) | set(after)):
            path = f"{prefix}.{k}" if prefix else k
            if k not in before:
                diffs.append({"field": path, "before": None, "after": after[k]})
            elif k not in after:
                diffs.append({"field": path, "before": before[k], "after": None})
            else:
                diffs.extend(_compute_diff(before[k], after[k], path))
    elif before != after:
        diffs.append({"field": prefix or "$", "before": before, "after": after})
    return diffs


def _vault_entity_file(vault_path: str | Path, entity_id: str, expected_type: str | None = None) -> Path:
    v = load_vault(vault_path)
    if entity_id not in v.entities:
        raise PatchSafetyError(f"target entity {entity_id} not found in vault {vault_path}")
    ent = v.entities[entity_id]
    if expected_type and ent.entity_type != expected_type:
        raise PatchSafetyError(f"entity {entity_id} has type {ent.entity_type}, expected {expected_type}")
    return Path(vault_path) / ent.relpath


def _next_person_id(vault_path: str | Path) -> str:
    v = load_vault(vault_path)
    mx = 0
    for pid in v.entities:
        if pid.startswith("P") and pid[1:].isdigit():
            mx = max(mx, int(pid[1:]))
    return f"P{mx + 1:06d}"


def _apply_payload_to_person(orig: dict[str, Any], payload: dict[str, Any]) -> dict[str, Any]:
    """Apply only whitelisted fields; preserve raw name and raw date strings."""
    out = copy.deepcopy(orig)
    for k in payload:
        if k in ("id", "entity_type", "created", "synthetic", "privacy", "family_ids") or k not in ALLOWED_PERSON_UPDATE_FIELDS:
            continue
        out[k] = copy.deepcopy(payload[k])
    if "name" in payload and isinstance(out.get("name"), dict) and isinstance(orig.get("name"), dict):
        merged_name = dict(orig["name"])
        for nk, nv in payload["name"].items():
            if nk != "raw":  # original name text is never overwritten
                merged_name[nk] = copy.deepcopy(nv)
        out["name"] = merged_name
    if "birth_date" in payload and isinstance(out.get("birth_date"), dict) and isinstance(orig.get("birth_date"), dict):
        if orig["birth_date"].get("raw"):
            out["birth_date"]["raw"] = orig["birth_date"]["raw"]
    ls = out.get("living_status", orig.get("living_status", "unknown"))
    priv = copy.deepcopy(orig.get("privacy") or {})
    priv["sensitive"] = bool(priv.get("sensitive", False))
    if priv.get("level") not in ("private", "family", "public"):
        priv["level"] = "private"
    if ls == "deceased":
        priv["living"] = False
    elif ls == "living":
        priv["living"] = True
        priv["level"] = "private"
    else:
        priv["living"] = "unknown"
        if priv["level"] == "public":
            priv["level"] = "private"
    out["privacy"] = priv
    out["updated"] = _today()
    return out


def create_proposal(
    case_dir: str | Path,
    action: str,
    *,
    payload: dict[str, Any],
    reason: str,
    evidence_packet: dict[str, Any],
    target_id: str | None = None,
    target_type: str = "person",
    vault_path: str | Path | None = None,
    conflict_report: dict[str, Any] | None = None,
    thread_id: str | None = None,
) -> dict[str, Any]:
    if action not in PATCH_ACTIONS:
        raise PatchSafetyError(f"unsupported patch action: {action!r}")
    meta = load_case_meta(case_dir)
    vp = Path(vault_path) if vault_path else (Path(meta["vault_path"]) if meta.get("vault_path") else None)
    before = None
    target_file = None
    if action == "update_person":
        target_id = target_id or payload.get("id")
        if not target_id or not vp:
            raise PatchSafetyError("update_person requires target_id and vault_path")
        target_file = _vault_entity_file(vp, target_id, "person")
        before, _ = load_markdown(target_file)
        after = _apply_payload_to_person(before, payload)
    elif action == "add_person":
        after = copy.deepcopy(payload)
    elif action in ("add_relationship", "remove_relationship"):
        fid = payload.get("family_id")
        if not fid or not vp:
            raise PatchSafetyError(f"{action} requires family_id and vault_path")
        ff = _vault_entity_file(vp, fid, "family")
        before, _ = load_markdown(ff)
        after = copy.deepcopy(before)
        if action == "add_relationship":
            after["children"] = copy.deepcopy(before.get("children") or [])
            after["partners"] = copy.deepcopy(before.get("partners") or [])
            kind = payload.get("kind", "child")
            entry: dict[str, Any] = {"person_id": payload.get("person_id")}
            if kind == "partner":
                entry.update({"role": payload.get("role", "unknown"), "note": payload.get("note", "")})
                after["partners"].append(entry)
            else:
                rt = payload.get("relation_type", "unknown")
                note = payload.get("note") or ("待查关系依据" if rt != "biological" else "")
                entry.update({"relation_type": rt, "birth_order": payload.get("birth_order"), "note": note})
                after["children"].append(entry)
        else:
            pid = payload.get("person_id")
            after["children"] = [c for c in (before.get("children") or []) if c.get("person_id") != pid]
            after["partners"] = [c for c in (before.get("partners") or []) if c.get("person_id") != pid]
    else:  # merge_persons
        after = {"proposal_note": "merge_persons 永不自动执行，仅生成人工核对清单", "payload": payload}

    existing = sorted((Path(case_dir) / "proposals").glob(f"{action}/PROP-*.json"))
    pid = f"PROP-{len(existing) + 1:04d}"
    while _proposal_exists(case_dir, pid):
        pid = f"PROP-{int(pid.split('-')[1]) + 1:04d}"
    ratings = evidence_packet.get("ratings") or []
    gps_statuses = sorted({r.get("status") for r in ratings if isinstance(r, dict) and r.get("status")})
    conflict_report = conflict_report or {
        "has_unresolved_conflicts": False,
        "conflicts": [],
        "note": "无登记未决冲突（仍需证据审计）",
    }
    prop = {
        "proposal_id": pid,
        "case_id": meta["case_id"],
        "action": action,
        "risk": PATCH_RISK[action],
        "target_type": "family" if action in ("add_relationship", "remove_relationship") else target_type,
        "target_id": target_id or (payload.get("family_id") if action in ("add_relationship", "remove_relationship") else None),
        "payload": payload,
        "evidence_packet": {**evidence_packet, "gps_statuses": gps_statuses},
        "conflict_report": conflict_report,
        "before": before,
        "after": after,
        "diff": _compute_diff(before, after),
        "reason": reason,
        "thread_id": thread_id,
        "status": "proposed",
        "approver": None,
        "review_note": None,
        "reviewed_at": None,
        "applied_at": None,
        "reverted_at": None,
        "second_confirmation": False,
        "backups": [],
        "synthetic": bool(meta.get("fictional", True)),
        "version": RESEARCH_VERSION,
        "audit_trail": [{"event": "created", "timestamp": utc_now(), "actor": "evidence_auditor"}],
    }
    _save_proposal(case_dir, prop)
    _audit(case_dir, {"proposal_id": pid, "event": "created", "action": action, "risk": prop["risk"]})
    return prop


def _proposal_exists(case_dir: str | Path, pid: str) -> bool:
    return any(p.get("proposal_id") == pid for p in _all_proposals(case_dir))


def _all_proposals(case_dir: str | Path) -> list[dict[str, Any]]:
    out = []
    for p in (Path(case_dir) / "proposals").glob("*/*.json"):
        if any(part in p.parts for part in ("backups", "manual-checklists")):
            continue
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(d, dict) and d.get("proposal_id"):
                out.append(d)
        except Exception:
            pass
    return out


def review_patch(
    case_dir: str | Path,
    proposal_id: str,
    decision: str,
    *,
    approver: str,
    note: str = "",
) -> dict[str, Any]:
    """Record human review. approver must identify a human reviewer, never an agent role."""
    from .constants import ROLES

    if decision not in ("approved", "rejected"):
        raise PatchSafetyError("review decision must be 'approved' or 'rejected'")
    if not approver or not approver.strip() or approver.strip() in ROLES or approver.strip().casefold() in ("ai", "system", "bot", "agent"):
        raise PatchSafetyError("approver must be a non-empty human reviewer identity, never an AI role name")
    path = _find_proposal_file(case_dir, proposal_id)
    prop = json.loads(path.read_text(encoding="utf-8"))
    if prop["status"] != "proposed":
        raise PatchSafetyError(f"proposal {proposal_id} already in status {prop['status']}; cannot review again")
    prop["status"] = decision
    prop["approver"] = approver.strip()
    prop["review_note"] = note
    prop["reviewed_at"] = utc_now()
    prop["audit_trail"].append({"event": "human_review", "decision": decision, "approver": approver.strip(), "note": note, "timestamp": utc_now()})
    _save_proposal(case_dir, prop)
    _audit(case_dir, {"proposal_id": proposal_id, "event": "human_review", "decision": decision, "approver": approver.strip()})
    return prop


def build_manual_merge_checklist(case_dir: str | Path, proposal_id: str) -> Path:
    prop = load_proposal(case_dir, proposal_id)
    out_dir = Path(case_dir) / "proposals" / "manual-checklists"
    out_dir.mkdir(parents=True, exist_ok=True)
    checklist = {
        "proposal_id": proposal_id,
        "action": "merge_persons",
        "auto_apply_allowed": False,
        "status": "manual_review_only",
        "payload": prop["payload"],
        "checklist": [
            "核对两份人物记录的全部来源原件与 locator（不得只看姓名相同）",
            "核查出生/死亡日期、出生地与配偶子女是否互斥；存在冲突则停止合并",
            "确认两人均已故且不含在世者隐私；检查非亲生关系 note",
            "人工决定保留 ID 与废弃 ID，逐项列出 family_ids、source_ids、variants 迁移 diff",
            "由两名人工审核者在正式库分支中手工执行，并运行 scripts/validate-vault",
        ],
        "created_at": utc_now(),
    }
    p = out_dir / f"{proposal_id}-merge-checklist.json"
    p.write_text(json.dumps(checklist, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return p


def _check_evidence_gate(prop: dict[str, Any]) -> None:
    statuses = set(prop["evidence_packet"].get("gps_statuses") or [])
    allowed = MIN_GPS_FOR_PATCH[prop["action"]]
    if not (statuses & allowed):
        raise PatchSafetyError(
            f"{prop['action']} blocked: evidence packet GPS statuses {sorted(statuses)} do not meet minimum {sorted(allowed)}"
        )
    cr = prop.get("conflict_report") or {}
    if cr.get("has_unresolved_conflicts") and prop["action"] in ("add_relationship", "remove_relationship"):
        raise PatchSafetyError(f"{prop['action']} blocked: unresolved conflicts present in conflict report")


def _vault_context(vault_path: Path) -> tuple[Any, set[str]]:
    v = load_vault(vault_path)
    if v.load_errors:
        raise PatchSafetyError(f"vault load errors before patch: {v.load_errors}")
    return v, {eid for eid in v.entities if v.entities[eid].entity_type == "source"}


def apply_patch(
    case_dir: str | Path,
    proposal_id: str,
    vault_path: str | Path | None = None,
    *,
    second_confirmation: bool = False,
) -> dict[str, Any]:
    prop = load_proposal(case_dir, proposal_id)
    if prop["status"] != "approved":
        raise PatchSafetyError(f"proposal {proposal_id} status is {prop['status']}; human approval required before writing vault")
    meta = load_case_meta(case_dir)
    vp_raw = vault_path or meta.get("vault_path")
    if not vp_raw:
        raise PatchSafetyError("vault_path is required")
    vp = Path(vp_raw)
    if prop["action"] == "merge_persons":
        checklist = build_manual_merge_checklist(case_dir, proposal_id)
        _audit(case_dir, {"proposal_id": proposal_id, "event": "merge_auto_execution_refused", "checklist": str(checklist.name)})
        raise PatchSafetyError(f"merge_persons is never auto-executed; manual checklist written to {checklist.name}")
    _check_evidence_gate(prop)
    if prop["action"] == "remove_relationship" and not second_confirmation:
        raise PatchSafetyError("remove_relationship requires second_confirmation=True (destructive unlink safeguard)")

    v, valid_sources = _vault_context(vp)
    # Verify referenced vault source entities exist (prevents dangling source_ids).
    payload_sources = set(prop["payload"].get("source_ids") or [])
    for sid in prop["evidence_packet"].get("source_ids") or []:
        if sid in valid_sources:
            payload_sources.add(sid)
    missing_src = sorted(s for s in payload_sources if s not in valid_sources)
    if missing_src and prop["action"] in ("add_person", "update_person"):
        raise PatchSafetyError(f"patch references source_ids not present as vault source records: {missing_src}")

    # Prepare file updates in memory: relpath -> (new_text, old_bytes, old_meta)
    updates: dict[str, tuple[str, bytes | None, dict | None]] = {}

    def stage_update(relp: str, meta_new: dict[str, Any], body_new: str) -> None:
        p = vp / relp
        raw = p.read_bytes() if p.exists() else None
        updates[relp] = (dump_frontmatter(meta_new, body_new), raw, meta_new)

    action = prop["action"]
    payload = prop["payload"]
    if action == "update_person":
        ent = v.entities[prop["target_id"]]
        orig = ent.meta
        updated = _apply_payload_to_person(orig, payload)
        # Preserve non-schema body unless user summary provided.
        body = ent.body.strip() or f"# {updated.get('title', ent.id)}\n"
        note = f"\n\n## 补丁记录 {proposal_id}\n\n- 原因：{prop['reason']}\n- 证据包 GPS：{', '.join(prop['evidence_packet'].get('gps_statuses') or [])}\n- 审核人：{prop['approver']}\n"
        stage_update(ent.relpath, updated, body + note)
    elif action == "add_person":
        new_id = payload.get("id") or _next_person_id(vp)
        if new_id in v.entities:
            raise PatchSafetyError(f"person id already exists: {new_id}")
        import re
        if not re.fullmatch(r"P\d{6}", new_id):
            raise PatchSafetyError(f"invalid person id format: {new_id}")
        src_ids = sorted(s for s in (payload.get("source_ids") or sorted(valid_sources)) if s in valid_sources)
        name_in = payload.get("name")
        if isinstance(name_in, str):
            name_in = {
                "raw": name_in, "primary": name_in, "simplified": payload.get("simplified") or name_in,
                "traditional": payload.get("traditional") or name_in, "surname": name_in[0], "given": name_in[1:],
                "variants": payload.get("variants") or [],
            }
        elif isinstance(name_in, dict):
            name_in = dict(name_in)
            name_in.setdefault("raw", name_in.get("primary", ""))
            name_in.setdefault("primary", name_in.get("raw", ""))
            name_in.setdefault("simplified", name_in.get("primary"))
            name_in.setdefault("traditional", name_in.get("primary"))
            name_in.setdefault("surname", str(name_in.get("raw", ""))[0])
            name_in.setdefault("given", str(name_in.get("raw", ""))[1:])
            name_in.setdefault("variants", [])
        else:
            raise PatchSafetyError("add_person payload requires name")
        ls = payload.get("living_status", "deceased")
        priv_living = False if ls == "deceased" else (True if ls == "living" else "unknown")
        status = payload.get("status", "reviewed" if src_ids else "lead")
        tier = payload.get("evidence_tier", "moderate_signal" if src_ids else "speculative")
        m = {
            "status": status,
            "evidence_tier": tier,
            "created": _today(),
            "updated": _today(),
            "source_ids": src_ids,
            "privacy": {"level": "private", "living": priv_living, "sensitive": False},
            "synthetic": bool(v.meta.get("fictional", meta.get("fictional", True))),
            "id": new_id,
            "entity_type": "person",
            "title": payload.get("title") or f"人物：{name_in['primary']}",
            "name": name_in,
            "gender": payload.get("gender", "unknown"),
            "birth_date": payload.get("birth_date") or {"raw": payload.get("birth_raw") or "生年待考", "calendar": "unknown", "precision": "unknown", "gregorian": None},
            "death_date": payload.get("death_date"),
            "birth_place": payload.get("birth_place") or {"raw": payload.get("birth_place_raw") or "原籍待考", "place_id": None},
            "death_place": payload.get("death_place"),
            "residence_places": payload.get("residence_places") or [],
            "occupation": payload.get("occupation"),
            "living_status": ls,
            "family_ids": [],
            "clan_ids": payload.get("clan_ids") or [],
        }
        relp = f"people/{new_id}-research-patch.md"
        body = f"# {m['title']}\n\n由人工批准补丁 `{proposal_id}` 添加。依据：{prop['reason']}\n"
        stage_update(relp, m, body)
        fl = payload.get("family_link")
        if fl:
            fid = fl["family_id"]
            fent = v.entities.get(fid)
            if not fent or fent.entity_type != "family":
                raise PatchSafetyError(f"family_link target {fid} missing or not family")
            fmeta = copy.deepcopy(fent.meta)
            if fl.get("as", "child") == "partner":
                fmeta["partners"].append({"person_id": new_id, "role": fl.get("role", "unknown"), "note": fl.get("note", "")})
            else:
                rt = fl.get("relation_type", "unknown")
                fmeta["children"].append({"person_id": new_id, "relation_type": rt, "birth_order": fl.get("birth_order"), "note": fl.get("note") or ("非亲生/待考关系依据说明" if rt != "biological" else "")})
                m["family_ids"] = [fid]
                # Re-stage person markdown AFTER updating family_ids so frontmatter
                # written to disk matches the reciprocal family membership.
                stage_update(relp, m, body)
                stage_update(fent.relpath, fmeta, fent.body.strip() + f"\n\n<!-- {proposal_id} link -->\n")
    elif action == "add_relationship":
        fid = payload["family_id"]
        pid = payload["person_id"]
        fent = v.entities.get(fid)
        pent = v.entities.get(pid)
        if not fent or fent.entity_type != "family" or not pent or pent.entity_type != "person":
            raise PatchSafetyError("add_relationship requires existing family_id and person_id in vault")
        kind = payload.get("kind", "child")
        rt = payload.get("relation_type", "unknown")
        note_txt = payload.get("note") or ("非亲生或待考关系，依据补丁说明，不默认为亲生" if rt != "biological" else "")
        fmeta = copy.deepcopy(fent.meta)
        if kind == "partner":
            if any(p.get("person_id") == pid for p in fmeta.get("partners", [])):
                raise PatchSafetyError("person already a partner in family")
            fmeta["partners"].append({"person_id": pid, "role": payload.get("role", "unknown"), "note": note_txt})
        else:
            if rt not in RELATION_TYPES:
                raise PatchSafetyError(f"invalid relation_type: {rt}")
            if any(c.get("person_id") == pid for c in fmeta.get("children", [])) or any(p.get("person_id") == pid for p in fmeta.get("partners", [])):
                raise PatchSafetyError("person already a member in conflicting role in family")
            fmeta["children"].append({"person_id": pid, "relation_type": rt, "birth_order": payload.get("birth_order"), "note": note_txt})
        pmeta = copy.deepcopy(pent.meta)
        fids = list(pmeta.get("family_ids") or [])
        if fid not in fids:
            fids.append(fid)
        pmeta["family_ids"] = fids
        pmeta["updated"] = _today()
        stage_update(fent.relpath, fmeta, fent.body.strip() + f"\n\n<!-- {proposal_id} -->\n")
        stage_update(pent.relpath, pmeta, pent.body.strip() + f"\n\n<!-- {proposal_id} family link -->\n")
    elif action == "remove_relationship":
        fid = payload["family_id"]
        pid = payload["person_id"]
        fent = v.entities.get(fid)
        pent = v.entities.get(pid)
        if not fent or fent.entity_type != "family" or not pent or pent.entity_type != "person":
            raise PatchSafetyError("remove_relationship requires existing family_id and person_id")
        fmeta = copy.deepcopy(fent.meta)
        fmeta["children"] = [c for c in (fmeta.get("children") or []) if c.get("person_id") != pid]
        fmeta["partners"] = [p for p in (fmeta.get("partners") or []) if p.get("person_id") != pid]
        pmeta = copy.deepcopy(pent.meta)
        pmeta["family_ids"] = [x for x in (pmeta.get("family_ids") or []) if x != fid]
        pmeta["updated"] = _today()
        stage_update(fent.relpath, fmeta, fent.body.strip() + f"\n\n<!-- {proposal_id} unlinked -->\n")
        stage_update(pent.relpath, pmeta, pent.body.strip() + f"\n\n<!-- {proposal_id} unlinked -->\n")

    # Back up originals before touching vault.
    bdir = Path(case_dir) / "proposals" / "backups" / proposal_id
    if bdir.exists():
        shutil.rmtree(bdir)
    bdir.mkdir(parents=True, exist_ok=True)
    backups = []
    for idx, (relp, (new_text, raw, _)) in enumerate(sorted(updates.items())):
        # Normalize Windows separators so backup filenames never contain path
        # separators (otherwise bdir / bname creates a missing subdirectory).
        bname = f"{idx:02d}-{relp.replace(chr(92), '/').replace('/', '__')}.orig"
        if raw is not None:
            (bdir / bname).write_bytes(raw)
        else:
            (bdir / bname).write_bytes(b"")
        backups.append({"relpath": relp, "backup_file": bname, "existed_before": raw is not None})

    written: list[str] = []
    try:
        for relp, (new_text, raw, _) in sorted(updates.items()):
            target = vp / relp
            target.parent.mkdir(parents=True, exist_ok=True)
            tmp = target.with_name(target.name + f".{proposal_id}.tmp")
            tmp.write_text(new_text, encoding="utf-8")
            tmp.replace(target)
            written.append(relp)
        vr = validate_vault(vp)
        if not vr.ok:
            raise PatchSafetyError(f"post-patch vault validation failed (rolling back): {vr.errors}")
    except Exception as exc:
        # Immediate rollback of every written file.
        for b in backups:
            dest = vp / b["relpath"]
            if b["existed_before"]:
                dest.write_bytes((bdir / b["backup_file"]).read_bytes())
            elif dest.exists():
                dest.unlink()
        _audit(case_dir, {"proposal_id": proposal_id, "event": "apply_rolled_back", "error": str(exc)})
        if isinstance(exc, PatchSafetyError):
            raise
        raise PatchSafetyError(f"apply failed and was rolled back: {exc}") from exc

    # Record post-apply hashes for safe revert conflict detection.
    for b in backups:
        cur_bytes = (vp / b["relpath"]).read_bytes() if (vp / b["relpath"]).exists() else None
        b["applied_sha256"] = _sha256_bytes(cur_bytes) if cur_bytes is not None else None
    prop["status"] = "applied"
    prop["applied_at"] = utc_now()
    prop["second_confirmation"] = bool(second_confirmation)
    prop["backups"] = backups
    prop["applied_after"] = {relp: meta_new for relp, (_, _, meta_new) in updates.items()}
    prop["audit_trail"].append({"event": "applied", "timestamp": utc_now(), "files": sorted(updates.keys()), "approver": prop["approver"]})
    # Save updated before/after snapshots for actual applied person (add_person id allocated now).
    if action == "add_person":
        for relp in updates:
            if relp.startswith("people/"):
                m_now, _ = load_markdown(vp / relp)
                if m_now.get("id") and m_now["id"] != payload.get("id") and m_now["id"] not in (v.entities or {}):
                    prop["target_id"] = m_now["id"]
                    prop["after"] = m_now
                    break
    _save_proposal(case_dir, prop)
    _audit(case_dir, {"proposal_id": proposal_id, "event": "applied", "files": sorted(updates.keys()), "approver": prop["approver"]})
    return prop


def revert_patch(case_dir: str | Path, proposal_id: str, vault_path: str | Path | None = None) -> dict[str, Any]:
    """Restore byte-for-byte pre-patch state, refusing if vault changed afterwards."""
    prop = load_proposal(case_dir, proposal_id)
    if prop["status"] != "applied":
        raise PatchSafetyError(f"only applied proposals can be reverted (current: {prop['status']})")
    meta = load_case_meta(case_dir)
    vp = Path(vault_path or meta.get("vault_path") or "")
    bdir = Path(case_dir) / "proposals" / "backups" / proposal_id
    # Conflict check first (no partial restore).
    for b in prop["backups"]:
        target = vp / b["relpath"]
        cur = target.read_bytes() if target.exists() else None
        cur_hash = _sha256_bytes(cur) if cur is not None else None
        if cur_hash != b.get("applied_sha256"):
            raise PatchSafetyError(f"cannot blind-revert {proposal_id}: file {b['relpath']} changed since patch applied")
    for b in prop["backups"]:
        dest = vp / b["relpath"]
        if b["existed_before"]:
            dest.write_bytes((bdir / b["backup_file"]).read_bytes())
        elif dest.exists():
            dest.unlink()
    vr = validate_vault(vp)
    if not vr.ok:
        raise PatchSafetyError(f"vault invalid after revert: {vr.errors}")
    prop["status"] = "reverted"
    prop["reverted_at"] = utc_now()
    prop["audit_trail"].append({"event": "reverted", "timestamp": utc_now(), "restored_files": len(prop["backups"])})
    _save_proposal(case_dir, prop)
    _audit(case_dir, {"proposal_id": proposal_id, "event": "reverted", "files": [b["relpath"] for b in prop["backups"]]})
    return prop

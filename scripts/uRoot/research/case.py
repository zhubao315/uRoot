"""Research Case workspace, manifest persistence, derived CSVs and Light Mode."""
from __future__ import annotations

import csv
import io
import json
from pathlib import Path
from typing import Any

import yaml

from ..constants import ROOT as REPO_ROOT
from ..frontmatter import load_markdown, load_yaml
from ..names import compare_names
from ..places import resolve_place
from .constants import (
    CASE_SUBDIRS,
    DEFAULT_MAX_WORKERS,
    REGISTER_SPECS,
    TASK_STATUS_DISPLAY,
)
from .tasks import make_task, utc_now, validate_task

COLLECTION_FILES = {
    "artifacts": "evidence/artifacts/artifacts.json",
    "claims": "evidence/claims/claims.json",
    "relationships": "evidence/relationships/relationships.json",
    "sources": "evidence/source-citations/sources.json",
    "crops": "evidence/crops/crops.json",
    "conflicts": "evidence/conflicts.json",
    "search_log": "evidence/search-log.json",
}

PROCESS_MD = """# uRoot Research PROCESS（研究流程约定）

1. **双模式**：线索级快速问答走 Light Mode（不建 Case 目录）；多来源/跨档案研究走 Case Mode。
2. **主数据**：Obsidian Markdown/YAML 永远是主数据；`registers/*.csv` 只是由 JSON/YAML 证据集合重新生成的审计视图，禁止手改 CSV 当主库。
3. **AI 不写正式家谱**：所有 Agent（含 Red Team、Evidence Auditor）只写 Case 目录与 Proposed Patch；只有经人工 `approved` 的补丁才能应用到 vault，且自动保留备份、diff、审核人和撤销记录。
4. **结论评级**：GPS 五级（Proven/Probable/Possible/Unresolved/Disproven）只对单条 Claim 与 Relationship 评级，不对人物打总分；空白记录不等于反证。
5. **来源独立性**：同源转载、翻拍、转录共享 `independence_group` 或 `derived_from` 链，不重复计为独立证据。
6. **多 Agent 诚实性**：本地执行为确定性规则模拟（标注 `local_deterministic_simulation`），不冒充真实在线检索；外部任务包导出后保持 `queued` 直到真实外部执行结果回传。
7. **隐私红线**：默认排除在世与生存状态未知者；本库测试夹具全部虚构（synthetic）。
"""


def case_yaml_path(case_dir: str | Path) -> Path:
    return Path(case_dir) / "case.yaml"


def load_case_meta(case_dir: str | Path) -> dict[str, Any]:
    meta = load_yaml(case_yaml_path(case_dir))
    if not isinstance(meta, dict):
        raise ValueError(f"invalid case.yaml in {case_dir}")
    return meta


def save_case_meta(case_dir: str | Path, meta: dict[str, Any]) -> None:
    text = yaml.safe_dump(meta, allow_unicode=True, sort_keys=False, width=1000)
    Path(case_yaml_path(case_dir)).write_text(text, encoding="utf-8")


def create_case(
    case_dir: str | Path,
    case_id: str,
    title: str,
    *,
    fictional: bool = True,
    max_workers: int = DEFAULT_MAX_WORKERS,
    objective: str = "",
    vault_path: str | None = None,
) -> Path:
    """Create the full Research Case workspace required by the blueprint."""
    cdir = Path(case_dir)
    cdir.mkdir(parents=True, exist_ok=True)
    for sub in CASE_SUBDIRS:
        (cdir / sub).mkdir(parents=True, exist_ok=True)
    ts = utc_now()
    meta = {
        "case_id": str(case_id),
        "title": title,
        "mode": "case",
        "objective": objective or title,
        "fictional": bool(fictional),
        "synthetic_marker": "SYNTHETIC FICTIONAL RESEARCH CASE — 纯虚构测试案例" if fictional else "",
        "version": "0.0.1",
        "created_at": ts,
        "updated_at": ts,
        "max_workers": max(1, int(max_workers)),
        "recommended_worker_range": [3, 5],
        "approval_policy": "human_approval_required_for_all_master_vault_patches",
        "master_data": "Obsidian Markdown/YAML (CSV registers are derived audit views only)",
        "vault_path": str(vault_path) if vault_path else None,
    }
    save_case_meta(cdir, meta)
    (cdir / "PROCESS.md").write_text(PROCESS_MD, encoding="utf-8")
    (cdir / "research-log.md").write_text(f"# Research Log — {title}\n\n- {ts} 创建 Case `{case_id}`（mode=case, max_workers={meta['max_workers']}）。\n", encoding="utf-8")
    save_tasks(cdir, [])
    for kind in COLLECTION_FILES:
        save_collection(cdir, kind, [], sync=False)
    from .state import update_research_state

    update_research_state(cdir, phase="intake", summary="Case 已初始化，尚未运行任务。", next_actions=["生成研究计划或导入输入材料"], blockers=[])
    sync_registers(cdir)
    return cdir


def manifest_path(case_dir: str | Path) -> Path:
    return Path(case_dir) / "task-manifest.yaml"


def load_tasks(case_dir: str | Path) -> list[dict[str, Any]]:
    p = manifest_path(case_dir)
    if not p.is_file():
        return []
    data = load_yaml(p) or {}
    tasks = data.get("tasks") or []
    for t in tasks:
        validate_task(t)
    return tasks


def save_tasks(case_dir: str | Path, tasks: list[dict[str, Any]]) -> None:
    cdir = Path(case_dir)
    for t in tasks:
        validate_task(t)
    data = {"case_id": load_case_meta(cdir)["case_id"], "updated_at": utc_now(), "tasks": tasks}
    tmp = manifest_path(cdir).with_suffix(".yaml.tmp")
    tmp.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=1200), encoding="utf-8")
    tmp.replace(manifest_path(cdir))
    # Materialized status folders (queue / running / completed+reviewed snapshots)
    for qdir in ("tasks/queue", "tasks/running", "tasks/completed"):
        for old in (cdir / qdir).glob("*.json"):
            old.unlink()
    for t in tasks:
        target = "tasks/running" if t["status"] == "running" else (
            "tasks/completed" if t["status"] in ("completed", "needs_review", "failed", "cancelled", "blocked") else "tasks/queue"
        )
        (cdir / target / f"{t['task_id']}.json").write_text(json.dumps(t, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    sync_registers(cdir)


def append_log(case_dir: str | Path, message: str) -> None:
    p = Path(case_dir) / "research-log.md"
    with p.open("a", encoding="utf-8") as f:
        f.write(f"- {utc_now()} {message}\n")


def load_collection(case_dir: str | Path, kind: str) -> list[dict[str, Any]]:
    if kind not in COLLECTION_FILES:
        raise KeyError(f"unknown evidence collection: {kind}")
    p = Path(case_dir) / COLLECTION_FILES[kind]
    if not p.is_file():
        return []
    return json.loads(p.read_text(encoding="utf-8"))


def save_collection(case_dir: str | Path, kind: str, items: list[dict[str, Any]], *, sync: bool = True) -> None:
    if kind not in COLLECTION_FILES:
        raise KeyError(f"unknown evidence collection: {kind}")
    p = Path(case_dir) / COLLECTION_FILES[kind]
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if sync:
        sync_registers(case_dir)


def _cell(v: Any) -> str:
    if v is None:
        return ""
    if isinstance(v, (dict, list)):
        return json.dumps(v, ensure_ascii=False, sort_keys=True)
    return str(v)


def sync_registers(case_dir: str | Path) -> dict[str, int]:
    """Regenerate the 7 derived CSV audit views from canonical JSON/YAML state."""
    cdir = Path(case_dir)
    rdir = cdir / "registers"
    rdir.mkdir(parents=True, exist_ok=True)
    claims = load_collection(cdir, "claims")
    rels = load_collection(cdir, "relationships")
    sources = load_collection(cdir, "sources")
    arts = load_collection(cdir, "artifacts")
    tasks = load_tasks(cdir) if manifest_path(cdir).is_file() else []
    conflicts = load_collection(cdir, "conflicts")

    # Map independence roots for sources and ratings for claims/relationships.
    indep_root = {}
    for s in sources:
        indep_root[s.get("source_id")] = s.get("_independent_root") or s.get("independence_group") or ""
    prop_rows = []
    for p in sorted((cdir / "proposals").glob("*/*.json")):
        if "backups" in p.parts or "manual-checklists" in p.parts:
            continue
        try:
            doc = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(doc, dict) and doc.get("proposal_id"):
                prop_rows.append(doc)
        except Exception:
            continue

    rows_by_file = {
        "claims.csv": [
            {
                "claim_id": c.get("claim_id"), "subject_id": c.get("subject_id"), "predicate": c.get("predicate"),
                "value_text": c.get("value"), "claim_type": c.get("claim_type", "fact"),
                "gps_status": c.get("gps_status", "unrated"), "independent_groups": c.get("independent_count", ""),
                "source_ids": c.get("source_ids", []),
            }
            for c in claims
        ],
        "relationships.csv": [
            {
                "relationship_id": r.get("relationship_id"), "from_person": r.get("from_person"),
                "to_person": r.get("to_person"), "relation_type": r.get("relation_type", "unknown"),
                "gps_status": r.get("gps_status", "unrated"), "independent_groups": r.get("independent_count", ""),
                "note": r.get("note", ""), "source_ids": r.get("source_ids", []),
            }
            for r in rels
        ],
        "sources.csv": [
            {
                "source_id": s.get("source_id"), "artifact_id": s.get("artifact_id"), "originality": s.get("originality"),
                "information_type": s.get("information_type"), "independence_group": s.get("independence_group"),
                "independent_root": s.get("_independent_root", ""), "repository": s.get("repository"),
                "locator": s.get("locator"), "verification_status": s.get("verification_status"), "sha256": s.get("sha256"),
            }
            for s in sources
        ],
        "artifacts.csv": [
            {
                "artifact_id": a.get("artifact_id"), "filename": a.get("filename"), "sha256": a.get("sha256"),
                "size_bytes": a.get("size_bytes"), "media_type": a.get("media_type"),
                "verification_status": a.get("verification_status", "unverified"), "repository": a.get("repository"),
            }
            for a in arts
        ],
        "tasks.csv": [
            {
                "task_id": t["task_id"], "role": t["role"], "task_type": t["task_type"], "status": t["status"],
                "display_status": TASK_STATUS_DISPLAY[t["status"]], "priority": t["priority"],
                "depends_on": t["depends_on"], "query_signature": t["query_signature"], "attempt": t["attempt"],
            }
            for t in tasks
        ],
        "conflicts.csv": [
            {
                "conflict_id": c.get("conflict_id"), "subject": c.get("subject"), "description": c.get("description"),
                "disposition": c.get("disposition", "open"), "resolution_note": c.get("resolution_note", ""),
                "related_claim_ids": c.get("related_claim_ids", []),
            }
            for c in conflicts
        ],
        "proposals.csv": [
            {
                "proposal_id": p.get("proposal_id"), "action": p.get("action"), "risk": p.get("risk"),
                "status": p.get("status"), "target_id": p.get("target_id"), "approver": p.get("approver"),
                "reason": p.get("reason"),
            }
            for p in prop_rows
        ],
    }
    counts = {}
    for fname, cols in REGISTER_SPECS.items():
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=list(cols), lineterminator="\n")
        w.writeheader()
        for r in rows_by_file[fname]:
            w.writerow({k: _cell(r.get(k)) for k in cols})
        (rdir / fname).write_text(buf.getvalue(), encoding="utf-8", newline="")
        counts[fname] = len(rows_by_file[fname])
    (rdir / "README.md").write_text(
        "# 派生审计 CSV（非主数据）\n\n本目录 7 个 CSV 全部由 `scripts/uRoot/research/case.py` 的 `sync_registers()` 从 Case 的 JSON/YAML 与补丁文件自动重建。"
        "修改 CSV 不会修改研究主数据；正式家谱只以 Obsidian Markdown/YAML Vault 为准。所有测试数据均为虚构（synthetic）。\n",
        encoding="utf-8",
    )
    return counts


def run_light_query(question: str, *, vault_path: str | Path | None = None) -> dict[str, Any]:
    """Light Mode: quick deterministic lookups without creating a Case workflow."""
    from ..dates import normalize_date

    matches: list[dict[str, Any]] = []
    scanned = 0
    if vault_path:
        vdir = Path(vault_path)
        for p in sorted(vdir.glob("people/*.md")):
            meta, _ = load_markdown(p)
            scanned += 1
            nm = meta.get("name") or {}
            tokens = {str(nm.get(k) or "") for k in ("raw", "primary", "simplified", "traditional")}
            for var in nm.get("variants") or []:
                if isinstance(var, dict) and var.get("text"):
                    tokens.add(str(var["text"]))
            if any(t and t in question for t in tokens):
                matches.append({
                    "id": meta.get("id"),
                    "name": nm.get("primary") or nm.get("raw"),
                    "living_status": meta.get("living_status"),
                    "birth_date": meta.get("birth_date"),
                    "privacy_note": "在世者细节默认隐藏" if meta.get("living_status") != "deceased" else "已故人",
                })
    place_hits = []
    # Only call place resolver when question appears geographic.
    from ..places import resolve_place as _rp
    try:
        pr = _rp(question)
        if pr and (pr.get("candidates") or pr.get("matches")):
            place_hits = pr.get("candidates") or pr.get("matches") or []
    except Exception:
        pass
    return {
        "mode": "light",
        "workflow_created": False,
        "question": question,
        "vault_persons_scanned": scanned,
        "matched_persons": matches[:20],
        "place_leads": place_hits[:5] if isinstance(place_hits, list) else [],
        "limitations": [
            "Light Mode 为本地规则级快速线索查询，不是多 Agent 穷尽检索",
            "匹配姓名或地名仅代表线索，必须回到来源原件核验后才能写入家谱",
        ],
    }

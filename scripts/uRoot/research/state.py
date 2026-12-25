"""Research session state rendering, checkpoints and crash-safe resume."""
from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

from .case import append_log, load_tasks, manifest_path, save_tasks, sync_registers
from .constants import TASK_STATUSES, TASK_STATUS_DISPLAY
from .tasks import utc_now


def render_research_state_md(meta: dict, state_doc: dict, tasks: list[dict]) -> str:
    counts = {s: 0 for s in TASK_STATUSES}
    display = {}
    for t in tasks:
        counts[t["status"]] += 1
        disp = TASK_STATUS_DISPLAY[t["status"]]
        display[disp] = display.get(disp, 0) + 1
    lines = [
        "# Research State（研究状态快照）",
        "",
        "> 本文件由 `research/state.py` 自动生成；机器可读状态在 `state/research-state.json`。",
        "",
        f"- Case：`{meta['case_id']}` — {meta['title']}",
        f"- 当前阶段：**{state_doc.get('phase', 'intake')}**",
        f"- 更新时间：{state_doc.get('updated_at')}",
        f"- 多 Agent 执行方式：`{state_doc.get('execution_mode', 'local_deterministic_simulation')}`",
        "",
        "## 状态面板",
        "",
        "| 内部状态 | 展示状态 | 数量 |",
        "|---|---|---|",
    ]
    for s in TASK_STATUSES:
        lines.append(f"| `{s}` | {TASK_STATUS_DISPLAY[s]} | {counts[s]} |")
    lines += [
        "",
        f"展示汇总：Queued={display.get('Queued', 0)} / Running={display.get('Running', 0)} / Awaiting Review={display.get('Awaiting Review', 0)} / Verified={display.get('Verified', 0)} / Rejected={display.get('Rejected', 0)} / Blocked={display.get('Blocked', 0)}",
        "",
        "## 任务明细",
        "",
        "| 任务 ID | 角色 | 类型 | 状态 | 依赖 | 摘要 |",
        "|---|---|---|---|---|---|",
    ]
    for t in tasks:
        summary = t.get("result_summary")
        brief = ""
        if isinstance(summary, dict):
            brief = str(summary.get("summary") or summary.get("note") or summary.get("execution_kind") or "")[:60]
        elif summary:
            brief = str(summary)[:60]
        lines.append(f"| `{t['task_id']}` | {t['role']} | {t['task_type']} | {TASK_STATUS_DISPLAY[t['status']]} (`{t['status']}`) | {', '.join(t['depends_on']) or '-'} | {brief} |")
    lines += [
        "",
        "## 当前结论与下一步",
        "",
        f"- 摘要：{state_doc.get('summary', '')}",
        f"- 下一步：{'；'.join(state_doc.get('next_actions') or []) or '无'}",
        f"- 阻塞原因：{'；'.join(state_doc.get('blockers') or []) or '无'}",
        "",
        "## 修改审计",
        "",
        "正式 Vault 的每次修改必须对应一个 `proposals/` 下的 Proposed Patch（before/after diff、证据包、冲突报告、审核人、时间戳与撤销备份）。",
    ]
    return "\n".join(lines) + "\n"


def update_research_state(
    case_dir: str | Path,
    *,
    phase: str,
    summary: str = "",
    next_actions: list[str] | None = None,
    blockers: list[str] | None = None,
    execution_mode: str = "local_deterministic_simulation",
) -> dict[str, Any]:
    from .case import load_case_meta

    cdir = Path(case_dir)
    meta = load_case_meta(cdir)
    prev = {}
    sp = cdir / "state" / "research-state.json"
    if sp.is_file():
        prev = json.loads(sp.read_text(encoding="utf-8"))
    doc = {
        "case_id": meta["case_id"],
        "phase": phase,
        "summary": summary or prev.get("summary", ""),
        "next_actions": list(next_actions if next_actions is not None else prev.get("next_actions", [])),
        "blockers": list(blockers if blockers is not None else prev.get("blockers", [])),
        "execution_mode": execution_mode,
        "updated_at": utc_now(),
        "resume_count": prev.get("resume_count", 0),
    }
    tasks = load_tasks(cdir) if manifest_path(cdir).is_file() else []
    sp.parent.mkdir(parents=True, exist_ok=True)
    sp.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (cdir / "research-state.md").write_text(render_research_state_md(meta, doc, tasks), encoding="utf-8")
    return doc


def save_checkpoint(case_dir: str | Path, label: str | None = None) -> str:
    cdir = Path(case_dir)
    cdir_state = cdir / "state" / "checkpoints"
    cdir_state.mkdir(parents=True, exist_ok=True)
    seq = len(list(cdir_state.glob("ckpt-*.json"))) + 1
    name = f"ckpt-{seq:04d}.json"
    snap = {
        "label": label or f"checkpoint-{seq}",
        "saved_at": utc_now(),
        "synthetic_checkpoint": True,
        "task_manifest_yaml": manifest_path(cdir).read_text(encoding="utf-8") if manifest_path(cdir).is_file() else "",
        "research_state_json": (cdir / "state" / "research-state.json").read_text(encoding="utf-8")
        if (cdir / "state" / "research-state.json").is_file() else "{}",
    }
    (cdir_state / name).write_text(json.dumps(snap, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return f"state/checkpoints/{name}"


def resume_case(case_dir: str | Path, *, checkpoint: str | None = None) -> dict[str, Any]:
    """Resume an interrupted Case safely.

    - Tasks left `running` are reset to `queued` and their partial worker files quarantined.
    - `completed` / `needs_review` outputs are never rerun automatically.
    - `blocked` / `waiting_for_user` keep their reasons and stay parked.
    """
    cdir = Path(case_dir)
    tasks = load_tasks(cdir)
    interrupted: list[str] = []
    completed_kept: list[str] = []
    blocked_kept: list[str] = []
    for t in tasks:
        if t["status"] == "running":
            t["status"] = "queued"
            t["updated_at"] = utc_now()
            t["error"] = "interrupted_during_run_reset_by_resume"
            summary = t.get("result_summary") if isinstance(t.get("result_summary"), dict) else {}
            summary["resumed_from_running"] = True
            t["result_summary"] = summary
            interrupted.append(t["task_id"])
            out_p = cdir / t["output_path"]
            if out_p.is_file():
                qdir = cdir / "agents" / "research-results" / "_interrupted"
                qdir.mkdir(parents=True, exist_ok=True)
                shutil.move(str(out_p), str(qdir / f"{out_p.name}.{utc_now().replace(':', '')}"))
        elif t["status"] in ("completed", "needs_review"):
            completed_kept.append(t["task_id"])
        elif t["status"] in ("blocked", "waiting_for_user"):
            blocked_kept.append(t["task_id"])
    save_tasks(cdir, tasks)
    sp = cdir / "state" / "research-state.json"
    doc = json.loads(sp.read_text(encoding="utf-8")) if sp.is_file() else {}
    doc["resume_count"] = int(doc.get("resume_count", 0)) + 1
    sp.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    from .case import load_case_meta

    (cdir / "research-state.md").write_text(render_research_state_md(load_case_meta(cdir), doc, tasks), encoding="utf-8")
    entry = {"resumed_at": utc_now(), "reset_to_queued": interrupted, "kept_completed": completed_kept, "kept_blocked_or_waiting": blocked_kept}
    hp = cdir / "state" / "resume-history.json"
    hist = json.loads(hp.read_text(encoding="utf-8")) if hp.is_file() else []
    hist.append(entry)
    hp.write_text(json.dumps(hist, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    append_log(cdir, f"断点恢复：{len(interrupted)} 个中断 running 任务重置为 queued（{interrupted}），保留已完成/待审 {len(completed_kept)} 个。")
    sync_registers(cdir)
    return entry

"""Research Orchestrator: role-based DAG, bounded concurrency, dedup, task packages.

Honesty contract:
- Local execution is deterministic rule-based simulation over supplied inputs and
  local case evidence; every worker result records
  ``execution_kind = "local_deterministic_simulation"`` and never claims to have
  browsed live archives or run external models.
- External task packages export prompts/schemas, leave tasks ``queued`` until real
  external envelopes are ingested, and then place them in ``needs_review``.
- Workers write ONLY their own result file. The main thread merges the manifest,
  evidence collections, and Proposed Patches sequentially (no write conflicts).
"""
from __future__ import annotations

import concurrent.futures
import copy
import json
import threading
import time
from pathlib import Path
from typing import Any, Callable

from ..constants import ROOT as REPO_ROOT
from ..frontmatter import load_markdown
from .case import (
    append_log,
    create_case,
    load_case_meta,
    load_collection,
    save_collection,
    save_tasks,
    load_tasks,
)
from .constants import DEFAULT_MAX_WORKERS, ROLE_CODES
from .evidence import audit_evidence
from .patch import create_proposal
from .redteam import run_red_team
from .roles import load_role, load_roles
from .state import save_checkpoint, update_research_state
from .tasks import (
    clamp_workers,
    deduplicate_tasks,
    display_status,
    make_task,
    topological_layers,
    transition_task,
    utc_now,
)


class SimulationConcurrency:
    """Bookkeeping lock so tests can prove real thread overlap and measure peak."""

    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.active = 0
        self.peak_active = 0
        self.threads: set[str] = set()
        self.spans: list[dict[str, Any]] = []

    def wrap(self, fn: Callable[[], dict]) -> dict:
        name = threading.current_thread().name
        t0 = time.monotonic()
        with self.lock:
            self.active += 1
            self.peak_active = max(self.peak_active, self.active)
            self.threads.add(name)
        try:
            return fn()
        finally:
            t1 = time.monotonic()
            with self.lock:
                self.active -= 1
                self.spans.append({"thread": name, "start": t0, "end": t1})


def build_plan(
    case_dir: str | Path,
    *,
    objective: str | None = None,
    extra_subtasks: list[dict[str, Any]] | None = None,
    roles_root: str | Path | None = None,
) -> list[dict[str, Any]]:
    """Create the T01–T08 DAG across all 8 roles (plus optional extra subtasks)."""
    cdir = Path(case_dir)
    meta = load_case_meta(cdir)
    obj = objective or meta.get("objective") or meta["title"]
    roles = load_roles(roles_root or REPO_ROOT)

    existing = {t["task_id"]: t for t in load_tasks(cdir)} if (cdir / "task-manifest.yaml").is_file() else {}

    def make(tid: str, role_id: str, title: str, task_type: str, deps: list[str], task_inputs: dict[str, Any], query: Any) -> dict[str, Any]:
        r = roles[role_id]
        t = make_task(
            tid, meta["case_id"], title, role=role_id, task_type=task_type, objective=f"{obj} — {title}",
            depends_on=deps, priority=5, prompt_or_instructions=f"{r['instructions']}\n本任务目标：{obj}\n聚焦：{title}",
            inputs=task_inputs, expected_outputs=list(r["output_schema"]["required"]),
            allowed_tools=list(r["allowed_tools"]), forbidden_actions=list(r["forbidden_actions"]),
            query=query, scope="research-dag",
        )
        return t

    t01 = existing.get("T01") or make("T01", "chief_researcher", "界定研究问题并确认研究策略", "case_intake", [], {"objective": obj, "known_facts": load_collection(cdir, "claims")}, {"plan": obj})
    t02 = existing.get("T02") or make("T02", "family_line_researcher", "梳理族谱世系、字辈与支系候选假说", "lineage_analysis", ["T01"], {"objective": obj}, {"lineage": obj})
    t03 = existing.get("T03") or make("T03", "archive_researcher", "规划档案馆藏与记录类别检索范围", "archive_scope_plan", ["T01"], {"objective": obj}, {"archive-scope": obj})
    t04 = existing.get("T04") or make("T04", "document_analyst", "文献哈希、转录核对与证据裁剪审计", "transcription_nine_layer", ["T02", "T03"], {"objective": obj}, {"docintel": obj})
    t05 = existing.get("T05") or make("T05", "identity_analyst", "身份消歧、罗马字与年代冲突检查", "identity_disambiguation", ["T02", "T03"], {"objective": obj}, {"identity": obj})
    t06 = existing.get("T06") or make("T06", "red_team_researcher", "独立红队反证：替代候选、同源依赖与漏查", "red_team_review", ["T04", "T05"], {"objective": obj}, {"redteam": obj})
    t07 = existing.get("T07") or make("T07", "evidence_auditor", "GPS 五要素逐条评级与补丁草案生成", "gps_audit", ["T06"], {"objective": obj}, {"gps-audit": obj})
    t08 = existing.get("T08") or make("T08", "family_historian", "汇总研究限制、证据脚注与家族史报告大纲", "narrative_draft", ["T07"], {"objective": obj}, {"narrative": obj})
    tasks = [t01, t02, t03, t04, t05, t06, t07, t08]

    for ex in extra_subtasks or []:
        tid = ex["task_id"]
        if tid in existing:
            continue
        role_id = ex["role"]
        r = roles[role_id]
        t = make_task(
            tid, meta["case_id"], ex.get("title", tid), role=role_id, task_type=ex.get("task_type", "custom_local_analysis"),
            objective=ex.get("objective", ex.get("title", tid)), depends_on=ex.get("depends_on") or ["T01"],
            priority=int(ex.get("priority", 5)), prompt_or_instructions=f"{r['instructions']}\n{ex.get('instructions', '')}",
            inputs=ex.get("inputs") or {}, expected_outputs=ex.get("expected_outputs") or list(r["output_schema"]["required"]),
            allowed_tools=list(ex.get("allowed_tools") or r["allowed_tools"]),
            forbidden_actions=list(r["forbidden_actions"]),
            query=ex.get("query", ex.get("inputs") or tid), scope=ex.get("scope") or task_type_scope(ex),
        )
        tasks.append(t)
    tasks, _ = deduplicate_tasks(tasks)
    # Validate DAG acyclic before saving.
    topological_layers(tasks)
    save_tasks(cdir, tasks)
    update_research_state(cdir, phase="planned", summary=f"已生成 {len(tasks)} 个任务（含 T01–T08 主干 DAG），等待执行。", next_actions=["执行 ready 任务或导出外部任务包"])
    append_log(cdir, f"生成研究 DAG 计划：{len(tasks)} 个任务。")
    return tasks


def task_type_scope(ex: dict[str, Any]) -> str:
    return str(ex.get("task_type", "custom_local_analysis")) + "-v1"


def _read_case_brief(cdir: Path) -> dict[str, Any]:
    p = cdir / "inputs" / "brief.json"
    if p.is_file():
        return json.loads(p.read_text(encoding="utf-8"))
    return {}


def _local_handler(task: dict[str, Any], cdir: Path) -> dict[str, Any]:
    """Deterministic local rule handler — no network calls, no fabricated persons."""
    brief = _read_case_brief(cdir)
    claims = load_collection(cdir, "claims")
    rels = load_collection(cdir, "relationships")
    sources = load_collection(cdir, "sources")
    role = task["role"]
    ttype = task["task_type"]
    inp = task["inputs"] or {}
    merged_in = {**brief, **inp}
    sleep_s = float(inp.get("sleep_seconds", 0) or 0)
    if sleep_s > 0:
        time.sleep(min(sleep_s, 5.0))

    base = {
        "execution_kind": "local_deterministic_simulation",
        "is_external_archive_lookup": False,
        "task_id": task["task_id"],
        "role": role,
        "task_type": ttype,
        "limitations": ["本地确定性规则模拟：未执行真实在线档案检索或外部大模型推理；外部事实须另行检索原件核验。"],
    }

    if "custom_output" in merged_in:
        return {
            **base,
            "custom_output": merged_in.get("custom_output"),
            "suggested_status": inp.get("suggested_status", "completed"),
            "summary": f"本地规则处理完成自定义任务 {task['task_id']}",
        }

    if role == "chief_researcher":
        out = {
            **base,
            "plan_summary": f"围绕「{task['objective']}」按世系/档案→文献/身份→红队→审计→撰写八角色推进",
            "subtask_proposals": ["T02", "T03", "T04", "T05", "T06", "T07", "T08"],
            "open_questions": [f"未闭合命题 {c.get('claim_id')}" for c in claims if not c.get("gps_status")] or ["待验证独立来源数量与引用完整度"],
            "stop_conditions": ["达到研究问题合理穷尽范围", "核心冲突已解释或明确保留为未解决", "并发数不超过配置上限"],
            "suggested_status": "completed",
            "summary": "完成研究策略与停止条件审查",
        }
        return out

    if role == "family_line_researcher":
        seed = merged_in.get("seed_persons") or []
        fam_recs = merged_in.get("family_records") or []
        cand_claims = []
        cand_rels = []
        allowed_subjects = {p.get("id") for p in seed if isinstance(p, dict)}
        for c in merged_in.get("candidate_claims") or []:
            if c.get("subject_id") in allowed_subjects:
                cand_claims.append(c)
        for r in merged_in.get("candidate_relationships") or []:
            if r.get("from_person") in allowed_subjects:
                cand_rels.append(r)
        return {
            **base,
            "candidate_claims": cand_claims,
            "candidate_relationships": cand_rels,
            "lineage_hypotheses": [f"依据输入族谱/家庭记录 {len(fam_recs)} 条梳理支系；不作无来源祖先推断"],
            "cited_sources": sorted({sid for c in cand_claims for sid in (c.get("source_ids") or [])}),
            "suggested_status": "needs_review" if (cand_claims or cand_rels) else "completed",
            "summary": f"整理候选事实 {len(cand_claims)} 条、候选关系 {len(cand_rels)} 条（均需人工与 GPS 复核）",
        }

    if role == "archive_researcher":
        repos = merged_in.get("candidate_repositories") or []
        expected_types = merged_in.get("expected_record_types") or []
        searched_types = set(merged_in.get("searched_record_types") or [])
        missing = [r for r in expected_types if r not in searched_types]
        from .docintel import archive_request_draft

        drafts = []
        for repo in repos[:3]:
            rname = repo if isinstance(repo, str) else repo.get("name", "目标馆藏")
            drafts.append(archive_request_draft({"person_label": merged_in.get("person_label", "【填写研究对象】")}, rname, "【待确认记录类别】", language="zh"))
        return {
            **base,
            "repository_plan": [{"repository": (r if isinstance(r, str) else r.get("name")), "status": "planned_only_not_searched_online"} for r in repos],
            "search_log_entries": merged_in.get("search_log") or [],
            "missing_record_classes": [{"record_type": m, "note": "计划检索但本地未执行；未查到不等于不存在"} for m in missing],
            "archive_request_drafts": drafts,
            "needs_external_lookup": True,
            "suggested_status": "needs_review" if drafts else "completed",
            "summary": f"生成 {len(repos)} 个馆藏计划与 {len(drafts)} 份查档草稿（未在线检索）",
        }

    if role == "document_analyst":
        from .docintel import hash_artifact, nine_layer_record

        hashes = []
        nine = []
        artifacts = merged_in.get("artifacts") or []
        for a in artifacts:
            p = a.get("path")
            if p and Path(p).is_file():
                info = hash_artifact(p)
                hashes.append({"artifact_id": a.get("artifact_id"), **info})
        for rec in merged_in.get("transcriptions") or []:
            nine.append(nine_layer_record(**rec))
        low_flags = [n for n in nine if n["review_status"] != "reviewed"]
        return {
            **base,
            "nine_layer_records": nine,
            "crops": [],
            "low_confidence_flags": [{"has_low_confidence": True, "count": len(low_flags)}] if low_flags else [],
            "artifact_hashes": hashes,
            "suggested_status": "needs_review" if (nine or hashes) else "completed",
            "summary": f"核验 {len(hashes)} 份文件哈希，处理 {len(nine)} 份九层转录（{len(low_flags)} 份保持草稿）",
        }

    if role == "identity_analyst":
        from ..names import compare_names

        pairs = merged_in.get("identity_pairs") or []
        comparisons = []
        for pr in pairs:
            comp = compare_names(pr.get("a", ""), pr.get("b", ""))
            comparisons.append({"pair_id": pr.get("pair_id"), "comparison": comp})
        return {
            **base,
            "identity_candidates": comparisons,
            "disambiguating_tests": ["比对生卒年与出生地", "核查族谱世次与字辈位置", "禁止仅凭罗马字相同自动合并"],
            "chronology_checks": merged_in.get("chronology_notes") or [],
            "name_variants": [],
            "suggested_status": "needs_review" if comparisons else "completed",
            "summary": f"完成 {len(comparisons)} 组姓名/罗马字比对（未自动合并）",
        }

    if role == "red_team_researcher":
        # Determine claims to review from explicit task input, or all case claims if main T06.
        target_ids = set(inp.get("claim_ids") or [])
        selected = [c for c in claims if (not target_ids and task["task_id"] == "T06") or c.get("claim_id") in target_ids]
        reports = []
        for c in selected:
            ctx = dict(merged_in.get("red_team_context") or {})
            # Per-claim context overrides when supplied.
            extra_ctx = (merged_in.get("per_claim_context") or {}).get(c.get("claim_id"))
            if isinstance(extra_ctx, dict):
                ctx.update(extra_ctx)
            rep = run_red_team(c, sources, ctx)
            (cdir / "agents" / "red-team").mkdir(parents=True, exist_ok=True)
            (cdir / "agents" / "red-team" / f"{task['task_id']}-{c['claim_id']}.json").write_text(
                json.dumps(rep, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )
            reports.append({"claim_id": c["claim_id"], "report": rep})
        return {
            **base,
            "red_team_reports": reports,
            "suggested_status": "completed",
            "summary": f"完成 {len(reports)} 份独立反证报告（未修改正式家谱）",
        }

    if role == "evidence_auditor":
        # Collect Red Team reports from case red-team directory (read-only; deterministic).
        rt_map: dict[str, dict] = {}
        idx_p = cdir / "agents" / "red-team" / "reports-index.json"
        if idx_p.is_file():
            for item in json.loads(idx_p.read_text(encoding="utf-8")):
                if isinstance(item, dict) and item.get("claim_id"):
                    rt_map.setdefault(item["claim_id"], item["report"])
        # Also allow auditor to use claims already annotated with red_team in collection.
        for c in claims:
            if c.get("claim_id") not in rt_map and c.get("red_team"):
                rt_map[c["claim_id"]] = c["red_team"]
        claims_for_audit = []
        for c in claims:
            cc = copy.deepcopy(c)
            if c.get("claim_id") in rt_map:
                cc["red_team"] = rt_map[c["claim_id"]]
            claims_for_audit.append(cc)
        audit = audit_evidence(claims_for_audit, rels, sources)
        (cdir / "agents" / "audit").mkdir(parents=True, exist_ok=True)
        (cdir / "agents" / "audit" / f"{task['task_id']}.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return {
            **base,
            "ratings": audit["claim_ratings"] + audit["relationship_ratings"],
            "independence_map": audit["independence"]["groups"],
            "gps_failures": {r["claim_id"]: [k for k, v in r["gps_elements"].items() if not v["passed"]] for r in audit["claim_ratings"]},
            "proposed_patches": [],
            "suggested_status": "completed",
            "summary": f"完成 GPS 审计：{audit['status_counts']}",
        }

    if role == "family_historian":
        statuses: dict[str, int] = {}
        for c in claims:
            s = c.get("gps_status") or "unrated"
            statuses[s] = statuses.get(s, 0) + 1
        return {
            **base,
            "narrative_sections": ["研究范围与方法", "已审计支系与时间线", "迁徙与口述（区分史实与传说）", "研究限制与未解决问题"],
            "evidence_footnotes": [{"claim_id": c.get("claim_id"), "sources": c.get("source_ids", []), "gps": c.get("gps_status")} for c in claims],
            "research_limitations": [
                f"命题结论分布：{statuses}",
                "本研究仅汇总已核验证据；Possible/Unresolved 一律标待考，家族口述传说单列，不冒充史实。",
            ],
            "living_privacy_check": {"living_persons_included": 0, "policy": "default_living_excluded"},
            "suggested_status": "completed",
            "summary": "生成家族史报告大纲、脚注映射与限制声明",
        }

    # Generic custom task fallback (also used in concurrency tests).
    return {
        **base,
        "custom_output": merged_in.get("custom_output", f"processed {task['task_id']}"),
        "suggested_status": inp.get("suggested_status", "completed"),
        "summary": f"本地规则处理完成 {task['task_id']}",
    }


def _dep_state(t: dict, by_id: dict[str, dict]) -> str:
    """Return 'ready', 'waiting', or 'blocked' based on dependencies."""
    for dep_id in t.get("depends_on", []):
        dep = by_id.get(dep_id)
        if dep is None:
            return "blocked"
        seen = set()
        while dep["status"] == "cancelled" and dep_id not in seen:
            seen.add(dep_id)
            pointer = (dep.get("result_summary") or {}).get("deduplicated_from")
            if pointer and pointer in by_id:
                dep_id = pointer
                dep = by_id[pointer]
            else:
                break
        if dep["status"] == "cancelled":
            return "blocked"
        if dep["status"] not in ("completed", "needs_review"):
            if dep["status"] in ("failed", "blocked"):
                return "blocked"
            return "waiting"
    return "ready"


def _atomic_write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + f".{threading.get_ident()}.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def execute_ready_tasks(
    case_dir: str | Path,
    *,
    max_workers: int | None = None,
    max_layers: int | None = None,
    custom_handlers: dict[str, Callable[[dict, Path], dict]] | None = None,
    default_sleep: float = 0.0,
) -> dict[str, Any]:
    """Execute ready DAG layers with bounded thread concurrency and clean merging."""
    cdir = Path(case_dir)
    meta = load_case_meta(cdir)
    workers = clamp_workers(max_workers if max_workers is not None else meta.get("max_workers", DEFAULT_MAX_WORKERS))
    tasks = load_tasks(cdir)
    # Pre-execution dedup across non-terminal tasks.
    queued_only = [t for t in tasks if t["status"] not in ("completed", "cancelled")]
    dedup_targets = [t for t in tasks if t["status"] not in ("completed", "cancelled")]
    deduplicate_tasks(dedup_targets)
    save_tasks(cdir, tasks)

    layers = topological_layers(tasks)
    by_id = {t["task_id"]: t for t in tasks}
    tracker = SimulationConcurrency()
    executed: list[str] = []
    skipped_blocked: list[str] = []
    custom_handlers = custom_handlers or {}
    layers_done = 0
    batch_t0 = time.monotonic()
    all_layer_spans: list[dict] = []

    for layer in layers:
        if max_layers is not None and layers_done >= max_layers:
            break
        # Ensure waiting tasks whose dependencies are already satisfied can run.
        pending: list[dict] = []
        for t in layer:
            if t["status"] in ("completed", "needs_review", "cancelled"):
                continue
            st = _dep_state(t, by_id)
            if st == "ready":
                pending.append(t)
            elif st == "blocked":
                transition_task(t, "blocked", note="前置依赖失败或被取消，任务阻塞", force=True)
                skipped_blocked.append(t["task_id"])
            else:
                skipped_blocked.append(t["task_id"])  # waiting on not-yet-finished dep; retried next pass
        save_tasks(cdir, tasks)
        if not pending:
            layers_done += 1
            continue

        for t in pending:
            transition_task(t, "running", force=True)
        save_tasks(cdir, tasks)
        layer_t0 = time.monotonic()

        def run_one(task_obj: dict) -> tuple[str, dict, float, float]:
            ts0 = time.monotonic()
            def call():
                if task_obj["task_type"] in custom_handlers:
                    res = custom_handlers[task_obj["task_type"]](task_obj, cdir)
                elif "*" in custom_handlers:
                    res = custom_handlers["*"](task_obj, cdir)
                else:
                    res = _local_handler(task_obj, cdir)
                if default_sleep and "sleep_seconds" not in (task_obj.get("inputs") or {}):
                    time.sleep(default_sleep)
                res.setdefault("execution_kind", "local_deterministic_simulation")
                # Worker writes ONLY its own result JSON file (atomic).
                res["_worker_result_path"] = task_obj["output_path"]
                _atomic_write_json(cdir / task_obj["output_path"], res)
                return res
            out = tracker.wrap(call)
            ts1 = time.monotonic()
            return task_obj["task_id"], out, ts0, ts1

        results: dict[str, dict] = {}
        with concurrent.futures.ThreadPoolExecutor(max_workers=min(workers, max(1, len(pending)))) as pool:
            futs = [pool.submit(run_one, t) for t in pending]
            for fut in concurrent.futures.as_completed(futs):
                tid, out, ts0, ts1 = fut.result()
                results[tid] = out
                all_layer_spans.append({"layer": layers_done, "task_id": tid, "start": round(ts0 - batch_t0, 4), "end": round(ts1 - batch_t0, 4)})

        # Main thread merges manifest and evidence collections sequentially.
        for t in pending:
            res = results[t["task_id"]]
            target_status = res.get("suggested_status", "completed")
            if target_status not in ("completed", "needs_review", "waiting_for_user", "blocked", "failed"):
                target_status = "completed"
            transition_task(t, target_status, force=True)
            summary = {k: v for k, v in res.items() if k not in ("candidate_claims", "candidate_relationships", "nine_layer_records", "archive_request_drafts")}
            t["result_summary"] = summary
            executed.append(t["task_id"])

            # Merge candidate evidence (only from explicit task inputs, never fabricated).
            claims = load_collection(cdir, "claims")
            rels = load_collection(cdir, "relationships")
            by_cid = {c.get("claim_id"): c for c in claims if c.get("claim_id")}
            by_rid = {r.get("relationship_id"): r for r in rels if r.get("relationship_id")}
            for c in res.get("candidate_claims") or []:
                if c.get("claim_id"):
                    by_cid.setdefault(c["claim_id"], c)
            for r in res.get("candidate_relationships") or []:
                if r.get("relationship_id"):
                    by_rid.setdefault(r["relationship_id"], r)
            save_collection(cdir, "claims", list(by_cid.values()), sync=False)
            save_collection(cdir, "relationships", list(by_rid.values()), sync=False)

            if t["role"] == "red_team_researcher" and res.get("red_team_reports"):
                idx_p = cdir / "agents" / "red-team" / "reports-index.json"
                existing_idx = json.loads(idx_p.read_text(encoding="utf-8")) if idx_p.is_file() else []
                merged_idx = {it["claim_id"]: it for it in existing_idx if isinstance(it, dict) and it.get("claim_id")}
                for entry in res["red_team_reports"]:
                    merged_idx[entry["claim_id"]] = entry
                idx_p.write_text(json.dumps(list(merged_idx.values()), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

            if t["role"] == "evidence_auditor" and "ratings" in res:
                ratings = {r["claim_id"]: r for r in res["ratings"]}
                cur_claims = load_collection(cdir, "claims")
                for c in cur_claims:
                    if c.get("claim_id") in ratings:
                        c["gps_status"] = ratings[c["claim_id"]]["status"]
                        c["independent_count"] = ratings[c["claim_id"]]["independent_count"]
                save_collection(cdir, "claims", cur_claims, sync=False)
                cur_rels = load_collection(cdir, "relationships")
                for r in cur_rels:
                    if r.get("relationship_id") in ratings:
                        r["gps_status"] = ratings[r["relationship_id"]]["status"]
                        r["independent_count"] = ratings[r["relationship_id"]]["independent_count"]
                save_collection(cdir, "relationships", cur_rels, sync=False)
                # Auto-draft proposals only if explicit patch proposals requested in brief/inputs.
                brief = _read_case_brief(cdir)
                for pc in (brief.get("proposed_patches") or []) + (t["inputs"].get("proposed_patches") or []):
                    ev_statuses = []
                    for cid in pc.get("claim_ids", []):
                        if cid in ratings:
                            ev_statuses.append(ratings[cid])
                    create_proposal(
                        cdir, pc["action"], payload=pc.get("payload", {}), reason=pc.get("reason", "研究审计自动起草（待人工审批）"),
                        evidence_packet={"ratings": ev_statuses, "claim_ids": pc.get("claim_ids", []), "source_ids": pc.get("source_ids", [])},
                        target_id=pc.get("target_id"), conflict_report=pc.get("conflict_report"),
                    )
        save_tasks(cdir, tasks)
        layers_done += 1
        save_checkpoint(cdir, label=f"after-layer-{layers_done}")

    # Compute overlapping task pairs as hard evidence of parallel execution.
    overlap_pairs = []
    for i in range(len(all_layer_spans)):
        for j in range(i + 1, len(all_layer_spans)):
            a, b = all_layer_spans[i], all_layer_spans[j]
            if a["layer"] == b["layer"] and min(a["end"], b["end"]) > max(a["start"], b["start"]) + 0.01:
                overlap_pairs.append((a["task_id"], b["task_id"]))

    update_research_state(
        cdir, phase="executed",
        summary=f"本轮执行 {len(executed)} 个任务，worker 并发上限 {workers}，观察峰值并发 {tracker.peak_active}。",
        next_actions=["人工审核待审任务与 Proposed Patch", "导出外部任务包或补充证据后恢复运行"],
        execution_mode="local_deterministic_simulation",
    )
    append_log(cdir, f"执行 DAG 批次：完成/推进 {len(executed)} 个任务，并发配置 {workers}，观测峰值 {tracker.peak_active}。")
    return {
        "executed_task_ids": executed,
        "blocked_or_waiting": skipped_blocked,
        "max_workers_configured": workers,
        "peak_active_workers": tracker.peak_active,
        "worker_threads_used": sorted(tracker.threads),
        "overlapping_task_pairs": overlap_pairs[:50],
        "parallelism_observed": bool(overlap_pairs),
        "synthetic_simulation": True,
        "execution_kind": "local_deterministic_simulation",
    }


def export_task_packages(case_dir: str | Path, task_ids: list[str] | None = None) -> dict[str, Any]:
    """Export portable task packages for real external executors; tasks stay queued."""
    cdir = Path(case_dir)
    meta = load_case_meta(cdir)
    roles = load_roles()
    tasks = load_tasks(cdir)
    exported = []
    for t in tasks:
        if t["status"] != "queued":
            continue
        if task_ids is not None and t["task_id"] not in task_ids:
            continue
        r = roles[t["role"]]
        pdir = cdir / "external_packages" / t["task_id"]
        pdir.mkdir(parents=True, exist_ok=True)
        pkg = {
            "package_version": "0.0.1",
            "case_id": meta["case_id"],
            "task_id": t["task_id"],
            "role": t["role"],
            "role_name": r["name"],
            "model_agnostic": True,
            "instructions": r["instructions"],
            "task_instructions": t["prompt_or_instructions"],
            "input_schema": r["input_schema"],
            "output_schema": r["output_schema"],
            "allowed_tools": t["allowed_tools"],
            "forbidden_actions": t["forbidden_actions"],
            "citation_requirements": r["citation_requirements"],
            "completion_conditions": r["completion_conditions"],
            "inputs": t["inputs"],
            "expected_return_envelope": {
                "task_id": t["task_id"],
                "executor_label": "【外部执行器名称】",
                "model_or_tool": "【实际模型或工具】",
                "executed_at": "【ISO8601 时间】",
                "execution_attestation": "【执行摘要/运行日志哈希等证明，不得留空】",
                "output": {k: "..." for k in r["output_schema"]["required"]},
                "claims": [],
                "relationships": [],
            },
        }
        (pdir / "package.json").write_text(json.dumps(pkg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (pdir / "PROMPT.md").write_text(
            f"# External Task Package {t['task_id']} ({t['role']})\n\n> synthetic-neutral prompt template; not evidence of execution.\n\n"
            f"## System Role Instructions\n\n{r['instructions']}\n\n## Task\n\n{t['prompt_or_instructions']}\n\n"
            f"## Forbidden Actions\n\n" + "\n".join(f"- {x}" for x in t["forbidden_actions"]) + "\n",
            encoding="utf-8",
        )
        # Honest state: stays queued, NOT running/completed.
        t["result_summary"] = {
            "external_package_exported": str((pdir / "package.json").relative_to(cdir)),
            "execution_status": "awaiting_external_executor",
            "note": "仅导出任务包，尚未在外部执行；保持 queued，绝不冒充并行完成。",
        }
        exported.append(t["task_id"])
    save_tasks(cdir, tasks)
    manifest = {
        "exported_at": utc_now(),
        "exported_task_ids": exported,
        "status": "awaiting_external_execution",
        "simulation_performed": False,
    }
    (cdir / "external_packages" / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    update_research_state(cdir, phase="external_packages_exported", summary=f"已导出 {len(exported)} 个外部任务包，全部保持 queued 等待真实执行回传。", next_actions=["外部执行后调用 ingest_external_result 回传结果"])
    return manifest


def ingest_external_result(case_dir: str | Path, task_id: str, envelope: dict[str, Any]) -> dict[str, Any]:
    """Validate and ingest a real external executor's result envelope."""
    cdir = Path(case_dir)
    tasks = load_tasks(cdir)
    target = next((t for t in tasks if t["task_id"] == task_id), None)
    if target is None:
        raise ValueError(f"unknown task_id {task_id}")
    if envelope.get("task_id") != task_id:
        raise ValueError("envelope task_id does not match target task")
    for k in ("executor_label", "execution_attestation"):
        if not isinstance(envelope.get(k), str) or not envelope[k].strip():
            raise ValueError(f"envelope missing non-empty provenance field: {k}")
    out = envelope.get("output")
    if not isinstance(out, dict):
        raise ValueError("envelope.output must be an object")
    roles = load_roles()
    required = roles[target["role"]]["output_schema"]["required"]
    missing = [k for k in required if k not in out]
    if missing:
        raise ValueError(f"external output missing required schema fields: {missing}")

    out_file = {
        **out,
        "execution_kind": "external_task_package",
        "executor_label": envelope["executor_label"],
        "model_or_tool": envelope.get("model_or_tool"),
        "executed_at": envelope.get("executed_at"),
        "execution_attestation": envelope["execution_attestation"],
        "task_id": task_id,
    }
    _atomic_write_json(cdir / target["output_path"], out_file)
    transition_task(target, "needs_review", force=True)
    target["result_summary"] = {
        "execution_kind": "external_task_package",
        "executor_label": envelope["executor_label"],
        "summary": f"已接收外部执行器回传结果并通过 Schema 校验，等待 Evidence Auditor 与人工复核（不直接置 Verified）",
    }
    # External submitted claims are appended as unrated candidates — never trusted as Proven by assertion.
    if envelope.get("claims"):
        claims = {c.get("claim_id"): c for c in load_collection(cdir, "claims") if c.get("claim_id")}
        for c in envelope["claims"]:
            if c.get("claim_id"):
                c = dict(c)
                c["gps_status"] = "unrated"  # must pass Evidence Auditor
                claims[c["claim_id"]] = c
        save_collection(cdir, "claims", list(claims.values()), sync=False)
    save_tasks(cdir, tasks)
    return target

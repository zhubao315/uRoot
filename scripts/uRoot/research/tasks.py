"""Research task schema, lifecycle transitions, DAG and query deduplication."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
from typing import Any

from .constants import (
    ALLOWED_TRANSITIONS,
    DEFAULT_MAX_WORKERS,
    ROLES,
    TASK_FIELDS,
    TASK_STATUSES,
    TASK_STATUS_DISPLAY,
)


class TaskValidationError(ValueError):
    pass


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def query_signature(case_id: str, role: str, task_type: str, query: Any, scope: Any = None) -> str:
    """Canonical query signature for deduplication (normalizes whitespace/case)."""
    def norm(v: Any) -> Any:
        if isinstance(v, str):
            return " ".join(v.casefold().split())
        if isinstance(v, dict):
            return {k: norm(v[k]) for k in sorted(v)}
        if isinstance(v, list):
            return sorted((json.dumps(norm(x), ensure_ascii=False, sort_keys=True) for x in v))
        return v

    payload = {"case_id": case_id, "role": role, "task_type": task_type, "query": norm(query), "scope": norm(scope)}
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:24]


def make_task(
    task_id: str,
    case_id: str,
    title: str,
    *,
    role: str,
    task_type: str,
    objective: str = "",
    depends_on: list[str] | None = None,
    priority: int = 5,
    prompt_or_instructions: str = "",
    inputs: dict[str, Any] | None = None,
    expected_outputs: list[str] | None = None,
    allowed_tools: list[str] | None = None,
    forbidden_actions: list[str] | None = None,
    query: Any = None,
    scope: Any = None,
    output_path: str = "",
    assigned_model: str | None = None,
    max_attempts: int = 2,
    now: str | None = None,
) -> dict[str, Any]:
    if role not in ROLES:
        raise TaskValidationError(f"unknown role {role!r}")
    ts = now or utc_now()
    inp = dict(inputs or {})
    sig = query_signature(case_id, role, task_type, query if query is not None else inp, scope if scope is not None else task_type)
    t = {
        "task_id": str(task_id),
        "case_id": str(case_id),
        "title": str(title),
        "objective": objective or str(title),
        "role": role,
        "task_type": task_type,
        "status": "queued",
        "priority": int(priority),
        "depends_on": list(depends_on or []),
        "assigned_model": assigned_model,
        "prompt_or_instructions": prompt_or_instructions,
        "inputs": inp,
        "expected_outputs": list(expected_outputs or ["task_result_json"]),
        "allowed_tools": list(allowed_tools or []),
        "forbidden_actions": list(forbidden_actions or ["modify_master_vault_without_approved_patch"]),
        "query_signature": sig,
        "output_path": output_path or f"agents/research-results/{task_id}.json",
        "attempt": 0,
        "max_attempts": int(max_attempts),
        "created_at": ts,
        "updated_at": ts,
        "started_at": None,
        "finished_at": None,
        "result_summary": None,
        "error": None,
    }
    validate_task(t)
    return t


def validate_task(task: dict[str, Any]) -> None:
    if not isinstance(task, dict):
        raise TaskValidationError("task must be a dict")
    keys = set(task.keys())
    missing = set(TASK_FIELDS) - keys
    extra = keys - set(TASK_FIELDS)
    if missing or extra:
        raise TaskValidationError(f"task {task.get('task_id')}: missing={sorted(missing)} extra={sorted(extra)} (must be exact 25 fields)")
    if task["status"] not in TASK_STATUSES:
        raise TaskValidationError(f"invalid task status {task['status']!r}")
    if task["role"] not in ROLES:
        raise TaskValidationError(f"invalid task role {task['role']!r}")
    if not isinstance(task["depends_on"], list):
        raise TaskValidationError("depends_on must be a list")


def display_status(task: dict[str, Any]) -> str:
    return TASK_STATUS_DISPLAY[task["status"]]


def transition_task(task: dict[str, Any], new_status: str, *, note: str | None = None, force: bool = False) -> dict[str, Any]:
    if new_status not in TASK_STATUSES:
        raise TaskValidationError(f"invalid target status {new_status!r}")
    cur = task["status"]
    if not force and new_status not in ALLOWED_TRANSITIONS.get(cur, set()):
        raise TaskValidationError(f"illegal transition {cur} -> {new_status} for {task['task_id']}")
    now = utc_now()
    task["status"] = new_status
    task["updated_at"] = now
    if new_status == "running":
        task["started_at"] = task.get("started_at") or now
        task["attempt"] = int(task.get("attempt") or 0) + 1
        task["finished_at"] = None
    if new_status in ("completed", "needs_review", "failed", "cancelled", "blocked"):
        task["finished_at"] = now
    if note is not None:
        summary = task.get("result_summary")
        if not isinstance(summary, dict):
            summary = {"previous": summary} if summary else {}
            task["result_summary"] = summary
        task["result_summary"]["note"] = note
    validate_task(task)
    return task


def topological_layers(tasks: list[dict[str, Any]]) -> list[list[dict[str, Any]]]:
    """Kahn layering: layer 0 has no unsatisfied prerequisites, etc. Raises on cycles."""
    by_id = {t["task_id"]: t for t in tasks}
    deps = {tid: {d for d in t.get("depends_on", []) if d != tid} for tid, t in by_id.items()}
    # Self-loop is a cycle.
    for tid, t in by_id.items():
        if tid in (t.get("depends_on") or []):
            raise ValueError(f"DAG cycle detected involving self-dependency: {tid}")
    missing = {d for ds in deps.values() for d in ds if d not in by_id}
    if missing:
        raise ValueError(f"unknown task dependencies: {sorted(missing)}")
    layers: list[list[dict[str, Any]]] = []
    done: set[str] = set()
    remaining = set(by_id)
    while remaining:
        ready = sorted(tid for tid in remaining if deps[tid] <= done)
        if not ready:
            raise ValueError(f"DAG cycle detected among tasks: {sorted(remaining)}")
        layers.append([by_id[tid] for tid in ready])
        done.update(ready)
        remaining.difference_update(ready)
    return layers


def deduplicate_tasks(tasks: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Return (kept_or_updated_tasks, duplicates_cancelled_with_pointer)."""
    seen: dict[str, str] = {}
    duplicates: list[dict[str, Any]] = []
    for t in tasks:
        if t["status"] == "cancelled":
            continue
        sig = t["query_signature"]
        if sig in seen:
            t["status"] = "cancelled"
            t["finished_at"] = utc_now()
            t["updated_at"] = t["finished_at"]
            prev = t.get("result_summary") if isinstance(t.get("result_summary"), dict) else {}
            prev["deduplicated_from"] = seen[sig]
            t["result_summary"] = prev
            duplicates.append(t)
        else:
            seen[sig] = t["task_id"]
    return tasks, duplicates


def clamp_workers(n: int | None) -> int:
    if n is None:
        return DEFAULT_MAX_WORKERS
    return max(1, int(n))

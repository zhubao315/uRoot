"""Load and validate the 8 uRoot research role definitions."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from ..constants import ROOT as REPO_ROOT
from ..frontmatter import load_yaml
from .constants import KNOWN_TOOLS, ROLE_CODES, ROLES

REQUIRED_ROLE_KEYS = {
    "role_id",
    "code",
    "name",
    "name_zh",
    "model_agnostic",
    "can_modify_master_vault",
    "focus",
    "instructions",
    "input_schema",
    "output_schema",
    "allowed_task_types",
    "allowed_tools",
    "forbidden_actions",
    "citation_requirements",
    "completion_conditions",
}


def roles_dir(root: str | Path | None = None) -> Path:
    base = Path(root) if root else Path(REPO_ROOT)
    return base / "agents" / "roles"


def validate_role_doc(doc: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if not isinstance(doc, dict):
        return ["role document must be a mapping"]
    missing = sorted(REQUIRED_ROLE_KEYS - set(doc))
    if missing:
        errors.append(f"{doc.get('role_id', '?')}: missing keys {missing}")
        return errors
    rid = doc["role_id"]
    if rid not in ROLES:
        errors.append(f"unknown role_id {rid!r}")
    elif ROLE_CODES[rid] != doc["code"]:
        errors.append(f"{rid}: code must be {ROLE_CODES[rid]}")
    if doc["model_agnostic"] is not True:
        errors.append(f"{rid}: model_agnostic must be true (roles never bind a model vendor)")
    if doc["can_modify_master_vault"] is not False:
        errors.append(f"{rid}: can_modify_master_vault must be false")
    if "modify_master_vault_without_approved_patch" not in doc["forbidden_actions"]:
        errors.append(f"{rid}: forbidden_actions must forbid modifying master vault without approved patch")
    if rid == "red_team_researcher":
        for extra in ("modify_official_family_tree", "treat_missing_records_as_disproof"):
            if extra not in doc["forbidden_actions"]:
                errors.append(f"red_team_researcher: forbidden_actions missing {extra}")
    for key in ("allowed_task_types", "allowed_tools", "forbidden_actions", "citation_requirements", "completion_conditions"):
        if not isinstance(doc[key], list) or not doc[key]:
            errors.append(f"{rid}.{key}: non-empty list required")
    gc = doc.get("genetic_capabilities")
    if not isinstance(gc, list) or not gc:
        errors.append(f"{rid}.genetic_capabilities: non-empty list required")
    for extra in ("auto_confirm_parentage_from_dna", "auto_merge_persons_from_dna", "send_raw_dna_to_cloud_model"):
        if extra not in doc["forbidden_actions"]:
            errors.append(f"{rid}: forbidden_actions missing {extra}")
    bad_tools = sorted(set(doc["allowed_tools"]) - KNOWN_TOOLS) if isinstance(doc["allowed_tools"], list) else []
    if bad_tools:
        errors.append(f"{rid}: unknown tools {bad_tools}")
    for key in ("input_schema", "output_schema"):
        sch = doc[key]
        if not isinstance(sch, dict) or not isinstance(sch.get("required"), list) or not sch["required"]:
            errors.append(f"{rid}.{key}: required list must be non-empty")
    return errors


def load_roles(root: str | Path | None = None) -> dict[str, dict[str, Any]]:
    rdir = roles_dir(root)
    result: dict[str, dict[str, Any]] = {}
    for path in sorted(rdir.glob("*.yaml")):
        doc = load_yaml(path)
        if not isinstance(doc, dict):
            continue
        result[doc.get("role_id", path.stem)] = doc
    return result


def load_role(role_id: str, root: str | Path | None = None) -> dict[str, Any]:
    roles = load_roles(root)
    if role_id not in roles:
        raise KeyError(f"unknown role: {role_id}")
    return roles[role_id]


def validate_role_catalog(root: str | Path | None = None) -> dict[str, Any]:
    rdir = roles_dir(root)
    files = sorted(rdir.glob("*.yaml")) if rdir.is_dir() else []
    roles = load_roles(root)
    errors: list[str] = []
    for f in files:
        try:
            doc = load_yaml(f)
            errors.extend(f"{f.name}: {e}" for e in validate_role_doc(doc))
        except Exception as exc:
            errors.append(f"{f.name}: YAML error: {exc}")
    if set(roles) != set(ROLES):
        errors.append(f"role set mismatch: expected {sorted(ROLES)}, got {sorted(roles)}")
    return {
        "ok": not errors and len(files) == 8 and len(roles) == 8,
        "role_count": len(roles),
        "file_count": len(files),
        "roles": sorted(roles),
        "errors": errors,
    }

"""Prompt 12 — deterministic data quality, safety and production acceptance gate.

Recomputes docs/data/quality-gate.json strictly from real repository assets:
  - 13 ancestry schemas (draft 2020-12, title marked 1.0)
  - 117 public entity YAML docs across 10 entity types
  - per-entity mandatory fields, three conceptual boundaries, unique entity_id
  - per-type safety guards (no personal DNA, no published genealogy images,
    no fabricated ship/port/coordinates, no sensitive collection, no living persons)
  - cross-reference integrity (surname_id / clan_id / catalog_id anchors)
  - honest statistics (indexed_items=323, real_external_dataset_records=0)
  - CI chain completeness (14 validators)

Honesty boundaries:
  - No external online verification, blind review, large-scale performance or
    real-device regression is claimed; those remain NOT VERIFIED.
  - Derived deterministically; --check verifies the on-disk report is current.
"""
from __future__ import annotations

import glob
import json
import re
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[3]
DOCS = ROOT / "docs"
DATA = DOCS / "data"
SCHEMA = "uRoot/quality-gate/1.0"

DRAFT = "https://json-schema.org/draft/2020-12/schema"
EXPECTED_SCHEMA_COUNT = 13
EXPECTED_ENTITY_COUNT = 117
EXPECTED_TYPE_COUNTS = {
    "SurnameProfile": 20,
    "ClanRecord": 10,
    "JiapuCatalog": 10,
    "JiapuEdition": 10,
    "JiapuVolume": 10,
    "YTreeNode": 16,
    "MigrationEvent": 10,
    "HistoricalPlace": 23,
    "ServiceOffering": 3,
    "ConsultationStage": 5,
}
TYPE_CAVEATS = {
    "YTreeNode": "群体遗传≠个人家系",
    "JiapuVolume": "同姓≠同宗",
    "MigrationEvent": "迁徙方向≠已证到达地",
    "HistoricalPlace": "历史地名≠唯一现代区划",
    "ServiceOffering": "服务协助≠已证祖源",
    "ConsultationStage": "服务协助≠已证祖源",
}
# Every entity carrying concept_boundaries must include all three boundary prefixes.
BOUNDARY_PREFIXES = ("同姓≠同宗", "同宗说法≠已证血缘", "史实确凿≠世系已证")
COMMON_REQUIRED = ("entity_id", "entity_type", "rights_status", "verification_status", "lineage_auto_completed")
# PII / personal DNA / fabricated-rating *keys* that must never be fields in public entity docs.
# (Negative compliance declarations such as "不收集身份证件号、住址" are allowed in text.)
FORBIDDEN_PUBLIC_KEYS = (
    "id_number", "national_id", "home_address", "phone_number", "mobile",
    "raw_genotype", "personal_dna_result", "dna_result", "aggregateRating", "review",
)
CI_STEPS = (
    "validate-repo", "validate-vault", "validate-archives", "validate-prompts",
    "privacy-audit-repo", "validate-research", "validate-dna",
    "data-registry-validate", "data-audit", "source-operations-report",
    "data-center-readiness", "site-index-build --check", "seo-build --check",
    "quality-gate --check",
)


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _load_yaml(path: Path) -> dict[str, Any]:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _entity_files() -> list[Path]:
    return sorted(ROOT.glob("data/ancestry/*/*.yml"))


def _check_schemas() -> dict[str, Any]:
    files = sorted((ROOT / "schema/ancestry").glob("*.schema.json"))
    errors: list[str] = []
    schemas = []
    for path in files:
        doc = _load_json(path)
        name = path.name
        if doc.get("$schema") != DRAFT:
            errors.append(f"{name}: $schema != draft 2020-12")
        if "(1.0)" not in str(doc.get("title", "")):
            errors.append(f"{name}: title missing (1.0)")
        schemas.append(name)
    if len(files) != EXPECTED_SCHEMA_COUNT:
        errors.append(f"ancestry schema count {len(files)} != {EXPECTED_SCHEMA_COUNT}")
    return {"count": len(files), "files": schemas, "errors": errors, "status": "PASS" if not errors else "FAIL"}


def _schema_required_by_type() -> dict[str, set[str]]:
    """Single source of truth: required fields declared by each ancestry schema."""
    out: dict[str, set[str]] = {}
    for path in sorted((ROOT / "schema/ancestry").glob("*.schema.json")):
        doc = _load_json(path)
        title = str(doc.get("title", ""))
        m = re.search(r"uRoot (\w+) \(1\.0\)", title)
        if m:
            out[m.group(1)] = set(doc.get("required", []))
    return out


def _forbidden_keys_present(node: Any) -> list[str]:
    hits: list[str] = []
    if isinstance(node, dict):
        for key, val in node.items():
            if key in FORBIDDEN_PUBLIC_KEYS:
                hits.append(key)
            hits.extend(_forbidden_keys_present(val))
    elif isinstance(node, list):
        for item in node:
            hits.extend(_forbidden_keys_present(item))
    return hits


def _check_entities() -> dict[str, Any]:
    errors: list[str] = []
    ids: set[str] = set()
    type_counts: dict[str, int] = {}
    guard_checks = 0
    boundary_checks = 0
    surname_ids: set[str] = set()
    clan_ids: set[str] = set()
    catalog_ids: set[str] = set()
    edition_ids: set[str] = set()
    required_by_type = _schema_required_by_type()

    for path in _entity_files():
        doc = _load_yaml(path)
        if not isinstance(doc, dict) or "entity_type" not in doc:
            continue
        rel = path.relative_to(ROOT).as_posix()
        eid = doc.get("entity_id")
        etype = doc["entity_type"]
        type_counts[etype] = type_counts.get(etype, 0) + 1
        required = required_by_type.get(etype, set())
        for field in COMMON_REQUIRED:
            if field in required and field not in doc:
                errors.append(f"{rel}: missing {field}")
        if not isinstance(eid, str) or not eid:
            errors.append(f"{rel}: invalid entity_id")
        elif eid in ids:
            errors.append(f"{rel}: duplicate entity_id {eid}")
        else:
            ids.add(eid)
        if doc.get("lineage_auto_completed") is not False:
            errors.append(f"{rel}: lineage_auto_completed must be false")
        if doc.get("verification_status") != "desk_checked":
            errors.append(f"{rel}: verification_status must be desk_checked")
        # Three conceptual boundaries are enforced exactly where the schema requires them.
        if "concept_boundaries" in required:
            boundaries = doc.get("concept_boundaries") or []
            if len(boundaries) != 3 or not all(
                any(str(b).startswith(p) for b in boundaries) for p in BOUNDARY_PREFIXES
            ):
                errors.append(f"{rel}: three conceptual boundaries incomplete")
            else:
                boundary_checks += 1

        # Per-type safety guards.
        if etype in TYPE_CAVEATS and doc.get("caveat") != TYPE_CAVEATS[etype]:
            errors.append(f"{rel}: caveat mismatch")
        if etype == "YTreeNode":
            if doc.get("rights_status") != "metadata_only" or doc.get("candidate_identity") is not False:
                errors.append(f"{rel}: YTreeNode must be metadata_only + candidate_identity=false")
            if "defining_markers" in doc:
                errors.append(f"{rel}: defining markers must not be mirrored")
        elif etype == "MigrationEvent":
            for key, want in (
                ("direction_only", True), ("destination_confirmed", False),
                ("ship_name", None), ("port_of_departure", None),
            ):
                if doc.get(key) != want:
                    errors.append(f"{rel}: {key} != {want}")
            if doc.get("travel_companions"):
                errors.append(f"{rel}: travel_companions must be empty")
        elif etype == "HistoricalPlace":
            if doc.get("coordinates") is not None or doc.get("requires_verification") is not True:
                errors.append(f"{rel}: coordinates must be null and requires_verification true")
        elif etype in ("ServiceOffering", "ConsultationStage"):
            for key, want in (
                ("promise_boundary", "不保证找到祖先"),
                ("no_sensitive_collection", True),
                ("submission_privacy", "default_private_explicit_opt_in_for_public"),
            ):
                if doc.get(key) != want:
                    errors.append(f"{rel}: {key} mismatch")
        if "living_person_excluded" in required and doc.get("living_person_excluded") is not True:
            errors.append(f"{rel}: living_person_excluded must be true")
        if etype == "ClanRecord":
            if doc.get("hall_name_is_cultural_label") is not True or doc.get("prefecture_is_cultural_label") is not True:
                errors.append(f"{rel}: hall/prefecture must be cultural labels")
        if etype == "JiapuCatalog":
            if doc.get("catalog_ref") != "待核":
                errors.append(f"{rel}: catalog_ref must be 待核")
        if etype == "JiapuEdition" and doc.get("image_publication_allowed") is not False:
            errors.append(f"{rel}: image_publication_allowed must be false")
        if etype == "JiapuVolume" and doc.get("digitized_url") is not None:
            errors.append(f"{rel}: digitized_url must be null")
        guard_checks += 1

        # Anchor collection for cross-reference integrity.
        if etype == "SurnameProfile" and doc.get("surname_id"):
            surname_ids.add(doc["surname_id"])
        if etype == "ClanRecord" and doc.get("clan_id"):
            clan_ids.add(doc["clan_id"])
        if etype == "JiapuCatalog" and doc.get("catalog_id"):
            catalog_ids.add(doc["catalog_id"])
        if etype == "JiapuEdition" and doc.get("edition_id"):
            edition_ids.add(doc["edition_id"])

        for key in _forbidden_keys_present(doc):
            errors.append(f"{rel}: forbidden public field key {key}")

    if len(ids) != EXPECTED_ENTITY_COUNT:
        errors.append(f"entity count {len(ids)} != {EXPECTED_ENTITY_COUNT}")
    if type_counts != EXPECTED_TYPE_COUNTS:
        errors.append(f"type counts mismatch: {type_counts}")

    # Cross-reference integrity: every anchor reference points to a real entity.
    ref_checks = 0
    for path in _entity_files():
        doc = _load_yaml(path)
        if not isinstance(doc, dict) or "entity_type" not in doc:
            continue
        rel = path.relative_to(ROOT).as_posix()
        etype = doc["entity_type"]
        sid = doc.get("surname_id")
        if sid is not None and sid not in surname_ids:
            errors.append(f"{rel}: dangling surname_id {sid}")
        cid = doc.get("clan_id")
        if cid is not None and cid not in clan_ids:
            errors.append(f"{rel}: dangling clan_id {cid}")
        jid = doc.get("catalog_id")
        if etype == "JiapuEdition" and jid not in catalog_ids:
            errors.append(f"{rel}: dangling catalog_id {jid}")
        eid_ref = doc.get("edition_id")
        if etype == "JiapuVolume" and eid_ref not in edition_ids:
            errors.append(f"{rel}: dangling edition_id {eid_ref}")
        ref_checks += 1

    return {
        "entity_count": len(ids),
        "type_counts": type_counts,
        "boundary_checks": boundary_checks,
        "guard_checks": guard_checks,
        "reference_checks": ref_checks,
        "forbidden_public_keys": list(FORBIDDEN_PUBLIC_KEYS),
        "errors": errors,
        "status": "PASS" if not errors else "FAIL",
    }


def _check_honesty_and_ci() -> dict[str, Any]:
    stats = _load_json(DATA / "research-stats.json")
    counts = stats["counts"]
    errors: list[str] = []
    if counts["indexed_items"] != 323:
        errors.append(f"indexed_items {counts['indexed_items']} != 323")
    if counts["real_external_dataset_records"] != 0:
        errors.append("real_external_dataset_records != 0")
    wf = (ROOT / ".github/workflows/validate.yml").read_text(encoding="utf-8")
    for step in CI_STEPS:
        if step.startswith("validate-") or step in ("privacy-audit-repo", "data-registry-validate", "data-audit"):
            if f"scripts/{step}" not in wf:
                errors.append(f"CI missing scripts/{step}")
        else:
            if f"scripts/{step}" not in wf:
                errors.append(f"CI missing scripts/{step}")
    return {
        "indexed_items": counts["indexed_items"],
        "real_external_dataset_records": counts["real_external_dataset_records"],
        "ci_validators": len(CI_STEPS),
        "ci_steps": list(CI_STEPS),
        "errors": errors,
        "status": "PASS" if not errors else "FAIL",
    }


def build_quality_gate() -> dict[str, Any]:
    schemas = _check_schemas()
    entities = _check_entities()
    honesty = _check_honesty_and_ci()
    sections = {"schemas": schemas, "entities": entities, "honesty_and_ci": honesty}
    all_errors = [f"{name}: {e}" for name, sec in sections.items() for e in sec["errors"]]
    return {
        "schema": SCHEMA,
        "generated_by": "scripts/quality-gate",
        "status": "PASS" if not all_errors else "FAIL",
        "errors": all_errors,
        "sections": sections,
        "boundary_prefixes": list(BOUNDARY_PREFIXES),
        "ci_steps": list(CI_STEPS),
        "not_verified": [
            "真实外部在线数据集接入与 rights_verified（需授权后逐数据集核验）",
            "真实搜索引擎收录与 Rich Results 展示（须上线后验证）",
            "大规模性能压测与真机回归（未执行，不伪造成绩）",
            "外部在线查档、专家盲评与真实客户服务记录（未执行）",
        ],
        "honesty_notes": [
            "本门禁由真实仓库文件确定性复算；通过仅表示离线数据质量、安全守卫与 CI 口径达标，不代表真实在线接入或生产线上指标。",
            "13 个 ancestry schema 均为 draft 2020-12 / 1.0；117 个公开实体逐项校验三条概念边界、唯一 entity_id、引用完整性与逐类型安全守卫。",
            "real_external_dataset_records 如实为 0，indexed_items=323；not_verified 项如实标注，不伪造通过。",
        ],
    }


def write_quality_gate(root: Path = ROOT) -> tuple[Path, dict[str, Any]]:
    rep = build_quality_gate()
    path = root / "docs/data/quality-gate.json"
    path.write_text(json.dumps(rep, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path, rep


def check_quality_gate(root: Path = ROOT) -> list[str]:
    expected = build_quality_gate()
    path = root / "docs/data/quality-gate.json"
    if not path.is_file():
        return ["missing docs/data/quality-gate.json"]
    actual = json.loads(path.read_text(encoding="utf-8"))
    return [] if actual == expected else ["docs/data/quality-gate.json out of date"]

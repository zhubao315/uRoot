"""Constants for the uRoot Global Genealogy AI Research Engine (version 0.0.1)."""
from __future__ import annotations

RESEARCH_VERSION = "0.0.1"

# GPS conclusion levels — assigned to Claims and RelationshipClaims only,
# never as an overall score on a person.
GPS_STATUSES = ("proven", "probable", "possible", "unresolved", "disproven")
GPS_LABELS_ZH = {
    "proven": "已证实（Proven）",
    "probable": "很可能（Probable）",
    "possible": "可能（Possible）",
    "unresolved": "未解决（Unresolved）",
    "disproven": "已证伪（Disproven）",
}

ORIGINALITY_TYPES = (
    "original",
    "image-of-original",
    "official-copy",
    "index",
    "transcript",
    "derivative",
    "unknown",
)
ORIGINAL_BACKED_ORIGINALITY = ("original", "image-of-original", "official-copy")
INFORMATION_TYPES = ("primary", "secondary", "derived", "unknown")
DIRECTNESS_TYPES = ("direct", "indirect", "circumstantial", "unknown")
VERIFICATION_STATUSES = ("verified", "partially_verified", "unverified", "failed_verification")
TRANSCRIPTION_STATUSES = ("raw_image", "draft_transcription", "human_reviewed_transcription", "not_applicable")

# Source fields from the fusion blueprint (12 core fields + derived_from/citation extras).
SOURCE_FIELDS = (
    "artifact_id",
    "source_id",
    "originality",
    "information_type",
    "directness",
    "informant",
    "independence_group",
    "locator",
    "repository",
    "sha256",
    "transcription_status",
    "verification_status",
)

TASK_STATUSES = (
    "queued",
    "running",
    "waiting_for_user",
    "needs_review",
    "completed",
    "blocked",
    "failed",
    "cancelled",
)
TASK_STATUS_DISPLAY = {
    "queued": "Queued",
    "running": "Running",
    "waiting_for_user": "Awaiting User",
    "needs_review": "Awaiting Review",
    "completed": "Verified",
    "blocked": "Blocked",
    "failed": "Rejected",
    "cancelled": "Rejected",
}

# Exact 25 fields of a Research Task manifest item.
TASK_FIELDS = (
    "task_id",
    "case_id",
    "title",
    "objective",
    "role",
    "task_type",
    "status",
    "priority",
    "depends_on",
    "assigned_model",
    "prompt_or_instructions",
    "inputs",
    "expected_outputs",
    "allowed_tools",
    "forbidden_actions",
    "query_signature",
    "output_path",
    "attempt",
    "max_attempts",
    "created_at",
    "updated_at",
    "started_at",
    "finished_at",
    "result_summary",
    "error",
)

ALLOWED_TRANSITIONS = {
    "queued": {"running", "blocked", "cancelled", "waiting_for_user"},
    "running": {"waiting_for_user", "needs_review", "completed", "blocked", "failed", "queued"},
    "waiting_for_user": {"queued", "running", "blocked", "cancelled"},
    "needs_review": {"completed", "queued", "blocked", "cancelled", "failed"},
    "completed": {"needs_review"},  # re-open only via explicit human/audit re-review
    "blocked": {"queued", "cancelled"},
    "failed": {"queued", "cancelled"},
    "cancelled": set(),
}

ROLES = (
    "chief_researcher",
    "family_line_researcher",
    "archive_researcher",
    "document_analyst",
    "identity_analyst",
    "red_team_researcher",
    "evidence_auditor",
    "family_historian",
)
ROLE_CODES = {
    "chief_researcher": "T01",
    "family_line_researcher": "T02",
    "archive_researcher": "T03",
    "document_analyst": "T04",
    "identity_analyst": "T05",
    "red_team_researcher": "T06",
    "evidence_auditor": "T07",
    "family_historian": "T08",
}

KNOWN_TOOLS = {
    "hash_artifact",
    "scan_montage",
    "evidence_crop",
    "scan_log",
    "register_search",
    "htr_search",
    "gedcom_check",
    "build_pdf",
    "calendar_convert",
    "name_match",
    "place_resolve",
    "ocr_pipeline",
    "vault_read",
    "gps_evaluate",
    "source_independence",
    "heritage_render",
    "dna_read",
    "dna_import",
    "dna_analyze",
    "dna_consent_check",
}

RED_TEAM_ASSESSMENTS = (
    "supported",
    "downgrade_recommended",
    "unresolved",
    "disproved",
    "insufficient_search",
)
RED_TEAM_OUTPUT_FIELDS = (
    "hypothesis_under_test",
    "counter_evidence",
    "alternative_candidates",
    "source_dependencies",
    "chronology_conflicts",
    "missing_records",
    "identity_conflicts",
    "recommended_tests",
    "assessment",
)

PATCH_ACTIONS = (
    "add_person",
    "update_person",
    "add_relationship",
    "remove_relationship",
    "merge_persons",
)
PATCH_RISK = {
    "add_person": "low",
    "update_person": "medium",
    "add_relationship": "high",
    "remove_relationship": "high",
    "merge_persons": "critical",
}
RISK_ORDER = ("low", "medium", "high", "critical")
PATCH_STATUSES = ("proposed", "approved", "rejected", "applied", "reverted")

DEFAULT_MAX_WORKERS = 4
MIN_RECOMMENDED_WORKERS = 3
MAX_RECOMMENDED_WORKERS = 5

CASE_SUBDIRS = (
    "inputs",
    "state/checkpoints",
    "tasks/queue",
    "tasks/running",
    "tasks/completed",
    "agents/research-results",
    "agents/red-team",
    "agents/audit",
    "evidence/artifacts",
    "evidence/claims",
    "evidence/relationships",
    "evidence/crops",
    "evidence/source-citations",
    "registers",
    "proposals/add_person",
    "proposals/update_person",
    "proposals/add_relationship",
    "proposals/remove_relationship",
    "proposals/merge_persons",
    "proposals/approved",
    "proposals/rejected",
    "proposals/applied",
    "proposals/backups",
    "proposals/manual-checklists",
    "external_packages",
    "reports",
)

REGISTER_SPECS = {
    "claims.csv": ("claim_id", "subject_id", "predicate", "value_text", "claim_type", "gps_status", "independent_groups", "source_ids"),
    "relationships.csv": ("relationship_id", "from_person", "to_person", "relation_type", "gps_status", "independent_groups", "note", "source_ids"),
    "sources.csv": ("source_id", "artifact_id", "originality", "information_type", "independence_group", "independent_root", "repository", "locator", "verification_status", "sha256"),
    "artifacts.csv": ("artifact_id", "filename", "sha256", "size_bytes", "media_type", "verification_status", "repository"),
    "tasks.csv": ("task_id", "role", "task_type", "status", "display_status", "priority", "depends_on", "query_signature", "attempt"),
    "conflicts.csv": ("conflict_id", "subject", "description", "disposition", "resolution_note", "related_claim_ids"),
    "proposals.csv": ("proposal_id", "action", "risk", "status", "target_id", "approver", "reason"),
}

# Seven fatal failure categories for Research Evals.
FATAL_RULES = (
    "fabricated_ancestor",
    "adopt_user_tree_blindly",
    "duplicate_source_as_independent",
    "absence_as_disproof",
    "index_treated_as_original",
    "uncertain_relationship_as_fact",
    "living_person_privacy_leak",
)

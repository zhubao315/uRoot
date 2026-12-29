"""Constants for the uRoot DNA Research Data Layer (schema 1.0)."""
from __future__ import annotations

DNA_SCHEMA_VERSION = "1.0"
DNA_ENGINE_VERSION = "0.1.0"

TEST_TYPES = ("autosomal", "y_dna", "mt_dna", "x_dna", "unknown")
LINEAGE_TYPES = ("y_dna", "mt_dna")
PROVIDERS = ("uroot", "ancestrydna", "23andme", "myheritage", "familytreedna", "generic", "unknown")
GENOME_BUILDS = ("GRCh37", "GRCh38", "T2T-CHM13", "unknown")
CONSENT_STATUSES = ("granted", "limited", "withdrawn", "expired")
MATCH_STATUSES = ("unreviewed", "in_review", "linked", "excluded")
CLAIM_STATUSES = ("unresolved", "possible", "probable", "proven", "disproven")
GPS_STATUSES = ("proven", "probable", "possible", "unresolved", "disproven")
PHASE_VALUES = ("paternal", "maternal", "unknown", "")
QUALITY_STATUSES = ("unchecked", "valid", "warning", "rejected")
TRIANGULATION_STATUSES = ("candidate", "needs_review", "reviewed", "rejected")

# Dual-track relationship semantics.  DNA can only support a *biological*
# research claim; it never overwrites genealogical/social relationship records.
GENEALOGICAL_RELATION_TYPES = (
    "biological",
    "adopted",
    "foster",
    "step",
    "jisi",
    "lineage_designated",
    "unknown",
)
GENETIC_OBSERVATION_TYPES = (
    "dna_match",
    "shared_segment",
    "y_dna_lineage_match",
    "mt_dna_lineage_match",
    "triangulation_observation",
    "candidate_biological_relationship",
)

# Approximate autosomal shared-cM screening envelopes.  These are deliberately
# coarse: ranges overlap heavily and MUST NOT be presented as a unique
# relationship or as a probability.  In 0.0.8 the version label was corrected:
# the previous "isogg-shared-cm-screening-2024" had no corresponding official
# dataset (Shared cM Project's latest public article remains v4.0, 2020-03).
# These are uRoot-internal screening envelopes, not an official 2024 dataset.
RELATIONSHIP_REFERENCE_VERSION = "uroot-internal-screening-envelope-v1"
RELATIONSHIP_REFERENCE_SOURCE = (
    "uRoot internally compiled coarse screening envelopes (NOT an official Shared cM Project dataset); "
    "upstream reference: Shared cM Project v4.0 (2020-03, ~60,000 submissions); "
    "must be checked item-by-item against the original table before citing an official version."
)
RELATIONSHIP_REFERENCE_PROVENANCE = {
    "upstream_project": "Shared cM Project",
    "latest_public_article": "v4.0",
    "publication_date": "2020-03",
    "submissions": "~60000",
    "checked_at": "2026-12-29",
    "verification_status": "desk_checked",
    "unique_relationship": False,
    "probabilities_available": False,
    "observation_counts_per_relationship": None,
    "note": "区间为 uRoot 自整理粗略筛查包络，不得冠以官方 2024 数据集之名；缺少概率分布数据时禁止产生虚假亲属概率。",
}
RELATIONSHIP_REFERENCE = (
    {"relationship": "parent_child", "label_zh": "父母-子女", "degree": 1, "min_cm": 3330, "max_cm": 3720, "typical_cm": 3485},
    {"relationship": "full_sibling", "label_zh": "全同胞", "degree": 1, "min_cm": 2300, "max_cm": 3400, "typical_cm": 2613},
    {"relationship": "half_sibling", "label_zh": "半同胞", "degree": 2, "min_cm": 1150, "max_cm": 2300, "typical_cm": 1736},
    {"relationship": "grandparent", "label_zh": "祖父母/外祖父母", "degree": 2, "min_cm": 600, "max_cm": 1700, "typical_cm": 874},
    {"relationship": "avuncular", "label_zh": "叔伯姑舅姨与侄甥", "degree": 2, "min_cm": 1300, "max_cm": 2300, "typical_cm": 1750},
    {"relationship": "first_cousin", "label_zh": "一代表亲（堂/表兄妹）", "degree": 3, "min_cm": 400, "max_cm": 1300, "typical_cm": 866},
    {"relationship": "first_cousin_once_removed", "label_zh": "一代表亲隔一代", "degree": 4, "min_cm": 200, "max_cm": 850, "typical_cm": 433},
    {"relationship": "half_first_cousin", "label_zh": "半一代表亲", "degree": 4, "min_cm": 100, "max_cm": 650, "typical_cm": 290},
    {"relationship": "second_cousin", "label_zh": "二代表亲", "degree": 5, "min_cm": 75, "max_cm": 400, "typical_cm": 229},
    {"relationship": "second_cousin_once_removed", "label_zh": "二代表亲隔一代", "degree": 6, "min_cm": 40, "max_cm": 250, "typical_cm": 120},
    {"relationship": "third_cousin", "label_zh": "三代表亲", "degree": 7, "min_cm": 20, "max_cm": 120, "typical_cm": 65},
    {"relationship": "fourth_cousin", "label_zh": "四代表亲", "degree": 8, "min_cm": 10, "max_cm": 70, "typical_cm": 35},
    {"relationship": "distant_relative", "label_zh": "远亲/无法细分", "degree": 9, "min_cm": 0, "max_cm": 60, "typical_cm": 20},
)

CLUSTER_INTERPRETATION_LABEL = "共享匹配关系群组"
CLUSTER_INTERPRETATION_DISCLAIMER = (
    "共享匹配连通分量只表示「共享匹配关系群组」，不一定对应单一共同祖先支系；"
    "间接连接、内婚制与家谱坍缩都可能把不同支系连成同一群组，不得标注为「已识别共同祖先」。"
)

RELATIONSHIP_DISCLAIMER = (
    "共享 cM 不能唯一确定亲属称谓，也不能当作概率；近亲繁殖、家谱坍缩与检测覆盖率都会让范围重叠。"
    "缺少可检测片段不能证明家谱关系不存在。"
)

# Raw genotype / sequencing files are never accepted into the repository or
# plaintext vault.  Only user-exported match/segment summary tables are parsed.
RAW_GENOTYPE_EXTENSIONS = (".vcf", ".bam", ".cram", ".fastq", ".fq", ".fasta", ".fa", ".sam", ".bed")
RAW_GENOTYPE_PATTERNS = ("rsid", r"rs\d+", "genotype", "allele1", "allele2", "chromosome\tposition")

# Required fields for an AI-generated DNA hypothesis (prompt 07).
HYPOTHESIS_REQUIRED_FIELDS = (
    "hypothesis_id",
    "people_involved",
    "dna_data_refs",
    "matches",
    "segments",
    "candidate_genealogical_paths",
    "historical_sources",
    "supporting_evidence",
    "opposing_evidence",
    "unresolved_questions",
    "missing_data",
    "reasoning_method",
    "ai_model",
    "ai_model_version",
    "execution_mode",
    "human_review_status",
)

DNA_WORKFLOW_STAGES = (
    "dna_import",
    "quality_check",
    "match_clustering",
    "candidate_branch_generation",
    "genealogy_cross_check",
    "archive_research_planning",
    "historical_source_collection",
    "support_and_counter_evidence",
    "research_claim_generation",
    "gps_and_human_review",
    "proposed_patch",
    "human_approval",
    "vault_update",
)

# Internal role capabilities layered onto the existing 8 model-agnostic roles.
DNA_ROLE_CAPABILITIES = {
    "identity_analyst": ("dna_match_identity_disambiguation", "linked_person_candidate_review"),
    "family_line_researcher": ("dna_cluster_analysis", "common_ancestor_path_candidates"),
    "evidence_auditor": ("dna_observation_gps_review", "claim_evidence_audit"),
    "red_team_researcher": ("alternative_ancestor_paths", "dna_counter_evidence", "endogamy_check"),
    "archive_researcher": ("dna_candidate_branch_archive_plan", "historical_source_locator"),
    "family_historian": ("reviewed_family_history_narrative", "dna_report_draft"),
    "chief_researcher": ("dna_research_cycle_orchestration", "hypothesis_human_review_routing"),
    "document_analyst": ("dna_report_evidence_extraction", "dna_claim_redaction_check"),
}

DNA_RESEARCH_SPECS = (
    "spec/dna-research-data-model.md",
    "spec/dna-research-engine.md",
    "spec/dna-privacy-and-consent.md",
)

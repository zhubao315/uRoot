"""Constants for the uRoot Open Research Data Hub (0.1.0)."""
from __future__ import annotations

DATA_HUB_VERSION = "0.1.0"
DATA_HUB_SCHEMA_VERSION = "1.0"
PROVENANCE_CHAIN = (
    "source",
    "dataset",
    "record",
    "document",
    "page",
    "evidence",
    "claim",
)

# License tiers A-I.  Repository MIT code license NEVER covers third-party data.
LICENSE_TIERS = {
    "A": {"code": "CC0", "name": "CC0 / Public Domain", "redistributable": True, "attribution_required": False},
    "B": {"code": "CC BY", "name": "CC BY", "redistributable": True, "attribution_required": True},
    "C": {"code": "CC BY-SA", "name": "CC BY-SA", "redistributable": True, "attribution_required": True},
    "D": {"code": "CC BY-NC-SA", "name": "CC BY-NC-SA", "redistributable": True, "attribution_required": True},
    "E": {"code": "CC BY-ND", "name": "CC BY-ND / Restricted Derivatives", "redistributable": False, "attribution_required": True},
    "F": {"code": "Metadata Only", "name": "Metadata Only", "redistributable": False, "attribution_required": True},
    "G": {"code": "Permission Required", "name": "Permission Required", "redistributable": False, "attribution_required": True},
    "H": {"code": "Link Only", "name": "Link Only", "redistributable": False, "attribution_required": True},
    "I": {"code": "Restricted Personal / Genetic Data", "name": "Restricted Personal / Genetic Data", "redistributable": False, "attribution_required": False},
}

REUSE_CLASSES = (
    "open_redistributable",
    "open_metadata_only",
    "api_with_agreement",
    "permission_required",
    "link_only",
    "prohibited",
)

SOURCE_STATUS_CLASSES = (
    "Open and Redistributable",
    "Open Metadata Only",
    "API with Agreement",
    "Permission Required",
    "Link Only",
    "Prohibited / Not Suitable",
)

# Operational status enum (Prompt 02 / 1.0). Monotonic progression from
# not_assessed to ingested; never write a higher status without the evidence.
OPERATIONAL_STATUSES = (
    "not_assessed",
    "desk_checked",
    "online_verified",
    "api_tested",
    "rights_verified",
    "ingested",
    "blocked",
)
INGESTION_PRIORITIES = ("P0", "P1", "P2", "P3", "unprioritized")

VALID_OPERATIONS = (
    "metadata_search",
    "metadata_linking",
    "external_link",
    "citation_only",
    "local_authorized_import",
    "bulk_mirror",
    "digital_object_redistribution",
    "full_text_reuse",
    "public_record_query_api",
    "commercial_reuse",
    "derivative_dataset_release",
)

PUBLIC_OPERATIONS = (
    "metadata_search",
    "metadata_linking",
    "external_link",
    "citation_only",
)

REUSE_ALLOWED = {
    "open_redistributable": ("metadata_search", "metadata_linking", "external_link", "citation_only", "derivative_dataset_release"),
    "open_metadata_only": ("metadata_search", "metadata_linking", "external_link", "citation_only"),
    "api_with_agreement": ("metadata_search", "metadata_linking", "external_link", "citation_only"),
    "permission_required": ("external_link", "citation_only"),
    "link_only": ("external_link", "citation_only"),
    "prohibited": (),
}

REUSE_CLASS_TO_STATUS = {
    "open_redistributable": "Open and Redistributable",
    "open_metadata_only": "Open Metadata Only",
    "api_with_agreement": "API with Agreement",
    "permission_required": "Permission Required",
    "link_only": "Link Only",
    "prohibited": "Prohibited / Not Suitable",
}

REUSE_FORBIDDEN = {
    "open_redistributable": ("commercial_reuse",),
    "open_metadata_only": ("bulk_mirror", "digital_object_redistribution", "full_text_reuse", "public_record_query_api"),
    "api_with_agreement": ("bulk_mirror", "digital_object_redistribution", "full_text_reuse", "public_record_query_api"),
    "permission_required": ("bulk_mirror", "digital_object_redistribution", "full_text_reuse", "public_record_query_api", "derivative_dataset_release"),
    "link_only": ("bulk_mirror", "digital_object_redistribution", "full_text_reuse", "public_record_query_api", "derivative_dataset_release"),
    "prohibited": VALID_OPERATIONS,
}

PERMISSION_STATUSES = (
    "verified_redistributable",
    "verified_metadata_only",
    "needs_api_registration_and_rights_review",
    "needs_written_permission",
    "link_only_no_copy",
    "prohibited_never_ingest",
)

REDISTRIBUTION_STATUSES = (
    "public_allowed",
    "metadata_only",
    "external_link_only",
    "not_allowed",
)

# 14 unified DNA / population-genetics literature topics (Prompt 05 & 06).
LITERATURE_TOPICS = (
    {"id": "T01", "zh": "东亚人口形成", "en": "East Asian population formation"},
    {"id": "T02", "zh": "中国南北人群交流", "en": "North-South Chinese population interaction"},
    {"id": "T03", "zh": "黄河流域古 DNA", "en": "Yellow River ancient DNA"},
    {"id": "T04", "zh": "长江流域古 DNA", "en": "Yangtze River ancient DNA"},
    {"id": "T05", "zh": "华南古人群", "en": "Southern China ancient populations"},
    {"id": "T06", "zh": "东南沿海和海岛迁徙", "en": "Southeast coast and island migration"},
    {"id": "T07", "zh": "南岛语系和台湾史前迁徙", "en": "Austronesian and Taiwan prehistory"},
    {"id": "T08", "zh": "中亚、河西走廊和丝绸之路", "en": "Central Asia, Hexi Corridor and Silk Road"},
    {"id": "T09", "zh": "中国历史时期人口交流", "en": "Historical-period population exchange in China"},
    {"id": "T10", "zh": "Y-DNA 父系谱系", "en": "Y-DNA paternal lineages"},
    {"id": "T11", "zh": "mtDNA 母系谱系", "en": "mtDNA maternal lineages"},
    {"id": "T12", "zh": "常染色体 IBD 和亲缘推断", "en": "Autosomal IBD and kinship inference"},
    {"id": "T13", "zh": "内婚制与 Pedigree Collapse", "en": "Endogamy and pedigree collapse"},
    {"id": "T14", "zh": "古 DNA 采样和研究伦理", "en": "Ancient DNA sampling and research ethics"},
)

# 16 literature discovery queries (Prompt 06).
DISCOVERY_QUERIES = (
    "Genealogy",
    "Chinese genealogy",
    "Chinese historical demography",
    "Chinese diaspora",
    "Chinese migration history",
    "Overseas Chinese archives",
    "Qiaopi",
    "Ancient DNA East Asia",
    "East Asian population genetics",
    "Y-DNA",
    "mtDNA",
    "Genetic genealogy",
    "Historical GIS",
    "Historical gazetteers",
    "Digital humanities",
    "Historical OCR / HTR",
)

LITERATURE_QUALITY_LEVELS = (
    "Peer-reviewed Article",
    "Review",
    "Preprint",
    "Dataset Descriptor",
    "Book / Monograph",
    "Archive Finding Aid",
    "Government Report",
    "Thesis / Dissertation",
    "Historical Primary Source",
)

# Connector kinds and planned status.
CONNECTOR_KINDS = (
    "api",
    "csv_tsv",
    "json_jsonld",
    "rdf_turtle",
    "xml_marc_mods",
    "iiif_manifest",
    "doi_literature",
)

# Document Intelligence pipeline stages (Prompt 07).
DOCUMENT_PIPELINE_STAGES = (
    "raw_file",
    "sha256",
    "document_type_detection",
    "page_split",
    "region_detection",
    "ocr_htr",
    "reading_order",
    "entity_extraction",
    "human_review",
    "evidence_fragment",
    "research_claim",
)

EVIDENCE_FRAGMENT_FIELDS = (
    "source_id",
    "document_id",
    "artifact_sha256",
    "page_id",
    "folio",
    "page_number",
    "bbox",
    "original_text",
    "transcription_text",
    "correction_history",
    "ocr_model",
    "ocr_version",
    "confidence",
    "reviewer",
    "review_status",
    "rights_status",
)

CHINESE_DOCUMENT_SPECIALTIES = (
    "traditional_and_simplified",
    "variant_characters",
    "taboo_characters",
    "vertical_layout",
    "multi_column_layout",
    "damaged_paper",
    "woodblock_print",
    "handwriting",
    "seals",
    "genealogy_lineage_tables",
    "traditional_chronology",
    "ganzhi_and_lunar_calendar",
)

# Honest boundary: nothing here is executed online in CI by default.
DEFAULT_CI_FETCH = False
OFFLINE_SIMULATION_LABEL = "local_deterministic_simulation"

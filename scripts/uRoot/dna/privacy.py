"""Privacy, consent and model-call boundaries for DNA research data."""
from __future__ import annotations

import re
from datetime import date, datetime
from typing import Any

from .constants import CONSENT_STATUSES

EMAIL_RE = re.compile(r"(?<![\w.+-])([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})")
PHONE_RE = re.compile(r"(?<!\d)(?:\+?86[-\s]?)?1[3-9]\d{9}(?!\d)")
US_SSN_RE = re.compile(r"(?<!\d)\d{3}-\d{2}-\d{4}(?!\d)")
CN_ID_RE = re.compile(r"(?<![0-9A-Za-z])[1-9]\d{5}(?:18|19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx](?![0-9A-Za-z])")
# Raw genotype payload keys are always rejected; other identifiers are simply
# never copied into the minimised summary.
RAW_FORBIDDEN_CLOUD_KEYS = {
    "raw_genotype",
    "raw_genotypes",
    "genotype",
    "genotypes",
    "alleles",
    "vcf",
    "bam",
    "fastq",
    "cram",
}
# Keys that must never be sent to a cloud model by default.
FORBIDDEN_CLOUD_KEYS = {
    "raw_genotype",
    "raw_genotypes",
    "genotype",
    "genotypes",
    "alleles",
    "vcf",
    "bam",
    "fastq",
    "segments",
    "chromosome_segments",
    "external_match_id",
    "kit_id",
    "email",
    "phone",
    "display_alias",
    "match_name",
    "owner_name",
    "consent_notes",
}
ALLOWED_CLOUD_SUMMARY_KEYS = {
    "profile_id",
    "test_type",
    "provider",
    "genome_build",
    "match_count",
    "shared_match_count",
    "cluster_count",
    "segment_count",
    "segment_bearing_match_count",
    "top_cm_bucket",
    "candidate_relationship_labels",
    "hypothesis_ids",
    "claim_ids",
    "consent_status",
    "data_quality_summary",
    "fields_sent",
    "receiver",
    "purpose",
    "withdraw_instructions",
}

SENSITIVE_TOPICS = ("disease", "cancer", "health_risk", "medical", "diagnosis", "疾病", "癌", "健康风险", "诊断", "用药")
PROHIBITED_USES = (
    "medical_diagnosis",
    "disease_risk_prediction",
    "health_screening",
    "law_enforcement_forensics",
    "insurance_underwriting",
    "employment_screening",
)


def redact_direct_identifiers(text: str) -> tuple[str, list[str]]:
    """Redact emails, phone numbers, SSN-like and CN-ID-like strings."""
    if not text:
        return text, []
    found: list[str] = []
    out = text
    for name, pattern in (
        ("email", EMAIL_RE),
        ("phone", PHONE_RE),
        ("us_ssn", US_SSN_RE),
        ("cn_id", CN_ID_RE),
    ):
        if pattern.search(out):
            found.append(name)
            out = pattern.sub(f"[redacted:{name}]", out)
    return out, found


def sanitize_raw_fields(row: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    cleaned: dict[str, Any] = {}
    found: list[str] = []
    for key, value in row.items():
        if isinstance(value, str):
            new_value, hits = redact_direct_identifiers(value)
            cleaned[key] = new_value
            found.extend(hits)
        else:
            cleaned[key] = value
    return cleaned, sorted(set(found))


def _parse_date(value: str | None) -> date | None:
    if not value:
        return None
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%Y-%m-%dT%H:%M:%S"):
        try:
            return datetime.strptime(value[:19], fmt).date()
        except ValueError:
            continue
    return None


def consent_is_active(consent: dict[str, Any], *, today: date | None = None, purpose: str = "family_history_research") -> bool:
    """Return True only for granted/limited, unexpired, non-withdrawn consent covering purpose."""
    today = today or date.today()
    status = consent.get("status")
    if status not in CONSENT_STATUSES or status not in {"granted", "limited"}:
        return False
    if consent.get("withdrawn_at"):
        return False
    expires = _parse_date(consent.get("expires_at"))
    if expires and expires < today:
        return False
    scopes = consent.get("scope") or []
    if isinstance(scopes, str):
        scopes = [scopes]
    if purpose not in scopes and "dna_research" not in scopes and "all_research" not in scopes:
        return False
    return True


def reject_prohibited_use(purpose: str) -> None:
    if any(term in purpose.lower() for term in PROHIBITED_USES):
        raise ValueError(
            "uRoot DNA research is limited to authorised family-history and genetic-genealogy research; "
            f"prohibited purpose: {purpose}"
        )


def build_cloud_ai_summary(
    dna_data: dict[str, Any],
    *,
    user_opt_in: bool = False,
    receiver: str = "user-selected-cloud-model",
    purpose: str = "family_history_research",
) -> dict[str, Any]:
    """Build a minimised, de-identified summary safe to send to a cloud model.

    Refuses unless the user explicitly opted in, and never includes raw
    genotype data, segments, kit IDs, match names or direct identifiers.
    """
    reject_prohibited_use(purpose)
    if not user_opt_in:
        raise PermissionError(
            "Cloud AI analysis requires explicit user opt-in. "
            "By default DNA data stays local; no raw DNA or match identifiers are sent."
        )
    if not isinstance(dna_data, dict):
        raise TypeError("dna_data must be a mapping")
    for key in dna_data:
        if key in RAW_FORBIDDEN_CLOUD_KEYS:
            raise ValueError(f"forbidden raw genotype field present in DNA payload: {key}")
    # Container collections are allowed as input, but the summary below only
    # copies aggregate counts and never raw records/identifiers.
    profiles = dna_data.get("profiles") or []
    matches = dna_data.get("matches") or []
    segments = dna_data.get("segments") or []
    clusters = dna_data.get("clusters") or []
    shared_edges = dna_data.get("shared_matches") or []
    if any(isinstance(m, dict) and m.get("raw_genotype") for m in matches):
        raise ValueError("raw genotype data must never be sent to a cloud model")

    def _bucket(cm: float) -> str:
        if cm >= 2000:
            return ">=2000"
        if cm >= 1000:
            return "1000-1999"
        if cm >= 400:
            return "400-999"
        if cm >= 100:
            return "100-399"
        return "<100"

    cm_values = [float(m.get("total_shared_cm", 0) or 0) for m in matches if isinstance(m, dict)]
    top = max(cm_values) if cm_values else 0
    summary = {
        "profile_id": (profiles[0].get("profile_id") if profiles and isinstance(profiles[0], dict) else "unknown"),
        "test_type": (profiles[0].get("test_type") if profiles and isinstance(profiles[0], dict) else "unknown"),
        "provider": (profiles[0].get("provider") if profiles and isinstance(profiles[0], dict) else "unknown"),
        "genome_build": (profiles[0].get("genome_build") if profiles and isinstance(profiles[0], dict) else "unknown"),
        "match_count": len(matches),
        "shared_match_count": len(shared_edges),
        "cluster_count": len(clusters),
        "segment_count": len(segments),
        "segment_bearing_match_count": len({s.get("match_id") for s in segments if isinstance(s, dict)}),
        "top_cm_bucket": _bucket(top),
        "candidate_relationship_labels": [],
        "hypothesis_ids": sorted(
            {h.get("hypothesis_id") for h in dna_data.get("hypotheses", []) if isinstance(h, dict) and h.get("hypothesis_id")}
        ),
        "claim_ids": sorted({c.get("claim_id") for c in dna_data.get("claims", []) if isinstance(c, dict) and c.get("claim_id")}),
        "consent_status": dna_data.get("consent_status", "unknown"),
        "data_quality_summary": {"missing_build": sum(1 for p in profiles if isinstance(p, dict) and p.get("genome_build") in (None, "", "unknown"))},
        "fields_sent": [],
        "receiver": receiver,
        "purpose": purpose,
        "withdraw_instructions": "用户可随时撤回授权并删除本地 DNA 数据；已发送摘要需另行联系接收方删除。",
    }
    summary["fields_sent"] = sorted(k for k in summary if k in ALLOWED_CLOUD_SUMMARY_KEYS)
    unknown = set(summary) - ALLOWED_CLOUD_SUMMARY_KEYS
    if unknown:
        raise AssertionError(f"unexpected cloud summary fields: {sorted(unknown)}")
    # Final safety net: no direct identifiers in the serialised summary.
    serialised = str(summary)
    if EMAIL_RE.search(serialised) or PHONE_RE.search(serialised) or US_SSN_RE.search(serialised):
        raise ValueError("de-identified summary still contains direct identifier patterns")
    return summary


def deletion_boundary_statement() -> dict[str, Any]:
    """Honest statement of what local deletion can and cannot guarantee."""
    return {
        "guaranteed": [
            "从应用数据库删除 DNA 记录与索引",
            "删除可控的加密本地副本文件",
            "清除当前页面内存中的 DNA 数据（刷新/关闭后）",
            "在存储支持时清除 localStorage 中的密文",
        ],
        "not_guaranteed": [
            "浏览器缓存、Service Worker 缓存与操作系统交换文件中的历史副本",
            "用户已下载的 CSV/TSV 原文件或加密备份",
            "闪存/磁盘介质上的物理覆写（浏览器无法保证安全擦除）",
            "已发送给外部模型或第三方的摘要/备份",
        ],
        "advice": "撤销授权或删除数据后，请同时删除本地原文件与导出的 .uroot 备份，并联系已接收数据的第三方。",
    }


def dna_privacy_audit(root_files: list[str]) -> dict[str, Any]:
    """Static audit: ensure no raw genotype file extension is tracked under repo paths."""
    from .constants import RAW_GENOTYPE_EXTENSIONS

    violations = [p for p in root_files if any(p.lower().endswith(ext) for ext in RAW_GENOTYPE_EXTENSIONS)]
    return {
        "ok": not violations,
        "checked": len(root_files),
        "raw_genotype_files": violations,
        "policy": "Raw genotype/sequencing files (VCF/BAM/CRAM/FASTQ/FASTA/SAM/BED) must never enter the repository or public Pages.",
    }

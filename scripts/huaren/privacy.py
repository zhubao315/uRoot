"""Repository privacy audit and synthetic-fixture verification.

Built-in rules look for Chinese resident ID numbers (checksum-validated),
mainland mobile numbers, US SSNs, email addresses, absolute user-home paths,
and common token prefixes.  An optional ``.private/anonymization-denylist.txt``
can list additional names/terms without committing them to the repository.

The audit also verifies that every fixture/example file carries an explicit
synthetic marker (虚构 / fictional / synthetic).
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

TEXT_EXTS = {
    ".md", ".markdown", ".txt", ".yml", ".yaml", ".json", ".jsonl", ".csv", ".tsv",
    ".py", ".sh", ".svg", ".ged", ".html", ".htm", ".css", ".js", ".ts", ".toml",
    ".ini", ".cfg", ".xml",
}
BINARY_EXTS = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf", ".zip", ".gz", ".tgz", ".woff",
    ".woff2", ".ttf", ".otf", ".ico", ".mp3", ".mp4", ".mov", ".xlsx", ".docx",
    ".pyc", ".so", ".dylib", ".dll",
}
SKIP_DIRS = {".git", ".private", "node_modules", ".venv", "venv", "__pycache__", ".pytest_cache", "dist", "build"}
SYNTHETIC_MARKERS = ("虚构", "fictional", "Fictional", "synthetic", "Synthetic", "SYNTHETIC", "示例数据")

CN_ID_RE = re.compile(
    r"(?<![0-9A-Za-z])([1-9]\d{5}(?:18|19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx])(?![0-9A-Za-z])"
)
CN_MOBILE_RE = re.compile(r"(?<![\dA-Za-z])(?:\+?86[-\s]?)?1[3-9]\d{9}(?![\dA-Za-z])")
US_SSN_RE = re.compile(r"(?<!\d)(\d{3})-(\d{2})-(\d{4})(?!\d)")
EMAIL_RE = re.compile(r"(?<![\w.+-])([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})")
USER_PATH_RE = re.compile(
    r"(?:/Users/[A-Za-z0-9._-]+/|/home/[A-Za-z0-9._-]+/|/root/[A-Za-z0-9._-]+/|[A-Za-z]:\\Users\\[^\\\s]+)"
)
TOKEN_RES = [
    ("github_token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b")),
    ("github_token", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("api_secret", re.compile(r"\bsk-[A-Za-z0-9]{20,}\b")),
]
ID_WEIGHTS = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
ID_CHECK = "10X98765432"


def _valid_cn_id(value: str) -> bool:
    value = value.upper()
    if len(value) != 18 or not re.fullmatch(r"\d{17}[\dX]", value):
        return False
    try:
        import datetime as _dt

        y, m, d = int(value[6:10]), int(value[10:12]), int(value[12:14])
        _dt.date(y, m, d)
        if not (1900 <= y <= 2100):
            return False
    except Exception:
        return False
    total = sum(int(value[i]) * ID_WEIGHTS[i] for i in range(17))
    return ID_CHECK[total % 11] == value[17]


def _redact(value: str) -> str:
    value = value.strip()
    if len(value) <= 4:
        return "*" * len(value)
    return f"{value[:2]}***{value[-2:]}"


def load_denylist(path: Path | None) -> list[str]:
    if not path or not path.is_file():
        return []
    terms: list[str] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        term = raw.strip()
        if not term or term.startswith("#"):
            continue
        terms.append(term)
    return terms


def _line_offsets(text: str):
    return text.splitlines()


def scan_text(text: str, *, deny_terms: list[str] | None = None, path_label: str = "<text>") -> list[dict]:
    findings: list[dict] = []
    deny_terms = deny_terms or []

    def add(rule: str, lineno: int, matched: str, note: str) -> None:
        findings.append(
            {
                "kind": "pii",
                "rule": rule,
                "path": path_label,
                "line": lineno,
                "preview": _redact(matched),
                "note": note,
            }
        )

    for lineno, line in enumerate(_line_offsets(text), start=1):
        for m in CN_ID_RE.finditer(line):
            if _valid_cn_id(m.group(1)):
                add("cn_resident_id", lineno, m.group(1), "checksum-valid 18-digit Chinese resident ID pattern")
        for m in CN_MOBILE_RE.finditer(line):
            add("cn_mobile", lineno, m.group(0), "mainland mobile number pattern")
        for m in US_SSN_RE.finditer(line):
            # avoid flagging dates like 2024-12-24 (4 digits) and invalid SSN groups
            area, group, serial = m.groups()
            if area not in ("000", "666") and not area.startswith("9") and group != "00" and serial != "0000":
                add("us_ssn", lineno, m.group(0), "US Social Security number pattern")
        for m in EMAIL_RE.finditer(line):
            add("email", lineno, m.group(1), "email address")
        for m in USER_PATH_RE.finditer(line):
            add("absolute_user_path", lineno, m.group(0), "absolute path containing a user name")
        for rule, rx in TOKEN_RES:
            for m in rx.finditer(line):
                add(rule, lineno, m.group(0), "credential-like token")
        lower = line.casefold()
        for term in deny_terms:
            if term.casefold() in lower:
                add("denylist_term", lineno, term, "term from private anonymization denylist")
    return findings


def resolve_upstream_paths(root: Path) -> set[str]:
    manifest = root / "spec" / "upstream_archives_sha256.txt"
    paths: set[str] = set()
    if manifest.is_file():
        for raw in manifest.read_text(encoding="utf-8").splitlines():
            parts = raw.strip().split(None, 1)
            if len(parts) == 2 and len(parts[0]) == 64:
                paths.add(parts[1].strip())
    return paths


def _iter_repo_files(root: Path):
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        yield path, rel.as_posix()


def audit_repo(
    root: str | Path,
    *,
    denylist_path: str | Path | None = None,
    check_fixtures: bool = True,
    skip_upstream: bool = True,
) -> dict[str, Any]:
    """Scan a repository.  Returns a JSON-serialisable report."""
    root = Path(root).resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"repository root not found: {root}")
    deny_file = Path(denylist_path) if denylist_path else root / ".private" / "anonymization-denylist.txt"
    deny_terms = load_denylist(deny_file)
    upstream_paths = resolve_upstream_paths(root) if skip_upstream else set()

    findings: list[dict] = []
    scanned = 0
    skipped_upstream: list[str] = []
    fixture_files = 0
    fixture_missing: list[str] = []
    fixture_meta_errors: list[str] = []

    for path, rel in _iter_repo_files(root):
        if path.suffix.lower() in BINARY_EXTS:
            continue
        if path.suffix.lower() not in TEXT_EXTS and path.name not in {"LICENSE", "Makefile", "Dockerfile"}:
            continue
        if rel in upstream_paths:
            skipped_upstream.append(rel)
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        scanned += 1
        findings.extend(scan_text(text, deny_terms=deny_terms, path_label=rel))

        if check_fixtures and rel.startswith("fixtures/"):
            fixture_files += 1
            if text.strip() and not any(marker in text for marker in SYNTHETIC_MARKERS):
                fixture_missing.append(rel)

    if check_fixtures:
        for meta in sorted(root.glob("fixtures/**/_meta/huaren-vault.yml")):
            rel = meta.relative_to(root).as_posix()
            try:
                from .frontmatter import load_yaml

                data = load_yaml(meta)
                if not isinstance(data, dict) or data.get("fictional") is not True:
                    fixture_meta_errors.append(f"{rel}: fictional must be true")
                if not isinstance(data, dict) or not data.get("synthetic_marker"):
                    fixture_meta_errors.append(f"{rel}: synthetic_marker must be present")
            except Exception as exc:
                fixture_meta_errors.append(f"{rel}: cannot parse metadata: {exc}")

    ok = not findings and not fixture_missing and not fixture_meta_errors
    return {
        "ok": ok,
        "root": str(root),
        "scanned_files": scanned,
        "skipped_upstream_archives": len(skipped_upstream),
        "denylist_terms": len(deny_terms),
        "findings": findings,
        "fixture_files_scanned": fixture_files,
        "fixture_files_missing_marker": fixture_missing,
        "fixture_meta_errors": fixture_meta_errors,
        "summary": {
            "pii_findings": len(findings),
            "fixture_missing_marker": len(fixture_missing),
            "fixture_meta_errors": len(fixture_meta_errors),
        },
    }


def format_text_report(report: dict) -> str:
    lines = []
    status = "PASS" if report.get("ok") else "FAIL"
    lines.append(f"privacy-audit-repo: {status}")
    lines.append(
        f"scanned_files={report.get('scanned_files')} "
        f"skipped_upstream={report.get('skipped_upstream_archives')} "
        f"denylist_terms={report.get('denylist_terms')}"
    )
    for f in report.get("findings", []):
        lines.append(
            f"  PII {f['rule']} at {f['path']}:{f['line']} preview={f['preview']} — {f['note']}"
        )
    for rel in report.get("fixture_files_missing_marker", []):
        lines.append(f"  FIXTURE marker missing: {rel}")
    for err in report.get("fixture_meta_errors", []):
        lines.append(f"  FIXTURE meta: {err}")
    if report.get("ok"):
        lines.append("No PII patterns or missing synthetic markers found.")
    return "\n".join(lines) + "\n"

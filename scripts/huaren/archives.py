"""Archive preservation and new Chinese/diaspora archive-guide validation."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from .constants import ROOT, iso_date
from .frontmatter import FrontmatterError, load_markdown

MANIFEST_REL = "spec/upstream_archives_sha256.txt"
EXPECTED_UPSTREAM_COUNT = 24
EXPECTED_NEW_COUNT = 21

REQUIRED_NEW_ARCHIVES = [
    "archives/chinese/mainland/01-archives.md",
    "archives/chinese/mainland/02-jiapu.md",
    "archives/chinese/mainland/03-gazetteers.md",
    "archives/chinese/mainland/04-household-civil-records.md",
    "archives/chinese/mainland/05-clans-ancestral-halls.md",
    "archives/chinese/mainland/06-epigraphy-tombstones.md",
    "archives/chinese/hong-kong/archives.md",
    "archives/chinese/macau/archives.md",
    "archives/chinese/taiwan/archives.md",
    "archives/diaspora/chinese-diaspora-research.md",
    "archives/diaspora/singapore.md",
    "archives/diaspora/malaysia.md",
    "archives/diaspora/indonesia.md",
    "archives/diaspora/thailand.md",
    "archives/diaspora/philippines.md",
    "archives/diaspora/vietnam-cambodia.md",
    "archives/diaspora/united-states-chinese.md",
    "archives/diaspora/canada-chinese.md",
    "archives/diaspora/australia-chinese.md",
    "archives/diaspora/europe-chinese.md",
    "archives/diaspora/latin-america-chinese.md",
]

REQUIRED_SECTIONS = [
    "区域与范围",
    "主要机构与馆藏",
    "官方入口与网址",
    "检索入口与关键词",
    "可查字段",
    "年代覆盖",
    "语言",
    "费用",
    "账号需求",
    "影像获取",
    "远程、到馆与人工代办",
    "历史背景",
    "中文姓名检索要点",
    "姓名异体与罗马字",
    "推荐研究流程",
    "替代与兜底路径",
    "引用格式",
    "隐私与限制",
    "最近核验",
]

ALLOWED_VERIFICATION = {"verified", "desk_checked", "needs_verification"}
URL_RE = re.compile(r"https?://[^\s<>)\]]+")


class ArchiveResult:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.stats: dict[str, Any] = {}

    @property
    def ok(self) -> bool:
        return not self.errors

    def err(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def load_manifest(root: Path) -> tuple[list[tuple[str, str]], list[str]]:
    errors: list[str] = []
    path = root / MANIFEST_REL
    if not path.is_file():
        return [], [f"missing baseline manifest {MANIFEST_REL}"]
    entries: list[tuple[str, str]] = []
    seen_paths: set[str] = set()
    for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not raw.strip():
            continue
        parts = raw.strip().split(None, 1)
        if len(parts) != 2 or not re.fullmatch(r"[0-9a-f]{64}", parts[0]):
            errors.append(f"{MANIFEST_REL}:{lineno}: expected '<sha256>  <path>'")
            continue
        digest, rel = parts[0], parts[1].strip()
        if rel in seen_paths:
            errors.append(f"{MANIFEST_REL}:{lineno}: duplicate path {rel}")
        seen_paths.add(rel)
        entries.append((digest, rel))
    return entries, errors


def check_upstream(root: Path, res: ArchiveResult) -> list[tuple[str, str]]:
    entries, errors = load_manifest(root)
    for e in errors:
        res.err(e)
    if len(entries) != EXPECTED_UPSTREAM_COUNT:
        res.err(
            f"{MANIFEST_REL}: expected {EXPECTED_UPSTREAM_COUNT} upstream archive entries, found {len(entries)}"
        )
    manifest_paths = set()
    for digest, rel in entries:
        manifest_paths.add(rel)
        if rel == "archives/README.md":
            res.err("manifest must not include archives/README.md")
        if not rel.startswith("archives/") or not rel.endswith(".md"):
            res.err(f"manifest path must be an upstream guide under archives/: {rel}")
        path = root / rel
        if not path.is_file():
            res.err(f"manifest archive guide missing: {rel}")
            continue
        actual = sha256_file(path)
        if actual != digest:
            res.err(f"upstream archive guide modified (sha256 mismatch): {rel}")
    # Any extra guide directly under archives/ that is not in the manifest is an upstream change.
    archives_dir = root / "archives"
    if archives_dir.is_dir():
        for path in sorted(archives_dir.glob("*.md")):
            rel = path.relative_to(root).as_posix()
            if rel == "archives/README.md":
                continue
            if rel not in manifest_paths:
                res.err(f"unexpected top-level archive guide not in baseline manifest: {rel}")
    return entries


def check_archive_readme(root: Path, res: ArchiveResult) -> None:
    path = root / "archives" / "README.md"
    if not path.is_file():
        res.err("archives/README.md is missing")
        return
    try:
        meta, body = load_markdown(path)
    except FrontmatterError as exc:
        res.err(f"archives/README.md: {exc}")
        return
    entry_points = meta.get("entry_points")
    if not isinstance(entry_points, list) or not {"international", "chinese", "diaspora"}.issubset(set(entry_points)):
        res.err("archives/README.md frontmatter entry_points must include international, chinese, diaspora")
    for token in ("international", "chinese", "diaspora"):
        if token not in body.lower():
            res.err(f"archives/README.md body must expose the {token} entry point")
    # All required new archive guides should be linked from the README.
    for rel in REQUIRED_NEW_ARCHIVES:
        target = rel.removeprefix("archives/")
        if target not in body:
            res.err(f"archives/README.md does not link to {rel}")


def _validate_urls(body: str, rel: str, res: ArchiveResult) -> list[str]:
    urls = []
    for raw in URL_RE.findall(body):
        url = raw.rstrip(".,;，。；）)]}")
        urls.append(url)
        try:
            p = urlparse(url)
        except Exception:
            res.err(f"{rel}: malformed URL {url!r}")
            continue
        host = (p.hostname or "").lower()
        if not host:
            res.err(f"{rel}: URL missing hostname: {url!r}")
            continue
        if "." not in host and host != "localhost":
            res.err(f"{rel}: URL hostname lacks a public suffix: {url!r}")
            continue
        if host in {"localhost", "127.0.0.1", "0.0.0.0"} or host.endswith(".local"):
            res.err(f"{rel}: non-public URL must not be cited as an archive entry: {url!r}")
        if host == "example.com" or host.endswith(".example.com") or host.endswith(".example") or host.endswith(".invalid"):
            res.err(f"{rel}: placeholder URL must not be cited in an archive guide: {url!r}")
    if len(urls) < 2:
        res.err(f"{rel}: at least two official http(s) URLs are required")
    return urls


def validate_archives(root: str | Path = ROOT) -> ArchiveResult:
    root = Path(root)
    res = ArchiveResult()
    entries = check_upstream(root, res)
    check_archive_readme(root, res)

    seen_paths: set[str] = set()
    verified_count = 0
    guide_summaries: list[dict] = []
    for rel in REQUIRED_NEW_ARCHIVES:
        path = root / rel
        if not path.is_file():
            res.err(f"missing required new archive guide: {rel}")
            continue
        seen_paths.add(rel)
        try:
            meta, body = load_markdown(path)
        except FrontmatterError as exc:
            res.err(f"{rel}: {exc}")
            continue
        for key in ("title", "region", "scope", "guide_type"):
            if not isinstance(meta.get(key), str) or not meta.get(key, "").strip():
                res.err(f"{rel}: frontmatter '{key}' must be a non-empty string")
        if meta.get("guide_type") not in {"chinese_archive_guide", "diaspora_overview"}:
            res.err(f"{rel}: guide_type must be chinese_archive_guide or diaspora_overview")
        vstatus = meta.get("verification_status")
        if vstatus not in ALLOWED_VERIFICATION:
            res.err(f"{rel}: verification_status must be one of {sorted(ALLOWED_VERIFICATION)}")
        last_checked = meta.get("last_checked")
        if iso_date(last_checked) is None:
            res.err(f"{rel}: last_checked must be YYYY-MM-DD")
        last_verified = meta.get("last_verified")
        if vstatus == "verified":
            if iso_date(last_verified) is None:
                res.err(f"{rel}: verification_status verified requires a YYYY-MM-DD last_verified")
            else:
                verified_count += 1
        else:
            if last_verified not in (None, ""):
                res.err(
                    f"{rel}: last_verified must be null unless verification_status is 'verified' (status={vstatus})"
                )
        langs = meta.get("languages")
        if not isinstance(langs, list) or not langs or not all(isinstance(x, str) and x for x in langs):
            res.err(f"{rel}: languages must be a non-empty list of strings")
        if not isinstance(meta.get("verification_note"), str) or not meta.get("verification_note", "").strip():
            res.err(f"{rel}: verification_note must explain what was and was not verified")
        domains = meta.get("official_domains")
        if not isinstance(domains, list) or not domains:
            res.err(f"{rel}: official_domains must list at least one official domain")
            domains = []

        # headings are H2 sections; allow numbering prefix
        headings = re.findall(r"^##\s+(.+?)\s*$", body, flags=re.M)
        normalized = [re.sub(r"^\d+[.、]\s*", "", h).strip() for h in headings]
        for section in REQUIRED_SECTIONS:
            if section not in normalized:
                res.err(f"{rel}: missing required H2 section '## {section}'")
        urls = _validate_urls(body, rel, res)
        lower_body = body.lower()
        for domain in domains:
            d = str(domain).lower().strip()
            if d and d not in lower_body:
                res.err(f"{rel}: official_domains entry {domain!r} does not appear in any URL/citation")
        for bad in ("TODO", "TBD", "FIXME"):
            if bad in body:
                res.warn(f"{rel}: contains placeholder token {bad}")

        text_len = len(body.strip())
        if text_len < 1800:
            res.err(f"{rel}: guide too thin ({text_len} chars); expected substantive coverage")
        guide_summaries.append(
            {
                "path": rel,
                "verification_status": vstatus,
                "urls": len(urls),
                "chars": text_len,
            }
        )

    # Extra new archive guides not in the required list are allowed but should still be sane.
    new_dir = root / "archives"
    extra = []
    for sub in ("chinese", "diaspora"):
        base = new_dir / sub
        if base.is_dir():
            for path in sorted(base.rglob("*.md")):
                rel = path.relative_to(root).as_posix()
                if rel not in seen_paths:
                    extra.append(rel)
    if extra:
        res.warn(f"additional new archive guides found (not in required set): {', '.join(extra)}")

    upstream_count = len(entries)
    total_guides = upstream_count + len(seen_paths)
    if len(seen_paths) != EXPECTED_NEW_COUNT:
        res.err(f"expected {EXPECTED_NEW_COUNT} new archive guides, found {len(seen_paths)}")
    if total_guides != 45:
        res.err(f"expected 45 archive guides total (24 upstream + 21 new), found {total_guides}")
    res.stats = {
        "upstream_guides": upstream_count,
        "new_guides": len(seen_paths),
        "total_guides": total_guides,
        "verified_new_guides": verified_count,
        "guides": guide_summaries,
    }
    return res

"""Archive preservation and new Chinese/diaspora archive-guide validation."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from .constants import ROOT, iso_date
from .frontmatter import FrontmatterError, load_markdown

PRESERVED_ARCHIVES = [
    "archives/african-american.md",
    "archives/australia-nz.md",
    "archives/austria.md",
    "archives/canada.md",
    "archives/england-wales.md",
    "archives/france.md",
    "archives/germany.md",
    "archives/hungary.md",
    "archives/ireland.md",
    "archives/italy.md",
    "archives/jewish-genealogy.md",
    "archives/mexico-latin-america.md",
    "archives/netherlands.md",
    "archives/norway.md",
    "archives/poland.md",
    "archives/russia-ukraine.md",
    "archives/scotland.md",
    "archives/spain-portugal.md",
    "archives/sweden.md",
    "archives/usa-colonial.md",
    "archives/usa-immigration.md",
    "archives/usa-census.md",
    "archives/usa-military.md",
    "archives/usa-vital-records.md",
]

PRESERVED_SHA256 = {
    "archives/african-american.md": "9a661a0cc358c305041dd6fd23b4d7278a4698119447e74d27d9173477371e35",
    "archives/australia-nz.md": "26f742bbf9a0411179fd3b1e0cd89fd58427d9aaaec7d01b5f793cb40ce676d0",
    "archives/austria.md": "53f50a10660a9f445de50f80a4c94a1a4a6f0f981487b509bedc2b27b90616a7",
    "archives/canada.md": "ff1d5785c4b52472fa953e96cc533f7c101147c4608fee1b14c81aa877dca2cc",
    "archives/england-wales.md": "1e75bd30965d04e75363bcc0f8f66f06d925abc0968e279bb078f11f902fb22a",
    "archives/france.md": "ca07a9f285498d14a7c755de827f0e7d8533203e8d11f753944ac885c4c92c6a",
    "archives/germany.md": "5c8a0e29a47d04ec6145cd594fc6f8a43bae7034bdbc613c3f15c5ae80ab07d4",
    "archives/hungary.md": "8d5460ccc33bb9312359430808c76c1229b7c79c4a1f6a084dbb813d312802ef",
    "archives/ireland.md": "fc13509a2378ebed970c61c62d455e432bc1ad6812f535fdd678839da95c9ebd",
    "archives/italy.md": "1fe9884722a9199b3586aa75e028d07fb6c86b9797303189c0632b44305a9245",
    "archives/jewish-genealogy.md": "c1ad7ee01977223de68f097d9aeaeb7e696bbe5d9d841e4b1db095f3e2aec023",
    "archives/mexico-latin-america.md": "a0c154fff298ca76d76d7e7e9d15c5ed4c9816e59dea69df57f6d4ffb2524446",
    "archives/netherlands.md": "0e754a036875084530d864ab1ee1b8b97f1ae126e0bf31398db05fc7acf34405",
    "archives/norway.md": "e5655ef5a15a7f2d2dc8711d367732a2f9d2c49c29bc7892be4ca42f957fe56c",
    "archives/poland.md": "cea16b908dcd883fa23bfd66ccc5aff8db6bc4084cc0db2d3bfa91f59fd28cfb",
    "archives/russia-ukraine.md": "a39bb903fb68f568254aa137b8adb3ecc4b3497f83e37a60b8e794c7c991a149",
    "archives/scotland.md": "d01726d631b564ae52c6be87e8c2032dc3b9d6520a5eb6657b8c22ce19abbcf5",
    "archives/spain-portugal.md": "28a4c881d97059505284d657fdd166ae0b60bc385d4e94b6aacbb8381973384c",
    "archives/sweden.md": "bce701ee1130cc8ae1e0bc7064c6d9bc99bbdb47af27600cbcceb260346b2082",
    "archives/usa-census.md": "02f50fc2cbf7aa716b3ca1711a879fbdb313a73b2fa3264d07955c88bb240898",
    "archives/usa-colonial.md": "999e8473df6ece4f5561fd0c2537a7be2ddd3a96598e6b5a5e7cb572c362199d",
    "archives/usa-immigration.md": "4f5bb49fea8e0ad4d24afa9cf77e62060646ca9c5c030f77243bd9267fabfd78",
    "archives/usa-military.md": "0785b782e80af2a69f3f2759bb563dca1bfb87809bebcc45f6ae9289e4370bd0",
    "archives/usa-vital-records.md": "8bd2a6417fa89fb5562346c6a5a808d79fbe3bb401eebdab64c9fdd86d612b7a",
}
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


def check_preserved_archives(root: Path, res: ArchiveResult) -> int:
    if len(PRESERVED_ARCHIVES) != 24 or set(PRESERVED_SHA256) != set(PRESERVED_ARCHIVES):
        res.err("preserved sha256 table must cover exactly the 24 preserved guides")
    count = 0
    for rel in PRESERVED_ARCHIVES:
        path = root / rel
        if not path.is_file():
            res.err(f"missing preserved archive guide: {rel}")
            continue
        expected = PRESERVED_SHA256.get(rel)
        if expected and sha256_file(path) != expected:
            res.err(f"preserved archive guide modified (sha256 mismatch): {rel}")
            continue
        count += 1
    archives_dir = root / "archives"
    if archives_dir.is_dir():
        for path in sorted(archives_dir.glob("*.md")):
            rel = path.relative_to(root).as_posix()
            if rel == "archives/README.md":
                continue
            if rel not in PRESERVED_ARCHIVES:
                res.err(f"unexpected top-level archive guide: {rel}")
    return count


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
    preserved_count = check_preserved_archives(root, res)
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

    if len(seen_paths) != EXPECTED_NEW_COUNT:
        res.err(f"expected {EXPECTED_NEW_COUNT} new archive guides, found {len(seen_paths)}")
    total_guides = preserved_count + len(seen_paths)
    if total_guides != 45:
        res.err(f"expected 45 archive guides total (24 preserved + 21 new), found {total_guides}")
    res.stats = {
        "preserved_guides": preserved_count,
        "new_guides": len(seen_paths),
        "total_guides": total_guides,
        "verified_new_guides": verified_count,
        "guides": guide_summaries,
    }
    return res

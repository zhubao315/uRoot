"""Top-level repository validation."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from .archives import validate_archives
from .constants import ROOT, iso_date
from .frontmatter import FrontmatterError, load_markdown
from .privacy import audit_repo
from .prompts import validate_prompts
from .vault import validate_vault

UPSTREAM_LICENSE_SHA256 = "3fdc90d2fa46e6412b9e612fb7ada2e1365882570d12747b82a26fb5c1e5af79"

REQUIRED_TOP = [
    "README.md",
    "README_EN.md",
    "START_HERE.md",
    "START_HERE.zh-TW.md",
    "AGENTS.md",
    "CLAUDE.md",
    "UPSTREAM.md",
    "CHANGELOG.md",
    "CONTRIBUTING.md",
    "LICENSE",
    ".gitignore",
]

REQUIRED_SPEC = [
    "spec/00_product_vision.md",
    "spec/01_scope_and_principles.md",
    "spec/02_data_model.md",
    "spec/03_archive_coverage.md",
    "spec/04_prompts_and_workflows.md",
    "spec/05_tooling_and_validation.md",
    "spec/06_privacy_safety_and_ethics.md",
    "spec/07_implementation_roadmap.md",
    "spec/acceptance-report.md",
    "spec/upstream_archives_sha256.txt",
]

REQUIRED_TEMPLATE_ROOT = [
    "vault-template/README.md",
    "vault-template/Home.md",
    "vault-template/_index.md",
    "vault-template/Research_Log.md",
    "vault-template/Open_Questions.md",
    "vault-template/Research_Strategy.md",
    "vault-template/Source_Register.md",
    "vault-template/Timeline.md",
    "vault-template/Privacy_and_Sharing.md",
    "vault-template/_meta/huaren-vault.yml",
]

TEMPLATE_ENTITIES = {
    "person": "person.md",
    "family": "family.md",
    "clan": "clan.md",
    "surname": "surname.md",
    "jiapu": "jiapu.md",
    "place": "place.md",
    "source": "source.md",
    "document": "document.md",
    "transcription": "transcription.md",
    "migration": "migration.md",
    "event": "event.md",
    "archive_request": "archive-request.md",
    "interview": "interview.md",
    "hypothesis": "hypothesis.md",
}

REQUIRED_DATA = [
    "data/calendar/era-years.yml",
    "data/names/dialect-romanizations.yml",
    "data/places/historical-places.yml",
    "schema/huaren-frontmatter.schema.json",
]

REQUIRED_REFERENCES = [
    "reference/chinese-naming-and-romanization.md",
    "reference/dialect-romanization-glossary.md",
    "reference/historical-place-mapping.md",
    "reference/calendar-conversion.md",
    "reference/chinese-ocr-guide.md",
    "reference/migration-events.md",
    "reference/evidence-and-confidence.md",
    "reference/privacy-and-living-persons.md",
    "reference/archive-maintenance.md",
    "reference/vault-data-model.md",
    "reference/gedcom-chinese-export.md",
    "reference/source-citation-zh.md",
    "reference/what-ai-can-and-cannot-do.md",
]

REQUIRED_WORKFLOWS = [
    "workflows/getting-started.md",
    "workflows/ancestral-origin-investigation.md",
    "workflows/jiapu-scan-analysis.md",
    "workflows/overseas-chinese-reverse-tracing.md",
    "workflows/surname-tanghao-zibei.md",
    "workflows/historical-place-resolution.md",
    "workflows/date-calendar-normalization.md",
    "workflows/evidence-review.md",
    "workflows/migration-timeline.md",
    "workflows/archive-request-and-follow-up.md",
]

REQUIRED_GUIDES = [
    "guides/beginner-01-what-is-root-tracing.md",
    "guides/beginner-02-obsidian-setup.md",
    "guides/beginner-03-read-a-jiapu.md",
    "guides/beginner-04-interview-elders.md",
    "guides/beginner-05-archive-visit-and-remote-request.md",
    "guides/beginner-06-ai-responsibly.md",
    "guides/no-obsidian-setup.md",
    "guides/tutorial-case-a-mainland-clan.md",
    "guides/tutorial-case-b-overseas-singapore.md",
    "guides/tutorial-case-c-cross-border.md",
]

REQUIRED_CHECKLISTS = [
    "checklists/first-week.md",
    "checklists/before-you-add-an-ancestor.md",
    "checklists/interview-elders.md",
    "checklists/scan-and-ocr.md",
    "checklists/archive-request.md",
    "checklists/share-safely.md",
    "checklists/verify-ai-findings.md",
]

REQUIRED_EXAMPLES = [
    "examples/README.md",
    "examples/case-a-mainland-clan.md",
    "examples/case-b-overseas-singapore.md",
    "examples/case-c-cross-border.md",
]

REQUIRED_SCRIPTS = [
    "scripts/validate-repo",
    "scripts/validate-vault",
    "scripts/validate-archives",
    "scripts/validate-prompts",
    "scripts/privacy-audit-repo",
    "scripts/calendar_convert",
    "scripts/name_match",
    "scripts/place_resolve",
    "scripts/gedcom_export",
    "scripts/gedcom_validate",
    "scripts/ocr_pipeline",
    "scripts/quality-report",
]

REQUIRED_WORKFLOWS_CI = [".github/workflows/validate.yml", ".github/workflows/release.yml"]
REQUIRED_FIXTURES = [
    "fixtures/minimal-vault",
    "fixtures/demo-vault",
    "fixtures/golden-runs",
    "fixtures/ocr/sample_pages.json",
    "fixtures/acceptance/README.md",
]

FRONTMATTER_REQUIRED_KEYS = {"id", "entity_type", "status", "evidence_tier", "source_ids", "privacy"}


class RepoResult:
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


def validate_template(root: Path, res: RepoResult) -> None:
    for rel in REQUIRED_TEMPLATE_ROOT:
        if not (root / rel).is_file():
            res.err(f"missing vault-template file: {rel}")
    folder_map = {
        "person": "people",
        "family": "families",
        "clan": "clans",
        "surname": "surnames",
        "jiapu": "jiapu",
        "place": "places",
        "source": "sources",
        "document": "documents",
        "transcription": "transcriptions",
        "migration": "migrations",
        "event": "events",
        "archive_request": "archive-requests",
        "interview": "interviews",
        "hypothesis": "hypotheses",
    }
    for etype, folder in folder_map.items():
        readme = root / "vault-template" / folder / "README.md"
        if not readme.is_file():
            res.err(f"missing entity folder README: vault-template/{folder}/README.md")
    for etype, tpl in TEMPLATE_ENTITIES.items():
        path = root / "vault-template" / "_templates" / tpl
        if not path.is_file():
            res.err(f"missing entity template: vault-template/_templates/{tpl}")
            continue
        try:
            meta, body = load_markdown(path)
        except FrontmatterError as exc:
            res.err(f"vault-template/_templates/{tpl}: {exc}")
            continue
        if meta.get("entity_type") != etype:
            res.err(f"vault-template/_templates/{tpl}: entity_type must be {etype!r}")
        missing = sorted(FRONTMATTER_REQUIRED_KEYS - set(meta))
        if missing:
            res.err(f"vault-template/_templates/{tpl}: missing keys {missing}")
        if len(body.strip()) < 60:
            res.err(f"vault-template/_templates/{tpl}: usage notes body too short")


def _strip_code(text: str) -> str:
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"`[^`\n]*`", "", text)
    return text


def check_markdown_links(root: Path, res: RepoResult) -> None:
    skip = set()
    manifest = root / "spec" / "upstream_archives_sha256.txt"
    if manifest.is_file():
        for line in manifest.read_text(encoding="utf-8").splitlines():
            parts = line.split(None, 1)
            if len(parts) == 2:
                skip.add(parts[1].strip())
    checked = 0
    broken = 0
    for path in sorted(root.rglob("*.md")):
        rel = path.relative_to(root).as_posix()
        if any(part in {".git", "node_modules", ".venv", ".pytest_cache", "__pycache__"} for part in path.parts):
            continue
        if rel in skip:
            continue
        text = _strip_code(path.read_text(encoding="utf-8"))
        for m in re.finditer(r"!?\[[^\]]*\]\(([^)\n]+)\)", text):
            target = m.group(1).strip()
            if target.startswith("<") and target.endswith(">"):
                target = target[1:-1].strip()
            if not target or target.startswith(("#", "http://", "https://", "mailto:", "tel:", "data:")):
                continue
            target = target.split("#", 1)[0].strip()
            if not target or "{{" in target or target.startswith("obsidian:"):
                continue
            if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target):
                continue
            target = target.replace("%20", " ")
            resolved = (path.parent / target).resolve()
            try:
                resolved.relative_to(root.resolve())
            except ValueError:
                res.err(f"{rel}: link escapes repository: {target}")
                broken += 1
                continue
            checked += 1
            if not resolved.exists():
                res.err(f"{rel}: broken relative link: {target}")
                broken += 1
    res.stats["links_checked"] = checked
    res.stats["links_broken"] = broken


def _check_file_exists(root: Path, rels: list[str], res: RepoResult, kind: str) -> None:
    for rel in rels:
        if not (root / rel).exists():
            res.err(f"missing {kind}: {rel}")


def validate_repo(
    root: str | Path = ROOT,
    *,
    check_links: bool = True,
    check_privacy: bool = True,
) -> RepoResult:
    root = Path(root).resolve()
    res = RepoResult()
    _check_file_exists(root, REQUIRED_TOP, res, "top-level document")
    _check_file_exists(root, REQUIRED_SPEC, res, "spec document")
    _check_file_exists(root, REQUIRED_DATA, res, "data/schema file")
    _check_file_exists(root, REQUIRED_REFERENCES, res, "reference document")
    _check_file_exists(root, REQUIRED_WORKFLOWS, res, "workflow document")
    _check_file_exists(root, REQUIRED_GUIDES, res, "guide/tutorial")
    _check_file_exists(root, REQUIRED_CHECKLISTS, res, "checklist")
    _check_file_exists(root, REQUIRED_EXAMPLES, res, "acceptance example")
    _check_file_exists(root, REQUIRED_SCRIPTS, res, "script")
    _check_file_exists(root, REQUIRED_WORKFLOWS_CI, res, "CI workflow")
    _check_file_exists(root, REQUIRED_FIXTURES, res, "fixture asset")

    # LICENSE must remain the upstream MIT license, byte-for-byte.
    lic = root / "LICENSE"
    if lic.is_file():
        import hashlib

        actual = hashlib.sha256(lic.read_bytes()).hexdigest()
        if actual != UPSTREAM_LICENSE_SHA256:
            res.err("LICENSE byte content changed from the upstream MIT license baseline")
        text = lic.read_text(encoding="utf-8")
        if "Copyright (c) 2026 Matt Prusak" not in text:
            res.err("LICENSE must preserve upstream copyright notice")

    # Top-level docs sanity: must not be empty and should be substantive.
    for rel in REQUIRED_TOP:
        p = root / rel
        if p.is_file() and p.suffix == ".md" and len(p.read_text(encoding="utf-8").strip()) < 200:
            res.err(f"{rel}: unexpectedly short (<200 chars)")

    validate_template(root, res)

    # Archive validator
    arch = validate_archives(root)
    res.errors.extend(f"archives: {e}" for e in arch.errors)
    res.warnings.extend(f"archives: {w}" for w in arch.warnings)
    res.stats["archives"] = arch.stats

    # Prompts validator
    pr = validate_prompts(root)
    res.errors.extend(f"prompts: {e}" for e in pr.errors)
    res.warnings.extend(f"prompts: {w}" for w in pr.warnings)
    res.stats["prompts"] = pr.stats

    # Fixture vaults
    vault_stats = {}
    for rel in ("fixtures/minimal-vault", "fixtures/demo-vault"):
        vpath = root / rel
        if vpath.is_dir():
            vr = validate_vault(vpath)
            res.errors.extend(f"{rel}: {e}" for e in vr.errors)
            res.warnings.extend(f"{rel}: {w}" for w in vr.warnings)
            vault_stats[rel] = vr.stats
    res.stats["vaults"] = vault_stats

    # Schema JSON parses
    import json

    schema_path = root / "schema" / "huaren-frontmatter.schema.json"
    if schema_path.is_file():
        try:
            json.loads(schema_path.read_text(encoding="utf-8"))
        except Exception as exc:
            res.err(f"schema/huaren-frontmatter.schema.json: invalid JSON: {exc}")

    # Data YAML loads
    from .frontmatter import load_yaml

    for rel in ("data/calendar/era-years.yml", "data/names/dialect-romanizations.yml", "data/places/historical-places.yml"):
        p = root / rel
        if p.is_file():
            try:
                if not isinstance(load_yaml(p), dict):
                    res.err(f"{rel}: top-level YAML must be a mapping")
            except Exception as exc:
                res.err(f"{rel}: invalid YAML: {exc}")

    # Scripts should be executable Python entry points
    for rel in REQUIRED_SCRIPTS:
        p = root / rel
        if p.is_file():
            first = p.read_text(encoding="utf-8").splitlines()[:1]
            if not first or not first[0].startswith("#!"):
                res.err(f"{rel}: missing shebang line")
            import os

            if not os.access(p, os.X_OK):
                res.warn(f"{rel}: not marked executable (chmod +x recommended)")

    # Required tests exist
    tests_dir = root / "scripts" / "tests"
    test_files = sorted(tests_dir.glob("test_*.py")) if tests_dir.is_dir() else []
    if len(test_files) < 5:
        res.err(f"expected at least 5 test modules under scripts/tests, found {len(test_files)}")
    res.stats["test_modules"] = [p.name for p in test_files]

    # CI references validators
    ci = root / ".github" / "workflows" / "validate.yml"
    if ci.is_file():
        ci_text = ci.read_text(encoding="utf-8")
        for script in ("validate-repo", "validate-vault", "validate-archives", "validate-prompts", "privacy-audit-repo"):
            if script not in ci_text:
                res.err(f".github/workflows/validate.yml does not run {script}")
    release = root / ".github" / "workflows" / "release.yml"
    if release.is_file():
        rel_text = release.read_text(encoding="utf-8")
        if "quality-report" not in rel_text or "release" not in rel_text:
            res.err(".github/workflows/release.yml must generate a quality report and attach it to a release")

    # Demo vault must cover all 14 entity types
    demo = root / "fixtures" / "demo-vault"
    if demo.is_dir():
        try:
            from .vault import load_vault

            v = load_vault(demo)
            present = {e.entity_type for e in v.entities.values()}
            expected = set(TEMPLATE_ENTITIES)
            if present != expected:
                res.err(
                    "fixtures/demo-vault must cover all 14 entity types; missing "
                    + ", ".join(sorted(expected - present))
                )
        except Exception as exc:
            res.err(f"fixtures/demo-vault: cannot load for coverage check: {exc}")

    if check_links:
        check_markdown_links(root, res)
    if check_privacy:
        pr_report = audit_repo(root)
        if not pr_report["ok"]:
            for f in pr_report["findings"]:
                res.err(f"privacy: {f['rule']} at {f['path']}:{f['line']}")
            for missing in pr_report["fixture_files_missing_marker"]:
                res.err(f"privacy: fixture missing synthetic marker: {missing}")
            for err in pr_report["fixture_meta_errors"]:
                res.err(f"privacy: {err}")
        res.stats["privacy"] = pr_report["summary"]

    res.stats["required_errors"] = len(res.errors)
    return res

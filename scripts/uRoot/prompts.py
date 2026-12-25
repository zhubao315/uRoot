"""Validation of the 21 numbered prompts, review cards and copy-ready templates."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from .constants import ROOT, iso_date
from .frontmatter import FrontmatterError, load_markdown

PROMPT_FIELDS = ["Goal", "Metric", "Direction", "Verify", "Guard", "Iterations", "Protocol"]
NUMBERS = [f"{i:02d}" for i in range(21)]
REQUIRED_TEMPLATES = [
    "ancestral-origin-investigation.md",
    "jiapu-scan-analysis.md",
    "overseas-chinese-reverse-tracing.md",
    "surname-tanghao-junwang-zibei.md",
]
REVIEW_SECTIONS = ["合格输出", "危险信号", "人工复核", "拒绝"]


class PromptResult:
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


def _h2_sections(body: str) -> dict[str, str]:
    """Map exact H2 heading text to its body (until the next H2/H1)."""
    lines = body.splitlines()
    sections: dict[str, list[str]] = {}
    current: str | None = None
    for line in lines:
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            current = m.group(1).strip()
            sections.setdefault(current, [])
        elif re.match(r"^#\s+", line):
            current = None
        elif current is not None:
            sections[current].append(line)
    return {k: "\n".join(v).strip() for k, v in sections.items()}


def _check_code_fence(body: str, rel: str, res: PromptResult) -> str | None:
    m = re.search(r"```[a-zA-Z0-9_-]*\n(.*?)```", body, flags=re.S)
    if not m:
        res.err(f"{rel}: missing fenced copy-ready code block")
        return None
    return m.group(1)


def validate_prompts(root: str | Path = ROOT) -> PromptResult:
    root = Path(root)
    res = PromptResult()
    prompts_dir = root / "prompts"
    review_dir = root / "review-cards"
    templates_dir = prompts_dir / "user-templates"

    if not prompts_dir.is_dir():
        res.err("prompts/ directory is missing")
        return res
    if not review_dir.is_dir():
        res.err("review-cards/ directory is missing")

    prompt_files = sorted(prompts_dir.glob("*.md"))
    numbered = [p for p in prompt_files if re.match(r"^\d{2}-.*\.md$", p.name)]
    found_numbers: dict[str, Path] = {}
    for p in numbered:
        num = p.name[:2]
        if num in found_numbers:
            res.err(f"duplicate numbered prompt {num}: {p.name} and {found_numbers[num].name}")
        found_numbers[num] = p
    if set(found_numbers) != set(NUMBERS):
        missing = sorted(set(NUMBERS) - set(found_numbers))
        extra = sorted(set(found_numbers) - set(NUMBERS))
        if missing:
            res.err(f"missing numbered prompts: {', '.join(missing)}")
        if extra:
            res.err(f"unexpected numbered prompts outside 00-20: {', '.join(extra)}")
    if len(numbered) != 21:
        res.err(f"expected exactly 21 numbered prompt files, found {len(numbered)}")

    readme = prompts_dir / "README.md"
    readme_text = readme.read_text(encoding="utf-8") if readme.is_file() else ""
    if not readme.is_file():
        res.err("prompts/README.md is missing")

    prompt_titles: dict[str, str] = {}
    for num in NUMBERS:
        path = found_numbers.get(num)
        if not path:
            continue
        rel = path.relative_to(root).as_posix()
        if readme_text and path.name not in readme_text:
            res.err(f"prompts/README.md does not link {path.name}")
        try:
            meta, body = load_markdown(path)
        except FrontmatterError as exc:
            res.err(f"{rel}: {exc}")
            continue
        if str(meta.get("prompt_id", "")) != num:
            res.err(f"{rel}: prompt_id must be '{num}'")
        if not isinstance(meta.get("title"), str) or not meta.get("title", "").strip():
            res.err(f"{rel}: title required")
        else:
            prompt_titles[num] = meta["title"]
        audience = meta.get("audience")
        if not isinstance(audience, list) or not {"human", "agent"}.issubset(set(audience)):
            res.err(f"{rel}: audience must include 'human' and 'agent'")
        if meta.get("language") != "zh-CN":
            res.err(f"{rel}: language must be 'zh-CN' (Chinese-first prompts)")
        if iso_date(meta.get("updated")) is None:
            res.err(f"{rel}: updated must be YYYY-MM-DD")
        sections = _h2_sections(body)
        last_pos = -1
        for field in PROMPT_FIELDS:
            if field not in sections:
                res.err(f"{rel}: missing required H2 section '## {field}'")
                continue
            content = sections[field]
            if len(content) < (20 if field != "Guard" else 60):
                res.err(f"{rel}: section ## {field} is too short or empty")
            m = re.search(rf"^##\s+{re.escape(field)}\s*$", body, flags=re.M)
            if m:
                if m.start() < last_pos:
                    res.err(f"{rel}: sections must follow the seven-field order {PROMPT_FIELDS}")
                last_pos = m.start()
        if "不得编造" not in body:
            res.err(f"{rel}: guardrail phrase '不得编造' missing")
        if "人工复核" not in body:
            res.err(f"{rel}: guardrail phrase '人工复核' missing")
        # Protocol must be actionable steps
        if "Protocol" in sections and not re.search(r"^\s*(?:[-*]|\d+\.)\s+", sections["Protocol"], flags=re.M):
            res.err(f"{rel}: Protocol must contain numbered or bulleted steps")
        # No unresolved template placeholders in the numbered prompts
        if "{{" in body or "TODO" in body or "TBD" in body:
            res.err(f"{rel}: unresolved placeholder found in numbered prompt")

    # Review cards
    review_files = sorted(review_dir.glob("*.md")) if review_dir.is_dir() else []
    review_readme = review_dir / "README.md"
    review_readme_text = review_readme.read_text(encoding="utf-8") if review_readme.is_file() else ""
    if review_dir.is_dir() and not review_readme.is_file():
        res.err("review-cards/README.md is missing")
    for num in NUMBERS:
        matches = [p for p in review_files if re.match(rf"^{num}-.*\.md$", p.name)]
        if len(matches) != 1:
            res.err(f"review-cards: expected exactly one review card for prompt {num}, found {len(matches)}")
            continue
        path = matches[0]
        rel = path.relative_to(root).as_posix()
        if review_readme_text and path.name not in review_readme_text:
            res.err(f"review-cards/README.md does not link {path.name}")
        text = path.read_text(encoding="utf-8")
        if f"{num}-" not in text:
            res.err(f"{rel}: does not reference prompt {num} or its file")
        if prompt_titles.get(num) and prompt_titles[num] not in text and path.name not in text:
            res.warn(f"{rel}: prompt title/file not mentioned")
        for sec in REVIEW_SECTIONS:
            if sec not in text:
                res.err(f"{rel}: missing required review section keyword '{sec}'")
        if len(text.strip()) < 350:
            res.err(f"{rel}: review card is too thin ({len(text.strip())} chars)")
        if "Review Card" not in text and "复核卡" not in text:
            res.warn(f"{rel}: title should identify it as a review card")

    # User templates
    if not templates_dir.is_dir():
        res.err("prompts/user-templates/ directory is missing")
    template_summaries = []
    for name in REQUIRED_TEMPLATES:
        path = templates_dir / name
        if not path.is_file():
            res.err(f"missing user prompt template: prompts/user-templates/{name}")
            continue
        rel = path.relative_to(root).as_posix()
        if readme_text and name not in readme_text:
            res.err(f"prompts/README.md does not link template {name}")
        try:
            meta, body = load_markdown(path)
        except FrontmatterError as exc:
            res.err(f"{rel}: {exc}")
            continue
        if meta.get("copy_ready") is not True:
            res.err(f"{rel}: copy_ready must be true")
        for key in ("template_id", "title", "use_case"):
            if not isinstance(meta.get(key), str) or not meta.get(key, "").strip():
                res.err(f"{rel}: frontmatter '{key}' required")
        if iso_date(meta.get("updated")) is None:
            res.err(f"{rel}: updated must be YYYY-MM-DD")
        if "## 使用方法" not in body:
            res.err(f"{rel}: missing '## 使用方法'")
        if "## 可复制提示词" not in body:
            res.err(f"{rel}: missing '## 可复制提示词'")
        code = _check_code_fence(body, rel, res)
        if code is not None:
            if "{{" not in code or "}}" not in code:
                res.err(f"{rel}: copy-ready block must include {{{{placeholder}}}} fields")
            if len(code.strip()) < 250:
                res.err(f"{rel}: copy-ready block is too short")
            if "不得编造" not in code:
                res.err(f"{rel}: copy-ready block must include the guardrail '不得编造'")
            if "人工复核" not in code:
                res.err(f"{rel}: copy-ready block must require '人工复核'")
        template_summaries.append(rel)

    res.stats = {
        "numbered_prompts": len(found_numbers),
        "review_cards": len([p for p in review_files if re.match(r"^\d{2}-.*\.md$", p.name)]),
        "user_templates": template_summaries,
        "prompt_titles": prompt_titles,
    }
    return res

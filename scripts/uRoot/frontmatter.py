"""YAML frontmatter parsing/writing with strict, duplicate-key-safe loading."""
from __future__ import annotations

import datetime as _dt
from pathlib import Path
from typing import Any

import yaml


class FrontmatterError(ValueError):
    """Raised when a Markdown file lacks a valid YAML frontmatter block."""


class _UniqueKeyLoader(yaml.SafeLoader):
    """SafeLoader that rejects duplicate mapping keys (a common hand-edit bug)."""

    def construct_mapping(self, node, deep=False):  # type: ignore[override]
        if isinstance(node, yaml.MappingNode):
            seen: set[str] = set()
            for key_node, _ in node.value:
                key = self.construct_object(key_node, deep=deep)
                if isinstance(key, str):
                    if key in seen:
                        raise yaml.constructor.ConstructorError(
                            "while constructing a mapping",
                            node.start_mark,
                            f"found duplicate key {key!r}",
                            key_node.start_mark,
                        )
                    seen.add(key)
        return super().construct_mapping(node, deep=deep)


def _plain(value: Any) -> Any:
    """Convert YAML dates to ISO strings so downstream checks are uniform."""
    if isinstance(value, dict):
        return {str(k): _plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    if isinstance(value, _dt.datetime):
        return value.date().isoformat()
    if isinstance(value, _dt.date):
        return value.isoformat()
    return value


def split_frontmatter(text: str) -> tuple[str, str]:
    """Split ``---`` delimited frontmatter from the Markdown body.

    Returns ``(yaml_text, body)``.  Raises FrontmatterError when missing.
    """
    if text.startswith("\ufeff"):
        text = text[1:]
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        raise FrontmatterError("missing opening YAML frontmatter delimiter '---' on line 1")
    for idx in range(1, len(lines)):
        if lines[idx].strip() in ("---", "..."):
            yaml_text = "".join(lines[1:idx])
            body = "".join(lines[idx + 1 :])
            return yaml_text, body
    raise FrontmatterError("missing closing YAML frontmatter delimiter '---'")


def parse_frontmatter(text: str, *, source: str | Path = "<string>") -> tuple[dict, str]:
    yaml_text, body = split_frontmatter(text)
    try:
        loaded = yaml.load(yaml_text, Loader=_UniqueKeyLoader)
    except yaml.YAMLError as exc:
        raise FrontmatterError(f"{source}: invalid YAML frontmatter: {exc}") from exc
    if loaded is None:
        loaded = {}
    if not isinstance(loaded, dict):
        raise FrontmatterError(f"{source}: YAML frontmatter must be a mapping/object")
    return _plain(loaded), body


def load_markdown(path: str | Path) -> tuple[dict, str]:
    path = Path(path)
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise FrontmatterError(f"{path}: file is not valid UTF-8") from exc
    return parse_frontmatter(text, source=path)


def load_yaml(path: str | Path) -> Any:
    path = Path(path)
    try:
        loaded = yaml.load(path.read_text(encoding="utf-8"), Loader=_UniqueKeyLoader)
    except yaml.YAMLError as exc:
        raise FrontmatterError(f"{path}: invalid YAML: {exc}") from exc
    return _plain(loaded)


def dump_frontmatter(meta: dict, body: str) -> str:
    dumped = yaml.safe_dump(
        meta,
        sort_keys=False,
        allow_unicode=True,
        default_flow_style=False,
        width=1000,
    ).rstrip()
    if not body.startswith("\n"):
        body = "\n" + body if body else "\n"
    if not body.endswith("\n"):
        body += "\n"
    return f"---\n{dumped}\n---\n{body}"

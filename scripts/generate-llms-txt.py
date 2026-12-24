#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Tecno Consultores
"""Generate deterministic English llms.txt (<=4096 B) and llms-full.txt from zensical.toml."""

from __future__ import annotations

import argparse
import json
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

MAX_LLMS_INDEX_BYTES = 4096
MAX_JSON_PASS_BYTES = 2048
MAX_JSON_FAIL_BYTES = 8192
SCHEMA_VERSION = "1.0.0"


@dataclass(frozen=True)
class NavPage:
    """Flattened navigation entry from zensical.toml."""

    section: str
    group: str
    title: str
    rel_path: str


@dataclass(frozen=True)
class SiteMeta:
    """Parsed site metadata from zensical.toml."""

    name: str
    description: str
    url: str
    docs_root: Path


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate or check deterministic English llms.txt and llms-full.txt.",
    )
    parser.add_argument(
        "--config",
        default="zensical.toml",
        help="Path to English zensical.toml (default: zensical.toml).",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Non-mutating check: exit 1 if llms.txt or llms-full.txt is missing or stale.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="json_mode",
        help="Emit minified JSON summary bounded to QA-AI-TOKEN-ECON-01 budgets.",
    )
    return parser.parse_args(argv)


def _flatten_entry(
    label: str,
    value: Any,
    section: str,
    group: str,
) -> list[NavPage]:
    if isinstance(value, str):
        return [NavPage(section=section, group=group, title=label, rel_path=value)]
    if isinstance(value, list):
        next_section = label if section == "Overview" else section
        next_group = "" if section == "Overview" else label
        return _flatten_nav(value, section=next_section, group=next_group)
    return []


def _flatten_nav(
    items: list[Any],
    section: str = "Overview",
    group: str = "",
) -> list[NavPage]:
    pages: list[NavPage] = []
    for entry in items:
        if not isinstance(entry, dict):
            continue
        for label, value in entry.items():
            pages.extend(_flatten_entry(str(label), value, section, group))
    return pages


def _canonical_url(site_url: str, rel_path: str) -> str:
    base = site_url.rstrip("/")
    clean = rel_path.lstrip("/")
    if clean == "index.md":
        return f"{base}/"
    if clean.endswith("/index.md"):
        return f"{base}/{clean[: -len('index.md')]}"
    if clean.endswith(".md"):
        return f"{base}/{clean[: -len('.md')]}/"
    return f"{base}/{clean}"


def _is_forbidden_spec_path(candidate: Path, root_resolved: Path) -> bool:
    rel_parts = candidate.relative_to(root_resolved).parts
    return "specs" in rel_parts or candidate.name.endswith(".spec.md")


def _resolve_doc_path(docs_root: Path, rel_path: str) -> Path:
    candidate = (docs_root / rel_path).resolve()
    root_resolved = docs_root.resolve()
    if root_resolved not in candidate.parents and candidate != root_resolved:
        raise ValueError(f"Nav path escapes docs_dir: {rel_path}")
    if _is_forbidden_spec_path(candidate, root_resolved):
        raise ValueError(f"Internal specs path forbidden in public docs: {rel_path}")
    if not candidate.is_file():
        raise FileNotFoundError(
            f"Missing documentation page declared in nav: {rel_path}"
        )
    return candidate


def _extract_first_summary(markdown_text: str) -> str:
    for line in markdown_text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith(
            ("#", "```", "===", "!!!", "|", "-", "---", ">", "<!--")
        ):
            continue
        return stripped[:120]
    return ""


def _group_prefix(meta: SiteMeta, items: list[NavPage]) -> str:
    base = meta.url.rstrip("/")
    parent_dir = str(Path(items[0].rel_path).parent).strip(".")
    return f"{base}/{parent_dir}/" if parent_dir else f"{base}/"


def _group_slugs(items: list[NavPage]) -> str:
    return ", ".join(
        f"`{Path(p.rel_path).stem}`"
        for p in items
        if not p.rel_path.endswith("/index.md")
    )


def _render_compact_group(
    meta: SiteMeta, group_name: str, items: list[NavPage]
) -> list[str]:
    if len(items) == 1:
        item = items[0]
        return [f"- [{item.title}]({_canonical_url(meta.url, item.rel_path)})"]
    prefix = _group_prefix(meta, items)
    slugs = _group_slugs(items)
    if any(p.rel_path.endswith("/index.md") for p in items):
        return [f"- **[{group_name}]({prefix})** (`<slug>/`): {slugs}"]
    return [f"- **{group_name}** (`{prefix}<slug>/`): {slugs}"]


def _partition_section_pages(
    pages: list[NavPage],
) -> tuple[list[NavPage], dict[str, list[NavPage]]]:
    direct: list[NavPage] = []
    grouped: dict[str, list[NavPage]] = {}
    for page in pages:
        if page.group:
            grouped.setdefault(page.group, []).append(page)
        else:
            direct.append(page)
    return direct, grouped


def _can_compact_direct(direct: list[NavPage]) -> bool:
    parents = {str(Path(p.rel_path).parent).strip(".") for p in direct}
    return len(direct) >= 2 and len(parents) == 1 and "" not in parents


def _group_direct_by_parent(direct: list[NavPage]) -> list[list[NavPage]]:
    buckets: dict[str, list[NavPage]] = {}
    for page in direct:
        parent = str(Path(page.rel_path).parent).strip(".")
        buckets.setdefault(parent, []).append(page)
    return list(buckets.values())


def _render_direct_pages(
    meta: SiteMeta, section: str, direct: list[NavPage]
) -> list[str]:
    lines: list[str] = []
    for items in _group_direct_by_parent(direct):
        if _can_compact_direct(items):
            lines.extend(_render_compact_group(meta, section, items))
        else:
            lines.extend(
                f"- [{p.title}]({_canonical_url(meta.url, p.rel_path)})" for p in items
            )
    return lines


def _render_section_block(
    meta: SiteMeta, section: str, pages: list[NavPage]
) -> list[str]:
    lines = [f"## {section}", ""]
    direct, grouped = _partition_section_pages(pages)
    lines.extend(_render_direct_pages(meta, section, direct))
    for group_name, items in grouped.items():
        lines.extend(_render_compact_group(meta, group_name, items))
    lines.append("")
    return lines


def _render_llms_index(meta: SiteMeta, pages: list[NavPage]) -> str:
    lines: list[str] = [
        f"# {meta.name}",
        "",
        f"> {meta.description}",
        "",
        "Canonical English links for AI coding agents and documentation tools:",
        "",
    ]
    by_section: dict[str, list[NavPage]] = {}
    for page in pages:
        by_section.setdefault(page.section, []).append(page)
    for section, sec_pages in by_section.items():
        lines.extend(_render_section_block(meta, section, sec_pages))

    base = meta.url.rstrip("/")
    lines.extend(
        [
            "## Full Documentation Corpus",
            "",
            f"- [Complete Markdown Reference]({base}/llms-full.txt)",
            f"- [Spanish Mirror Portal]({base}/es/)",
            "",
        ]
    )
    rendered = "\n".join(lines)
    size = len(rendered.encode("utf-8"))
    if size > MAX_LLMS_INDEX_BYTES:
        raise ValueError(
            f"Generated llms.txt exceeds {MAX_LLMS_INDEX_BYTES} bytes ({size} bytes)"
        )
    return rendered


def _render_llms_full(meta: SiteMeta, pages: list[NavPage]) -> str:
    chunks: list[str] = [
        f"# {meta.name} — Complete Documentation",
        "",
        f"> {meta.description}",
        f"> Canonical site: {meta.url.rstrip('/')}/",
        "",
    ]
    for page in pages:
        doc_path = _resolve_doc_path(meta.docs_root, page.rel_path)
        url = _canonical_url(meta.url, page.rel_path)
        body = doc_path.read_text(encoding="utf-8").strip()
        summary = _extract_first_summary(body)
        chunks.extend(
            [
                "---",
                "",
                f"<!-- Section: {page.section} | Title: {page.title} | URL: {url} -->",
                f"Source: {url}",
                *([] if not summary else [f"Summary: {summary}"]),
                "",
                body,
                "",
            ]
        )
    return "\n".join(chunks).rstrip() + "\n"


def build_outputs(config_path: Path) -> tuple[Path, str, Path, str]:
    """Load zensical.toml and render (llms_path, llms_txt, full_path, llms_full_txt)."""
    data = tomllib.loads(config_path.read_text(encoding="utf-8"))
    project = data.get("project", {})
    nav = project.get("nav", [])
    if not isinstance(nav, list) or not nav:
        raise ValueError("zensical.toml must define a non-empty [project].nav list")

    meta = SiteMeta(
        name=str(project["site_name"]),
        description=str(project["site_description"]),
        url=str(project["site_url"]),
        docs_root=(config_path.parent / str(project.get("docs_dir", "docs"))).resolve(),
    )
    pages = _flatten_nav(nav)
    for page in pages:
        _resolve_doc_path(meta.docs_root, page.rel_path)

    llms_index = _render_llms_index(meta, pages)
    llms_full = _render_llms_full(meta, pages)
    return (
        meta.docs_root / "llms.txt",
        llms_index,
        meta.docs_root / "llms-full.txt",
        llms_full,
    )


def _sync_target(path: Path, expected: str, check_only: bool) -> str | None:
    current = path.read_text(encoding="utf-8") if path.is_file() else None
    if current == expected:
        return None
    if check_only:
        return path.name
    path.write_text(expected, encoding="utf-8")
    return None


def _emit_result(payload: dict[str, Any], json_mode: bool, exit_code: int) -> int:
    if json_mode:
        raw = json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
        stream = sys.stdout if exit_code == 0 else sys.stderr
        print(raw, file=stream)
        return exit_code
    if exit_code != 0:
        print(str(payload.get("error", "llms generation failed")), file=sys.stderr)
    return exit_code


def _build_payload(
    stale: list[str],
    llms_bytes: int,
    full_bytes: int,
    check_only: bool,
) -> tuple[dict[str, Any], int]:
    if stale:
        return (
            {
                "schema_version": SCHEMA_VERSION,
                "command": "generate-llms-txt.py",
                "status": "FAIL",
                "exit_code": 1,
                "diagnostic_code": "DOCS-LLMS-001",
                "stale_files": stale,
                "error": "Stale or missing LLM docs (run `make docs-llms`): "
                + ", ".join(stale),
            },
            1,
        )
    return (
        {
            "schema_version": SCHEMA_VERSION,
            "command": "generate-llms-txt.py",
            "status": "PASS",
            "exit_code": 0,
            "diagnostic_code": "DOCS-LLMS-000",
            "mode": "check" if check_only else "write",
            "llms_txt_bytes": llms_bytes,
            "llms_full_txt_bytes": full_bytes,
        },
        0,
    )


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint."""
    args = _parse_args(argv)
    config_path = Path(args.config).resolve()
    try:
        llms_path, llms_txt, full_path, llms_full_txt = build_outputs(config_path)
    except (FileNotFoundError, KeyError, ValueError, tomllib.TOMLDecodeError) as exc:
        err_payload = {
            "schema_version": SCHEMA_VERSION,
            "command": "generate-llms-txt.py",
            "status": "ERROR",
            "exit_code": 2,
            "diagnostic_code": "DOCS-CLI-001",
            "error": str(exc),
        }
        return _emit_result(err_payload, bool(args.json_mode), 2)

    stale = [
        item
        for path, expected in [(llms_path, llms_txt), (full_path, llms_full_txt)]
        if (item := _sync_target(path, expected, bool(args.check))) is not None
    ]
    payload, code = _build_payload(
        stale,
        len(llms_txt.encode("utf-8")),
        len(llms_full_txt.encode("utf-8")),
        bool(args.check),
    )
    return _emit_result(payload, bool(args.json_mode), code)


if __name__ == "__main__":
    raise SystemExit(main())

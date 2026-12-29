#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Tecno Consultores
"""Validate EN<->ES parity, internal links/anchors, spec isolation, SEC-06, CSS, and Phase 2 slugs."""

from __future__ import annotations

import argparse
import json
import re
import sys
import tomllib
import unicodedata
from pathlib import Path
from typing import Any

from scripts.brand_rules import (
    Finding,
)
from scripts.brand_rules import (
    check_brand_assets as _check_brand_assets,
)
from scripts.brand_rules import (
    check_social_brand_icons as _check_social_brand_icons,
)
from scripts.evergreen_rules import (
    check_evergreen_markdown as _check_evergreen_markdown,
)

SCHEMA_VERSION = "1.0.0"
MAX_JSON_PASS_BYTES = 2048
MAX_JSON_FAIL_BYTES = 8192

REQUIRED_PHASE2_SLUGS: tuple[str, ...] = (
    "qa-11x/quickstart.md",
    "qa-11x/blueprints.md",
    "qa-11x/security.md",
    "mcp/index.md",
    "qa-11x/repos/qa-11x-ecosystem.md",
    "qa-11x/repos/qa-11x.md",
    "qa-11x/repos/qa-11x-lab.md",
    "qa-11x/repos/qa-11x-website.md",
    "qa-11x/repos/qa-11x-fleet-sync.md",
    "qa-11x/repos/qa-11x-ci-adapters.md",
    "qa-11x/repos/qa-11x-compliance-bundle.md",
    "qa-11x/repos/qa-11x-hub.md",
    "qa-11x/repos/qa-11x-ui.md",
    "qa-11x/repos/qa-11x-bench.md",
    "mcp/skills/qa-11x-architect.md",
    "mcp/skills/qa-11x-docker-certifier.md",
    "mcp/skills/docker-trivy-keydb-hardening.md",
    "mcp/skills/graphify-ast-navigator.md",
    "mcp/skills/refactoring-ui.md",
    "mcp/skills/qa-11x-devsecops-hardener.md",
    "mcp/skills/qa-11x-systematic-debugging.md",
    "mcp/skills/qa-11x-screenplay-builder.md",
    "mcp/skills/qa-11x-llm-evaluator.md",
    "mcp/skills/qa-11x-vibe-rescue.md",
    "mcp/skills/tactical-patterns-11x.md",
    "mcp/skills/qa-11x-reverse-specs.md",
    "mcp/skills/qa-11x-spec-driven.md",
)

REQUIRED_SITE_ARTIFACTS: tuple[str, ...] = (
    "index.html",
    "es/index.html",
    "_headers",
    "_routes.json",
    "llms.txt",
    "llms-full.txt",
    "sitemap.xml",
    "es/sitemap.xml",
    "assets/logo.svg",
    "es/assets/logo.svg",
    "favicon.ico",
    "favicons/favicon.svg",
    "es/favicons/favicon.svg",
    "favicons/favicon-32x32.png",
    "favicons/favicon-48x48.png",
    "favicons/apple-touch-icon.png",
    "favicons/icon-192.png",
    "favicons/icon-512.png",
    "favicons/icon-512-maskable.png",
    "favicons/site.webmanifest",
    "brand/og-default.jpg",
)

ALLOWED_SPEC_SKILL_PREFIXES: tuple[str, ...] = (
    "mcp/skills/qa-11x-reverse-specs",
    "es/mcp/skills/qa-11x-reverse-specs",
    "mcp/skills/qa-11x-spec-driven",
    "es/mcp/skills/qa-11x-spec-driven",
)

_FENCE_RE = re.compile(r"```.*?```", re.DOTALL)
_INLINE_CODE_RE = re.compile(r"`[^`\n]+`")
_MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*$")
_SECRET_RE = re.compile(
    r"(?:ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|"
    r"glpat-[A-Za-z0-9_-]{16,}|pypi-AgE[A-Za-z0-9_-]{16,}|"
    r"AKIA[0-9A-Z]{16}|xox[baprs]-[A-Za-z0-9-]{10,}|"
    r"BEGIN [A-Z ]*PRIVATE KEY)"
)
_SPEC_LEAK_RE = re.compile(r"(?:docs/specs/|SPEC-DOCS-11X)")
_PROPOSALS_LEAK_RE = re.compile(r"(?:^|[/\s`\"'(])propuestas/", re.IGNORECASE)


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate bilingual Zensical docs parity, links, anchors, SEC-06, and slugs.",
    )
    parser.add_argument("--en-config", default="zensical.toml")
    parser.add_argument("--es-config", default="zensical.es.toml")
    parser.add_argument(
        "--site-dir",
        default="",
        help="Optional compiled site/ directory to verify built artifacts and zero spec leakage.",
    )
    parser.add_argument("--json", action="store_true", dest="json_mode")
    return parser.parse_args(argv)


def _iter_nav_value(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        return _iter_nav_paths(value)
    return []


def _iter_nav_paths(nav: list[Any]) -> list[str]:
    paths: list[str] = []
    for entry in nav:
        if isinstance(entry, dict):
            for value in entry.values():
                paths.extend(_iter_nav_value(value))
    return paths


def _slugify_heading(text: str) -> str:
    cleaned = re.sub(r"`([^`]+)`", r"\1", text)
    cleaned = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", cleaned)
    cleaned = re.sub(r"[*_~]", "", cleaned)
    normalized = unicodedata.normalize("NFKD", cleaned)
    ascii_only = "".join(ch for ch in normalized if not unicodedata.combining(ch))
    slug = re.sub(r"[^a-z0-9\s-]", "", ascii_only.lower()).strip()
    return re.sub(r"[\s-]+", "-", slug)


def _extract_anchors(raw_md: str) -> set[str]:
    stripped = _FENCE_RE.sub("", raw_md)
    counts: dict[str, int] = {}
    anchors: set[str] = set()
    for line in stripped.splitlines():
        match = _HEADING_RE.match(line.strip())
        if not match:
            continue
        base = _slugify_heading(match.group(2))
        if not base:
            continue
        seen = counts.get(base, 0)
        counts[base] = seen + 1
        anchors.add(base if seen == 0 else f"{base}-{seen}")
    return anchors


def _load_locale(config_path: Path) -> tuple[Path, list[str]]:
    data = tomllib.loads(config_path.read_text(encoding="utf-8"))
    project = data["project"]
    docs_root = (config_path.parent / str(project["docs_dir"])).resolve()
    nav = project.get("nav", [])
    if not isinstance(nav, list) or not nav:
        raise ValueError(f"Empty or invalid nav in {config_path.name}")
    return docs_root, _iter_nav_paths(nav)


def _check_parity(
    en_root: Path,
    es_root: Path,
    en_nav: list[str],
    es_nav: list[str],
) -> list[Finding]:
    findings: list[Finding] = []
    if en_nav != es_nav:
        findings.append(
            Finding("DOCS-VAL-PARITY", "zensical*.toml", "EN and ES nav paths diverge")
        )
    en_files = sorted(str(p.relative_to(en_root)) for p in en_root.rglob("*.md"))
    es_files = sorted(str(p.relative_to(es_root)) for p in es_root.rglob("*.md"))
    if en_files != es_files:
        findings.append(
            Finding(
                "DOCS-VAL-PARITY",
                "website/docs*",
                f"EN/ES Markdown file trees diverge ({len(en_files)} vs {len(es_files)})",
            )
        )
    return findings


def _check_nav_existence(root: Path, nav_paths: list[str], label: str) -> list[Finding]:
    findings: list[Finding] = []
    for rel in nav_paths:
        if "specs" in Path(rel).parts or rel.endswith(".spec.md"):
            findings.append(
                Finding("DOCS-VAL-SPEC", f"{label}/{rel}", "Spec path declared in nav")
            )
        if not (root / rel).is_file():
            findings.append(
                Finding("DOCS-VAL-MISSING", f"{label}/{rel}", "Missing nav page")
            )
    return findings


def _check_phase2_slugs(en_nav: list[str], es_nav: list[str]) -> list[Finding]:
    en_set = set(en_nav)
    es_set = set(es_nav)
    findings: list[Finding] = []
    for slug in REQUIRED_PHASE2_SLUGS:
        if slug not in en_set or slug not in es_set:
            findings.append(
                Finding(
                    "DOCS-VAL-SLUG",
                    slug,
                    "Required Phase 2 redirect target slug missing from nav",
                )
            )
    return findings


def _check_css_parity(en_root: Path, es_root: Path) -> list[Finding]:
    en_css = en_root / "stylesheets" / "extra.css"
    es_css = es_root / "stylesheets" / "extra.css"
    if not en_css.is_file() or not es_css.is_file():
        return [
            Finding(
                "DOCS-VAL-CSS",
                "stylesheets/extra.css",
                "Missing extra.css in EN or ES docs",
            )
        ]
    if en_css.read_bytes() != es_css.read_bytes():
        return [
            Finding(
                "DOCS-VAL-CSS",
                "stylesheets/extra.css",
                "EN and ES stylesheets/extra.css are not byte-identical",
            )
        ]
    return []


def _is_within_root(resolved: Path, docs_root: Path) -> bool:
    return resolved == docs_root or docs_root in resolved.parents


def _resolve_link_target(
    md_file: Path, docs_root: Path, raw_target: str
) -> tuple[Path | None, str, Finding | None]:
    target_path, _, anchor = raw_target.strip().partition("#")
    if target_path.startswith(("http://", "https://", "mailto:")):
        return None, "", None
    resolved = md_file if not target_path else (md_file.parent / target_path).resolve()
    if not _is_within_root(resolved, docs_root):
        return (
            None,
            "",
            Finding("DOCS-VAL-LINK", md_file.name, f"Link escapes docs: {raw_target}"),
        )
    if not resolved.is_file():
        return (
            None,
            "",
            Finding("DOCS-VAL-LINK", md_file.name, f"Broken link: {raw_target}"),
        )
    return resolved, anchor, None


def _check_anchor_match(
    rel_src: str,
    resolved: Path,
    anchor: str,
    anchor_cache: dict[Path, set[str]],
) -> Finding | None:
    if not anchor or resolved.suffix != ".md":
        return None
    anchors = anchor_cache.setdefault(
        resolved, _extract_anchors(resolved.read_text(encoding="utf-8"))
    )
    if anchor in anchors:
        return None
    return Finding(
        "DOCS-VAL-ANCHOR",
        rel_src,
        f"Broken anchor '#{anchor}' targeting {resolved.name}",
    )


def _check_md_links(
    md_file: Path,
    docs_root: Path,
    raw: str,
    anchor_cache: dict[Path, set[str]],
) -> list[Finding]:
    findings: list[Finding] = []
    rel_src = str(md_file.relative_to(docs_root))
    clean = _INLINE_CODE_RE.sub("", _FENCE_RE.sub("", raw))
    for match in _MD_LINK_RE.finditer(clean):
        resolved, anchor, err = _resolve_link_target(md_file, docs_root, match.group(1))
        if err is not None:
            findings.append(err)
        elif resolved is not None:
            anchor_err = _check_anchor_match(rel_src, resolved, anchor, anchor_cache)
            if anchor_err is not None:
                findings.append(anchor_err)
    return findings


def _check_markdown_tree(docs_root: Path, label: str) -> list[Finding]:
    findings: list[Finding] = []
    anchor_cache: dict[Path, set[str]] = {}
    for md_file in sorted(docs_root.rglob("*.md")):
        rel = f"{label}/{md_file.relative_to(docs_root)}"
        raw = md_file.read_text(encoding="utf-8")
        if _SPEC_LEAK_RE.search(raw):
            findings.append(
                Finding("DOCS-VAL-SPEC", rel, "Internal docs/specs/ reference leaked")
            )
        if _SECRET_RE.search(raw):
            findings.append(
                Finding("DOCS-VAL-SEC06", rel, "Unredacted secret pattern detected")
            )
        findings.extend(_check_evergreen_markdown(raw, rel))
        findings.extend(_check_md_links(md_file, docs_root, raw, anchor_cache))
    return findings


def _is_leaked_spec_artifact(rel_lower: str, name_lower: str) -> bool:
    if rel_lower.startswith(ALLOWED_SPEC_SKILL_PREFIXES):
        return False
    return "spec" in name_lower or rel_lower.startswith("specs")


def _check_required_artifacts(site_dir: Path) -> list[Finding]:
    findings: list[Finding] = []
    for rel in REQUIRED_SITE_ARTIFACTS:
        artifact = site_dir / rel
        if not artifact.is_file() or artifact.stat().st_size == 0:
            findings.append(
                Finding("DOCS-VAL-SITE", rel, "Missing or empty compiled site artifact")
            )
    return findings


def _check_site_spec_leaks(site_dir: Path) -> list[Finding]:
    findings: list[Finding] = []
    for item in sorted(site_dir.rglob("*")):
        rel_str = str(item.relative_to(site_dir)).lower()
        if _is_leaked_spec_artifact(rel_str, item.name.lower()):
            findings.append(
                Finding(
                    "DOCS-VAL-SPEC", rel_str, "Internal spec artifact leaked into site/"
                )
            )
    return findings


def _check_gitignore_proposals(repo_root: Path) -> list[Finding]:
    gitignore = repo_root / ".gitignore"
    if not gitignore.is_file():
        return []
    entries = {
        line.strip() for line in gitignore.read_text(encoding="utf-8").splitlines()
    }
    if "/propuestas/" in entries:
        return []
    return [
        Finding(
            "DOCS-VAL-PROPOSALS",
            ".gitignore",
            "Missing '/propuestas/' entry in .gitignore",
        )
    ]


def _check_dir_proposals_leak(root: Path, label: str) -> list[Finding]:
    findings: list[Finding] = []
    for item in sorted(root.rglob("*")):
        rel = item.relative_to(root)
        if "propuestas" in (part.lower() for part in rel.parts):
            findings.append(
                Finding(
                    "DOCS-VAL-PROPOSALS",
                    f"{label}/{rel}",
                    "Proposals artifact leaked into published tree",
                )
            )
    return findings


def _check_llms_proposals_leak(en_root: Path) -> list[Finding]:
    findings: list[Finding] = []
    for name in ("llms.txt", "llms-full.txt"):
        target = en_root / name
        if target.is_file() and _PROPOSALS_LEAK_RE.search(
            target.read_text(encoding="utf-8")
        ):
            findings.append(
                Finding(
                    "DOCS-VAL-PROPOSALS",
                    f"en/{name}",
                    "Proposals reference leaked into LLM endpoint",
                )
            )
    return findings


def _check_site_dir(site_dir: Path) -> list[Finding]:
    return (
        _check_required_artifacts(site_dir)
        + _check_site_spec_leaks(site_dir)
        + _check_dir_proposals_leak(site_dir, "site")
    )


def validate_portal(
    en_config: Path, es_config: Path, site_dir: Path | None = None
) -> tuple[list[Finding], dict[str, int]]:
    """Run all documentation validations and return (findings, stats)."""
    en_root, en_nav = _load_locale(en_config)
    es_root, es_nav = _load_locale(es_config)
    findings: list[Finding] = []
    findings.extend(_check_parity(en_root, es_root, en_nav, es_nav))
    findings.extend(_check_nav_existence(en_root, en_nav, "en"))
    findings.extend(_check_nav_existence(es_root, es_nav, "es"))
    findings.extend(_check_phase2_slugs(en_nav, es_nav))
    findings.extend(_check_css_parity(en_root, es_root))
    findings.extend(_check_brand_assets(en_root, es_root))
    findings.extend(_check_social_brand_icons(en_config))
    findings.extend(_check_social_brand_icons(es_config))
    findings.extend(_check_markdown_tree(en_root, "en"))
    findings.extend(_check_markdown_tree(es_root, "es"))
    findings.extend(_check_gitignore_proposals(en_config.parent))
    findings.extend(_check_dir_proposals_leak(en_root, "en"))
    findings.extend(_check_dir_proposals_leak(es_root, "es"))
    findings.extend(_check_llms_proposals_leak(en_root))
    if site_dir is not None:
        findings.extend(_check_site_dir(site_dir))
    stats = {
        "en_pages": len(en_nav),
        "es_pages": len(es_nav),
        "phase2_slugs": len(REQUIRED_PHASE2_SLUGS),
        "findings": len(findings),
    }
    return findings, stats


def _serialize_payload(
    items: list[dict[str, str]],
    stats: dict[str, int],
    passed: bool,
    truncated: bool,
) -> str:
    payload: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "command": "validate-docs.py",
        "status": "PASS" if passed else "FAIL",
        "exit_code": 0 if passed else 1,
        "diagnostic_code": "DOCS-VAL-000" if passed else "DOCS-VAL-001",
        "stats": stats,
        "truncated": truncated,
        "findings": items,
    }
    return json.dumps(payload, separators=(",", ":"), ensure_ascii=False)


def _cap_json_payload(findings: list[Finding], stats: dict[str, int]) -> str:
    passed = not findings
    limit = MAX_JSON_PASS_BYTES if passed else MAX_JSON_FAIL_BYTES
    items = [f.to_dict() for f in findings]
    truncated = False
    raw = _serialize_payload(items, stats, passed, truncated)
    while len(raw.encode("utf-8")) > limit and items:
        items = items[:-1]
        truncated = True
        raw = _serialize_payload(items, stats, passed, truncated)
    return raw


def _print_text_summary(findings: list[Finding], stats: dict[str, int]) -> None:
    if not findings:
        print(
            f"[PASS] docs-11x validated ({stats['en_pages']} EN / "
            f"{stats['es_pages']} ES pages, {stats['phase2_slugs']} Phase 2 slugs)."
        )
        return
    for finding in findings[:25]:
        print(f"[{finding.code}] {finding.path}: {finding.message}", file=sys.stderr)


def _emit_cli_error(exc: Exception, json_mode: bool) -> int:
    if json_mode:
        err = json.dumps(
            {
                "schema_version": SCHEMA_VERSION,
                "command": "validate-docs.py",
                "status": "ERROR",
                "exit_code": 2,
                "diagnostic_code": "DOCS-CLI-001",
                "error": str(exc),
            },
            separators=(",", ":"),
        )
        print(err, file=sys.stderr)
    else:
        print(f"Error: {exc}", file=sys.stderr)
    return 2


def _emit_validation_output(
    findings: list[Finding], stats: dict[str, int], json_mode: bool
) -> int:
    if json_mode:
        stream = sys.stdout if not findings else sys.stderr
        print(_cap_json_payload(findings, stats), file=stream)
    else:
        _print_text_summary(findings, stats)
    return 0 if not findings else 1


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint."""
    args = _parse_args(argv)
    en_cfg = Path(args.en_config).resolve()
    es_cfg = Path(args.es_config).resolve()
    site_dir = Path(args.site_dir).resolve() if args.site_dir else None
    try:
        findings, stats = validate_portal(en_cfg, es_cfg, site_dir)
    except (FileNotFoundError, KeyError, ValueError, tomllib.TOMLDecodeError) as exc:
        return _emit_cli_error(exc, bool(args.json_mode))
    return _emit_validation_output(findings, stats, bool(args.json_mode))


if __name__ == "__main__":
    raise SystemExit(main())

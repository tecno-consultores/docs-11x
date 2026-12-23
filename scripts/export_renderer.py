#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Tecno Consultores
"""Pure-stdlib Markdown preprocessing and HTML/ePUB assembly for docs-11x exports."""

from __future__ import annotations

import html
import posixpath
import re
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

MAX_CLOUDFLARE_FILE_BYTES = 25 * 1024 * 1024
_ADMONITION_RE = re.compile(r'^!!!\s+([a-zA-Z0-9_-]+)(?:\s+"([^"]*)")?\s*$')
_TAB_RE = re.compile(r'^===\s+"([^"]+)"\s*$')
_MD_LINK_RE = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)\)")
_SPEC_LEAK_RE = re.compile(r"docs/specs/|v1\d0-[a-z0-9-]+\.spec\.md", re.IGNORECASE)
_PROPOSALS_RE = re.compile(r"(^|[\s(`\"'/])propuestas/", re.IGNORECASE)
_SECRET_RE = re.compile(
    r"(AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{20,}|-----BEGIN [A-Z ]+PRIVATE KEY-----|"
    r"sk-[A-Za-z0-9]{20,}|password\s*[:=]\s*['\"](?!<|EXAMPLE|REDACTED|changeme)[^'\"]{8,}['\"])"
)


@dataclass(frozen=True)
class ExportPage:
    """Flattened documentation page from zensical*.toml."""

    section: str
    group: str
    title: str
    rel_path: str


@dataclass(frozen=True)
class VolumeSpec:
    """Exportable documentation volume definition."""

    slug: str
    title_en: str
    title_es: str
    subtitle_en: str
    subtitle_es: str
    prefixes: tuple[str, ...]


@dataclass(frozen=True)
class RenderContext:
    """Shared context for preprocessing pages inside a volume."""

    lang: str
    site_url: str
    docs_root: Path
    volume_anchors: dict[str, str]


@dataclass(frozen=True)
class CoverContext:
    """Metadata for rendering the editorial PDF cover and TOC."""

    volume: VolumeSpec
    lang: str
    site_url: str
    logo_svg: str
    build_date: str


VOLUMES: tuple[VolumeSpec, ...] = (
    VolumeSpec(
        slug="complete",
        title_en="docs-11x Complete Reference Manual",
        title_es="Manual de Referencia Completo docs-11x",
        subtitle_en="Unified technical documentation for QA-11X, Ops-11X, HostGrid, Nginx Proxy Manager MCP, QA↔Ops Integration, MCP & AI Agents, mygit CLI, and Development & Laboratories.",
        subtitle_es="Documentación técnica unificada de QA-11X, Ops-11X, HostGrid, Nginx Proxy Manager MCP, Integración QA↔Ops, MCP & Agentes IA, mygit CLI y Desarrollo y Laboratorios.",
        prefixes=(),
    ),
    VolumeSpec(
        slug="qa-11x",
        title_en="QA-11X Enterprise Quality & Security Standard",
        title_es="Estándar QA-11X de Calidad y Seguridad Empresarial",
        subtitle_en="Rule Zero ephemeral Docker, 13-layer pyramid, 46 STIG/OWASP rules, and all 10 QA-11X repositories.",
        subtitle_es="Docker efímero Regla Cero, pirámide de 13 capas, 46 reglas STIG/OWASP y los 10 repositorios de QA-11X.",
        prefixes=("qa-11x/",),
    ),
    VolumeSpec(
        slug="ops-11x",
        title_en="Ops-11X Sovereign Infrastructure, HostGrid & NPM MCP",
        title_es="Ops-11X Infraestructura Soberana, HostGrid y NPM MCP",
        subtitle_en="5 Constitutional Laws, 4 distribution layers, sovereign blueprints, Launchpad .deb hosts, HostGrid Day-2 Linux fleet, and Nginx Proxy Manager MCP (39 tools).",
        subtitle_es="5 Leyes Constitucionales, 4 capas de distribución, blueprints soberanos, hosts Launchpad .deb, HostGrid para flotas Linux Día 2 y Nginx Proxy Manager MCP (39 tools).",
        prefixes=("ops-11x/", "hostgrid/", "nginx-proxy-manager-mcp/"),
    ),
    VolumeSpec(
        slug="integration",
        title_en="11X Ecosystem Map & QA↔Ops Integration",
        title_es="Mapa del Ecosistema 11X e Integración QA↔Ops",
        subtitle_en="How all 5 pillars interconnect, role-based easy install profiles, frozen contracts, and end-to-end flow.",
        subtitle_es="Cómo se interconectan los 5 pilares, recetas de instalación por perfil, contratos congelados y flujo E2E.",
        prefixes=("integration/",),
    ),
    VolumeSpec(
        slug="mcp",
        title_en="MCP Servers, Proxmox/MikroTik & AI Agents",
        title_es="Servidores MCP, Proxmox/MikroTik y Agentes IA",
        subtitle_en="Catalog of 7 MCP servers (135 tools), QA-11X, Ops-11X, Nginx Proxy Manager MCP, Proxmox MCP, MikroTik MCP, HostGrid MCP, and 16 modular skills.",
        subtitle_es="Catálogo de 7 servidores MCP (135 herramientas), QA-11X, Ops-11X, Nginx Proxy Manager MCP, Proxmox MCP, MikroTik MCP, HostGrid MCP y 16 skills.",
        prefixes=("mcp/", "proxmox-mcp/", "mikrotik-mcp/"),
    ),
    VolumeSpec(
        slug="mygit",
        title_en="mygit CLI Complete Guide",
        title_es="Guía Completa de mygit CLI",
        subtitle_en="Token-efficient Git workflow, multi-forge mirroring, parallel worktrees, SemVer releases, and AI guardrails.",
        subtitle_es="Flujo Git eficiente en tokens, espejado multi-forja, worktrees paralelos, releases SemVer y guardias IA.",
        prefixes=("mygit/",),
    ),
    VolumeSpec(
        slug="development",
        title_en="11X Development, Laboratories & Sovereign Publishing",
        title_es="Desarrollo 11X, Laboratorios y Publicación Soberana",
        subtitle_en="Ecosystem control planes, SDD/EARS workflow, Ground-Truth & trimodal laboratories, pre-release guards G1-G5, 6-channel publishing, and docs-11x evergreen maintenance.",
        subtitle_es="Planos de control del ecosistema, flujo SDD/EARS, laboratorios Ground-Truth y trimodales, compuertas G1-G5, publicación en 6 canales y mantenimiento evergreen de docs-11x.",
        prefixes=("development/",),
    ),
)

VOLUME_MAP: dict[str, VolumeSpec] = {vol.slug: vol for vol in VOLUMES}


def page_anchor(rel_path: str) -> str:
    """Convert a relative Markdown path into a deterministic HTML anchor ID."""
    stem = rel_path[:-3] if rel_path.endswith(".md") else rel_path
    slug = re.sub(r"[^a-z0-9]+", "-", stem.lower()).strip("-")
    return f"page-{slug}"


def canonical_url(site_url: str, rel_path: str) -> str:
    """Build canonical portal URL for a relative Markdown path."""
    base = site_url.rstrip("/")
    if rel_path == "index.md":
        return f"{base}/"
    if rel_path.endswith("/index.md"):
        return f"{base}/{rel_path[:-8]}"
    if rel_path.endswith(".md"):
        return f"{base}/{rel_path[:-3]}/"
    return f"{base}/{rel_path}"


def _flatten_entry(
    label: str,
    value: Any,
    section: str,
    group: str,
) -> list[ExportPage]:
    if isinstance(value, str):
        return [ExportPage(section=section, group=group, title=label, rel_path=value)]
    if isinstance(value, list):
        next_section = label if section == "Overview" else section
        next_group = "" if section == "Overview" else label
        return _flatten_nav(value, section=next_section, group=next_group)
    return []


def _flatten_nav(
    items: list[Any],
    section: str = "Overview",
    group: str = "",
) -> list[ExportPage]:
    pages: list[ExportPage] = []
    for entry in items:
        if not isinstance(entry, dict):
            continue
        for label, value in entry.items():
            pages.extend(_flatten_entry(str(label), value, section, group))
    return pages


def load_nav_pages(config_path: Path) -> tuple[str, Path, list[ExportPage]]:
    """Load site_url, docs_root, and ordered ExportPage list from zensical*.toml."""
    data = tomllib.loads(config_path.read_text(encoding="utf-8"))
    project = data.get("project", {})
    nav = project.get("nav", [])
    if not isinstance(nav, list) or not nav:
        raise ValueError("zensical config must define a non-empty [project].nav")
    site_url = str(project["site_url"])
    docs_root = (config_path.parent / str(project.get("docs_dir", "docs"))).resolve()
    return site_url, docs_root, _flatten_nav(nav)


def _matches_volume(page: ExportPage, volume: VolumeSpec) -> bool:
    if page.rel_path == "downloads.md":
        return False
    if not volume.prefixes:
        return True
    return page.rel_path.startswith(volume.prefixes)


def select_volume_pages(
    pages: list[ExportPage], volume: VolumeSpec
) -> list[ExportPage]:
    """Select pages belonging to a volume (excluding downloads.md self-reference)."""
    return [p for p in pages if _matches_volume(p, volume)]


def check_export_safety(raw: str, rel_path: str) -> list[str]:
    """Fail-closed check blocking SEC-06 secrets, internal specs, and propuestas/."""
    errors: list[str] = []
    if _SPEC_LEAK_RE.search(raw):
        errors.append(f"{rel_path}: internal docs/specs/ reference leaked")
    if _PROPOSALS_RE.search(raw):
        errors.append(f"{rel_path}: internal propuestas/ reference leaked")
    if _SECRET_RE.search(raw):
        errors.append(f"{rel_path}: unredacted SEC-06 secret pattern detected")
    return errors


def _strip_indent(line: str) -> str | None:
    if line.startswith("    "):
        return line[4:]
    if line.strip() == "":
        return ""
    return None


def _consume_indented(lines: list[str], start: int) -> tuple[list[str], int]:
    body: list[str] = []
    idx = start
    while idx < len(lines):
        stripped = _strip_indent(lines[idx])
        if stripped is None:
            break
        body.append(stripped)
        idx += 1
    while body and body[-1] == "":
        body.pop()
    return body, idx


def _render_box(
    css_classes: str, title_class: str, title: str, body: list[str]
) -> list[str]:
    escaped = html.escape(title)
    return [
        f"::: {{{css_classes}}}",
        f'<p class="{title_class}">{escaped}</p>',
        "",
        *body,
        ":::",
        "",
    ]


def _try_convert_block(lines: list[str], idx: int) -> tuple[list[str], int] | None:
    line = lines[idx]
    if adm := _ADMONITION_RE.match(line):
        kind = adm.group(1).lower()
        title = adm.group(2) if adm.group(2) is not None else kind.capitalize()
        body, next_idx = _consume_indented(lines, idx + 1)
        return _render_box(
            f".admonition .admonition-{kind}", "admonition-title", title, body
        ), next_idx
    if tab := _TAB_RE.match(line):
        body, next_idx = _consume_indented(lines, idx + 1)
        return _render_box(".tab-block", "tab-title", tab.group(1), body), next_idx
    return None


def convert_zensical_blocks(raw: str) -> str:
    """Convert Zensical admonitions (!!!) and tabs (===) into Pandoc fenced divs."""
    lines = raw.splitlines()
    out: list[str] = []
    in_fence = False
    idx = 0
    while idx < len(lines):
        line = lines[idx]
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            out.append(line)
            idx += 1
            continue
        block = None if in_fence else _try_convert_block(lines, idx)
        if block is not None:
            out.extend(block[0])
            idx = block[1]
            continue
        out.append(line)
        idx += 1
    return "\n".join(out) + "\n"


def _rewrite_link_match(
    match: re.Match[str], current_rel: str, ctx: RenderContext
) -> str:
    label, target = match.group(1), match.group(2)
    if target.startswith(("http://", "https://", "mailto:", "#")):
        return match.group(0)
    path_part, _, _anchor = target.partition("#")
    base_dir = posixpath.dirname(current_rel)
    joined = posixpath.normpath(posixpath.join(base_dir, path_part))
    if joined in ctx.volume_anchors:
        return f"[{label}](#{ctx.volume_anchors[joined]})"
    return f"[{label}]({canonical_url(ctx.site_url, joined)})"


def rewrite_links(raw: str, current_rel: str, ctx: RenderContext) -> str:
    """Rewrite relative Markdown links outside fenced code blocks."""
    out: list[str] = []
    in_fence = False
    for line in raw.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            out.append(line)
            continue
        if in_fence:
            out.append(line)
            continue
        out.append(
            _MD_LINK_RE.sub(
                lambda m: _rewrite_link_match(m, current_rel, ctx),
                line,
            )
        )
    return "\n".join(out) + "\n"


def prepare_page_markdown(page: ExportPage, ctx: RenderContext) -> str:
    """Read, safety-check, preprocess, and rewrite links for one Markdown page."""
    doc_path = (ctx.docs_root / page.rel_path).resolve()
    raw = doc_path.read_text(encoding="utf-8")
    errors = check_export_safety(raw, page.rel_path)
    if errors:
        raise ValueError("; ".join(errors))
    converted = convert_zensical_blocks(raw)
    return rewrite_links(converted, page.rel_path, ctx)


def build_print_markdown(pages: list[ExportPage], ctx: RenderContext) -> str:
    """Assemble combined Markdown wrapped in semantic chapter sections for PDF HTML."""
    chunks: list[str] = []
    for page in pages:
        body = prepare_page_markdown(page, ctx).strip()
        anchor = page_anchor(page.rel_path)
        kicker = html.escape(
            f"{page.section} / {page.group}" if page.group else page.section
        )
        chunks.append(
            f'<section id="{anchor}" class="doc-chapter">\n'
            f'<p class="chapter-kicker">{kicker}</p>\n\n'
            f"{body}\n\n"
            "</section>\n"
        )
    return "\n".join(chunks)


def build_epub_markdown(pages: list[ExportPage], ctx: RenderContext) -> str:
    """Assemble clean Markdown chapters with anchors for Pandoc ePUB 3 output."""
    chunks: list[str] = []
    for page in pages:
        body = prepare_page_markdown(page, ctx).strip()
        anchor = page_anchor(page.rel_path)
        chunks.append(f'<div id="{anchor}"></div>\n\n{body}\n')
    return "\n\n".join(chunks) + "\n"


def volume_title(volume: VolumeSpec, lang: str) -> tuple[str, str]:
    """Return localized (title, subtitle) for a volume."""
    if lang == "es":
        return volume.title_es, volume.subtitle_es
    return volume.title_en, volume.subtitle_en


def _build_toc_html(pages: list[ExportPage], lang: str) -> str:
    heading = "Tabla de Contenidos" if lang == "es" else "Table of Contents"
    items: list[str] = []
    last_section = ""
    for page in pages:
        if page.section != last_section:
            items.append(f'<li class="toc-section">{html.escape(page.section)}</li>')
            last_section = page.section
        anchor = page_anchor(page.rel_path)
        title = html.escape(page.title)
        items.append(f'<li class="toc-item"><a href="#{anchor}">{title}</a></li>')
    return (
        '<section class="toc-page">'
        f'<h1 class="toc-title">{heading}</h1>'
        f'<ul class="toc-list">{"".join(items)}</ul>'
        "</section>"
    )


def assemble_print_html(
    cover: CoverContext,
    pages: list[ExportPage],
    body_html: str,
    css_href: str,
) -> str:
    """Wrap Pandoc HTML5 body with editorial 11X cover page, TOC, and print CSS."""
    title, subtitle = volume_title(cover.volume, cover.lang)
    lang_label = "Español (ES)" if cover.lang == "es" else "English (EN)"
    edition_label = (
        f"Edición Offline · {len(pages)} capítulos · {cover.build_date}"
        if cover.lang == "es"
        else f"Offline Edition · {len(pages)} chapters · {cover.build_date}"
    )
    toc_html = _build_toc_html(pages, cover.lang)
    return (
        f'<!doctype html><html lang="{cover.lang}"><head>'
        '<meta charset="utf-8">'
        f"<title>{html.escape(title)}</title>"
        f'<link rel="stylesheet" href="{html.escape(css_href)}">'
        "</head><body>"
        '<section class="cover-page">'
        '<div class="cover-header">'
        f'<div class="cover-logo">{cover.logo_svg}</div>'
        '<div class="cover-brand">Tecno Consultores · Familia 11X</div>'
        "</div>"
        '<div class="cover-main">'
        f'<div class="cover-badge">{html.escape(lang_label)}</div>'
        f'<h1 class="cover-title">{html.escape(title)}</h1>'
        f'<p class="cover-subtitle">{html.escape(subtitle)}</p>'
        '<div class="cover-bar"></div>'
        "</div>"
        '<div class="cover-meta">'
        f"<p><strong>{html.escape(edition_label)}</strong></p>"
        f"<p>{html.escape(cover.site_url)}</p>"
        "<p>MIT Open Source · QA-11X &amp; Ops-11X Documentation Portal</p>"
        "</div>"
        "</section>"
        f"{toc_html}"
        f"<main>{body_html}</main>"
        "</body></html>\n"
    )

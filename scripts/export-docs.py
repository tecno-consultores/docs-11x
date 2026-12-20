#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Tecno Consultores
"""Deterministic offline PDF (WeasyPrint) & ePUB 3 (Pandoc) exporter for docs-11x."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from scripts.export_renderer import (
    MAX_CLOUDFLARE_FILE_BYTES,
    VOLUME_MAP,
    VOLUMES,
    CoverContext,
    ExportPage,
    RenderContext,
    VolumeSpec,
    assemble_print_html,
    build_epub_markdown,
    build_print_markdown,
    load_nav_pages,
    page_anchor,
    select_volume_pages,
    volume_title,
)

SCHEMA_VERSION = "1.0.0"


@dataclass(frozen=True)
class ExportConfig:
    """Resolved execution settings for one export run."""

    repo_root: Path
    output_dir: Path
    pandoc_bin: str
    weasyprint_bin: str
    build_date: str
    dry_run: bool


@dataclass(frozen=True)
class ArtifactEntry:
    """Verified generated export artifact record."""

    rel_path: str
    volume: str
    lang: str
    fmt: str
    bytes_size: int
    sha256: str


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate deterministic EN/ES PDF and ePUB 3 docs-11x exports.",
    )
    parser.add_argument("--en-config", default="zensical.toml")
    parser.add_argument("--es-config", default="zensical.es.toml")
    parser.add_argument("--output-dir", default="site/downloads")
    parser.add_argument("--lang", choices=("all", "en", "es"), default="all")
    parser.add_argument("--volumes", default="all")
    parser.add_argument("--pandoc-bin", default="/usr/bin/pandoc")
    parser.add_argument("--weasyprint-bin", default="/usr/bin/weasyprint")
    parser.add_argument("--build-date", default="")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--json", action="store_true", dest="json_mode")
    return parser.parse_args(argv)


def _lookup_volume(slug: str) -> VolumeSpec:
    if slug not in VOLUME_MAP:
        raise ValueError(f"Unknown volume slug: {slug}")
    return VOLUME_MAP[slug]


def _resolve_volumes(raw: str) -> list[VolumeSpec]:
    if raw == "all":
        return list(VOLUMES)
    slugs = list(filter(None, map(str.strip, raw.split(","))))
    if not slugs:
        raise ValueError("No valid volumes selected")
    return list(map(_lookup_volume, slugs))


def _run_tool(cmd: list[str], cwd: Path) -> str:
    proc = subprocess.run(
        cmd,
        cwd=str(cwd),
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout).strip()[:400]
        raise RuntimeError(f"Command failed ({proc.returncode}): {cmd[0]}: {detail}")
    return proc.stdout


def _record_artifact(
    file_path: Path, output_dir: Path, meta: tuple[str, str, str]
) -> ArtifactEntry:
    if not file_path.is_file():
        raise RuntimeError(f"Missing export artifact: {file_path}")
    size = file_path.stat().st_size
    if size <= 0:
        raise RuntimeError(f"Empty export artifact: {file_path}")
    if size > MAX_CLOUDFLARE_FILE_BYTES:
        raise RuntimeError(
            f"Artifact exceeds Cloudflare 25 MiB limit ({size} B): {file_path.name}"
        )
    digest = hashlib.sha256(file_path.read_bytes()).hexdigest()
    vol_slug, lang, fmt = meta
    return ArtifactEntry(
        rel_path=str(file_path.relative_to(output_dir)),
        volume=vol_slug,
        lang=lang,
        fmt=fmt,
        bytes_size=size,
        sha256=digest,
    )


def _render_pdf(
    cfg: ExportConfig,
    cover: CoverContext,
    pages: list[ExportPage],
    print_md: str,
) -> ArtifactEntry:
    out_path = (
        cfg.output_dir / cover.lang / f"docs-11x-{cover.volume.slug}-{cover.lang}.pdf"
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="docs11x-pdf-") as tmp:
        tmp_dir = Path(tmp)
        md_file = tmp_dir / "book.md"
        html_file = tmp_dir / "book.html"
        md_file.write_text(print_md, encoding="utf-8")
        body_html = _run_tool(
            [
                cfg.pandoc_bin,
                "--from",
                "gfm+fenced_divs+raw_html",
                "--to",
                "html5",
                str(md_file),
            ],
            cfg.repo_root,
        )
        css_href = str((cfg.repo_root / "website" / "exporter" / "print.css").resolve())
        full_html = assemble_print_html(cover, pages, body_html, css_href)
        html_file.write_text(full_html, encoding="utf-8")
        _run_tool(
            [
                cfg.weasyprint_bin,
                "--base-url",
                str(cfg.repo_root),
                str(html_file),
                str(out_path),
            ],
            cfg.repo_root,
        )
    return _record_artifact(
        out_path, cfg.output_dir, (cover.volume.slug, cover.lang, "pdf")
    )


def _render_epub(
    cfg: ExportConfig,
    cover: CoverContext,
    epub_md: str,
) -> ArtifactEntry:
    out_path = (
        cfg.output_dir / cover.lang / f"docs-11x-{cover.volume.slug}-{cover.lang}.epub"
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    title, _subtitle = volume_title(cover.volume, cover.lang)
    css_path = (cfg.repo_root / "website" / "exporter" / "epub.css").resolve()
    cover_img = (
        cfg.repo_root / "website" / "docs" / "favicons" / "icon-512.png"
    ).resolve()
    with tempfile.TemporaryDirectory(prefix="docs11x-epub-") as tmp:
        md_file = Path(tmp) / "book.md"
        md_file.write_text(epub_md, encoding="utf-8")
        cmd = [
            cfg.pandoc_bin,
            "--from",
            "gfm+fenced_divs+raw_html",
            "--to",
            "epub3",
            "--toc",
            "--toc-depth=2",
            "--css",
            str(css_path),
            "--metadata",
            f"title={title}",
            "--metadata",
            "author=Tecno Consultores",
            "--metadata",
            f"lang={cover.lang}",
            "--metadata",
            f"date={cover.build_date}",
            "--metadata",
            "rights=MIT License",
        ]
        if cover_img.is_file():
            cmd.extend(["--epub-cover-image", str(cover_img)])
        cmd.extend(["-o", str(out_path), str(md_file)])
        _run_tool(cmd, cfg.repo_root)
    return _record_artifact(
        out_path, cfg.output_dir, (cover.volume.slug, cover.lang, "epub")
    )


def _export_language(
    cfg: ExportConfig,
    lang: str,
    config_path: Path,
    volumes: list[VolumeSpec],
) -> list[ArtifactEntry]:
    site_url, docs_root, all_pages = load_nav_pages(config_path)
    logo_svg = (docs_root / "assets" / "logo.svg").read_text(encoding="utf-8").strip()
    entries: list[ArtifactEntry] = []
    for volume in volumes:
        pages = select_volume_pages(all_pages, volume)
        anchors = {p.rel_path: page_anchor(p.rel_path) for p in pages}
        ctx = RenderContext(
            lang=lang, site_url=site_url, docs_root=docs_root, volume_anchors=anchors
        )
        print_md = build_print_markdown(pages, ctx)
        epub_md = build_epub_markdown(pages, ctx)
        if cfg.dry_run:
            continue
        cover = CoverContext(
            volume=volume,
            lang=lang,
            site_url=site_url,
            logo_svg=logo_svg,
            build_date=cfg.build_date,
        )
        entries.append(_render_pdf(cfg, cover, pages, print_md))
        entries.append(_render_epub(cfg, cover, epub_md))
    return entries


def _write_manifests(
    output_dir: Path, entries: list[ArtifactEntry], build_date: str
) -> None:
    ordered = sorted(entries, key=lambda item: item.rel_path)
    sums_lines = [f"{item.sha256}  {item.rel_path}" for item in ordered]
    (output_dir / "SHA256SUMS.txt").write_text(
        "\n".join(sums_lines) + "\n", encoding="utf-8"
    )
    manifest = {
        "schema_version": SCHEMA_VERSION,
        "build_date": build_date,
        "total_files": len(ordered),
        "total_bytes": sum(item.bytes_size for item in ordered),
        "files": [
            {
                "path": item.rel_path,
                "volume": item.volume,
                "lang": item.lang,
                "format": item.fmt,
                "bytes": item.bytes_size,
                "sha256": item.sha256,
            }
            for item in ordered
        ],
    }
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def _emit(payload: dict[str, Any], json_mode: bool, exit_code: int) -> int:
    stream = sys.stdout if exit_code == 0 else sys.stderr
    if json_mode:
        print(
            json.dumps(payload, separators=(",", ":"), ensure_ascii=False), file=stream
        )
        return exit_code
    if exit_code == 0:
        msg = (
            f"[PASS] docs-11x exports ({payload['files_generated']} files, "
            f"{payload['total_bytes']} bytes, dry_run={payload['dry_run']})."
        )
        print(msg, file=stream)
    else:
        print(f"[FAIL] {payload.get('error', 'export failed')}", file=stream)
    return exit_code


def _resolve_output_dir(raw: str, repo_root: Path) -> Path:
    out_dir = Path(raw)
    return out_dir if out_dir.is_absolute() else (repo_root / out_dir).resolve()


def _select_lang_configs(
    lang: str, en_cfg: Path, es_cfg: Path
) -> list[tuple[str, Path]]:
    if lang == "all":
        return [("en", en_cfg), ("es", es_cfg)]
    return [(lang, en_cfg if lang == "en" else es_cfg)]


def _run_export(args: argparse.Namespace) -> dict[str, Any]:
    en_cfg = Path(args.en_config).resolve()
    es_cfg = Path(args.es_config).resolve()
    repo_root = en_cfg.parent
    out_dir = _resolve_output_dir(str(args.output_dir), repo_root)
    build_date = args.build_date or datetime.now(UTC).strftime("%Y-%m-%d")
    volumes = _resolve_volumes(str(args.volumes))
    cfg = ExportConfig(
        repo_root=repo_root,
        output_dir=out_dir,
        pandoc_bin=str(args.pandoc_bin),
        weasyprint_bin=str(args.weasyprint_bin),
        build_date=build_date,
        dry_run=bool(args.dry_run),
    )
    entries: list[ArtifactEntry] = []
    for lang, cfg_path in _select_lang_configs(str(args.lang), en_cfg, es_cfg):
        entries.extend(_export_language(cfg, lang, cfg_path, volumes))
    if not cfg.dry_run:
        _write_manifests(out_dir, entries, build_date)
    return {
        "schema_version": SCHEMA_VERSION,
        "command": "export-docs.py",
        "status": "PASS",
        "exit_code": 0,
        "diagnostic_code": "DOCS-EXPORT-000",
        "dry_run": cfg.dry_run,
        "files_generated": len(entries),
        "total_bytes": sum(item.bytes_size for item in entries),
    }


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint."""
    args = _parse_args(argv)
    try:
        payload = _run_export(args)
    except (FileNotFoundError, KeyError, ValueError, RuntimeError) as exc:
        err = {
            "schema_version": SCHEMA_VERSION,
            "command": "export-docs.py",
            "status": "FAIL",
            "exit_code": 1,
            "diagnostic_code": "DOCS-EXPORT-001",
            "error": str(exc),
        }
        return _emit(err, bool(args.json_mode), 1)
    return _emit(payload, bool(args.json_mode), 0)


if __name__ == "__main__":
    raise SystemExit(main())

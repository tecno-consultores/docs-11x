# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Tecno Consultores
"""Unit tests for offline PDF & ePUB 3 documentation exporter (SPEC-DOCS-11X-V130)."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
from scripts import export_renderer as renderer

REPO_ROOT = Path(__file__).resolve().parents[2]
EXPORT_SCRIPT = REPO_ROOT / "scripts" / "export-docs.py"
ZENSICAL_TOML = REPO_ROOT / "zensical.toml"
ZENSICAL_ES_TOML = REPO_ROOT / "zensical.es.toml"


def _load_export_mod() -> Any:
    spec = importlib.util.spec_from_file_location("export_docs_mod", EXPORT_SCRIPT)
    assert spec is not None
    assert spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules["export_docs_mod"] = mod
    spec.loader.exec_module(mod)
    return mod


def test_req_022_renderer_nav_volumes_and_markdown_preprocessing(
    tmp_path: Path,
) -> None:
    """REQ-022, REQ-023, REQ-035, REQ-039, REQ-051, REQ-055: Nav loading, volume filtering (incl. HostGrid, NPM MCP, myapt & Development), admonitions, tabs, links, cover/TOC."""
    site_url, docs_root, pages = renderer.load_nav_pages(ZENSICAL_TOML)
    assert site_url == "https://docs-11x.tecnoconsultores.net/"
    assert docs_root == (REPO_ROOT / "website" / "docs").resolve()
    assert len(pages) == 93

    complete = renderer.select_volume_pages(pages, renderer.VOLUME_MAP["complete"])
    assert len(complete) == 92
    assert all(p.rel_path != "downloads.md" for p in complete)
    dev_pages = renderer.select_volume_pages(pages, renderer.VOLUME_MAP["development"])
    assert len(dev_pages) == 5
    assert any(p.rel_path == "development/laboratories.md" for p in dev_pages)
    qa_pages = renderer.select_volume_pages(pages, renderer.VOLUME_MAP["qa-11x"])
    assert len(qa_pages) == 36
    assert any(p.rel_path == "qa-11x/docker-images.md" for p in qa_pages)
    assert any(p.rel_path == "mcp/qa-11x-tools.md" for p in qa_pages)
    assert any(p.rel_path == "mcp/skills/index.md" for p in qa_pages)
    assert any(p.rel_path == "mcp/skills/qa-11x-convergence-loop.md" for p in qa_pages)
    assert any(p.rel_path == "mcp/skills/qa-11x-curia.md" for p in qa_pages)
    ops_pages = renderer.select_volume_pages(pages, renderer.VOLUME_MAP["ops-11x"])
    assert any(p.rel_path == "ops-11x/index.md" for p in ops_pages)
    assert any(p.rel_path == "mcp/ops-11x-tools.md" for p in ops_pages)
    assert any(p.rel_path == "hostgrid/index.md" for p in ops_pages)
    assert any(p.rel_path == "proxmox-mcp/index.md" for p in ops_pages)
    assert any(p.rel_path == "mikrotik-mcp/index.md" for p in ops_pages)
    assert any(p.rel_path == "nginx-proxy-manager-mcp/index.md" for p in ops_pages)
    assert any(p.rel_path == "dockerhub-mcp/index.md" for p in ops_pages)
    assert any(p.rel_path == "mygit/index.md" for p in ops_pages)
    assert any(p.rel_path == "myapt/index.md" for p in ops_pages)
    assert len(ops_pages) == 42
    assert len(renderer.select_volume_pages(pages, renderer.VOLUME_MAP["mcp"])) == 37
    assert len(renderer.select_volume_pages(pages, renderer.VOLUME_MAP["mygit"])) == 13
    assert (
        len(renderer.select_volume_pages(pages, renderer.VOLUME_MAP["integration"]))
        == 8
    )

    # Helpers: canonical_url, page_anchor, flatten edge cases, volume_title EN/ES
    assert renderer.page_anchor("qa-11x/index.md") == "page-qa-11x-index"
    assert renderer.page_anchor("raw") == "page-raw"
    assert renderer.canonical_url(site_url, "index.md") == site_url
    assert renderer.canonical_url(site_url, "mcp/index.md") == f"{site_url}mcp/"
    assert renderer.canonical_url(site_url, "downloads.md") == f"{site_url}downloads/"
    assert renderer.canonical_url(site_url, "llms.txt") == f"{site_url}llms.txt"
    assert renderer._flatten_entry("x", 42, "Overview", "") == []
    assert renderer._flatten_nav(["ignored", {"Home": "index.md"}]) == [
        renderer.ExportPage("Overview", "", "Home", "index.md")
    ]
    assert renderer.volume_title(renderer.VOLUME_MAP["complete"], "en")[0].startswith(
        "docs-11x"
    )
    assert renderer.volume_title(renderer.VOLUME_MAP["complete"], "es")[0].startswith(
        "Manual"
    )

    # Empty nav config fails closed
    bad_cfg = tmp_path / "bad.toml"
    bad_cfg.write_text('[project]\nsite_url="https://x/"\nnav=[]\n', encoding="utf-8")
    with pytest.raises(ValueError, match="non-empty"):
        renderer.load_nav_pages(bad_cfg)

    # Zensical admonitions, tabs, fenced code preservation, and link rewriting
    sample_md = (
        "# Title\n\n"
        '!!! warning "Heads Up"\n'
        "    Line one.\n\n"
        "    Line two.\n\n"
        "!!! tip\n"
        "    Default title.\n\n"
        '=== "Profile A"\n'
        "    ```bash\n"
        "    echo [untouched](other.md)\n"
        "    ```\n\n"
        "See [InVol](b.md), [OutVol](../ops-11x/index.md), [Ext](https://example.com), [Anc](#x).\n\n"
        "!!! note\n"
        "    Tail block at EOF.\n"
    )
    converted = renderer.convert_zensical_blocks(sample_md)
    assert ".admonition .admonition-warning" in converted
    assert '<p class="admonition-title">Heads Up</p>' in converted
    assert '<p class="admonition-title">Tip</p>' in converted
    assert ".tab-block" in converted
    assert '<p class="tab-title">Profile A</p>' in converted

    ctx = renderer.RenderContext(
        lang="en",
        site_url=site_url,
        docs_root=tmp_path,
        volume_anchors={"qa-11x/b.md": "page-qa-11x-b"},
    )
    rewritten = renderer.rewrite_links(converted, "qa-11x/a.md", ctx)
    assert "[InVol](#page-qa-11x-b)" in rewritten
    assert f"[OutVol]({site_url}ops-11x/)" in rewritten
    assert "[Ext](https://example.com)" in rewritten
    assert "[Anc](#x)" in rewritten
    assert "echo [untouched](other.md)" in rewritten

    # Cover + TOC HTML assembly (EN & ES)
    sample_pages = [
        renderer.ExportPage("QA-11X", "", "Overview", "qa-11x/index.md"),
        renderer.ExportPage("QA-11X", "Repos", "Lab", "qa-11x/repos/qa-11x-lab.md"),
    ]
    for lang, expected in (("en", "Table of Contents"), ("es", "Tabla de Contenidos")):
        cover = renderer.CoverContext(
            volume=renderer.VOLUME_MAP["qa-11x"],
            lang=lang,
            site_url=site_url,
            logo_svg="<svg></svg>",
            build_date="2026-12-20",
        )
        full_html = renderer.assemble_print_html(
            cover, sample_pages, "<p>Body</p>", "/print.css"
        )
        assert expected in full_html
        assert "#page-qa-11x-index" in full_html


def test_req_025_safety_guards_block_specs_proposals_and_secrets(
    tmp_path: Path,
) -> None:
    """REQ-025: Fail-closed safety blocks SEC-06 secrets, docs/specs/, and propuestas/."""
    assert renderer.check_export_safety("Clean content.\n", "ok.md") == []
    assert len(renderer.check_export_safety("See docs/specs/a.md", "a.md")) == 1
    assert len(renderer.check_export_safety("Drop into propuestas/x.md", "b.md")) == 1
    fake_aws = "AKIA" + "IOSFODNN7EXAMPLE"
    assert len(renderer.check_export_safety(f"token {fake_aws}", "c.md")) == 1

    bad_doc = tmp_path / "bad.md"
    bad_doc.write_text("Leaked docs/specs/internal.spec.md\n", encoding="utf-8")
    ctx = renderer.RenderContext("en", "https://example.com/", tmp_path, {})
    with pytest.raises(ValueError, match="docs/specs/"):
        renderer.prepare_page_markdown(
            renderer.ExportPage("S", "", "Bad", "bad.md"), ctx
        )


def test_req_022_export_cli_dry_run_fake_tools_and_error_paths(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """REQ-022 & REQ-025: CLI dry-run, stubbed pandoc/weasyprint end-to-end, limits, and errors."""
    mod = _load_export_mod()

    # Real repo dry-run validates all 67 EN/ES pages without pandoc/weasyprint
    assert (
        mod.main(
            [
                "--en-config",
                str(ZENSICAL_TOML),
                "--es-config",
                str(ZENSICAL_ES_TOML),
                "--dry-run",
                "--json",
            ]
        )
        == 0
    )
    dry_payload = json.loads(capsys.readouterr().out)
    assert dry_payload["status"] == "PASS"
    assert dry_payload["dry_run"] is True

    # Real repo dry-run in text mode (single language, relative output dir)
    assert (
        mod.main(
            [
                "--en-config",
                str(ZENSICAL_TOML),
                "--es-config",
                str(ZENSICAL_ES_TOML),
                "--output-dir",
                "site/downloads",
                "--lang",
                "es",
                "--volumes",
                "integration",
                "--dry-run",
            ]
        )
        == 0
    )
    assert "[PASS] docs-11x exports" in capsys.readouterr().out

    # End-to-end with stubbed subprocess.run for pandoc and weasyprint (works under /tmp noexec)
    def fake_run(cmd: list[str], **_kwargs: Any) -> subprocess.CompletedProcess[str]:
        if cmd[0] == "/fake/fail":
            return subprocess.CompletedProcess(cmd, 3, "", "boom")
        if cmd[0] == "/fake/weasyprint":
            Path(cmd[-1]).write_bytes(b"%PDF-1.7FAKE")
            return subprocess.CompletedProcess(cmd, 0, "", "")
        if "-o" in cmd:
            out_idx = cmd.index("-o") + 1
            Path(cmd[out_idx]).write_bytes(b"EPUB3DATA")
            return subprocess.CompletedProcess(cmd, 0, "", "")
        return subprocess.CompletedProcess(cmd, 0, "<section>HTML</section>\n", "")

    monkeypatch.setattr(mod.subprocess, "run", fake_run)
    out_dir = tmp_path / "downloads"
    assert (
        mod.main(
            [
                "--en-config",
                str(ZENSICAL_TOML),
                "--es-config",
                str(ZENSICAL_ES_TOML),
                "--output-dir",
                str(out_dir),
                "--lang",
                "en",
                "--volumes",
                "integration,mygit",
                "--pandoc-bin",
                "/fake/pandoc",
                "--weasyprint-bin",
                "/fake/weasyprint",
                "--build-date",
                "2026-12-20",
                "--json",
            ]
        )
        == 0
    )
    res = json.loads(capsys.readouterr().out)
    assert res["files_generated"] == 4
    assert (out_dir / "en" / "docs-11x-integration-en.pdf").is_file()
    assert (out_dir / "en" / "docs-11x-integration-en.epub").is_file()
    assert (out_dir / "SHA256SUMS.txt").is_file()
    manifest = json.loads((out_dir / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["total_files"] == 4

    # Cover-image absent branch in _render_epub
    isolated_root = tmp_path / "no-cover-repo"
    (isolated_root / "website" / "exporter").mkdir(parents=True)
    (isolated_root / "website" / "exporter" / "epub.css").write_text(
        "", encoding="utf-8"
    )
    no_cover_cfg = mod.ExportConfig(
        repo_root=isolated_root,
        output_dir=out_dir,
        pandoc_bin="/fake/pandoc",
        weasyprint_bin="/fake/weasyprint",
        build_date="2026-12-20",
        dry_run=False,
    )
    no_cover_ctx = renderer.CoverContext(
        volume=renderer.VOLUME_MAP["mygit"],
        lang="es",
        site_url="https://docs-11x.tecnoconsultores.net/es/",
        logo_svg="<svg></svg>",
        build_date="2026-12-20",
    )
    assert mod._render_epub(no_cover_cfg, no_cover_ctx, "# Demo\n").fmt == "epub"

    # Error paths: unknown volume, empty volume list, tool failure, missing/empty/oversized artifact
    assert mod.main(["--volumes", "nonexistent", "--dry-run"]) == 1
    assert "[FAIL]" in capsys.readouterr().err

    assert mod.main(["--volumes", " , ", "--dry-run", "--json"]) == 1
    assert json.loads(capsys.readouterr().err)["diagnostic_code"] == "DOCS-EXPORT-001"

    assert (
        mod.main(
            [
                "--en-config",
                str(ZENSICAL_TOML),
                "--output-dir",
                str(out_dir),
                "--lang",
                "en",
                "--volumes",
                "integration",
                "--pandoc-bin",
                "/fake/fail",
                "--weasyprint-bin",
                "/fake/weasyprint",
            ]
        )
        == 1
    )
    assert "boom" in capsys.readouterr().err

    with pytest.raises(RuntimeError, match="Missing export artifact"):
        mod._record_artifact(tmp_path / "nope.pdf", tmp_path, ("x", "en", "pdf"))

    empty_file = tmp_path / "empty.pdf"
    empty_file.write_bytes(b"")
    with pytest.raises(RuntimeError, match="Empty export artifact"):
        mod._record_artifact(empty_file, tmp_path, ("x", "en", "pdf"))

    big_file = tmp_path / "big.pdf"
    big_file.write_bytes(b"1234567890")
    monkeypatch.setattr(mod, "MAX_CLOUDFLARE_FILE_BYTES", 5)
    with pytest.raises(RuntimeError, match="25 MiB"):
        mod._record_artifact(big_file, tmp_path, ("x", "en", "pdf"))

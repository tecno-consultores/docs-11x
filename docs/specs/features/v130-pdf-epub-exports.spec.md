<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (C) 2026 Tecno Consultores -->

# Feature Spec: Offline PDF & ePUB 3 Documentation Exports (`docs-11x`)

- **Spec-ID:** SPEC-DOCS-11X-V130
- **Status:** APPROVED
- **Origin:** FORWARD
- **Scope:** `website/exporter/Dockerfile`, `website/exporter/print.css`, `website/exporter/epub.css`, `scripts/export_renderer.py`, `scripts/export-docs.py`, `scripts/build-exports.sh`, `scripts/validate-docs.py`, `scripts/deploy-cloudflare.sh`, `scripts/run-bash-kcov.py`, `website/docs/downloads.md`, `website/docs-es/downloads.md`, `website/docs/index.md`, `website/docs-es/index.md`, `website/docs/_headers`, `website/docs/stylesheets/extra.css`, `website/docs-es/stylesheets/extra.css`, `zensical.toml`, `zensical.es.toml`, `Makefile`, `tests/unit/test_docs_site.unit.py`, `tests/unit/test_export_docs.unit.py`, `tests/bats/build_exports.bats`, `CHANGELOG.md`, `CHANGELOG.es.md`
- **Updated:** 2026-12-20
- **Approved-By:** User (`2026-12-20`)

## 1. Requirements (EARS)

- **REQ-022** `[MUST]` (`Ubiquitous`): THE SYSTEM SHALL generate **24 deterministic offline documentation artifacts** (`6` volumes × `2` languages EN/ES × `2` formats PDF + ePUB 3) directly into `site/downloads/{en,es}/` (never committed to Git), covering `complete`, `qa-11x`, `ops-11x`, `integration`, `mcp`, and `mygit`, plus `site/downloads/SHA256SUMS.txt` and `site/downloads/manifest.json`, inside a hardened non-root read-only `--network none` Docker exporter image (`website/exporter/Dockerfile`, `WeasyPrint` + `Pandoc` + local open-source fonts).
- **REQ-023** `[MUST]` (`Ubiquitous`): THE SYSTEM SHALL render PDFs with an editorial light print theme featuring a Direction C `11X` cover page (Cyan `#0891b2` + Tecno Consultores Green `#46b074`), clickable table of contents, `@page` running headers and page numbers, styled Zensical admonitions/tabs, and intact monospace ASCII diagrams, while rendering navigable ePUB 3 books with embedded metadata and cover art, plus `@media print` styling in byte-identical `stylesheets/extra.css`.
- **REQ-024** `[MUST]` (`Ubiquitous`): THE SYSTEM SHALL provide 1:1 mirrored bilingual download pages (`website/docs/downloads.md` and `website/docs-es/downloads.md`) linked from navigation as a dedicated top-level tab (keeping `Home`/`Inicio` as a direct `index.md` leaf and `llms.txt <= 4,096 B`), homepages, and `/downloads/*` Cloudflare `_headers`.
- **REQ-025** `[MUST]` (`Unwanted`): IF any exported PDF/ePUB contains unredacted `SEC-06` secrets, internal `*spec*` or `propuestas/` references, exceeds Cloudflare Pages' `25 MiB` single-file limit, or fails `SHA256SUMS.txt` verification, THEN `scripts/export-docs.py`, `scripts/validate-docs.py`, and `scripts/deploy-cloudflare.sh` SHALL fail closed with non-zero exit code.

## 2. Out of Scope (Anti-YAGNI)

- Committing compiled `.pdf` or `.epub` binary artifacts into Git history.
- Using external CDN fonts, web requests at render time, or LaTeX toolchains requiring multi-gigabyte TeXLive installations.
- Running full WeasyPrint/Pandoc Docker image builds inside GitHub Actions PR CI (offline unit tests validate 100% of Python/Bash export logic; full 24-file rendering runs locally in Rule Zero Docker before Cloudflare Pages deployment).

## 3. Conformance Matrix

| REQ-ID | Priority | Status | Implementation | Verification Test | Notes |
| :--- | :---: | :---: | :--- | :--- | :--- |
| REQ-022 | MUST | PASS | `website/exporter/Dockerfile`, `scripts/export-docs.py`, `scripts/build-exports.sh` | `tests/unit/test_export_docs.unit.py`, `tests/bats/build_exports.bats` | 24 files (`6` volumes × EN/ES × PDF/ePUB, `7.06 MB` total, `24/24` SHA-256 OK) |
| REQ-023 | MUST | PASS | `website/exporter/print.css`, `website/exporter/epub.css`, `scripts/export_renderer.py`, `website/docs/stylesheets/extra.css`, `website/docs-es/stylesheets/extra.css` | `tests/unit/test_export_docs.unit.py` | Editorial light single-page 11X cover + TOC + `@page` + ePUB 3 + `@media print` visually verified |
| REQ-024 | MUST | PASS | `website/docs/downloads.md`, `website/docs-es/downloads.md`, `zensical.toml`, `zensical.es.toml`, `website/docs/_headers` | `tests/unit/test_docs_site.unit.py` | 1:1 EN/ES (`67` pages), `Home`/`Inicio` leaf preserved, dedicated `Downloads`/`Descargas` tab (`len(nav) == 7`), `llms.txt <= 4,096 B` |
| REQ-025 | MUST | PASS | `scripts/export-docs.py`, `scripts/validate-docs.py`, `scripts/deploy-cloudflare.sh` | `tests/unit/test_export_docs.unit.py` | Fail-closed `SEC-06`, `< 25 MiB`, SHA-256 verification, `100%` Python / `96.4%` Bash kcov |

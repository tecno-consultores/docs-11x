<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (C) 2026 Tecno Consultores -->

# 📜 Changelog — `docs-11x`

> 🌐 **Language:** **English (Canonical)** · [🇪🇸 Leer en Español](CHANGELOG.es.md)

All notable changes to `tecno-consultores/docs-11x` are documented in this file following [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Fixed
- Replaced blocked `npm install` / `npx` invocations in `scripts/run-qa11x-cli.sh` (`--prefetch-dir` and `QA_OFFLINE=0` fallback) with `pnpm add --dir /qa11x-cli --ignore-scripts` and `pnpm dlx --yes` for full compatibility with hardened `sinfallas/base-node-ionic:26` in GitHub Actions CI, locked by Python and BATS regression tests.

### Added
- Initial **Phase 1** implementation of the unified bilingual (EN `/` + ES `/es/`) Zensical technical documentation portal for the 11X Family (`https://docs-11x.tecnoconsultores.net/`), certified under **Standard QA-11X Enterprise Pure Thin-Repo** (`SPEC-DOCS-11X`).
- Dual `zensical.toml` and `zensical.es.toml` configurations with 5 top-level `navigation.tabs`, `font = false`, `anchor_linenums = false`, DevSecOps 11X WCAG 2.1/2.2 AA dark-first/light/system palette in byte-identical `stylesheets/extra.css`, per-page EN↔ES language switcher (`website/overrides/partials/alternate.html`), and `hreflang="x-default"` (`website/overrides/main.html`).
- Complete 1:1 EN and ES technical documentation verified against all 11 sibling repositories (`10` QA-11X repos, `13` modular skills, `ops-11x`, `QA↔Ops` frozen contracts, and `MCP & AI Agents` playbooks), preserving all Phase 2 `301` redirect target slugs.
- Zero-dependency Python 3.15 stdlib engines (`scripts/generate-llms-txt.py` with `--check`/`--json` and `scripts/validate-docs.py` with EN↔ES parity, link/anchor integrity, `SEC-06`, spec isolation, `extra.css` parity, and Phase 2 slug checks).
- Hardened Rule Zero Docker manifests (`docker-compose.docs.yml`, `docker-compose.qa.yml`), Cloudflare Pages local deployer (`wrangler.toml`, OWASP OSHP `_headers`, `robots.txt`, pinned `website/deployer/Dockerfile`, and `scripts/deploy-cloudflare.sh` with `0600` credential and artifact guards).
- Verification-only `.github/workflows/ci.yml` (`permissions: contents: read`, SHA-40 pinned actions), Pytest (`>= 95%` line+branch), BATS + rootless `kcov` (`>= 95%`), offline trimodal lab (`tests/lab/`, `scripts/run-docs-lab.sh`), FINOS CALM architecture (`architecture/docs-11x.calm.json`), and Graphify AST graph.

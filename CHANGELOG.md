<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (C) 2026 Tecno Consultores -->

# 📜 Changelog — `docs-11x`

> 🌐 **Language:** **English (Canonical)** · [🇪🇸 Leer en Español](CHANGELOG.es.md)

All notable changes to `tecno-consultores/docs-11x` are documented in this file following [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- **Unified Ecosystem Interconnection Map & Easy-Install Guide (`integration/ecosystem-map-and-setup.md`, EN + ES):**
  - Added the canonical bilingual guide (`66` EN / `66` ES pages) explaining to both humans and AI coding agents how all 5 pillars of the 11X ecosystem (`mygit`, `QA-11X`, `Ops-11X`, `Proxmox MCP`, `MikroTik MCP`) interconnect via deterministic JSON/SARIF/contract boundaries without sharing credentials or mutating across privilege domains.
  - Included a quick tool decision matrix, 4 copy-paste role-based installation profiles (`Profile A` Developer workstation, `Profile B` Infra/DevOps operator, `Profile C` Hypervisor/Network SRE, `Profile D` Remote Ubuntu target host), a unified read-only `mcp_config.json` template, and a 4-step AI agent session bootstrap protocol.
  - Cross-linked from `zensical*.toml` (`QA↔Ops Integration`), portal homepages, `integration/index.md`, `mcp/index.md`, and `mcp/agent-playbook.md`, with regression coverage (`test_req_021_ecosystem_map_and_easy_install_guide`) and updated `llms.txt` / `llms-full.txt`.
- **MikroTik MCP (`@sinfallas/mcp-mikrotik-rest` `v2.0.0`) Documentation Consolidation (EN + ES):**
  - Added 4 EN + 4 ES technical reference pages under `mikrotik-mcp/` (`index`, `tools-and-profiles`, `cis-cve-and-drift`, `setup-http-and-cli`) nested in `MCP & AI Agents` covering all `29` tools (`25` RO + `4` Safe Mode 60s), `5` profiles, `9` typed blueprints, `9/10` SOP prompts, `5/6` `mikrotik://` resources, `36`-directive RouterOS v7 CIS benchmark, NIST NVD v2.0 CVEs, local `0600` SARIF 2.1.0 / RoSGrid Federation Bundle v1 export, Ed25519 config drift, Stateless Streamable HTTP (RBAC/JWT/RFC 9728/OTLP), and `9` CLI subcommands (`65` EN / `65` ES pages, `5` MCP servers / `84` cataloged tools).
  - Compacted grouped nav rendering in `scripts/generate-llms-txt.py` so `website/docs/llms.txt` stays deterministically under the `4,096 B` budget while preserving clickable links to all sections.
- **Single-Writer Proposals Inbox Protocol (`propuestas/`):**
  - Added `/propuestas/` to `.gitignore` and `**/propuestas` to `.trivy.yaml`, and documented the single-writer sibling-repo intake workflow (`propuestas/YYYY-MM-DD-<project>-<slug>.md` -> archive in `propuestas/implementados-no-tocar/`) in `AGENTS.md`, `CONTRIBUTING.md`, and `CONTRIBUTING.es.md`.
  - Extended `scripts/validate-docs.py` and `tests/unit/test_docs_site.unit.py` with fail-closed `DOCS-VAL-PROPOSALS` guards verifying `/propuestas/` in `.gitignore` and zero proposal leakage into `website/docs*/`, `site/`, `llms.txt`, or `llms-full.txt`.
- **Unified 11X Monogram Brand Identity (Direction C), `UI-11X-03` Favicons & OpenGraph (`SPEC-DOCS-11X-V120`, `REQ-015..REQ-018`):**
  - Replaced the generic `lucide/shield-check` header icon with the custom Direction C geometric `11X` monogram SVG (`assets/logo.svg` & `favicons/favicon.svg`, `900 B`, byte-identical across EN and ES, Electric Cyan `#22d3ee` + Tecno Consultores Green `#46b074` + crisp `#f1f5f9` `X` & twin-folio bar) in `zensical.toml`, `zensical.es.toml`, and `stylesheets/extra.css`.
  - Replaced legacy footer social icons (`lucide/shield-check` and `lucide/server`) with custom Direction C `11X` monogram SVGs for QA-11X (`website/overrides/.icons/brand/qa-11x.svg`) and Ops-11X (`website/overrides/.icons/brand/ops-11x.svg`), aligned the ES Ops-11X footer link to `/es/`, added `.md-social__link svg.tc-brand-icon` styling, and locked fail-closed `DOCS-VAL-BRAND` regression guards in `scripts/validate-docs.py` and `tests/unit/test_docs_site.unit.py`.
  - Shipped full `UI-11X-03` favicon & PWA manifest kit (`favicon.ico` multi-frame `16/32/48`, `favicon-32x32.png`, `favicon-48x48.png`, `apple-touch-icon.png` `180x180`, `icon-192.png`, `icon-512.png`, `icon-512-maskable.png`, `site.webmanifest` with separate `any`/`maskable` entries) and deterministic `1200x630` DevTools `brand/og-default.jpg` wired in `website/overrides/main.html` and `website/docs/_headers`.
  - Extended `scripts/validate-docs.py`, `tests/unit/test_docs_site.unit.py`, and `tests/lab/run_trimodal_lab.py` with fail-closed `DOCS-VAL-BRAND` and compiled `site/` brand artifact verification.
- **Proxmox MCP (`@sinfallas/mcp-proxmox-rest` `v1.0.0` GA) & `mygit` (`v2.4.0`) Documentation Consolidation (`SPEC-DOCS-11X-V110`, `REQ-011..REQ-014`):**
  - Added 4 EN + 4 ES technical reference pages under `proxmox-mcp/` (`index`, `tools-and-profiles`, `cis-cve-and-migration`, `deployment-and-semaphore`) nested in `MCP & AI Agents` (`55` total cataloged MCP tools across `4` servers).
  - Consolidated all 11 EN + 11 ES `mygit` documentation pages under the new 6th top-level tab `mygit CLI` (`website/docs/mygit/` and `website/docs-es/mygit/`), preserving exact slug structure (`getting-started/`, `guides/`, `reference/`, `ai-agents/`) for `1:1` HTTP `301` redirects from `mygit.sinfallas.org` and replacing legacy `llms*.txt` URLs with canonical `docs-11x` endpoints (`61` EN / `61` ES pages, `llms.txt = 3,890 B <= 4,096 B`).

### Changed
- **Cross-Repository Audit & Full Ecosystem Sync (`QA-11X v3.24.0`, Satellites & Cross-References EN + ES):**
  - Synchronized `QA-11X` to **`v3.24.0`** with **`46` static security rules** (`+QA-IGNORE-FORBIDDEN`), `13+1` certify checks, `package-antigravity-plugin.sh`, `grep`-free `install-skill.sh`, and 2-step TMS DNS rebinding guards across `index`, `mcp/{index,qa-11x-tools,skills/qa-11x-architect}`, `qa-11x/{index,quickstart,security}`, and `qa-11x/repos/{qa-11x,qa-11x-ecosystem}` (EN + ES).
  - Aligned satellite repository pages and `qa-11x-ecosystem` inventory with verified upstream releases (`qa-11x-website v2.0.0`, `qa-11x-ci-adapters v1.1.1`, `qa-11x-bench v1.0.1`, `qa-11x-lab v1.3.1`, `qa-11x-fleet-sync v1.1.1`, `qa-11x-compliance-bundle v1.2.1`), aligned `ops-11x/engine-and-rules` (`9` public entrypoints + `18` helpers + `__init__.py`) and `integration/{index,end-to-end-flow}` (`contracts/v1.1.0-freeze.json` + Proxmox/MikroTik SARIF federation), and unified the skills index to **`16` skills** (`13` QA-11X + `ops-11x-architect` + Proxmox MCP + MikroTik MCP) alongside `mcp/agent-playbook` cross-references.
- **Ops-11X `v1.1.0` Release & Hardening Sync (`ops-11x@1.1.0`, `@sinfallas/mcp-ops-11x@1.1.0`, `base-ops-11x:1.1.0`, Launchpad `1.1.0-1`):**
  - Updated EN/ES `index`, `mcp/{index,ops-11x-tools}`, `integration/contracts`, `ops-11x/{index,quickstart,engine-and-rules,security-and-dr,blueprints,packaging-launchpad}`, `tests/unit/test_docs_site.unit.py`, and regenerated `website/docs/llms.txt` + `website/docs/llms-full.txt`.
  - Synced `sinfallas/base-ops-11x:1.1.0` (`linux/amd64`, digest `sha256:c3e14331...`, `15/15` verified binaries, `0` Python CVEs, `0` secrets, transparently noting `148` Debian `13.8` OS CVEs + `171` Go binary CVEs and `linux/arm64` tracked for `v1.1.1`), added active `contracts/v1.1.0-freeze.json` alongside intact `v1.0.0`, documented `deploy_gate.py` fail-closed `backup_verified=False` / `--hmac-key-file` / optional `cosign verify-blob`, async hardened `engineBridge.ts`, `SEC-06`/`_drift_ssrf.py`/`_k8s_rules.py`/tiered `mutmut` hardening, removal of orphaned `scripts/audit-edge.sh`, and Launchpad `1.1.0-1` packages (`ops-11x-target-host` `91a1550` with `flock` + `util-linux` + `0660` audit log + compose-root allowlist; `ops-11x-runner-host` `2b7dbd9`).
- **`mygit v2.5.0` & Proxmox MCP Official Portal Sync (EN + ES):**
  - Updated `mygit` references to `mygit-cli@2.5.0` / `@v2.5.0` / `2.5.x` across `index`, `mygit/getting-started/installation`, and `mygit/reference/testing-security`, reflecting `--read-only` Docker QA, combined `--cov-append` `>= 95%` coverage, BATS (`make qa-bats`), opt-in `make qa-mutation`, centralized docs in `docs-11x` (retiring standalone `make docs-*`), and `v2.5.0` security guardrails.
  - Added canonical product portal links to `https://mcp-proxmox-rest.tecnoconsultores.net/` (EN) and `https://mcp-proxmox-rest.tecnoconsultores.net/es/` (ES) in `proxmox-mcp/index` and home portal callout.
- **Ops-11X 4-Piece Distribution Architecture & Latest Releases Sync (`ops-11x@1.0.3`, `@sinfallas/mcp-ops-11x@1.0.4`, `base-ops-11x:1.0.2`, `ppa:sinfallas/stuff`):**
  - Updated EN/ES `index`, `ops-11x/{index,quickstart,engine-and-rules,packaging-launchpad}`, `mcp/{index,ops-11x-tools}`, and `integration/contracts` (plus regenerated `website/docs/llms.txt` and `website/docs/llms-full.txt`).
  - Documented the complete 4-layer architecture diagram and responsibility matrix clarifying that all 4 pieces are not required on the same machine (`ops-11x@1.0.3` PyPI single source of truth, thin TypeScript `@sinfallas/mcp-ops-11x@1.0.4` npmjs adapter + PyPI prerequisite + 4-step `engineBridge.ts` resolution + `OPS11X_PYTHON_BIN` + MCP client JSON config, self-contained 15-tool `sinfallas/base-ops-11x:1.0.2` Docker image pinned to `sha256:0a3ca53f...` with verified `-c` offline check, and remote-server-only Ubuntu 24.04/26.04 LTS `.deb` packages on `ppa:sinfallas/stuff`).
- **Ops-11X `v1.0.2` & Published `@sinfallas/mcp-ops-11x@1.0.2` Sync:** Updated EN/ES `ops-11x/{index,quickstart}` and `mcp/{index,ops-11x-tools}` (plus regenerated `website/docs/llms-full.txt`) to reflect `ops-11x v1.0.2`, live npmjs publication (`npx -y @sinfallas/mcp-ops-11x --stdio`), Git-installable CLI (`uv tool install`), and live `ppa:sinfallas/stuff` packages.

## [1.0.1] - 2026-12-19

### Changed
- **Live Launchpad PPA (`ppa:sinfallas/stuff`) & `ROADMAP.md` Parity:**
  - Documented the live signed Ubuntu 24.04 (`noble`) / 26.04 (`resolute`) PPA packages (`qa-11x-compliance-bundle`, `qa-11x-fleet-sync`, `ops-11x-target-host`, `ops-11x-runner-host`) across EN/ES repo guides, `ops-11x/packaging-launchpad`, and `integration/local-sovereignty`, and regenerated `website/docs/llms.txt` + `website/docs/llms-full.txt`.
  - Graduated Phase 2 in `ROADMAP.md` to match `ROADMAP.es.md` (`100%` complete).
- **Graduated Phase 2 (`100%`) — Ecosystem Handoff & `qa-11x-website` `ADR-002` Sync:**
  - Graduated Phase 2 out of `ROADMAP.{md,es.md}` following live Cloudflare Pages publication (`https://docs-11x.tecnoconsultores.net/`), `qa-11x-website` `ADR-002` simplification (`10` canonical EN/ES product routes, `5` desktop header links with `Docs ↗`, and `56` allowlisted HTTP `301` redirects across `_worker.js`, `public/_redirects`, and `nginx/default.conf`), and canonical bilingual `docs-11x` links in `README.{md,es.md}` across all `12` sibling repositories (`10` QA-11X repos + `ops-11x` + `ops-11x-website`).
  - Synchronized `website/docs/qa-11x/repos/qa-11x-website.md` and `website/docs-es/qa-11x/repos/qa-11x-website.md` (and regenerated `website/docs/llms.txt` + `website/docs/llms-full.txt`) to document the active `ADR-002` product portal architecture (`10` routes, `5` header links, `56` allowlisted `301` redirects with strict `404` on unknown slugs, `321` synced upstream manifest artifacts, and redesigned value-proposition homepage).

### Fixed
- Replaced blocked `npm install` / `npx` invocations in `scripts/run-qa11x-cli.sh` (`--prefetch-dir` and `QA_OFFLINE=0` fallback) with `pnpm add --dir /qa11x-cli --ignore-scripts` and `pnpm dlx --yes` for full compatibility with hardened `sinfallas/base-node-ionic:26` in GitHub Actions CI, locked by Python and BATS regression tests.

## [1.0.0] - 2026-12-18

### Added
- Initial **Phase 1** implementation of the unified bilingual (EN `/` + ES `/es/`) Zensical technical documentation portal for the 11X Family (`https://docs-11x.tecnoconsultores.net/`), certified under **Standard QA-11X Enterprise Pure Thin-Repo** (`SPEC-DOCS-11X`).
- Dual `zensical.toml` and `zensical.es.toml` configurations with 5 top-level `navigation.tabs`, `font = false`, `anchor_linenums = false`, DevSecOps 11X WCAG 2.1/2.2 AA dark-first/light/system palette in byte-identical `stylesheets/extra.css`, per-page EN↔ES language switcher (`website/overrides/partials/alternate.html`), and `hreflang="x-default"` (`website/overrides/main.html`).
- Complete 1:1 EN and ES technical documentation verified against all 11 sibling repositories (`10` QA-11X repos, `13` modular skills, `ops-11x`, `QA↔Ops` frozen contracts, and `MCP & AI Agents` playbooks), preserving all Phase 2 `301` redirect target slugs.
- Zero-dependency Python 3.15 stdlib engines (`scripts/generate-llms-txt.py` with `--check`/`--json` and `scripts/validate-docs.py` with EN↔ES parity, link/anchor integrity, `SEC-06`, spec isolation, `extra.css` parity, and Phase 2 slug checks).
- Hardened Rule Zero Docker manifests (`docker-compose.docs.yml`, `docker-compose.qa.yml`), Cloudflare Pages local deployer (`wrangler.toml`, OWASP OSHP `_headers`, `robots.txt`, pinned `website/deployer/Dockerfile`, and `scripts/deploy-cloudflare.sh` with `0600` credential and artifact guards).
- Verification-only `.github/workflows/ci.yml` (`permissions: contents: read`, SHA-40 pinned actions), Pytest (`>= 95%` line+branch), BATS + rootless `kcov` (`>= 95%`), offline trimodal lab (`tests/lab/`, `scripts/run-docs-lab.sh`), FINOS CALM architecture (`architecture/docs-11x.calm.json`), and Graphify AST graph.

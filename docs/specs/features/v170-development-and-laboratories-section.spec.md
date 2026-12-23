<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (C) 2026 Tecno Consultores -->

# Feature Spec: Dedicated Bilingual Development & Laboratories Section (`docs-11x`)

- **Spec-ID:** SPEC-DOCS-11X-V170
- **Status:** APPROVED
- **Origin:** FORWARD
- **Scope:** `zensical.toml`, `zensical.es.toml`, `scripts/export_renderer.py`, `website/docs/development/**`, `website/docs-es/development/**`, `website/docs/index.md`, `website/docs-es/index.md`, `website/docs/downloads.md`, `website/docs-es/downloads.md`, `website/docs/qa-11x/repos/qa-11x-lab.md`, `website/docs-es/qa-11x/repos/qa-11x-lab.md`, `website/docs/integration/governance-security-and-licenses.md`, `website/docs-es/integration/governance-security-and-licenses.md`, `website/docs/hostgrid/quickstart-and-deployment.md`, `website/docs-es/hostgrid/quickstart-and-deployment.md`, `website/docs/llms.txt`, `website/docs/llms-full.txt`, `tests/unit/test_docs_site.unit.py`, `tests/unit/test_export_docs.unit.py`, `CHANGELOG.md`, `CHANGELOG.es.md`
- **Updated:** 2026-12-23
- **Approved-By:** User (`2026-12-23` — dedicated `Development` / `Desarrollo` section, Git push, Cloudflare Pages deploy & cache purge)

## 1. Requirements (EARS)

- **REQ-049** `[MUST]` (`Ubiquitous`): THE SYSTEM SHALL provide a dedicated top-level navigation section named **`Development`** in `zensical.toml` and **`Desarrollo`** in `zensical.es.toml` (placed immediately before `Downloads` / `Descargas`), separated cleanly from end-user usage documentation, with exact 1:1 EN/ES parity across 5 pages (`development/index.md`, `development/workflow-and-sdd.md`, `development/laboratories.md`, `development/releases-and-publishing.md`, `development/docs-11x-maintenance.md`) totaling `84` EN and `84` ES pages.
- **REQ-050** `[MUST]` (`Ubiquitous`): THE SYSTEM SHALL document all three laboratory layers in `development/laboratories.md` (the `6` standalone Ground-Truth repositories — `qa-11x-lab`, `ops-11x-lab`, `hostgrid-lab`, `mcp-proxmox-lab`, `mcp-mikrotik-lab`, `mygit-lab` — including directory topology `LAB_UPSTREAM_DIR`/`SANDBOX_DIR`, full `./harness/run-lab.sh` CLI contract, `SEC-01` `.env*` masking, Socketless Chaos Proxy, and Promptfoo Mode 1/2; the `10`-repo embedded `QA-LAB-11X-STD` standard; and specialized/live labs `run-ops-lab.sh`, `run-image-lab.sh`, `run-docs-lab.sh`, `qa-11x-hub` live lab, and MikroTik `live-chr-suite.mjs`) alongside both ecosystem control planes (`qa-11x-ecosystem` and `ops-11x-ecosystem`), end-to-end development/SDD workflows, pre-release anti-regression guards (`G1–G5`) with sovereign 6-channel publishing runbooks, and `docs-11x` evergreen maintenance.
- **REQ-051** `[MUST]` (`Ubiquitous`): THE SYSTEM SHALL expose a dedicated `development` PDF & ePUB 3 export volume (`docs-11x-development-{en,es}.{pdf,epub}`) in `scripts/export_renderer.py` and `website/docs*/downloads.md` while keeping the `complete` manual inclusive of all `83` non-downloads pages, updating cross-links from `index.md`, `qa-11x/repos/qa-11x-lab.md`, and `integration/governance-security-and-licenses.md` (explicitly classifying `hostgrid-lab` as `GPL-3.0-only`, `mygit-lab` as `GPL-2.0-only`, and `ops-11x-ecosystem` plus MIT labs under `MIT`), and removing the residual version pin from `hostgrid/quickstart-and-deployment.md`.
- **REQ-052** `[MUST]` (`Unwanted`): IF any new or modified page under `website/docs/` or `website/docs-es/` violates `DOCS-VAL-EVERGREEN`, leaks internal spec or proposals inbox paths, breaks EN/ES parity or anchors, or causes `website/docs/llms.txt` to exceed `4,096` bytes, THEN `scripts/validate-docs.py`, `scripts/generate-llms-txt.py --check`, and `tests/unit/` SHALL fail closed before commit or deployment.

## 2. Out of Scope (Anti-YAGNI)

- Renaming or removing any existing Phase 2 redirect target slug or moving user-facing quickstart/usage guides into `development/`.
- Weakening `_SPEC_LEAK_RE`, `_PROPOSALS_LEAK_RE`, or `DOCS-VAL-EVERGREEN` security/evergreen validation rules.
- Modifying any sibling repository outside `/home/sinfallas/webs/docs-11x`.

## 3. Conformance Matrix

| REQ-ID | Priority | Status | Implementation | Verification Test | Notes |
| :--- | :---: | :---: | :--- | :--- | :--- |
| REQ-049 | MUST | PASS | `zensical.toml:L128`, `zensical.es.toml:L128`, `website/docs/development/index.md:L1`, `website/docs-es/development/index.md:L1` | `tests/unit/test_docs_site.unit.py:L1605` | Dedicated `Development` / `Desarrollo` top-level nav with 5 EN/ES pages (`84` total) |
| REQ-050 | MUST | PASS | `website/docs/development/laboratories.md:L1`, `website/docs/development/workflow-and-sdd.md:L1`, `website/docs/development/releases-and-publishing.md:L1`, `website/docs/development/docs-11x-maintenance.md:L1` | `tests/unit/test_docs_site.unit.py:L1605` | Complete 3-layer lab reference, both control planes, SDD/EARS, G1–G5 & publishing, docs-11x maintenance |
| REQ-051 | MUST | PASS | `scripts/export_renderer.py:L121`, `website/docs/downloads.md:L20`, `website/docs-es/downloads.md:L20`, `website/docs/integration/governance-security-and-licenses.md:L13`, `website/docs/hostgrid/quickstart-and-deployment.md:L133` | `tests/unit/test_export_docs.unit.py:L36`, `tests/unit/test_docs_site.unit.py:L1605` | Dedicated `development` PDF/ePUB volume, SPDX lab licenses, evergreen HostGrid lab row, cross-links |
| REQ-052 | MUST | PASS | `website/docs/llms.txt:L1`, `website/docs/llms-full.txt:L1`, `CHANGELOG.md:L12`, `CHANGELOG.es.md:L12` | `tests/unit/test_docs_site.unit.py:L1605` | `llms.txt <= 4,096 B`, 0 `DOCS-VAL-EVERGREEN`/spec/proposals leaks, 100% test coverage |

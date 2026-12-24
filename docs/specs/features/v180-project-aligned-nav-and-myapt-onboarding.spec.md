<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (C) 2026 Tecno Consultores -->

# Feature Spec: Project-Aligned Navigation (`Ops-11X` / `QA-11X`) & `myapt` Bilingual Onboarding (`docs-11x`)

- **Spec-ID:** SPEC-DOCS-11X-V180
- **Status:** APPROVED
- **Origin:** FORWARD
- **Scope:** `zensical.toml`, `zensical.es.toml`, `scripts/generate-llms-txt.py`, `scripts/evergreen_rules.py`, `scripts/export_renderer.py`, `website/docs/myapt/**`, `website/docs-es/myapt/**`, `website/docs/index.md`, `website/docs-es/index.md`, `website/docs/ops-11x/{index,packaging-launchpad}.md`, `website/docs-es/ops-11x/{index,packaging-launchpad}.md`, `website/docs/integration/{contracts,ecosystem-map-and-setup,governance-security-and-licenses}.md`, `website/docs-es/integration/{contracts,ecosystem-map-and-setup,governance-security-and-licenses}.md`, `website/docs/hostgrid/patching-and-governance.md`, `website/docs-es/hostgrid/patching-and-governance.md`, `website/docs/mcp/index.md`, `website/docs-es/mcp/index.md`, `website/docs/development/{index,laboratories}.md`, `website/docs-es/development/{index,laboratories}.md`, `website/docs/downloads.md`, `website/docs-es/downloads.md`, `website/docs/llms.txt`, `website/docs/llms-full.txt`, `tests/unit/test_docs_site.unit.py`, `tests/unit/test_export_docs.unit.py`, `CHANGELOG.md`, `CHANGELOG.es.md`
- **Updated:** 2026-12-24
- **Approved-By:** User (`2026-12-24` — move `mygit` into `Ops-11X`, place every project MCP inside its owning project section, onboard `myapt` + `myapt-lab`, commit, push, deploy to Cloudflare Pages & purge cache)

## 1. Requirements (EARS)

- **REQ-053** `[MUST]` (`Ubiquitous`): THE SYSTEM SHALL organize top-level navigation in `zensical.toml` and `zensical.es.toml` into 6 symmetrical bilingual sections (`Home`/`Inicio`, `QA-11X`, `Ops-11X`, `QA↔Ops Integration`/`Integración QA↔Ops`, `Development`/`Desarrollo`, `Downloads`/`Descargas`) such that every project's MCP documentation resides under its owning project section (`QA-11X` owns `mcp/qa-11x-tools.md`, `mcp/skills/**`, and `qa-11x/repos/qa-11x-ui.md`; `Ops-11X` owns `mcp/ops-11x-tools.md`, `hostgrid/**`, `proxmox-mcp/**`, `mikrotik-mcp/**`, `nginx-proxy-manager-mcp/**`, `mygit/**`, and `myapt/**`), while cross-ecosystem `mcp/index.md` and `mcp/agent-playbook.md` reside under `QA↔Ops Integration`, preserving 100% of existing canonical URL slugs and all 27 Phase 2 redirect slugs.
- **REQ-054** `[MUST]` (`Ubiquitous`): THE SYSTEM SHALL provide 1:1 mirrored EN (`website/docs/myapt/{index,commands}.md`) and ES (`website/docs-es/myapt/{index,commands}.md`) evergreen documentation for `myapt` (pure Python `3.11+` stdlib parallel APT CLI, `.deb`-only Launchpad PPA `ppa:sinfallas/stuff`, native DEB822 + OpenPGP v4, Dual-UX `--json` & `MYAPT_JSON=1`, semantic exit codes `0,1,2,4,5,6`, anti-SSRF & `MYAPT_READ_ONLY=1`, and HostGrid Day-2 `/etc/hostgrid/agent.json` boundary under `OPS-DEPLOY-GATE-01`), register `myapt-lab` (`QA-LAB-11X-STD`, Groups A–F) in `development/laboratories.md`, cross-link `myapt` across portal pages, and extend `scripts/evergreen_rules.py` to block volatile `myapt`/`myapt-lab` version pins.
- **REQ-055** `[MUST]` (`Ubiquitous`): THE SYSTEM SHALL compact multi-directory direct section pages per parent directory in `scripts/generate-llms-txt.py` (keeping `website/docs/llms.txt <= 4,096` bytes with `CC <= 5`, `mypy --strict`, and `>= 95%` branch coverage) and align PDF & ePUB 3 export volume definitions in `scripts/export_renderer.py` so `qa-11x`, `ops-11x`, and `integration` match their owning navigation sections while preserving all existing download volume slugs (`complete`, `qa-11x`, `ops-11x`, `integration`, `mcp`, `mygit`, `development`).
- **REQ-056** `[MUST]` (`Unwanted`): IF any updated page, navigation move, or generated artifact breaks EN/ES parity, internal links, Phase 2 slugs, `DOCS-VAL-EVERGREEN`, `SEC-06`, or `llms.txt <= 4,096 B`, THEN `scripts/validate-docs.py`, `scripts/generate-llms-txt.py --check`, and `tests/unit/` SHALL fail closed prior to commit, push, or Cloudflare deployment.

## 2. Out of Scope (Anti-YAGNI)

- Applying `propuestas/2026-12-24-ops-11x-wave3-simplified-stack-no-ansible.md` before Wave 3 implementation and Rule Zero certification complete in sibling repositories.
- Renaming existing file paths (`mygit/**`, `mcp/**`, `proxmox-mcp/**`, `mikrotik-mcp/**`, `nginx-proxy-manager-mcp/**`, `hostgrid/**`) that would break published URLs or Phase 2 redirects.
- Modifying any sibling repository outside `/home/sinfallas/webs/docs-11x`.

## 3. Conformance Matrix

| REQ-ID | Priority | Status | Implementation | Verification Test | Notes |
| :--- | :---: | :---: | :--- | :--- | :--- |
| REQ-053 | MUST | PASS | `zensical.toml:L19`, `zensical.es.toml:L19` | `tests/unit/test_docs_site.unit.py:L1820` | 6 project-aligned tabs, all MCPs under owning project, `mygit` + `myapt` inside `Ops-11X`, 27 Phase 2 slugs preserved |
| REQ-054 | MUST | PASS | `website/docs/myapt/index.md:L1`, `website/docs/myapt/commands.md:L1`, `website/docs-es/myapt/index.md:L1`, `website/docs-es/myapt/commands.md:L1`, `scripts/evergreen_rules.py:L46` | `tests/unit/test_docs_site.unit.py:L1820` | 100% evergreen `myapt` + `myapt-lab` docs, HostGrid Day-2 contract, and `DOCS-VAL-EVERGREEN` guard |
| REQ-055 | MUST | PASS | `scripts/generate-llms-txt.py:L175`, `scripts/export_renderer.py:L73` | `tests/unit/test_export_docs.unit.py:L36`, `tests/unit/test_docs_site.unit.py:L1820` | Per-directory direct compaction (`llms.txt <= 4,096 B`) and aligned PDF/ePUB volume prefixes |
| REQ-056 | MUST | PASS | `website/docs/llms.txt:L1`, `website/docs/llms-full.txt:L1`, `CHANGELOG.md:L12`, `CHANGELOG.es.md:L12` | `tests/unit/test_docs_site.unit.py:L1820` | Full Rule Zero `make qa-ci` + `make certify` + `certify_11x_gate` PASS |

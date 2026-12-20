<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (C) 2026 Tecno Consultores -->

# Feature Spec: Consolidate Proxmox MCP (`v1.0.0`) & `mygit` (`v2.4.0`) Documentation into `docs-11x`

- **Spec-ID:** SPEC-DOCS-11X-V110
- **Status:** APPROVED
- **Origin:** FORWARD
- **Scope:** `zensical.toml`, `zensical.es.toml`, `website/docs/proxmox-mcp/`, `website/docs-es/proxmox-mcp/`, `website/docs/mygit/`, `website/docs-es/mygit/`, `website/docs/index.md`, `website/docs-es/index.md`, `website/docs/mcp/index.md`, `website/docs-es/mcp/index.md`, `tests/unit/test_docs_site.unit.py`
- **Updated:** 2026-12-19
- **Approved-By:** User (`2026-12-19`)

## 1. Requirements (EARS)

- **REQ-011** `[MUST]` (`Ubiquitous`): THE SYSTEM SHALL document `@sinfallas/mcp-proxmox-rest` (`v1.0.0` GA) in bilingual 1:1 EN/ES parity under `website/docs/proxmox-mcp/` and `website/docs-es/proxmox-mcp/` (`index.md`, `tools-and-profiles.md`, `cis-cve-and-migration.md`, `deployment-and-semaphore.md`) nested inside `MCP & AI Agents` (`MCP & Agentes IA`), covering all `26` MCP tools, `5` toolset profiles, `30` CIS directives, CVE/drift/VMware migration audits, Safe Mode triple-lock, Semaphore REST connector, SARIF 2.1.0/HostGrid federation, and UID `10001` Docker Compose deployment.
- **REQ-012** `[MUST]` (`Ubiquitous`): THE SYSTEM SHALL host the complete bilingual EN/ES `mygit` (`v2.4.0`) documentation under a 6th top-level tab `mygit CLI` (`website/docs/mygit/` and `website/docs-es/mygit/`, `11` EN + `11` ES pages preserving `getting-started/`, `guides/`, `reference/`, and `ai-agents/` slugs for exact `301` redirect parity from `mygit.sinfallas.org`).
- **REQ-013** `[MUST]` (`Unwanted`): IF any migrated `mygit` or new `proxmox-mcp` documentation page references deprecated `https://mygit.sinfallas.org/llms*.txt`, introduces broken internal links/anchors, violates EN↔ES 1:1 parity, or causes generated `website/docs/llms.txt` to exceed `4,096` bytes, THEN `scripts/validate-docs.py`, `scripts/generate-llms-txt.py --check`, and `tests/unit/test_docs_site.unit.py` SHALL fail closed with non-zero exit code.
- **REQ-014** `[MUST]` (`Ubiquitous`): THE SYSTEM SHALL update home and MCP catalog pages (`index.md`, `mcp/index.md`, EN & ES) to index all `4` ecosystem MCP servers (`55` total model-visible tools: `20` QA-11X + `8` Ops-11X + `1` QA-11X UI + `26` Proxmox MCP) and `mygit CLI`.

## 2. Out of Scope (Anti-YAGNI)

- Modifying Python engine runtime contracts in `scripts/generate-llms-txt.py` or `scripts/validate-docs.py`.
- Adding deployment steps to `.github/workflows/ci.yml` (remains strictly read-only verification).

## 3. Conformance Matrix

| REQ-ID | Priority | Status | Implementation | Verification Test | Notes |
| :--- | :---: | :---: | :--- | :--- | :--- |
| REQ-011 | MUST | PASS | `website/docs/proxmox-mcp/index.md:L1`, `zensical.toml:L60` | `tests/unit/test_docs_site.unit.py:L559` | 4 EN + 4 ES pages documenting `@sinfallas/mcp-proxmox-rest` `v1.0.0` GA (`26` tools, `5` profiles, `30` CIS, Semaphore, SARIF, UID `10001`) |
| REQ-012 | MUST | PASS | `website/docs/mygit/index.md:L1`, `zensical.toml:L84` | `tests/unit/test_docs_site.unit.py:L559` | 11 EN + 11 ES pages migrated under 6th top-level tab `mygit CLI` preserving exact slugs for `301` redirect parity from `mygit.sinfallas.org` |
| REQ-013 | MUST | PASS | `website/docs/llms.txt:L1`, `scripts/validate-docs.py:L358` | `tests/unit/test_docs_site.unit.py:L559` | Zero deprecated `mygit.sinfallas.org/llms` links, `61` EN / `61` ES 1:1 parity, `0` findings, `llms.txt` `3,890 B <= 4,096 B` |
| REQ-014 | MUST | PASS | `website/docs/index.md:L15`, `website/docs/mcp/index.md:L7` | `tests/unit/test_docs_site.unit.py:L559` | Home & MCP catalog updated to `4` MCP servers (`55` total tools) and `mygit CLI` in EN & ES |

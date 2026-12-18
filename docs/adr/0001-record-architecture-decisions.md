<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (C) 2026 Tecno Consultores -->

# 0001. Unified Centralized Bilingual Zensical Portal Architecture (`docs-11x`)

> 🌐 **Language:** **English (Canonical)** · [🇪🇸 Leer en Español](0001-record-architecture-decisions.es.md)

- **Date:** 2026-12-18
- **Status:** Accepted
- **Deciders:** Tecno Consultores (`SPEC-DOCS-11X` Ratification 7/7)

## Context

The **11X Family** spans 10 `QA-11X` repositories plus `ops-11x`, 28 MCP tools (`20` QA-11X + `8` Ops-11X), 13 modular QA skills, 15 polyglot stacks, and frozen cross-repo JSON/SARIF contracts. Previously, technical manuals lived fragmented across repository READMEs and the product marketing site (`qa-11x-website`).

## Decision

1. **Centralized Single Source of Truth:** Maintain all technical documentation directly inside `tecno-consultores/docs-11x` (`website/docs/` EN `/` + `website/docs-es/` ES `/es/`) with 100% self-contained offline builds (zero local sibling-path coupling at build time).
2. **Dual Zensical Offline Builds (`Rule Zero`):** Build EN and ES sequentially inside pinned non-root `read_only: true` Zensical containers (`network_mode: none`), with `font = false`, `anchor_linenums = false`, DevSecOps 11X WCAG 2.1/2.2 AA light/dark/system tokens, per-page EN↔ES switcher, and `hreflang="x-default"`.
3. **Deterministic AI Endpoints & Validation:** Generate English-only `website/docs/llms.txt` (`<= 4,096 B`) and `website/docs/llms-full.txt` via pure Python 3.15 stdlib `scripts/generate-llms-txt.py`, and verify parity, links, `SEC-06`, spec isolation, and Phase 2 `301` target slugs via `scripts/validate-docs.py`.
4. **Read-Only CI & Local Cloudflare Pages Deploy:** Keep `.github/workflows/ci.yml` strictly verification-only (`permissions: contents: read`) and deploy exclusively locally via `./scripts/deploy-cloudflare.sh` with a pinned hardened Wrangler container and `0600` `.env.cloudflare`.

## Consequences

- **Positive:** Zero external build dependencies, instant offline verification, consistent EN↔ES technical reference for both humans and AI agents, and stable target URLs ready for Phase 2 `301` redirects from `qa-11x.tecnoconsultores.net`.
- **Trade-offs:** Major updates in sibling repositories require syncing the corresponding section in `docs-11x` (mitigated by strict validation gates and canonical README links in Phase 2).

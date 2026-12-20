<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (C) 2026 Tecno Consultores -->

# Feature Spec: Unified 11X Brand Identity (Direction C Monogram), `UI-11X-03` Favicons & OpenGraph (`docs-11x`)

- **Spec-ID:** SPEC-DOCS-11X-V120
- **Status:** APPROVED
- **Origin:** FORWARD
- **Scope:** `zensical.toml`, `zensical.es.toml`, `website/overrides/main.html`, `website/overrides/.icons/brand/qa-11x.svg`, `website/overrides/.icons/brand/ops-11x.svg`, `website/docs/stylesheets/extra.css`, `website/docs-es/stylesheets/extra.css`, `website/docs/_headers`, `website/docs/assets/logo.svg`, `website/docs-es/assets/logo.svg`, `website/docs/favicon.ico`, `website/docs/favicons/site.webmanifest`, `website/docs-es/favicons/favicon.svg`, `website/docs/brand/og-default.jpg`, `scripts/brand_rules.py`, `scripts/validate-docs.py`, `Makefile`, `pyproject.toml`, `tests/unit/test_docs_site.unit.py`, `tests/lab/run_trimodal_lab.py`, `CHANGELOG.md`, `CHANGELOG.es.md`
- **Updated:** 2026-12-19
- **Approved-By:** User (`/grill-me` 7/7 + Direction C selection, `2026-12-19`)

## 1. Requirements (EARS)

- **REQ-015** `[MUST]` (`Ubiquitous`): THE SYSTEM SHALL replace the generic `lucide/shield-check` header icon with the canonical Direction C geometric `11X` monogram SVG (`assets/logo.svg`, `< 1,024` bytes, self-contained dark rounded tile `#070b12`, Electric Cyan `#22d3ee` + Tecno Consultores Green `#46b074` bridge frame & pillars, crisp `#f1f5f9` `X` & twin-folio bar) configured identically in `zensical.toml` and `zensical.es.toml` and mirrored byte-for-byte across `website/docs/` and `website/docs-es/`.
- **REQ-016** `[MUST]` (`Ubiquitous`): THE SYSTEM SHALL ship a complete `UI-11X-03` favicon & PWA manifest kit in `website/docs/` (`favicon.ico` multi-frame `16x16`/`32x32`/`48x48`, `favicons/favicon.svg` mirrored byte-for-byte in `website/docs-es/favicons/favicon.svg`, `favicons/favicon-32x32.png`, `favicons/favicon-48x48.png`, `favicons/apple-touch-icon.png` `180x180`, `favicons/icon-192.png`, `favicons/icon-512.png`, `favicons/icon-512-maskable.png`, and `favicons/site.webmanifest` with separate `any` and `maskable` icon entries) plus a deterministic `1200x630` DevTools editorial `brand/og-default.jpg`, wired via `<link>` and OpenGraph/Twitter meta tags in `website/overrides/main.html`.
- **REQ-017** `[MUST]` (`Unwanted`): IF `assets/logo.svg` or `favicons/favicon.svg` diverge between EN and ES trees, OR any required `UI-11X-03` / OpenGraph brand asset is missing or empty in source or compiled `site/`, THEN `scripts/validate-docs.py` and `tests/unit/test_docs_site.unit.py` SHALL fail closed with diagnostic code `DOCS-VAL-BRAND` or `DOCS-VAL-SITE` and non-zero exit code.
- **REQ-018** `[MUST]` (`Ubiquitous`): THE SYSTEM SHALL replace legacy generic footer social icons (`lucide/shield-check` for QA-11X and `lucide/server` for Ops-11X) in `zensical.toml` and `zensical.es.toml` with custom Direction C `11X` monogram SVGs (`website/overrides/.icons/brand/qa-11x.svg` and `website/overrides/.icons/brand/ops-11x.svg`, `< 1,024` bytes each, `class="tc-brand-icon"`, `fill: none` preserved in `stylesheets/extra.css`) and enforce fail-closed `DOCS-VAL-BRAND` checks in `scripts/validate-docs.py`.

## 2. Out of Scope (Anti-YAGNI)

- Modifying external repositories (`qa-11x-website/`, `ops-11x-website/`) directly from the `docs-11x` workspace (their ready-to-drop Direction C brand kits and agent handoff prompts are delivered strictly outside this repo in the conversation artifacts directory).
- Introducing external web fonts, third-party CDN scripts, or relaxing OWASP OSHP CSP headers in `website/docs/_headers`.
- Auto-pushing to `origin` or auto-deploying to Cloudflare Pages without explicit user command (`QA-GIT-GATE-01`).

## 3. Conformance Matrix

| REQ-ID | Priority | Status | Implementation | Verification Test | Notes |
| :--- | :---: | :---: | :--- | :--- | :--- |
| REQ-015 | MUST | PASS | `zensical.toml:L109`, `zensical.es.toml:L109`, `website/docs/assets/logo.svg:L1` | `tests/unit/test_docs_site.unit.py:L615` | Direction C `11X` monogram SVG (`900 B < 1 KB`), EN↔ES byte-identical |
| REQ-016 | MUST | PASS | `website/overrides/main.html:L13`, `website/docs/favicons/site.webmanifest:L1`, `website/docs/_headers:L25` | `tests/unit/test_docs_site.unit.py:L639` | Full `UI-11X-03` multi-frame `.ico` (`16/32/48`), PNGs, `site.webmanifest`, `1200x630` OG |
| REQ-017 | MUST | PASS | `scripts/brand_rules.py:L73`, `scripts/validate-docs.py:L368` | `tests/unit/test_docs_site.unit.py:L639` | Fail-closed `DOCS-VAL-BRAND` + `DOCS-VAL-SITE` guards (`CC <= 5`, `100%` cov, trimodal lab verified) |
| REQ-018 | MUST | PASS | `zensical.toml:L172`, `zensical.es.toml:L172`, `website/overrides/.icons/brand/qa-11x.svg:L1`, `website/overrides/.icons/brand/ops-11x.svg:L1`, `scripts/brand_rules.py:L117` | `tests/unit/test_docs_site.unit.py:L704` | Direction C QA-11X & Ops-11X footer monograms (`RED -> GREEN` locked, zero legacy icons) |

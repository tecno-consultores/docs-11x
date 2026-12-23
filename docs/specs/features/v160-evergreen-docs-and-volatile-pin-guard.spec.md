<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (C) 2026 Tecno Consultores -->

# Feature Spec: Evergreen Documentation Policy & Fail-Closed Volatile Pin Guard (`docs-11x`)

- **Spec-ID:** SPEC-DOCS-11X-V160
- **Status:** APPROVED
- **Origin:** FORWARD
- **Scope:** `AGENTS.md`, `scripts/validate-docs.py`, `scripts/export_renderer.py`, `website/docs/**`, `website/docs-es/**`, `website/docs/llms-full.txt`, `tests/unit/test_docs_site.unit.py`, `tests/unit/test_export_docs.unit.py`, `CHANGELOG.md`, `CHANGELOG.es.md`
- **Updated:** 2026-12-23
- **Approved-By:** User (`2026-12-23` — Option A)

## 1. Requirements (EARS)

- **REQ-045** `[MUST]` (`Ubiquitous`): THE SYSTEM SHALL enforce an **Evergreen Documentation Policy** across `website/docs/`, `website/docs-es/`, and `scripts/export_renderer.py` that omits volatile 11X ecosystem patch/minor release numbers (`vX.Y.Z`), volatile package/image pins (`@X.Y.Z`, `==X.Y.Z`, `:X.Y.Z`), GitHub tag URLs (`/releases/tag/vX.Y.Z`), hardcoded OCI hex digests (`sha256:<8..64-hex>`), short/full Git commit SHAs, and ephemeral GitHub Actions run URLs, replacing them with canonical evergreen registry/release links (`/releases/latest`, npmjs, PyPI, Official MCP Registry, Docker Hub, Launchpad PPA) and explicit placeholder examples (`@sha256:<DIGEST>`) where digest pinning is taught.
- **REQ-046** `[MUST]` (`Unwanted`): IF any published Markdown page under `website/docs/` or `website/docs-es/` contains a hardcoded `sha256:<8..64-hex>` digest, a volatile 11X package/image/registry/release-tag SemVer pin, a Git commit SHA reference, a volatile 11X product version badge, or a GitHub Actions run URL, THEN `scripts/validate-docs.py` SHALL fail closed with exit code `1` and emit a structured `DOCS-VAL-EVERGREEN` finding while remaining compliant with `CC <= 5`, `radon Grade A`, `mypy --strict`, `bandit` 0 findings, and `>= 95%` branch coverage.
- **REQ-047** `[MUST]` (`Ubiquitous`): THE SYSTEM SHALL preserve stable external standards, frozen protocol/schema contracts (`SARIF 2.1.0`, `DISA STIG V6R5`, `OWASP ASVS 5.0`, `CycloneDX 1.5`, `NIST OSCAL 1.1.3`, `PostgreSQL 17`, `TLS 1.3`, `WCAG 2.2 AA`, `contracts/v1.0.0-freeze.json`, `contracts/v1.1.0-freeze.json`, `QA-LAB-11X-STD`), minimum runtime prerequisites (`Node >= 24`, `Python >= 3.12`), and runtime platform track tags (`sinfallas/base-python-uv:3.15`, `sinfallas/base-node-ionic:26`, `sinfallas/base-go:1.27`, etc.) without false positives in `DOCS-VAL-EVERGREEN`.
- **REQ-048** `[MUST]` (`Ubiquitous`): THE SYSTEM SHALL codify the Evergreen Documentation Policy in `AGENTS.md` (explicitly defining what AI agents MAY and MUST NOT write in `docs-11x` and when sibling agents may open a proposal in `propuestas/`), co-evolve unit tests (`tests/unit/test_docs_site.unit.py`, `tests/unit/test_export_docs.unit.py`) to verify evergreen invariants and negative `DOCS-VAL-EVERGREEN` fixtures, and regenerate `website/docs/llms-full.txt` while keeping `website/docs/llms.txt <= 4,096` bytes.

## 2. Out of Scope (Anti-YAGNI)

- Removing real digest pins (`@sha256:...`) from executable infrastructure files (`docker-compose.qa.yml`, `docker-compose.docs.yml`, `website/deployer/Dockerfile`, `scripts/run-qa11x-cli.sh`), which remain mandatory under Rule Zero & `SEC-08`.
- Modifying historical release entries inside `CHANGELOG.md`, `CHANGELOG.es.md`, or archived files in `propuestas/implementados-no-tocar/`.
- Changing any Phase 2 redirect target slug or `zensical*.toml` navigation structure.

## 3. Conformance Matrix

| REQ-ID | Priority | Status | Implementation | Verification Test | Notes |
| :--- | :---: | :---: | :--- | :--- | :--- |
| REQ-045 | MUST | PASS | `website/docs/index.md:L17`, `website/docs-es/index.md:L17`, `website/docs/downloads.md:L36`, `website/docs-es/downloads.md:L36`, `scripts/export_renderer.py:L92` | `tests/unit/test_docs_site.unit.py:L1562` | 100% evergreen EN/ES portal & PDF/ePUB volume subtitles |
| REQ-046 | MUST | PASS | `scripts/evergreen_rules.py:L65`, `scripts/validate-docs.py:L318` | `tests/unit/test_docs_site.unit.py:L1562` | Fail-closed `DOCS-VAL-EVERGREEN` guard for digests, 11X SemVer pins, commit SHAs, version badges, and CI run URLs |
| REQ-047 | MUST | PASS | `scripts/evergreen_rules.py:L11`, `scripts/validate-docs.py:L318` | `tests/unit/test_docs_site.unit.py:L1562` | Zero false positives on external standards, frozen contract filenames, and placeholder digest patterns |
| REQ-048 | MUST | PASS | `AGENTS.md:L27`, `website/docs/llms-full.txt:L1`, `CHANGELOG.md:L12`, `CHANGELOG.es.md:L12` | `tests/unit/test_docs_site.unit.py:L1562` | Documented agent policy, co-evolved tests, `llms.txt <= 4,096 B` |

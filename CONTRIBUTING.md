<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (C) 2026 Tecno Consultores -->

# 🤝 Contributing to `docs-11x`

> 🌐 **Language:** **English (Canonical)** · [🇪🇸 Leer en Español](CONTRIBUTING.es.md)

Thank you for contributing to `tecno-consultores/docs-11x` (MIT Open Source). Contributors must adhere to our [Code of Conduct](CODE_OF_CONDUCT.md), [Security Policy](SECURITY.md), and **Standard QA-11X (Tier: `enterprise`, Pure Thin-Repo)**.

## Engineering Rules

1. **1:1 Bilingual Parity:** Every edit under `website/docs/` (EN) must include its exact mirrored update under `website/docs-es/` (ES), synchronized in `zensical.toml` and `zensical.es.toml`, with byte-identical `stylesheets/extra.css`.
2. **Factual Accuracy:** Technical claims (CLI commands, exit codes, MCP tool names, schemas, and security controls) must reflect the actual source repositories — never invent flags or deprecated paths.
3. **Rule Zero Execution:** Run all Python/Bash checks, Zensical builds, and trimodal labs inside Docker (`make qa-ci`). Never run tooling directly on the host.
4. **Deterministic AI Endpoints:** Regenerate `website/docs/llms.txt` and `website/docs/llms-full.txt` via `make docs-llms` after any navigation or English doc change.
5. **Local Sovereignty (`QA-GIT-GATE-01`):** Update `CHANGELOG.{md,es.md}`, clean `site/` and caches (`make clean`), pass `certify`, and commit locally using Conventional Commits. Never automate `git push` or Cloudflare deploys.
6. **Single-Writer Proposals Inbox (`propuestas/`):** Agents working in sibling repositories (`qa-11x`, `ops-11x`, `mygit`, `mcp-proxmox-rest`, `mcp-mikrotik-rest`) must never edit `website/docs/**` or `website/docs-es/**` directly; they deposit a secret-free (`SEC-06`) proposal in gitignored `propuestas/YYYY-MM-DD-<project>-<slug>.md`. Only the dedicated `docs-11x` agent verifies facts read-only, applies 1:1 EN/ES changes, certifies in Rule Zero Docker, and archives processed proposals to `propuestas/implementados-no-tocar/`.

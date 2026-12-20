<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (C) 2026 Tecno Consultores -->

# 📚 `docs-11x` — Unified Bilingual 11X Technical Documentation Portal

> 🌐 **Language:** **English (Canonical)** · [🇪🇸 Leer en Español](README.es.md)  
> 🌍 **Live Portal:** [`https://docs-11x.tecnoconsultores.net/`](https://docs-11x.tecnoconsultores.net/) (EN `/` · ES `/es/`)  
> 🤖 **AI Endpoints:** [`/llms.txt`](https://docs-11x.tecnoconsultores.net/llms.txt) (`<= 4 KB`) · [`/llms-full.txt`](https://docs-11x.tecnoconsultores.net/llms-full.txt)

Centralized, self-contained **Zensical** technical manual for the entire **Tecno Consultores 11X Family**:
- **QA-11X:** Rule Zero, 10 executive laws, 13-layer pyramid, 15 polyglot stacks, 22 DISA STIG V6R5 / OWASP ASVS 5.0 controls (45 static rules), Wave 4–5 features, and all **10 QA-11X repositories**.
- **Ops-11X:** 5 Constitutional Laws, sovereign IaC/Ansible/Semaphore/Zot/Greenmask/CrowdSec/Beszel/OpenTofu blueprints, Kubernetes Helm (`restricted`) + Ollama/Bifrost AI Gateway, DR/rollback `< 15s`, Python stdlib engine, and Launchpad `.deb` packaging.
- **QA↔Ops Integration:** Frozen JSON/SARIF contracts (`pr_verdict_attestation.json`, `fleet.lock.json`, `SARIF 2.1.0`, FINOS CALM), end-to-end signed verification flow, and local sovereignty (`QA-GIT-GATE-01`).
- **MCP & AI Agents:** Complete reference for **20 QA-11X MCP tools**, **13 modular QA skills**, **8 Ops-11X MCP tools**, **26 Proxmox MCP tools (`@sinfallas/mcp-proxmox-rest`)**, token economy, and agent playbooks.
- **mygit CLI:** Consolidated bilingual documentation for `mygit-cli` (`v2.4.0`) — zero-dependency Git automation, multi-forge mirroring, SemVer releases, parallel worktrees, and compact `--json` for AI agents.

---

## ⚡ Quick Commands (Rule Zero Ephemeral Docker)

All builds, linters, tests, and local previews run inside serialized non-root pinned Docker containers (`QA_MAX_CONCURRENT_CONTAINERS=1`, `--network none` offline):

```bash
# Build EN (/) + ES (/es/) static sites offline & regenerate llms*.txt
make docs-build

# Verify llms.txt freshness, EN<->ES parity, links, zero spec leaks, and Cloudflare dry-run
make docs-check

# Live local preview on loopback (127.0.0.1:8000)
make docs-serve        # English
make docs-serve-es     # Spanish

# Full QA-11X Enterprise verification (Python lint/tests >=95%, Bash BATS/kcov >=95%, Lab, CALM)
make qa-ci
```

## 🚀 Local Cloudflare Pages Deployment (`QA-GIT-GATE-01`)

GitHub Actions (`.github/workflows/ci.yml`) is **strictly read-only verification** (`permissions: contents: read`, zero deploy jobs). Deployments are executed exclusively locally by a human operator:

```bash
cp .env.example .env.cloudflare && chmod 600 .env.cloudflare
# Fill CLOUDFLARE_API_TOKEN and CLOUDFLARE_ACCOUNT_ID in .env.cloudflare
./scripts/deploy-cloudflare.sh --dry-run
./scripts/deploy-cloudflare.sh --preview --build
./scripts/deploy-cloudflare.sh --production --build
```

## 📄 Governance & Documentation

- [Testing Guide](TESTING.md) · [Changelog](CHANGELOG.md) · [Living Roadmap](ROADMAP.md)
- [Security Policy](SECURITY.md) · [Contributing](CONTRIBUTING.md) · [Code of Conduct](CODE_OF_CONDUCT.md)
- [ADR 0001: Portal Architecture](docs/adr/0001-record-architecture-decisions.md) · [AI Agent Governance](AGENTS.md)
- License: **MIT** ([LICENSE](LICENSE)) — © 2026 Tecno Consultores.

# 11X Family Technical Documentation

Welcome to the unified bilingual technical reference for the **Tecno Consultores 11X Family** (`https://docs-11x.tecnoconsultores.net/`), covering **QA-11X** (core, MCP & 16 skills), **Ops-11X** (core, HostGrid, Proxmox/MikroTik/Nginx Proxy Manager MCPs, **`mygit` CLI**, and **`myapt` CLI**), **QA↔Ops Integration** (frozen contracts, MCP catalog & AI agent playbook), and **Development & Laboratories**.

!!! info "Product Portals vs. Technical Manual"
    - **New Here? Start with:** [Ecosystem Map & Easy Install (Humans & AI Agents)](integration/ecosystem-map-and-setup.md) — visual interconnection map, tool decision matrix, copy-paste setup by profile, and unified `mcp_config.json`.
    - **Product & Observatory Portals:** [qa-11x.tecnoconsultores.net](https://qa-11x.tecnoconsultores.net/) · [ops-11x.tecnoconsultores.net](https://ops-11x.tecnoconsultores.net/) · [ops-11x.tecnoconsultores.net/hostgrid](https://ops-11x.tecnoconsultores.net/hostgrid) · [ops-11x.tecnoconsultores.net/mikrotik](https://ops-11x.tecnoconsultores.net/mikrotik) · [ops-11x.tecnoconsultores.net/proxmox](https://ops-11x.tecnoconsultores.net/proxmox)
    - **AI Agent Endpoints:** [`/llms.txt`](https://docs-11x.tecnoconsultores.net/llms.txt) (`<= 4 KB` index) · [`/llms-full.txt`](https://docs-11x.tecnoconsultores.net/llms-full.txt) (complete Markdown corpus)
    - **Offline Reading:** [Downloads (PDF & ePUB 3)](downloads.md) — complete manual + 6 pillar & development guides in EN & ES with SHA-256 checksums.

---

## Architecture of the 11X Ecosystem

The 11X Family strictly separates **what is verified** (`QA-11X`, air-gapped offline certification with zero live production credentials) from **where and how it is delivered** (`Ops-11X`, sovereign infrastructure, backup-before-mutate gates, and manual human release triggers). Both families operate 100% standalone or interoperate exclusively through frozen JSON/SARIF contracts with zero code coupling.

| Pillar | Scope | Primary Distribution | Start Here |
| :--- | :--- | :--- | :--- |
| **QA-11X** | 13-layer verification pyramid, 15 polyglot stacks, 22 STIG/ASVS controls (46 static rules), Wave 4–5, **`20` QA MCP tools**, **`16` modular skills**, **`qa-11x-ui` (`1` MCP tool)**, `QA-LAB-11X-STD`, 10 repos | `@sinfallas/mcp-qa-11x` (npmjs / Official MCP Registry) | [QA-11X Overview](qa-11x/index.md) · [QA-11X MCP (20)](mcp/qa-11x-tools.md) · [Skills (16)](mcp/skills/index.md) |
| **Ops-11X** | 5 Constitutional Laws, **`9` Ops MCP tools**, Wave 3 Simplified Hybrid Stack (cloud-only OpenTofu, GitLab + GitHub Actions CD, `verify-deploy`, Zot, Greenmask, Observability-Lite, K8s Helm, Ollama+Bifrost, Launchpad `.deb` hosts `myapt`+`midocker`), plus **HostGrid**, **Fleet MCPs**, **`mygit`**, and **`myapt`** | `ops-11x` (PyPI) · `@sinfallas/mcp-ops-11x` (npm) · `sinfallas/base-ops-11x` | [Ops-11X Overview](ops-11x/index.md) · [Ops-11X MCP (9)](mcp/ops-11x-tools.md) |
| **HostGrid** *(Ops-11X)* | Day-2 offline-first Linux fleet control plane: Go `1.27` static agent + DMZ relay + POSIX fallback, PG17 HA (`22` ORM tables, zero Redis, `NOSUPERUSER NOBYPASSRLS`), Maker-Checker canary patching, DISA STIG V6R5, HMAC WORM, `10` MCP tools | `HostGrid` (`GPL-3.0-only`, `sinfallas/hostgrid-{server,web,relay}`) | [HostGrid Overview](hostgrid/index.md) · [Security & MCP (10)](hostgrid/security-and-mcp.md) |
| **Ops-11X Fleet MCPs** | Zero-SSH REST MCP servers: **[Proxmox MCP (29)](proxmox-mcp/index.md)** (PVE/PBS/PDM, `proxmox_provision_guest`, Safe Mode v2, `30` CIS), **[MikroTik MCP (29)](mikrotik-mcp/index.md)** (RouterOS v7, Safe Mode 60s, `36` CIS), **[Nginx Proxy Manager MCP (39)](nginx-proxy-manager-mcp/index.md)** (`S1`–`S8`, Hybrid Safe Mode, `20` `NPM-SEC`) | `@sinfallas/mcp-{proxmox-rest,mikrotik-rest,nginx-proxy-manager}` (MIT, npmjs / MCP Registry) | [Proxmox MCP](proxmox-mcp/index.md) · [MikroTik MCP](mikrotik-mcp/index.md) · [NPM MCP](nginx-proxy-manager-mcp/index.md) |
| **`mygit` & `myapt` CLIs** *(Ops-11X)* | Zero-dependency Python `3.11+` Dual-UX `--json` CLIs: **[`mygit`](mygit/index.md)** (multi-forge Git mirroring, SemVer releases, parallel worktrees) and **[`myapt`](myapt/index.md)** (parallel stdlib APT downloads, native DEB822 + OpenPGP v4 PPAs, HostGrid Day-2 guardrails) | `mygit-cli` (PyPI / PPA) · `myapt` (`.deb`-only Launchpad PPA `ppa:sinfallas/stuff`) | [mygit Overview](mygit/index.md) · [myapt Overview](myapt/index.md) |
| **QA↔Ops Integration & MCP Catalog** | 11 frozen QA contracts + Ops frozen ledger (`v2.0.0`) + `myapt`↔`HostGrid` contract, Cosign/HMAC attestation verification, cross-ecosystem catalog (`137` MCP tools across `7` servers) & AI Agent Playbook | Frozen Contracts + `137` MCP tools (`7` servers) + `16` skills | [Ecosystem Map](integration/ecosystem-map-and-setup.md) · [MCP Catalog](mcp/index.md) · [AI Playbook](mcp/agent-playbook.md) |

---

## Fast Entry Points by Role

- **New User or AI Agent Onboarding:** Start with [Ecosystem Map & Easy Install](integration/ecosystem-map-and-setup.md) to see how all 5 pillars interconnect and copy-paste the exact install recipe and unified `mcp_config.json` for your role.
- **Application Developer:** Run a 15-second zero-LLM audit in [QA-11X Quick Start](qa-11x/quickstart.md) and explore your language stack in [Polyglot Blueprints](qa-11x/blueprints.md).
- **Platform / DevSecOps Engineer:** Review [Security, STIG & AI Governance](qa-11x/security.md), [Ops-11X Sovereign Blueprints](ops-11x/blueprints.md), [HostGrid Day-2 Linux Fleet](hostgrid/index.md), [Nginx Proxy Manager MCP](nginx-proxy-manager-mcp/index.md), and the [End-to-End Signed Delivery Flow](integration/end-to-end-flow.md).
- **AI Coding Agent & IDE Operator:** Configure MCP servers in [MCP Catalog](mcp/index.md), review [QA-11X MCP Tools](mcp/qa-11x-tools.md), [Ops-11X MCP Tools](mcp/ops-11x-tools.md), [Nginx Proxy Manager MCP](nginx-proxy-manager-mcp/index.md), [MikroTik MCP](mikrotik-mcp/index.md), [Proxmox MCP](proxmox-mcp/index.md), [HostGrid MCP](hostgrid/security-and-mcp.md), [`mygit` CLI](mygit/index.md), and [`myapt` CLI](myapt/index.md), and browse the [Skills Index (16)](mcp/skills/index.md).
- **Compliance & Security Auditor:** Inspect [Wave 4–5 Features](qa-11x/wave4-5-features.md), [`qa-11x-compliance-bundle`](qa-11x/repos/qa-11x-compliance-bundle.md) (NIST OSCAL 1.1.3 / SLSA / OpenVEX), and [`qa-11x-hub`](qa-11x/repos/qa-11x-hub.md).
- **Contributors, Maintainers & Lab Operators:** Use the dedicated [Development](development/index.md) section (strictly separated from end-user guides) for the `qa-11x-ecosystem` & `ops-11x-ecosystem` control planes, [SDD/EARS Workflow](development/workflow-and-sdd.md), [Ground-Truth & Trimodal Laboratories](development/laboratories.md), [Sovereign Publishing](development/releases-and-publishing.md), and [Maintaining `docs-11x`](development/docs-11x-maintenance.md).
- **Offline Reader / Print Distribution:** Grab the complete manual or individual pillar books in [Downloads (PDF & ePUB 3)](downloads.md).

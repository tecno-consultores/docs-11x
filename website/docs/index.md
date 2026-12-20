# 11X Family Technical Documentation

Welcome to the unified bilingual technical reference for the **Tecno Consultores 11X Family** (`https://docs-11x.tecnoconsultores.net/`), covering **QA-11X**, **Ops-11X**, **MikroTik MCP**, **Proxmox MCP**, **`mygit` CLI**, frozen cross-repository contracts, and the **MCP & AI Agents** playbook.

!!! info "Product Portals vs. Technical Manual"
    - **New Here? Start with:** [Ecosystem Map & Easy Install (Humans & AI Agents)](integration/ecosystem-map-and-setup.md) — visual interconnection map, tool decision matrix, copy-paste setup by profile, and unified `mcp_config.json`.
    - **Product & Observatory Portals:** [qa-11x.tecnoconsultores.net](https://qa-11x.tecnoconsultores.net/) · [ops-11x.tecnoconsultores.net](https://ops-11x.tecnoconsultores.net/) · [mcp-mikrotik-rest.tecnoconsultores.net](https://mcp-mikrotik-rest.tecnoconsultores.net/) · [mcp-proxmox-rest.tecnoconsultores.net](https://mcp-proxmox-rest.tecnoconsultores.net/)
    - **AI Agent Endpoints:** [`/llms.txt`](https://docs-11x.tecnoconsultores.net/llms.txt) (`<= 4 KB` index) · [`/llms-full.txt`](https://docs-11x.tecnoconsultores.net/llms-full.txt) (complete Markdown corpus)
    - **Offline Reading:** [Downloads (PDF & ePUB 3)](downloads.md) — complete manual + 5 pillar guides in EN & ES with SHA-256 checksums.

---

## Architecture of the 11X Ecosystem

The 11X Family strictly separates **what is verified** (`QA-11X`, air-gapped offline certification with zero live production credentials) from **where and how it is delivered** (`Ops-11X`, sovereign infrastructure, backup-before-mutate gates, and manual human release triggers). Both families operate 100% standalone or interoperate exclusively through frozen JSON/SARIF contracts with zero code coupling.

| Pillar | Scope | Primary Package / Version | Start Here |
| :--- | :--- | :--- | :--- |
| **QA-11X** | 13-layer verification pyramid, 15 polyglot stacks, 22 STIG/ASVS controls (46 static rules), Wave 4–5, 10 repos | `@sinfallas/mcp-qa-11x` (`v3.24.0`) | [QA-11X Overview](qa-11x/index.md) · [Quick Start](qa-11x/quickstart.md) |
| **Ops-11X** | 5 Constitutional Laws, Ansible/Semaphore, Zot, Greenmask, Observability-Lite, OpenTofu, K8s Helm, Ollama+Bifrost | `ops-11x@1.1.0` (PyPI) · `@sinfallas/mcp-ops-11x@1.1.1` (npm) · `base-ops-11x:1.1.0` | [Ops-11X Overview](ops-11x/index.md) · [Quick Start](ops-11x/quickstart.md) |
| **QA↔Ops Integration** | 11 frozen QA contracts + Ops `v1.1.0` ledger, Cosign/HMAC attestation verification, zero `docker.sock` | Frozen Contracts `v1.1.0` + Wave 4–5 | [Decoupled Architecture](integration/index.md) · [Frozen Contracts](integration/contracts.md) |
| **MCP & AI Agents** | 20 QA MCP tools, 8 Ops MCP tools, 1 UI tool, 26 Proxmox MCP tools, 29 MikroTik MCP tools, 16 modular/companion skills, token economy | `84` MCP tools + `16` skills | [MCP Catalog](mcp/index.md) · [MikroTik MCP](mikrotik-mcp/index.md) · [Proxmox MCP](proxmox-mcp/index.md) |
| **mygit CLI** | Zero-dependency Python 3.11+ Git CLI: multi-forge mirroring, SemVer releases, parallel worktrees, compact `--json` | `mygit-cli@2.5.0` (PyPI / PPA) | [mygit Overview](mygit/index.md) · [AI Playbook](mygit/ai-agents/playbook.md) |

---

## Fast Entry Points by Role

- **New User or AI Agent Onboarding:** Start with [Ecosystem Map & Easy Install](integration/ecosystem-map-and-setup.md) to see how all 5 pillars interconnect and copy-paste the exact install recipe and unified `mcp_config.json` for your role.
- **Application Developer:** Run a 15-second zero-LLM audit in [QA-11X Quick Start](qa-11x/quickstart.md) and explore your language stack in [Polyglot Blueprints](qa-11x/blueprints.md).
- **Platform / DevSecOps Engineer:** Review [Security, STIG & AI Governance](qa-11x/security.md), [Ops-11X Sovereign Blueprints](ops-11x/blueprints.md), and the [End-to-End Signed Delivery Flow](integration/end-to-end-flow.md).
- **AI Coding Agent & IDE Operator:** Configure MCP servers in [MCP Catalog](mcp/index.md), review [QA-11X MCP Tools](mcp/qa-11x-tools.md), [Ops-11X MCP Tools](mcp/ops-11x-tools.md), [MikroTik MCP](mikrotik-mcp/index.md), [Proxmox MCP](proxmox-mcp/index.md), and [mygit CLI](mygit/index.md), and browse the [Skills Index (16)](mcp/skills/index.md).
- **Compliance & Security Auditor:** Inspect [Wave 4–5 Features](qa-11x/wave4-5-features.md), [`qa-11x-compliance-bundle`](qa-11x/repos/qa-11x-compliance-bundle.md) (NIST OSCAL 1.1.3 / SLSA / OpenVEX), and [`qa-11x-hub`](qa-11x/repos/qa-11x-hub.md).
- **Offline Reader / Print Distribution:** Grab the complete manual or individual pillar books in [Downloads (PDF & ePUB 3)](downloads.md).

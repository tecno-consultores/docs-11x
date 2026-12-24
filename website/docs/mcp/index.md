# MCP Catalog & AI Token Economy

The 11X Family provides **7 hardened Model Context Protocol (MCP) servers** engineered for deterministic verification, strict workspace confinement, and minimal context-window overhead (`QA-AI-TOKEN-ECON-01`).

---

## 1. MCP Server Inventory (`137` Total Model-Visible Tools)

| MCP Server | Package / Version | Model Tools | Resources / App Tools | Purpose |
| :--- | :--- | :---: | :--- | :--- |
| **QA-11X Core** | [`@sinfallas/mcp-qa-11x`](https://www.npmjs.com/package/@sinfallas/mcp-qa-11x) (Official MCP Registry `io.github.tecno-consultores/mcp-qa-11x`) | **`20`** (`13` core + `7` ext) | `13` resources (`?lang=en\|es`) | Discovery, AST blast radius, bootstrap, Rule Zero Docker QA, STIG/OWASP (46 rules), CALM, AI evals, certification |
| **Ops-11X** | [`@sinfallas/mcp-ops-11x`](https://www.npmjs.com/package/@sinfallas/mcp-ops-11x) (Official MCP Registry `io.github.tecno-consultores/mcp-ops-11x` → PyPI [`ops-11x`](https://pypi.org/project/ops-11x/)) | **`9`** *(frozen ceiling)* | `8` RO/plan/gate/verify + `1` opt-in local scaffold | Thin TS adapter delegating topology (`2.0`), hardening SARIF (`OPS-IMG-SYNTHETIC-DIGEST`), fail-closed Cosign/HMAC/`--dr-receipt` deploy gate, runbook, blast radius, DR verify, Anti-SSRF drift, and `verify_live_deployment` (0 SSH, 0 live `tofu apply`) |
| **MikroTik MCP** | [`@sinfallas/mcp-mikrotik-rest`](https://www.npmjs.com/package/@sinfallas/mcp-mikrotik-rest) (Official MCP Registry `io.github.tecno-consultores/mcp-mikrotik-rest`) | **`29`** (`25` RO + `4` Safe Mode 60s) | `5` profiles + `9/10` SOP prompts + `5/6` resources (`2` UI widgets) | Zero-SSH RouterOS v7.13+ fleet NOC/SecOps, `36` CIS rules, NVD CVEs, Ed25519 drift, strict `Host:`/DNS-pinned `undici`/JWT cross-check HTTP, `SEC-17` sanitizer, SARIF/RoSGrid export |
| **Proxmox MCP** | [`@sinfallas/mcp-proxmox-rest`](https://www.npmjs.com/package/@sinfallas/mcp-proxmox-rest) (Official MCP Registry `io.github.tecno-consultores/mcp-proxmox-rest`) | **`29`** (`23` RO/plan/export + `6` Safe Mode) | `5` toolset profiles + bundled `SKILL.md` | Zero-SSH PVE 8/9 + PBS 3/4 + **PDM RO (`:8443`)** fleet diagnostics, **curated LXC/QEMU provisioning (`proxmox_provision_guest`, replacing `bpg/proxmox`)**, **official PVE/PBS API & Admin Guide grounding** (air-gap local node `:8006`), `30` live CIS rules, multi-component CVEs, Ed25519 drift, VMware migration, Safe Mode v2 (`PlanStore`) + singleton OIDC JWKS + OWASP OSHP + `/metrics`, SARIF 2.1.0 |
| **QA-11X UI** | [`@sinfallas/qa-11x-ui`](https://www.npmjs.com/package/@sinfallas/qa-11x-ui) (Official MCP Registry `io.github.tecno-consultores/qa-11x-ui`) | **`1`** (`open_qa11x_studio`) | `1` UI resource + `5` app-only tools | Read-only `SEP-1865` visual studio (`< 2 MiB`) for Antigravity / VS Code / MCP Apps |
| **HostGrid MCP** | [`hostgrid-mcp`](../hostgrid/security-and-mcp.md) (embedded in `tecno-consultores/HostGrid`, **`GPL-3.0-only`**) | **`10`** (`9` RO + `1` `propose_patch_plan`) | HTTP `POST /api/v1/mcp` + stdio `python3 -m app.mcp --stdio` | Service-layer RBAC Day-2 Linux fleet posture, drift, CVEs/EOL, HMAC WORM verification, SARIF export & governed patch plan drafts (human Maker-Checker + Step-Up MFA required to apply) |
| **Nginx Proxy Manager MCP** | [`@sinfallas/mcp-nginx-proxy-manager`](../nginx-proxy-manager-mcp/index.md) (MIT, Official MCP Registry `io.github.tecno-consultores/mcp-nginx-proxy-manager`) | **`39`** (`sre-ro` `24` default) | `4` profiles + `4` `npm://` resources + `4` `sop_*` prompts | Zero-SSH Nginx Proxy Manager `v2.11–v2.17+` edge reverse-proxy & TLS fleet governance, `S1`–`S8` guardrails, Hybrid Safe Mode HMAC plans, `20` `NPM-SEC` checks, Ed25519 drift, NVD CVEs, `0600` SARIF 2.1.0, official docs grounding & hardened Streamable HTTP |

---

## 2. AI Token Economy (`QA-AI-TOKEN-ECON-01` & `OPS-AI-TOKEN-ECON-01`)

To prevent context-window saturation across multi-repo coding sessions:
- **Lean MCP Tool Lists:** `--toolset=core` exposes `13` QA tools (`<= 14.3 KB`); `--toolset=auto` dynamically activates extension tools from workspace markers; `--toolset=full` stays `<= 22.5 KB`; `@sinfallas/mcp-ops-11x` stays `<= 5 KB`; `@sinfallas/qa-11x-ui` stays `<= 4,096 B` (`1` model-visible tool + `5` `app`-only tools, `<= 160` chars/tool, `<= 80` chars/param).
- **Dual-UX Compact JSON (`QA-CLI-DUAL-UX-01`):** Every CLI supports `--json` with `NO_COLOR=1`, zero ANSI escapes, minified keys, **`PASS <= 2 KB`**, and **`FAIL <= 8 KB`** (truncated with `truncated: true` + `report_path` to `.agents/.cache/`).
- **Bounded Root Governance:** Every repository enforces `AGENTS.md <= 8 KB` and `llms.txt <= 4 KB`, plus progressive-disclosure skills loaded only on demand (`0` prompt overhead until matched).
- **AST-First Navigation:** Query `inspect_ast_blast_radius` (`graphify-out/graph.json`) before running `grep` or targeted `40–80L` reads.

Explore: [Ecosystem Map & Easy Install](../integration/ecosystem-map-and-setup.md) · [QA-11X MCP Tools (20)](qa-11x-tools.md) · [Ops-11X MCP Tools (9)](ops-11x-tools.md) · [Nginx Proxy Manager MCP (39)](../nginx-proxy-manager-mcp/index.md) · [MikroTik MCP (29)](../mikrotik-mcp/index.md) · [Proxmox MCP (29)](../proxmox-mcp/index.md) · [HostGrid MCP (10)](../hostgrid/security-and-mcp.md) · [mygit CLI](../mygit/index.md) · [myapt CLI](../myapt/index.md) · [AI Agent Playbook](agent-playbook.md) · [Skills Index (16)](skills/index.md).

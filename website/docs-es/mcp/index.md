# Catálogo MCP y Economía de Tokens IA

La Familia 11X ofrece **7 servidores Model Context Protocol (MCP) endurecidos**, diseñados para verificación determinista, confinamiento estricto de espacio de trabajo y consumo mínimo de ventana de contexto (`QA-AI-TOKEN-ECON-01`).

---

## 1. Inventario de Servidores MCP (`137` Herramientas Visibles al Modelo)

| Servidor MCP | Paquete / Versión | Herramientas Modelo | Recursos / Solo-App | Propósito |
| :--- | :--- | :---: | :--- | :--- |
| **QA-11X Core** | [`@sinfallas/mcp-qa-11x`](https://www.npmjs.com/package/@sinfallas/mcp-qa-11x) (Official MCP Registry `io.github.tecno-consultores/mcp-qa-11x`) | **`20`** (`13` core + `7` ext) | `13` recursos (`?lang=en\|es`) | Descubrimiento, blast radius AST, bootstrap, Docker QA Rule Zero, STIG/OWASP (46 reglas), CALM, AI evals, certificación |
| **Ops-11X** | [`@sinfallas/mcp-ops-11x`](https://www.npmjs.com/package/@sinfallas/mcp-ops-11x) (Official MCP Registry `io.github.tecno-consultores/mcp-ops-11x` → PyPI [`ops-11x`](https://pypi.org/project/ops-11x/)) | **`9`** *(techo congelado)* | `8` RO/plan/gate/verify + `1` scaffold local opt-in | Adaptador TS fino delegando topología (`2.0`), SARIF hardening (`OPS-IMG-SYNTHETIC-DIGEST`), deploy gate fail-closed Cosign/HMAC/`--dr-receipt`, runbook, blast radius, verificación DR, drift Anti-SSRF y `verify_live_deployment` (0 SSH, 0 `tofu apply` vivo) |
| **MikroTik MCP** | [`@sinfallas/mcp-mikrotik-rest`](https://www.npmjs.com/package/@sinfallas/mcp-mikrotik-rest) (Official MCP Registry `io.github.tecno-consultores/mcp-mikrotik-rest`) | **`29`** (`25` RO + `4` Safe Mode 60s) | `5` perfiles + `9/10` prompts SOP + `5/6` recursos (`2` widgets UI) | NOC/SecOps cero-SSH RouterOS v7.13+, `36` directivas CIS, CVEs NVD, drift Ed25519, HTTP con validación estricta `Host:`/`undici` DNS-pinned/JWT cruzado, sanitizador `SEC-17`, exportación SARIF/RoSGrid |
| **Proxmox MCP** | [`@sinfallas/mcp-proxmox-rest`](https://www.npmjs.com/package/@sinfallas/mcp-proxmox-rest) (Official MCP Registry `io.github.tecno-consultores/mcp-proxmox-rest`) | **`29`** (`23` RO/plan/export + `6` Safe Mode) | `5` perfiles + `SKILL.md` empaquetado | Diagnóstico cero-SSH PVE 8/9 + PBS 3/4 + **PDM RO (`:8443`)**, **aprovisionamiento curado LXC/QEMU (`proxmox_provision_guest`, reemplaza `bpg/proxmox`)**, **grounding oficial API/Admin Guide PVE/PBS** (nodo local `:8006` *air-gap*), `30` directivas CIS en vivo, CVEs multi-componente, drift Ed25519, migración VMware, Safe Mode v2 (`PlanStore`) + singleton OIDC JWKS + OWASP OSHP + `/metrics`, SARIF 2.1.0 |
| **QA-11X UI** | [`@sinfallas/qa-11x-ui`](https://www.npmjs.com/package/@sinfallas/qa-11x-ui) (Official MCP Registry `io.github.tecno-consultores/qa-11x-ui`) | **`1`** (`open_qa11x_studio`) | `1` recurso UI + `5` solo-app | Estudio visual `SEP-1865` solo lectura (`< 2 MiB`) para Antigravity / VS Code / MCP Apps |
| **HostGrid MCP** | [`hostgrid-mcp`](../hostgrid/security-and-mcp.md) (embebido en `tecno-consultores/HostGrid`, **`GPL-3.0-only`**) | **`10`** (`9` RO + `1` `propose_patch_plan`) | HTTP `POST /api/v1/mcp` + stdio `python3 -m app.mcp --stdio` | RBAC en capa de servicios para postura Linux Día 2, drift, CVEs/EOL, verificación WORM HMAC, exportación SARIF y borradores gobernados de parcheo (exige Maker-Checker + Step-Up MFA humano para aplicar) |
| **Nginx Proxy Manager MCP** | [`@sinfallas/mcp-nginx-proxy-manager`](../nginx-proxy-manager-mcp/index.md) (MIT, Official MCP Registry `io.github.tecno-consultores/mcp-nginx-proxy-manager`) | **`39`** (`sre-ro` `24` por defecto) | `4` perfiles + `4` recursos `npm://` + `4` prompts `sop_*` | Gobierno cero-SSH de proxy inverso y flotas TLS en Nginx Proxy Manager `v2.11–v2.17+`, guardrails `S1`–`S8`, planes HMAC Safe Mode Híbrido, `20` reglas `NPM-SEC`, drift Ed25519, CVEs NVD, SARIF 2.1.0 `0600`, grounding oficial de docs y Streamable HTTP endurecido |

---

## 2. Economía de Tokens IA (`QA-AI-TOKEN-ECON-01` y `OPS-AI-TOKEN-ECON-01`)

Para evitar saturar la ventana de contexto en sesiones multi-repositorio:
- **Listas de Herramientas Compactas:** `--toolset=core` expone `13` herramientas QA (`<= 14.3 KB`); `--toolset=auto` activa extensiones dinámicamente según marcadores del proyecto; `--toolset=full` permanece `<= 22.5 KB`; `@sinfallas/mcp-ops-11x` permanece `<= 5 KB`; `@sinfallas/qa-11x-ui` permanece `<= 4,096 B` (`1` herramienta visible al modelo + `5` solo-`app`, `<= 160` car./tool, `<= 80` car./param).
- **JSON Compacto Dual-UX (`QA-CLI-DUAL-UX-01`):** Cada CLI soporta `--json` con `NO_COLOR=1`, cero escapes ANSI, claves minificadas, **`PASS <= 2 KB`** y **`FAIL <= 8 KB`** (truncado con `truncated: true` + `report_path` hacia `.agents/.cache/`).
- **Gobernanza Acotada:** Todo repositorio impone `AGENTS.md <= 8 KB` y `llms.txt <= 4 KB`, además de skills de carga progresiva (`0` sobrecarga de prompt hasta que apliquen).
- **Navegación AST-First:** Consultar `inspect_ast_blast_radius` (`graphify-out/graph.json`) antes de usar `grep` o lecturas acotadas de `40–80L`.

Explora: [Mapa del Ecosistema e Instalación Fácil](../integration/ecosystem-map-and-setup.md) · [Herramientas MCP QA-11X (20)](qa-11x-tools.md) · [Herramientas MCP Ops-11X (9)](ops-11x-tools.md) · [Nginx Proxy Manager MCP (39)](../nginx-proxy-manager-mcp/index.md) · [MikroTik MCP (29)](../mikrotik-mcp/index.md) · [Proxmox MCP (29)](../proxmox-mcp/index.md) · [HostGrid MCP (10)](../hostgrid/security-and-mcp.md) · [mygit CLI](../mygit/index.md) · [myapt CLI](../myapt/index.md) · [Playbook para Agentes IA](agent-playbook.md) · [Índice de Skills (16)](skills/index.md).

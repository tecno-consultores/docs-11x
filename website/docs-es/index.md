# Documentación Técnica de la Familia 11X

Bienvenido al manual técnico bilingüe unificado de la **Familia 11X de Tecno Consultores** (`https://docs-11x.tecnoconsultores.net/es/`), que cubre **QA-11X** (núcleo, MCP y 16 skills), **Ops-11X** (núcleo, HostGrid, MCPs de Proxmox/MikroTik/Nginx Proxy Manager, **`mygit` CLI** y **`myapt` CLI**), **Integración QA↔Ops** (contratos congelados, catálogo MCP y playbook IA) y **Desarrollo y Laboratorios**.

!!! info "Portales de Producto vs. Manual Técnico"
    - **¿Empiezas aquí?** Lee el [Mapa del Ecosistema e Instalación Fácil (Humanos y Agentes IA)](integration/ecosystem-map-and-setup.md) — diagrama de interconexión, matriz de decisión, recetas por perfil y `mcp_config.json` unificado.
    - **Portales de Producto y Observatorio:** [qa-11x.tecnoconsultores.net/es/](https://qa-11x.tecnoconsultores.net/es/) · [ops-11x.tecnoconsultores.net/es/](https://ops-11x.tecnoconsultores.net/es/) · [ops-11x.tecnoconsultores.net/es/hostgrid](https://ops-11x.tecnoconsultores.net/es/hostgrid) · [ops-11x.tecnoconsultores.net/es/mikrotik](https://ops-11x.tecnoconsultores.net/es/mikrotik) · [ops-11x.tecnoconsultores.net/es/proxmox](https://ops-11x.tecnoconsultores.net/es/proxmox)
    - **Endpoints para Agentes IA:** [`/llms.txt`](https://docs-11x.tecnoconsultores.net/llms.txt) (índice `<= 4 KB`) · [`/llms-full.txt`](https://docs-11x.tecnoconsultores.net/llms-full.txt) (corpus Markdown completo)
    - **Lectura Offline:** [Descargas (PDF y ePUB 3)](downloads.md) — manual completo + 6 guías por pilar y desarrollo en EN y ES con sumas SHA-256.

---

## Arquitectura del Ecosistema 11X

La Familia 11X separa estrictamente **qué se verifica** (`QA-11X`, certificación offline air-gapped sin credenciales de producción) de **dónde y cómo se despliega** (`Ops-11X`, infraestructura soberana, compuertas respaldo-antes-de-mutar y activación humana manual). Ambas familias operan 100% de forma independiente o se integran exclusivamente mediante contratos JSON/SARIF congelados con cero acoplamiento de código.

| Pilar | Alcance | Distribución Principal | Comenzar Aquí |
| :--- | :--- | :--- | :--- |
| **QA-11X** | Pirámide de 13 capas, 15 stacks políglotas, 22 controles STIG/ASVS (46 reglas estáticas), Wave 4–5, **`20` tools MCP QA**, **`16` skills modulares**, **`qa-11x-ui` (`1` tool MCP)**, `QA-LAB-11X-STD`, 10 repos | `@sinfallas/mcp-qa-11x` (npmjs / Official MCP Registry) | [Visión General QA-11X](qa-11x/index.md) · [MCP QA-11X (20)](mcp/qa-11x-tools.md) · [Skills (16)](mcp/skills/index.md) |
| **Ops-11X** | 5 Leyes Constitucionales, **`8` tools MCP Ops**, Ansible/Semaphore, Zot, Greenmask, Observability-Lite, OpenTofu, K8s Helm, Ollama+Bifrost, hosts Launchpad `.deb`, además de **HostGrid**, **MCPs de Flota**, **`mygit`** y **`myapt`** | `ops-11x` (PyPI) · `@sinfallas/mcp-ops-11x` (npm) · `sinfallas/base-ops-11x` | [Visión General Ops-11X](ops-11x/index.md) · [MCP Ops-11X (8)](mcp/ops-11x-tools.md) |
| **HostGrid** *(Ops-11X)* | Plano de control offline-first Día 2 para flotas Linux: agente estático Go `1.27` + relay DMZ + Plan B POSIX, PG17 HA (`22` tablas ORM, cero Redis, `NOSUPERUSER NOBYPASSRLS`), parcheo canario Maker-Checker, DISA STIG V6R5, WORM HMAC, `10` tools MCP | `HostGrid` (`GPL-3.0-only`, `sinfallas/hostgrid-{server,web,relay}`) | [Visión General HostGrid](hostgrid/index.md) · [Seguridad y MCP (10)](hostgrid/security-and-mcp.md) |
| **MCPs de Flota Ops-11X** | Servidores MCP REST cero-SSH: **[Proxmox MCP (28)](proxmox-mcp/index.md)** (PVE/PBS/PDM, Safe Mode v2, `30` CIS), **[MikroTik MCP (29)](mikrotik-mcp/index.md)** (RouterOS v7, Safe Mode 60s, `36` CIS), **[Nginx Proxy Manager MCP (39)](nginx-proxy-manager-mcp/index.md)** (`S1`–`S8`, Safe Mode Híbrido, `20` `NPM-SEC`) | `@sinfallas/mcp-{proxmox-rest,mikrotik-rest,nginx-proxy-manager}` (MIT, npmjs / MCP Registry) | [Proxmox MCP](proxmox-mcp/index.md) · [MikroTik MCP](mikrotik-mcp/index.md) · [NPM MCP](nginx-proxy-manager-mcp/index.md) |
| **CLIs `mygit` y `myapt`** *(Ops-11X)* | CLIs Python `3.11+` sin dependencias con Dual-UX `--json`: **[`mygit`](mygit/index.md)** (espejado Git multi-forja, releases SemVer, worktrees paralelos) y **[`myapt`](myapt/index.md)** (descarga paralela APT stdlib, PPAs DEB822 + OpenPGP v4, guardrails HostGrid Día 2) | `mygit-cli` (PyPI / PPA) · `myapt` (solo `.deb` Launchpad PPA `ppa:sinfallas/stuff`) | [Visión General mygit](mygit/index.md) · [Visión General myapt](myapt/index.md) |
| **Integración QA↔Ops y Catálogo MCP** | 11 contratos QA congelados + ledger Ops congelado + contrato `myapt`↔`HostGrid`, verificación Cosign/HMAC, catálogo transversal (`135` herramientas MCP en `7` servidores) y Playbook IA | Contratos Congelados + `135` tools MCP (`7` servidores) + `16` skills | [Mapa del Ecosistema](integration/ecosystem-map-and-setup.md) · [Catálogo MCP](mcp/index.md) · [Playbook IA](mcp/agent-playbook.md) |

---

## Accesos Rápidos por Rol

- **Nuevo Usuario o Agente IA:** Comienza en [Mapa del Ecosistema e Instalación Fácil](integration/ecosystem-map-and-setup.md) para ver cómo se interconectan los 5 pilares y copiar la receta de instalación y `mcp_config.json` unificado para tu perfil.
- **Desarrollador de Aplicaciones:** Ejecuta una auditoría sin LLM en 15 segundos en [Inicio Rápido QA-11X](qa-11x/quickstart.md) y revisa tu stack en [Blueprints Políglotas](qa-11x/blueprints.md).
- **Ingeniero de Plataforma / DevSecOps:** Consulta [Seguridad, STIG y Gobernanza IA](qa-11x/security.md), [Blueprints Soberanos de Ops-11X](ops-11x/blueprints.md), [HostGrid Flotas Linux Día 2](hostgrid/index.md), [Nginx Proxy Manager MCP](nginx-proxy-manager-mcp/index.md) y el [Flujo Firmado de Extremo a Extremo](integration/end-to-end-flow.md).
- **Operador de Agentes IA e IDE:** Configura servidores MCP en [Catálogo MCP](mcp/index.md), revisa [Herramientas MCP QA-11X](mcp/qa-11x-tools.md), [Herramientas MCP Ops-11X](mcp/ops-11x-tools.md), [Nginx Proxy Manager MCP](nginx-proxy-manager-mcp/index.md), [MikroTik MCP](mikrotik-mcp/index.md), [Proxmox MCP](proxmox-mcp/index.md), [HostGrid MCP](hostgrid/security-and-mcp.md), [`mygit` CLI](mygit/index.md) y [`myapt` CLI](myapt/index.md), y navega el [Índice de Skills (16)](mcp/skills/index.md).
- **Auditor de Cumplimiento y Seguridad:** Revisa [Capacidades Wave 4–5](qa-11x/wave4-5-features.md), [`qa-11x-compliance-bundle`](qa-11x/repos/qa-11x-compliance-bundle.md) (NIST OSCAL 1.1.3 / SLSA / OpenVEX) y [`qa-11x-hub`](qa-11x/repos/qa-11x-hub.md).
- **Contribuidores, Mantenedores y Operadores de Laboratorios:** Utiliza la sección dedicada de [Desarrollo](development/index.md) (separada de las guías de uso final) para los planos de control `qa-11x-ecosystem` y `ops-11x-ecosystem`, [Flujo SDD/EARS](development/workflow-and-sdd.md), [Laboratorios Ground-Truth y Trimodales](development/laboratories.md), [Publicación Soberana](development/releases-and-publishing.md) y [Mantenimiento de `docs-11x`](development/docs-11x-maintenance.md).
- **Lectura Offline / Impresión:** Descarga el manual completo o libros individuales por pilar en [Descargas (PDF y ePUB 3)](downloads.md).

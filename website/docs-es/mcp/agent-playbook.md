# Playbook para Agentes IA de Programación (Protocolo 11X)

Este playbook define el protocolo operativo para agentes IA (Antigravity, Claude Code, Codex, Cursor, Windsurf, Copilot, etc.) al trabajar en cualquier repositorio 11X.

---

## 1. Descubrimiento Multi-Repo y `llms.txt` Primero

1. Leer `AGENTS.md` (`<= 8 KB`) y `llms.txt` (`<= 4 KB`) en la raíz del espacio de trabajo.
2. En la primera tarea mutante, invocar `inspect_project_config` y anunciar `[QA-11X | Tier: <tier> | Path: <DOCS_ONLY|MICRO_CHANGE|FULL_11X>]`.
3. Consumir documentación indexada en [`https://docs-11x.tecnoconsultores.net/llms.txt`](https://docs-11x.tecnoconsultores.net/llms.txt) o el corpus Markdown completo en [`/llms-full.txt`](https://docs-11x.tecnoconsultores.net/llms-full.txt), y revisar [Mapa del Ecosistema e Instalación Fácil](../integration/ecosystem-map-and-setup.md) para el enrutamiento entre proyectos y `mcp_config.json` unificado.

---

## 2. Ejecución Proporcional en 3 Rutas

| Ruta | Criterio | Flujo |
| :--- | :--- | :--- |
| **`DOCS_ONLY`** | Markdown humano `*.md` / `docs/**` (excluyendo `.agents/{skills,rules,schemas}/`) | `0` Docker QA/AST -> sincronizar `CHANGELOG.md` -> `certify_11x_gate` -> commit local. |
| **`MICRO_CHANGE`** | `<= 3` archivos, `< 5` llamadores AST, `0` cambios en rutas/ORM | Plan de 3 líneas -> `inspect_ast_blast_radius` -> `QA-TEST-SYNC-01` + `run_ephemeral_qa` -> refresco AST -> `certify_11x_gate` -> `clean_workspace_11x(dry_run=false)` -> commit local. |
| **`FULL_11X`** | `> 3` archivos, nueva API/UI/ORM/seguridad o blast `MED`/`HIGH` | `/plan` -> spec EARS `REQ-NNN` aprobada -> `session_flight_recorder` (`spec_path`) -> pirámide completa + `QA-TEST-SYNC-01` -> `verify_spec_conformance.py` -> refresco AST -> `certify_11x_gate` -> limpieza -> commit local. |

---

## 3. Graphify AST-First y Disciplina de Tokens

- **Búsqueda en 3 Capas:** `inspect_ast_blast_radius` -> `grep` dirigido -> lecturas acotadas `40–80L` (nunca volcar archivos completos sin necesidad).
- **Cero `docker run` Paralelo en Subagentes:** Los subagentes paralelos pueden leer o editar archivos disjuntos, pero **solo el coordinador (o `run_ephemeral_qa` serializado) ejecuta Docker QA** (`QA_MAX_CONCURRENT_CONTAINERS=1`).
- **Consumo Dual-UX `--json`:** Pasar siempre `--json` a los CLIs 11X (`PASS <= 2 KB`, `FAIL <= 8 KB`) y `mygit` (`mygit context --recent 5 --with-diff-stat --json`, `mygit diff-summary --json`).
- **Disciplina en MCPs Standalone de Flota:** Para red, virtualización, proxy inverso perimetral o flotas Linux Día 2, operar en modo solo lectura por defecto con [MikroTik MCP](../mikrotik-mcp/index.md) (`29` tools, Safe Mode 60s doble bloqueo), [Proxmox MCP](../proxmox-mcp/index.md) (`28` tools, Safe Mode triple bloqueo), [Nginx Proxy Manager MCP](../nginx-proxy-manager-mcp/index.md) (`39` tools, `sre-ro` `24` por defecto, guardrails `S1`–`S8` + Safe Mode Híbrido) y [HostGrid MCP](../hostgrid/security-and-mcp.md) (`10` tools, `9` RO + `propose_patch_plan` con RBAC) — nunca usar SSH directo desde agentes.
- **Crítica Técnica Objetiva:** Omitir halagos; verificar premisas contra AST, archivos y presupuestos; señalar defectos o alternativas más simples directamente.
- **Compuerta de Cierre (`QA-GIT-GATE-01`):** Verificar siempre evidencia fresca de Docker tras la última edición, purgar cachés L1 (`clean_workspace_11x`), crear commit(s) locales limpios y **DETENERSE** (nunca ejecutar `git push` ni despliegues automáticos).

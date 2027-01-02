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
- **Disciplina en MCPs Standalone de Flota y Entrega Ola 3:** Para red, virtualización, registro de contenedores, proxy inverso perimetral o flotas Linux Día 2, operar en modo solo lectura por defecto con [MikroTik MCP](../mikrotik-mcp/index.md) (`30` tools, `9` dominios `modern_v7`, `group_by` guiado + `summary_only`, mTLS + OIDC/JWKS, Safe Mode 60s), [Proxmox MCP](../proxmox-mcp/index.md) (`30` tools, federación RO PDM 1.0 GA, Safe Mode v2 + `PlanStore` incl. `proxmox_provision_guest` y `proxmox_export_guest_blueprint`), [Nginx Proxy Manager MCP](../nginx-proxy-manager-mcp/index.md) (`40` tools, `sre-ro` `25` por defecto, `npm_batch_fleet_audit`, OIDC/JWKS, guardrails `S1`–`S8` + Safe Mode Híbrido), [Docker Hub MCP](../dockerhub-mcp/index.md) (`37` tools, `sre-ro` `20` por defecto, `hub_diff_sbom_attestations` y multi-registro OCI v1.1 opt-in, guardrails `D1`–`D8` + Safe Mode Híbrido HMAC-SHA256, `0` `docker.sock`), [Ops-11X MCP](ops-11x-tools.md) (`9` tools incl. `verify_live_deployment` RO, cero SSH embebido/`tofu apply` vivo) y [HostGrid MCP](../hostgrid/security-and-mcp.md) (`10` tools, `9` RO + `propose_patch_plan` con RBAC). Para entregas de clientes en Ola 3, combina los MCPs activos con los CLIs locales (`mygit`, `gh`, `glab` y `tofu` solo nube), deteniéndote estrictamente en `QA-GIT-GATE-01` y en las aprobaciones humanas de Safe Mode v2.
- **Crítica Técnica Objetiva:** Omitir halagos; verificar premisas contra AST, archivos y presupuestos; señalar defectos o alternativas más simples directamente.
- **Compuerta de Cierre (`QA-GIT-GATE-01`):** Verificar siempre evidencia fresca de Docker tras la última edición, purgar cachés L1 (`clean_workspace_11x`), crear commit(s) locales limpios y **DETENERSE** (nunca ejecutar `git push` ni despliegues automáticos).

---

## 4. 28 Agentes IA Soportados y 6 Plugins Nativos (`--agents`)

`npx -y @sinfallas/mcp-qa-11x@latest quickstart --agents auto` detecta marcadores del workspace y genera puentes Thin-Repo mínimos para **28 agentes IA de programación** (`21` clientes MCP nativos, **`6` plugins nativos de marketplace**: `.claude-plugin/`, `.antigravity-plugin/`, `.cursor-plugin/`, `.codex-plugin/`, `.devin-plugin/`, `.hermes-plugin/`, además de hooks `SessionStart` / `SubagentStart` en `hooks/qa-11x-hooks.json` y `hooks/hooks-cursor.json`):

| ID de Agente (`--agents`) | Asistente / Entorno | Categoría | Archivo Puente Generado | Alcance de Integración |
| :--- | :--- | :--- | :--- | :--- |
| `antigravity` | Google Antigravity IDE | IDE | `AGENTS.md` | Completo (Skills + `$HOME` + MCP + `.antigravity-plugin/`) |
| `claude-code` | Claude Code CLI | CLI | `CLAUDE.md` | Completo (Skills + `$HOME` + MCP + `.claude-plugin/` + hooks `SessionStart`/`SubagentStart`) |
| `claude-desktop` | Claude Desktop | Desktop | `AGENTS.md` | Puente + MCP JSON multi-SO |
| `cursor` | Cursor IDE | IDE | `.cursor/rules/qa-11x.mdc` | Completo (Skills + MCP + `.cursor-plugin/` + hook `sessionStart`) |
| `windsurf` | Windsurf (Codeium) | IDE | `.windsurfrules` | Completo (Skills + `$HOME` `global_rules.md` + MCP) |
| `copilot` | GitHub Copilot (VS Code) | IDE | `.github/copilot-instructions.md` | Puente + `~/.copilot/skills` + MCP VS Code |
| `codex` | OpenAI Codex CLI | CLI | `AGENTS.md` | Completo (Skills + `$HOME` + MCP TOML + `.codex-plugin/`) |
| `gemini-cli` | Google Gemini CLI | CLI | `GEMINI.md` | Completo (Skills + `$HOME` + `gemini-extension.json` + MCP) |
| `gemini-code-assist` | Gemini Code Assist | IDE | `.gemini/styleguide.md` | Puente + skills `.gemini/` compartidos y MCP IDE |
| `cline` | Cline (VS Code / CLI) | IDE | `.clinerules` | Puente + MCP `cline_mcp_settings.json` |
| `roo-code` | Roo Code | IDE | `.roo/rules/qa-11x.md` | Puente + MCP `rooveterinaryinc.roo-cline` |
| `aider` | Aider CLI | CLI | `.aider.conf.yml` (`read: AGENTS.md`) | Puente declarativo YAML *(sin registro stdio MCP nativo)* |
| `continue` | Continue.dev | IDE | `.continue/rules/qa-11x.md` | Puente + `.continue/mcpServers/qa-11x.yaml` |
| `zed` | Zed Editor AI | IDE | `.rules` | Completo (Puente + `~/.config/zed/AGENTS.md` + MCP `context_servers`) |
| `devin` | Devin Autonomous Agent | Autónomo | `AGENTS.md` | Puente + `.devin-plugin/` + `mcp_config.json` |
| `cody` | Sourcegraph Cody | IDE | `.sourcegraph/qa-11x.rule.md` | Puente declarativo *(configuración enterprise/IDE)* |
| `amazon-q` | Amazon Q Developer | IDE | `.amazonq/rules/qa-11x.md` | Puente + `~/.aws/amazonq/mcp.json` |
| `jetbrains-ai` | JetBrains AI / Junie | IDE | `.junie/guidelines.md` | Puente + `~/.junie/mcp/mcp.json` |
| `augment` | Augment Code | IDE | `.augment/rules/qa-11x.md` | Puente + `~/.augment/settings.json` |
| `trae` | Trae IDE | IDE | `.trae/rules/qa-11x.md` | Puente + `.trae/mcp.json` |
| `hermes` | Hermes Agent | Autónomo | `AGENTS.md` | Puente + `~/.hermes/skills` + `.hermes-plugin/plugin.yaml` + MCP |
| `opencode` | OpenCode CLI | CLI | `AGENTS.md` | Completo (Skills + `$HOME` + `mcp.qa-11x`) |
| `goose` | Block Goose | CLI | `.goosehints` | Puente + YAML `config.yaml` `extensions:` |
| `kilo-code` | Kilo Code | IDE | `.kilocode/rules/qa-11x.md` | Puente + `kilocode.kilo-code` y `kilo.jsonc` |
| `bolt` | Bolt.new | Vibe-Coding | `.bolt/prompt` | Puente declarativo *(conectores HTTP/SSE remotos en nube)* |
| `lovable` | Lovable.dev | Vibe-Coding | `.lovable/rules.md` | Puente declarativo *(Custom Knowledge / MCP remoto en nube)* |
| `v0` | Vercel v0 | Vibe-Coding | `.v0/rules.md` | Puente declarativo *(brief de proyecto / MCP remoto en nube)* |
| `replit` | Replit Agent | Vibe-Coding | `replit.md` | Puente + `.agents/skills/` del workspace (`install-skill --target workspace`) |

---

## 5. Protocolo de Cierre, Tarjeta A2A, Compactador Zero-LLM y LLMs Locales

### Protocolo Obligatorio de Cierre en 11 Pasos (`FULL_11X`)
Antes de cerrar cualquier tarea `FULL_11X`, los agentes ejecutan: (1) pruebas unitarias `>= 95 %` + BDD (`QA-TEST-SYNC-01`), (2) ejecución fresca serializada en Docker Regla Cero, (3) sincronización bilingüe de docs/CHANGELOG/ROADMAP/TESTING + `session_flight_recorder` (`CERTIFIED_CLEAN`; `action="clear"` emite `memory_handoff_hint` redactado `SEC-06` `<= 500` car. para memoria persistente opcional `engram` con el perfil compacto de 8 herramientas `engram mcp --tools=core,mem_session_summary,mem_session_start`), (4) `certify_11x_gate` completo verificando secretos, Trivy, unicidad de claves JSON, cero UI/API huérfanas, fronteras AST y FINOS CALM, paridad ORM/migraciones, `verify_spec_conformance.py`, `QA-GITIGNORE-TEST-01`, cobertura diferencial y limpieza L1 (`clean_workspace_11x`) antes de detenerse en `git commit` local. Para auditorías iterativas de convergencia al 100 % del repositorio o paneles asesores multiperspectiva explícitos, carga [`qa-11x-convergence-loop`](skills/qa-11x-convergence-loop.md) (`convergence_loop_ctl.py`) y [`qa-11x-curia`](skills/qa-11x-curia.md) (`curia_tally.py`, subagentes reales aislados de solo lectura, `0` Docker por asesor e invariante `DRAFT`-only para specs).

### Tarjeta A2A (`agentCard.ts`) y `TaskStateGuard`
- **`/.well-known/agent-card.json`:** Manifiesto Agent2Agent (`0.2.1`) determinista escrito atómicamente (anti-path-traversal y anti-symlink) que declara skills, `promptGuard`, Docker Regla Cero y `QA-GIT-GATE-01`.
- **Extensión `task-capacity` (`1..32`):** Aplicada mediante URI canónica `urn:qa-11x:extensions:task-capacity:v1` (y compatibilidad `urn:quaia:extensions:task-capacity:v1`) respaldada por `TaskStateGuard` (estados `AVAILABLE` / `BUSY` `409` / `BROKEN`, `DEFAULT_TELEMETRY_TIMEOUT_MS = 8,000 ms`, `DEFAULT_HEAVY_TRANSFER_TIMEOUT_MS = 180,000 ms`).

### Compactador de Contexto Zero-LLM en 2 Niveles (`compact_context_11x.py`)
Resumir historiales largos con un LLM secundario abre una superficie de **Inyección de Prompt Indirecta** (OWASP LLM01). En su lugar, `compact_context_11x.py` estima tokens de forma determinista (`ceil(len / 4)`, dispara al superar el `90 %` de `--context-window`, por defecto `200,000`) y compacta sin invocar ningún LLM:
- **Nivel 1 (Enmascaramiento de Salidas Antiguas):** Conserva intactos los 6 resultados de herramientas más recientes (`--keep-recent-tools 6`) y sustituye los anteriores por `"[tool result cleared]"` preservando los `assistant.tool_calls`.
- **Nivel 2 (Poda Atómica):** Descarta los grupos atómicos más antiguos `assistant(tool_calls) + tool_result` (sin separar jamás llamadas de sus resultados y preservando siempre el bloque `system` inicial y el primer prompt `user`) hasta bajar del umbral y cumplir `--keep-last-messages 20`.

### Perfiles de Inferencia Local (`Ollama` y `vLLM >= 0.29.0`)
- **Mensaje Único de Sistema:** Fusiona todas las directivas de gobernanza y esquemas de herramientas en un único mensaje `role: "system"` en el índice `0` (múltiples mensajes de sistema rompen plantillas Jinja estrictas en modelos locales abiertos).
- **Decodificación Guiada (`vLLM`):** Configura `tool_choice: "required"` en pasos de verificación obligatorios y declara todos los campos de esquemas JSON de salida en `required`.
- **Perfiles Duales de Muestreo y Timeouts GPU:** Usa **`thinking: none`** (`temperature: 0.7`, `top_p: 0.8`, `presence_penalty: 0.0`) para enrutamiento rápido/extracción JSON y **`thinking: low | medium`** (`temperature: 1.0`, `top_p: 0.95`, `presence_penalty: 0.5`; **nunca `presence_penalty >= 1.5`**, que rompe bucles de *tool calling*) para diagnóstico AST y depuración. Alinea `--max-model-len` con el umbral de compactación del `90 %` y configura timeouts de lectura `>= 180s` (`heavy_transfer`) en hosts de GPU única.

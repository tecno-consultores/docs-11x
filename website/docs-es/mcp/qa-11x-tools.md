# Herramientas MCP QA-11X (20), Recursos (13) y CLI (14)

- **Paquete:** [`@sinfallas/mcp-qa-11x`](https://www.npmjs.com/package/@sinfallas/mcp-qa-11x) (`bin: mcp-qa-11x`, Node `>= 24.0.0`, MCP Registry: `io.github.tecno-consultores/mcp-qa-11x`)

---

## 1. Las 20 Herramientas MCP Canónicas (`--toolset=core|auto|full`)

| # | Herramienta | Grupo | Propósito |
| :-: | :--- | :---: | :--- |
| 1 | `inspect_project_config` | `core` | Detecta 16 stacks (incl. `iac/` doble motor), frameworks políglotas Nivel-1 y Kotlin JVM, flags de linters, pilares faltantes, `6` categorías Companion MCP (incl. `persistent_memory` / `engram`), tier y actualizaciones |
| 2 | `inspect_ast_blast_radius` | `core` | Consulta `graphify-out/graph.json` (incl. `*.astro`, `*.razor`, `*.cshtml`) para Q&A de código, hotspots y blast radius |
| 3 | `audit_test_pyramid_gaps` | `core` | Audita brechas L01–L14 (incl. `L14_PROPERTY_STATEFUL_METAMORPHIC` solo `enterprise`), archivos/APIs huérfanos (incl. Astro, Remix/RRv7, TanStack Start, Litestar, Blazor/bUnit, Quarkus/Micronaut/Ktor, Kotlin JVM) y cobertura de especificaciones |
| 4 | `fetch_blueprint_bundle` | `core` | Obtiene plantillas y scripts por stack verificados con SHA-256 (`include_content: false`) |
| 5 | `bootstrap_or_merge_11x` | `core` | Fusión quirúrgica de `.example` sin alterar código de app (`dry_run` por defecto) |
| 6 | `init_or_append_agents_md` | `core` | Crea/actualiza el conector Thin-Repo `AGENTS.md`, `.qa-11x.json` y docs de gobernanza |
| 7 | `reconcile_agents_governance` | `core` | Respalda, poda reglas duplicadas en `.agents/` y parchea `.gitignore` |
| 8 | `propose_skill_evolution_pr` | `core` | Genera propuesta de evolución Dual-Consumer y URL de GitHub (nunca envía correo) |
| 9 | `session_flight_recorder` | `core` | `save`/`recover`/`clear` atómico de `session_checkpoint.json` (`0600`) y `ACTIVE_TASK.md`; `clear` emite `memory_handoff_hint` aditivo redactado `SEC-06` (`<= 500` car.) preservando `spec_path` |
| 10 | `run_ephemeral_qa` | `core` | Ejecuta etapas Docker QA serializadas Rule Zero (`lint`, `unit`, `sast`, `all`, etc.), `expect_red`, auto-limpia L1; soporta **Remote Workspace Runner sobre OpenSSH** agnóstico opt-in (`QA_REMOTE_RUNNER_*` > `.qa-11x.json#remoteRunner`, `mode: "off" \| "ssh" \| "auto"`, cero parámetro `remote_host` preservando `RunEphemeralQaInputSchema` congelado, `tar` por defecto / `rsync` opt-in, pre-flight remoto Regla Cero + `slot-0.lock` por UID + desmontaje en `finally` + recolección anti-zip-slip); en hosts sin GNU `make` (`ENOENT`), resuelve recetas `Makefile` para `docker compose`, `docker run`, `$(MAKE) -C` y wrappers verificados `./scripts/qa.sh <stage>` (archivo regular `<= 512 KiB` sin symlinks `+x` dentro del workspace, `shell: false`, `--rm` + `--cap-drop=ALL` + `docker compose`/`docker run` activos, cero `--privileged`, revalidación anti-TOCTOU previa al spawn) registrando `.agents/.qa-evidence.json` y recolectando cobertura |
| 11 | `clean_workspace_11x` | `core` | Limpieza 3 niveles (cachés L1 incl. `.astro`, `.react-router`, `.tanstack`, contenedores detenidos, redes huérfanas; preserva reportes, imágenes y `PROTECTED_BREAKER_REL_PATHS` incl. `.agents/.cache/convergence_state.json`) |
| 12 | `audit_security_stig_owasp` | `core` | 22 controles STIG V6R5 / ASVS 5.0 + 48 reglas estáticas (`+QA-UI-I18N-01`, `+SEC-FAIL-CLOSED-HTTP`, `+SEC-03` HCL y plantillas SQL Kotlin, `SEC-17` ampliada, `SEC-10` permisos `.env`, `QA-IGNORE-EXPIRED` `<= 90d`, `FORBIDDEN_BASELINE_RULES`, `QA11X_REFERENCE_DATE`, `ENTERPRISE_HOLLOW_GATE`), SARIF 2.1.0 y línea base |
| 13 | `certify_11x_gate` | `core` | Compuerta pre-commit de `13+1` chequeos (incl. paridad Gate 7 Drizzle/TypeORM/Exposed, `RED -> GREEN` criptográfico opt-in y advertencia informativa no bloqueante `[CHANGELOG-DETAIL-01]` en paridad con `certify_task_completion.sh` Gate 10 cuando cambian `>= 4` archivos de código/config sin entradas estructuradas bajo `## [Unreleased]` — `rc=0` incluso bajo `--strict`, exenta en `starter` sin `CHANGELOG.md`) |
| 14 | `analyze_ecosystem_specs` | `ext` | Especificaciones inversas multi-repo `:ro` cero huella (incl. rutas políglotas Nivel-1 y DTOs Kotlin), OpenAPI 3.1 y explorador HTML |
| 15 | `audit_vibe_prototype` | `ext` | Diagnostica/endurece prototipos IA (`VIBE-SEC-001`..`QA-005`) + SQL RLS PG17 |
| 16 | `evaluate_agent_trajectory` | `ext` | Evalúa trayectorias de agentes y RAG offline/Docker (`rawTrace`, orden AST) |
| 17 | `run_llm_red_team` | `ext` | Audita configuraciones Promptfoo vs OWASP LLM Top 10 y sondas offline/Docker |
| 18 | `validate_calm_architecture` | `ext` | Valida modelos FINOS CALM `1.2`, 7 controles QA-11X, autodescubrimiento, claves duplicadas/controles colgantes y `"architecture/calm.json": "declined"` |
| 19 | `evaluate_release_gate` | `ext` | Evalúa `GO`/`NO_GO` desde JUnit XML anti-XXE, telemetría, defectos y Meta-Compuertas aditivas `MG-05` (`release_evolution_dr`) y `MG-06` (`supply_chain_privacy_mcp`) |
| 20 | `sync_enterprise_tms` | `ext` | Sincronización de trazabilidad sin infra (`inventory`/`push`/`pull`) Jira/Zephyr/Xray/GitHub |

### Filtrado `--toolset` (`QA_11X_TOOLSET`)
- `full` *(predeterminado)*: Las **20** herramientas (`<= 22.5 KB`).
- `core`: Estrictamente las **13** herramientas base (`<= 14.3 KB`).
- `auto`: Inicia con `core` y activa herramientas de extensión según marcadores del repositorio (`.bolt`/`.lovable`/`.v0`/`.replit` -> `audit_vibe_prototype`; `architecture/` o tier `enterprise` -> `validate_calm_architecture`; marcadores IA/Promptfoo -> `evaluate_agent_trajectory` + `run_llm_red_team`; `.qa-11x.json` -> `evaluate_release_gate` + `sync_enterprise_tms`; `>= 2` subproyectos -> `analyze_ecosystem_specs`).

---

## 2. Los 13 Recursos MCP (`?lang=en|es`)

1. `blueprint://manifest` (`application/json`)
2. `blueprint://core/philosophy`
3. `blueprint://security/disa-owasp-22`
4. `blueprint://database/postgres-rls-worm`
5. `blueprint://{stack}/readme` *(plantilla para los 16 stacks, incl. `blueprint://iac/readme`)*
6. `blueprint://ui/refactoring-ui/{topic}` *(plantilla)*
7. `blueprint://core/active-task-template`
8. `blueprint://core/cleanup-script`
9. `blueprint://core/roadmap-validator`
10. `blueprint://ai/evals-redteam`
11. `blueprint://mobile-appium/readme`
12. `blueprint://vibe-rescue/readme`
13. `blueprint://skills/tactical-patterns-11x`

---

## 3. Los 14 Subcomandos CLI (`mcp-qa-11x`)

`quickstart` · `install-skill` (`install`) · `init-agents` (`init-agents-md`) · `reconcile-agents` · `tms-sync` · `doctor` (`status`, soporta `--fleet-lock`, consejos no bloqueantes de perfil Engram y la sonda Regla Cero `remote_runner` — satisfaciendo Regla Cero en `mode: "ssh"` en clientes ligeros sin Docker local cuando Docker + Compose remotos están sanos) · `upgrade` (`cache-clean`) · `certify` (`--strict`, `--release-gate`, `--share`, `--badge`) · `audit` (`security|pyramid|vibe|calm|all`, `text|json|sarif`, `--fail-on`) · `blast-radius` (`--changed-since`, `--git-signals`) · `mcp-config` (`--client auto|all|<id>`, 21 IDEs, `--install`, `--toolset`) · `completion` (`fish|bash|zsh`) · `uninstall` (`--scope project|global|all`) · `diagnose-session` (`--discover`, `--transcript`, `--redact skeleton|evidence|full`).

---

## 4. Companion MCPs (`6` Categorías) y Handoff de Memoria Persistente (`engram`)

`detectCompanionMcps` (`mcp-server/src/utils/companionMcpDetector.ts`) inspecciona configuraciones locales de clientes en JSON, JSONC, TOML y YAML (parser lineal sin backtracking que respeta comentarios `#` y banderas `disabled: true` / `enabled: false`, con redacción estricta `SEC-06` sin exponer valores crudos de `env`) en **6 categorías Companion MCP**: `browser_live`, `sast_taint`, `sca_container`, `lsp_symbolic`, `mobile_live` y **`persistent_memory` (`engram`)**:

- **Perfil Compacto Recomendado de 8 Herramientas:** Clasifica la configuración detectada de `engram` como `virgin` (ausente), `broad` (p. ej. `--tools=agent`) o `lean` (`engram mcp --tools=core,mem_session_summary,mem_session_start`), mostrando consejos opcionales no bloqueantes en EN/ES (`COMPANION_MEMORY_INSTALL`, `COMPANION_MEMORY_TRIM_PROFILE`) en `inspect_project_config` y `mcp-qa-11x doctor` sin marcar `exitCode = 1`, añadir bloqueos ni desplazar los `<= 3` pasos obligatorios.
- **Handoff Redactado `SEC-06` en Flight Recorder:** `session_flight_recorder(action="clear")` emite el campo aditivo `memory_handoff_hint` (`<= 500` caracteres, redactado bajo `SEC-06`, preservando el contexto `spec_path` previo al cierre) tanto en `native-ts` como en `python-ctl`, manteniendo congelado el contrato en disco `session_checkpoint.schema.json` (`"1.0"`) y las `20` herramientas MCP.

# Herramientas MCP Ops-11X (Techo Congelado de 8)

- **Paquete:** [`@sinfallas/mcp-ops-11x`](https://www.npmjs.com/package/@sinfallas/mcp-ops-11x) **`v1.0.2`** en vivo en npmjs (`npx -y @sinfallas/mcp-ops-11x --stdio`, `bin: mcp-ops-11x`, Node `>= 22.0.0`, `tools/list <= 5 KB`)
- **Techo Constitucional (`OPS-DEPLOY-GATE-01`):** Congelado estrictamente en **`8/8` herramientas** (`7` solo lectura/plan/gate + `1` scaffold local opt-in). Cero SSH vivo, cero `ansible-playbook`, cero `tofu apply`, cero `docker compose up` remoto.

---

## 1. Las 8 Herramientas MCP Congeladas

| # | Herramienta | Modo | Parámetros Clave |
| :-: | :--- | :--- | :--- |
| 1 | `inspect_infra_topology` | Offline RO (`readOnlyHint: true`) | `workspace_path`, `topology_path?` |
| 2 | `audit_infra_hardening` | Offline RO (`readOnlyHint: true`) | `workspace_path`, `external_sarif_paths?`, `detail?: "summary"\|"full"`, `limit? (1..50)`, `offset?` |
| 3 | `evaluate_deploy_gate` | Offline RO (`readOnlyHint: true`) | `workspace_path`, `topology_path`, `target_app`, `image_digest`, `rollback_digest?`, `attestation_path?`, `fleet_lock_path?`, `backup_verified?` |
| 4 | `generate_release_runbook` | Offline RO (`readOnlyHint: true`) | `workspace_path`, `topology_path`, `verdict_path`, `format?: "json"\|"markdown"` |
| 5 | `bootstrap_or_merge_ops` | Scaffold Local (`destructiveHint: false`) | `workspace_path`, `client`, `provider?`, `profile?`, `dry_run?` (`true` por defecto), **`confirm_local_write?`**, `write_examples_on_conflict?` |
| 6 | `analyze_plan_blast_radius` | Offline RO (`readOnlyHint: true`) | `workspace_path`, `plan_path`, `backup_override_verified?` |
| 7 | `verify_dr_backup_restore` | Offline RO (`readOnlyHint: true`) | `workspace_path`, `topology_path`, `report_path?`, `max_age_hours?`, `max_rto_seconds?` |
| 8 | `audit_live_drift` | Offline / Opt-in RO (`readOnlyHint: true`) | `workspace_path`, `topology_path`, `observed_state_path?`, `target_url?`, `allow_live_ro?`, `timeout_seconds? (<=5)`, `detail?`, `limit?`, `offset?` |

---

## 2. Confinamiento de Seguridad y Guardias de Escritura

- **`OPS11X_WORKSPACE_ROOTS` (`pathGuard.ts`):** Lista de directorios separados por `:` (por defecto `[process.cwd()]`). Aplica `SEC-PATH-01`: rechaza bytes NUL, segmentos `..`, cadenas de symlinks (`> 16`), symlinks rotos y cualquier escape por `realpathSync`.
- **Guardia `confirm_local_write`:** Invocar `bootstrap_or_merge_ops` con `dry_run: false` sin `confirm_local_write: true` falla cerrado con `OPS-DEPLOY-GATE-01` antes de escribir. Nunca sobreescribe archivos productivos existentes (`status: "skipped_existing"`, sidecar `.ops-11x.example` opcional).
- **Puente Python con Lista Blanca (`engineBridge.ts`):** Invoca `execFileSync("python3", ["-m", moduleName, ...])` únicamente contra `8` módulos autorizados sin interpolación shell, con `QA_OFFLINE=1`, `NO_COLOR=1`, timeout 30s y buffer máx. 8 MiB.
- **Anti-Bloqueo CLI/MCP (`QA-CLI-TTY-01`):** `npx -y @sinfallas/mcp-ops-11x --stdio` inicia el transporte MCP; `npx -y @sinfallas/mcp-ops-11x --json` imprime el catálogo de 8 herramientas; en TTY sin argumentos imprime ayuda y sale `0`.

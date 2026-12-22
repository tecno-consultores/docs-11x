# Herramientas MCP Ops-11X (Techo Congelado de 8)

- **Paquete:** [`@sinfallas/mcp-ops-11x`](https://www.npmjs.com/package/@sinfallas/mcp-ops-11x) **`v1.1.2`** en vivo en npmjs y Official MCP Registry ([`io.github.tecno-consultores/mcp-ops-11x`](https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.tecno-consultores/mcp-ops-11x), `npx -y @sinfallas/mcp-ops-11x --stdio`, `bin: mcp-ops-11x`, Node `>= 22.0.0`, `tools/list <= 5 KB`, `--test-coverage-branches=95`)
- **Prerrequisito del Motor Central:** [`ops-11x@1.1.2`](https://pypi.org/project/ops-11x/) en PyPI (`Python >= 3.12` stdlib puro, `0` deps externas)
- **Techo Constitucional (`OPS-DEPLOY-GATE-01`):** Congelado estrictamente en **`8/8` herramientas** (`7` solo lectura/plan/gate + `1` scaffold local opt-in con `dry_run=true` por defecto). Cero SSH vivo, cero `ansible-playbook`, cero `tofu apply`, cero `docker compose up` remoto.

---

## 1. Adaptador TypeScript Fino y Prerrequisito PyPI

`@sinfallas/mcp-ops-11x@1.1.2` es un **adaptador MCP ligero en Node/TypeScript** (`@modelcontextprotocol/sdk` + `zod`). **No reimplementa reglas de infraestructura**: valida esquemas Zod, hace cumplir `OPS11X_WORKSPACE_ROOTS` (`SEC-PATH-01`) y delega cada llamada al motor Python de PyPI [`ops-11x@1.1.2`](../ops-11x/engine-and-rules.md) mediante `engineBridge.ts` asíncrono:

```text
Agente IA (stdio) ─▶ @sinfallas/mcp-ops-11x@1.1.2 (Node/TS) ─▶ engineBridge.ts ─▶ ops-11x@1.1.2 (PyPI Python) ─▶ JSON <= 8 KB + SARIF 2.1.0 offline
```

### Prerrequisito Obligatorio Antes de Ejecutar `npx -y @sinfallas/mcp-ops-11x`

Instala el motor Python stdlib puro una sola vez en la misma máquina:

```bash
uv tool install ops-11x
# Alternativa:
pip install ops-11x
```

### Orden Determinista de Resolución en 4 Pasos (`engineBridge.ts`)

Al invocar un módulo autorizado, `engineBridge.ts` resuelve el intérprete Python en este orden determinista exacto:

1. **Variable de entorno `OPS11X_PYTHON_BIN`** — override explícito del intérprete (máxima prioridad).
2. **Monorepo local (`engine/__init__.py`)** — si corre desde un checkout fuente junto a `mcp-server/`, busca en `PATH` por orden `python3.15` → `python3.14` → `python3.13` → `python3.12` → `python3` fijando `PYTHONPATH` a la raíz del repositorio.
3. **Ejecutable `ops-11x` en `PATH`** — aplica guardia `isAbsolute` + `X_OK` y lee de forma segura hasta `1024 B` de su shebang `#!` para resolver entornos aislados de `uv tool` / `pipx` automáticamente sin filtrar `PYTHONPATH`.
4. **`python3` del sistema** — respaldo para instalaciones vía `pip install ops-11x`.

### Ejemplo de Configuración JSON para Clientes MCP

```json
{
  "mcpServers": {
    "ops-11x": {
      "command": "npx",
      "args": ["-y", "@sinfallas/mcp-ops-11x", "--stdio"],
      "env": {
        "OPS11X_WORKSPACE_ROOTS": "/ruta/a/client-ops"
      }
    }
  }
}
```

!!! tip "Override de Entorno Virtual Personalizado"
    Si `ops-11x` está instalado en un entorno virtual fuera de `PATH`, añade `"OPS11X_PYTHON_BIN": "/ruta/al/venv/bin/python3"` dentro del bloque `"env"` anterior.

---

## 2. Las 8 Herramientas MCP Congeladas

| # | Herramienta | Modo | Parámetros Clave |
| :-: | :--- | :--- | :--- |
| 1 | `inspect_infra_topology` | Offline RO (`readOnlyHint: true`) | `workspace_path`, `topology_path?` |
| 2 | `audit_infra_hardening` | Offline RO (`readOnlyHint: true`) | `workspace_path`, `external_sarif_paths?`, `detail?: "summary"\|"full"`, `limit? (1..50)`, `offset?` |
| 3 | `evaluate_deploy_gate` | Offline RO (`readOnlyHint: true`) | `workspace_path`, `topology_path`, `target_app`, `image_digest`, `rollback_digest?`, `attestation_path?`, `fleet_lock_path?`, **`dr_receipt_path?`** (recibo criptográfico obligatorio en topologías stateful; `backup_verified` sin recibo se rechaza en `v1.1.2`) |
| 4 | `generate_release_runbook` | Offline RO (`readOnlyHint: true`) | `workspace_path`, `topology_path`, `verdict_path`, `format?: "json"\|"markdown"` |
| 5 | `bootstrap_or_merge_ops` | Scaffold Local (`destructiveHint: false`) | `workspace_path`, `client`, `provider?`, `profile?`, `dry_run?` (`true` por defecto), **`confirm_local_write?`**, `write_examples_on_conflict?` |
| 6 | `analyze_plan_blast_radius` | Offline RO (`readOnlyHint: true`) | `workspace_path`, `plan_path`, `backup_override_verified?` |
| 7 | `verify_dr_backup_restore` | Offline RO (`readOnlyHint: true`) | `workspace_path`, `topology_path`, `report_path?`, `max_age_hours?`, `max_rto_seconds?` |
| 8 | `audit_live_drift` | Offline / Opt-in RO (`readOnlyHint: true`) | `workspace_path`, `topology_path`, `observed_state_path?`, `target_url?`, `allow_live_ro?`, `timeout_seconds? (<=5)`, `detail?`, `limit?`, `offset?` |

---

## 3. Confinamiento de Seguridad y Guardias de Escritura

- **`OPS11X_WORKSPACE_ROOTS` (`pathGuard.ts`):** Lista de directorios separados por `:` (por defecto `[process.cwd()]`). Aplica `SEC-PATH-01`: rechaza bytes NUL, segmentos `..`, cadenas de symlinks (`> 16`), symlinks rotos y cualquier escape por `realpathSync`.
- **Guardia `confirm_local_write`:** Invocar `bootstrap_or_merge_ops` con `dry_run: false` sin `confirm_local_write: true` falla cerrado con `OPS-DEPLOY-GATE-01` antes de escribir. Nunca sobreescribe archivos productivos existentes (`status: "skipped_existing"`, sidecar `.ops-11x.example` opcional).
- **Puente Python Asíncrono con Lista Blanca (`engineBridge.ts`):** Invoca `execFile(pythonBin, ["-m", moduleName, ...])` asíncrono mediante el resolvedor de 4 pasos (guardia `isAbsolute`+`X_OK` en `PATH`, lectura segura de shebang de `1024 B`) únicamente contra `8` módulos autorizados sin interpolación shell, con allowlist mínima de entorno (sin filtrar `PYTHONPATH`), `PYTHONDONTWRITEBYTECODE=1`, `QA_OFFLINE=1`, `NO_COLOR=1`, redacción de `stderr`, timeout 30s y buffer máx. 8 MiB.
- **Anti-Bloqueo CLI/MCP (`QA-CLI-TTY-01`):** `npx -y @sinfallas/mcp-ops-11x --stdio` inicia el transporte MCP; `npx -y @sinfallas/mcp-ops-11x --json` imprime el catálogo de 8 herramientas; en TTY sin argumentos imprime ayuda y sale `0`.

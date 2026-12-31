# Herramientas MCP Ops-11X (Techo Congelado de 9)

- **Paquete:** [`@sinfallas/mcp-ops-11x`](https://www.npmjs.com/package/@sinfallas/mcp-ops-11x) en vivo en npmjs y Official MCP Registry ([`io.github.tecno-consultores/mcp-ops-11x`](https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.tecno-consultores/mcp-ops-11x), `npx -y @sinfallas/mcp-ops-11x@latest --stdio`, `bin: mcp-ops-11x`, Node `>= 22.0.0`, `tools/list <= 5 KB`, `--test-coverage-branches=95`)
- **Prerrequisito del Motor Central:** [`ops-11x`](https://pypi.org/project/ops-11x/) en PyPI (`Python >= 3.12` stdlib puro, `0` deps externas)
- **Techo Constitucional (`OPS-DEPLOY-GATE-01` y `contracts/v2.1.0-freeze.json` + `v2.0.0` preservado):** Congelado estrictamente en **`9/9` herramientas** (`8` solo lectura/plan/gate/verificación + `1` scaffold local opt-in con `dry_run=true` por defecto, `tools/list <= 6 KB`, `openWorldHint` explícito, `OPS11X_REQUIRE_HMAC="1"` por defecto en `server.json`). Adaptador ligero con **cero cliente SSH embebido**, **cero `tofu apply` vivo** y **cero `docker compose up` remoto**.

---

## 1. Adaptador TypeScript Fino y Prerrequisito PyPI

`@sinfallas/mcp-ops-11x` es un **adaptador MCP ligero en Node/TypeScript** (`@modelcontextprotocol/sdk` + `zod`). **No reimplementa reglas de infraestructura**: valida esquemas Zod, hace cumplir `OPS11X_WORKSPACE_ROOTS` (`SEC-PATH-01`) y delega cada llamada al motor Python de PyPI [`ops-11x`](../ops-11x/engine-and-rules.md) mediante `engineBridge.ts` asíncrono:

```text
Agente IA (stdio) ─▶ @sinfallas/mcp-ops-11x (Node/TS) ─▶ engineBridge.ts ─▶ ops-11x (PyPI Python) ─▶ JSON <= 8 KB + SARIF 2.1.0 offline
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

## 2. Las 9 Herramientas MCP Congeladas

| # | Herramienta | Modo | Parámetros Clave |
| :-: | :--- | :--- | :--- |
| 1 | `inspect_infra_topology` | Offline RO (`readOnlyHint: true`) | `workspace_path`, `topology_path?` |
| 2 | `audit_infra_hardening` | Offline RO (`readOnlyHint: true`) | `workspace_path`, `external_sarif_paths?`, `detail?: "summary"\|"full"`, `limit? (1..50)`, `offset?` |
| 3 | `evaluate_deploy_gate` | Offline RO (`readOnlyHint: true`) | `workspace_path`, `topology_path`, `target_app`, `image_digest`, `rollback_digest?`, `attestation_path?`, `fleet_lock_path?`, **`dr_receipt_path?`** (recibo criptográfico obligatorio en topologías stateful; `backup_verified` sin recibo se rechaza) |
| 4 | `generate_release_runbook` | Offline RO (`readOnlyHint: true`) | `workspace_path`, `topology_path`, `verdict_path`, `format?: "json"\|"markdown"` |
| 5 | `bootstrap_or_merge_ops` | Scaffold Local (`destructiveHint: false`) | `workspace_path`, `client`, `provider?`, `profile?`, `forge?`, `ci_mode?`, `dry_run?` (`true` por defecto), **`confirm_local_write?`**, `write_examples_on_conflict?` |
| 6 | `analyze_plan_blast_radius` | Offline RO (`readOnlyHint: true`) | `workspace_path`, `plan_path`, `backup_override_verified?` |
| 7 | `verify_dr_backup_restore` | Offline RO (`readOnlyHint: true`) | `workspace_path`, `topology_path`, `report_path?`, `max_age_hours?`, `max_rto_seconds?` |
| 8 | `audit_live_drift` | Offline / Opt-in RO (`readOnlyHint: true`) | `workspace_path`, `topology_path`, `observed_state_path?`, `target_url?`, `allow_live_ro?`, `timeout_seconds? (<=5)`, `detail?`, `limit?`, `offset?` |
| 9 | `verify_live_deployment` | Offline / Opt-in RO (`readOnlyHint: true`) | `workspace_path`, `topology_path`, `app`, `expected_digest`, `health_url?`, `observed_file_path?`, `backup_evidence_path?`, `allow_live_ro?`, `timeout_seconds? (<=5)` — delega a `ops-11x verify-deploy` (salud de contenedores, `@sha256:` activo + `N-1`, TLS/OSHP, cero puertos de bases de datos expuestos, recibos PBS/Restic; cero SSH embebido) |

---

## 3. Confinamiento de Seguridad y Guardias de Escritura

- **`OPS11X_WORKSPACE_ROOTS` (`pathGuard.ts`):** Lista de directorios separados por `:` (por defecto `[process.cwd()]`). Aplica `SEC-PATH-01`: rechaza bytes NUL, segmentos `..`, cadenas de symlinks (`> 16`), symlinks rotos y cualquier escape por `realpathSync`.
- **Guardia `confirm_local_write`:** Invocar `bootstrap_or_merge_ops` con `dry_run: false` sin `confirm_local_write: true` falla cerrado con `OPS-DEPLOY-GATE-01` antes de escribir. Nunca sobreescribe archivos productivos existentes (`status: "skipped_existing"`, sidecar `.ops-11x.example` opcional).
- **Puente Python Asíncrono con Lista Blanca (`engineBridge.ts`):** Invoca `execFile(pythonBin, ["-P", "-m", moduleName, ...])` con `PYTHONSAFEPATH=1` y validación `realpathSync` mediante el resolvedor de 4 pasos (guardia `isAbsolute`+`X_OK` en `PATH`, lectura segura de shebang de `1024 B`) únicamente contra `9` módulos autorizados sin interpolación shell, con allowlist mínima de entorno (admitiendo `SSL_CERT_FILE` / `OPS11X_ALLOW_UNSIGNED_ATTESTATION` sin filtrar `PYTHONPATH`), `PYTHONDONTWRITEBYTECODE=1`, `QA_OFFLINE=1`, `NO_COLOR=1`, propagación `isError: true` en timeouts/crashes, redacción de `stderr`, timeout 30s y buffer máx. 8 MiB. Verificado offline con ESLint + AST TypeScript (`scripts/lint-mcp-ts.mjs`, `0` `devDependencies` nuevas).
- **Anti-Bloqueo CLI/MCP (`QA-CLI-TTY-01`):** `npx -y @sinfallas/mcp-ops-11x --stdio` inicia el transporte MCP; `npx -y @sinfallas/mcp-ops-11x --json` imprime el catálogo de 9 herramientas; en TTY sin argumentos imprime ayuda y sale `0`.

### Subcomandos CLI de Mantenimiento (`doctor` y `upgrade`)

Preservando intacto el techo constitucional congelado de **`9/9` herramientas MCP** (cero dependencias npm nuevas y cero auto-actualizaciones silenciosas en memoria bajo `OPS-DEPLOY-GATE-01`), la CLI del adaptador ofrece subcomandos explícitos para operadores:

```bash
# Diagnóstico offline por defecto (resolución del motor Python + cachés _npx; cero egreso de red)
npx -y @sinfallas/mcp-ops-11x doctor --json

# Chequeo dual opt-in anti-SSRF (npm + PyPI; respeta --offline, OPS11X_OFFLINE=true, QA_OFFLINE=1)
npx -y @sinfallas/mcp-ops-11x doctor --live --json

# Previsualizar o purgar cachés obsoletas ~/.npm/_npx bajo confinamiento anti-symlink SEC-PATH-01
npx -y @sinfallas/mcp-ops-11x upgrade --dry-run --json
npx -y @sinfallas/mcp-ops-11x upgrade [--cache-only] [--offline] [--json]
```

- **Lista Blanca Dual Anti-SSRF (`doctor --live`):** Consulta exclusivamente `https://registry.npmjs.org/@sinfallas/mcp-ops-11x/latest` (`<= 64 KiB`) y `https://pypi.org/pypi/ops-11x/json` (`<= 128 KiB`) sobre HTTPS `:443`, aplicando bloqueo SSRF IPv6 ampliado de 128 bits (`::ffff:7f00:1`, RFC 2765 IPv4-traducido, 6to4, Teredo servidor/cliente, NAT64, ULA, link-local, `%zone`) + fijación de IP DNS bajo `autoSelectFamily` (`opts.all`) en Node `>= 22` + `AbortSignal.timeout` de reloj (`updateCheck.ts`), timeout `<= 5000 ms`, `maxRedirects <= 1` validado, redacción de userinfo URL y bloques PEM, sondeo real del motor Python `ops-11x` instalado, comparación SemVer estricta, detección de deriva local adaptador-vs-motor y degradación fail-soft redactada (`<= 200` caracteres). Con `--offline`, `OPS11X_OFFLINE=true` o `QA_OFFLINE=1` garantiza cero egreso externo (`skipped_offline`).
- **`upgrade` Asistido (`OPS-DEPLOY-GATE-01`):** Purga de forma segura cachés obsoletas `~/.npm/_npx` con guardas anti-symlink (`SEC-PATH-01`), excluye el propio directorio `_npx` activo en la poda, sondea el motor Python `ops-11x` realmente instalado, soporta `upgrade --cache-only` offline real, muestra el estado de actualización dual npm/PyPI junto a comandos explícitos para el operador (`npx -y @sinfallas/mcp-ops-11x@latest upgrade`, `uv tool upgrade ops-11x`, `pip install -U ops-11x`) y emite `reload_notice` para recargar el servidor MCP en el IDE sin ejecutar instaladores automáticamente.

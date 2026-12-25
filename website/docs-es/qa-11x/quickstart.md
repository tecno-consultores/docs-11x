# Inicio Rápido de QA-11X

Ejecuta una **auditoría de seguridad y pirámide sin LLM en 15 segundos** sobre cualquier repositorio, adopta **Pure Thin-Repo** en 30 segundos o conecta [`@sinfallas/mcp-qa-11x`](https://www.npmjs.com/package/@sinfallas/mcp-qa-11x) en cualquiera de los **28 agentes IA de programación soportados** (`21` clientes MCP nativos).

---

## 1. Auditoría de 15 Segundos Sin LLM (Cero Escrituras)

Ejecuta el auditor estático directamente sin instalar archivos globales ni consumir tokens LLM:

```bash
# Auditoría estática de seguridad (46 reglas), pirámide 13 capas, vibe-rescue y FINOS CALM
npx -y @sinfallas/mcp-qa-11x@latest audit --mode all --format text

# Salida SARIF 2.1.0 legible por máquina con umbral de severidad
npx -y @sinfallas/mcp-qa-11x@latest audit --mode security --format sarif --fail-on high
```

La autodetección cubre los **16 stacks hidratables** (incluido `iac/` doble motor con `IAC_ENGINE=opentofu|terraform`) más detección **zero-new-image** para **Astro**, **Remix / React Router v7**, **TanStack Start**, **Drizzle ORM y TypeORM** (Gate 7), **Litestar**, **Blazor / Razor** (bUnit), **Quarkus / Micronaut / Ktor** y **Kotlin JVM** de primera clase (`java/detekt.yml.example`, JetBrains Exposed ORM e inyección SQL por plantillas `SEC-03`).

---

## 2. Instalación por Rol

### Desarrollador Individual (Onboarding en 30 Segundos)

```bash
# 1. Inicializar .qa-11x.json v3, conector Thin-Repo en AGENTS.md y check de PR
npx -y @sinfallas/mcp-qa-11x@latest quickstart

# 2. Instalar las 13 skills modulares globales sin duplicar copias en repos consumidores
npx -y @sinfallas/mcp-qa-11x@latest install-skill

# 3. Configurar servidor MCP automáticamente en los IDEs detectados (Antigravity, Claude Code, Cursor, Codex, VS Code, etc.)
npx -y @sinfallas/mcp-qa-11x@latest mcp-config --client auto --install --toolset auto

# 4. Verificar Docker Engine, reglas NetworkManager unmanaged, skills y configuración MCP
npx -y @sinfallas/mcp-qa-11x@latest doctor
```

!!! tip "Higiene de Credenciales Fuera del Repositorio (`SEC-10`)"
    Guarda cualquier archivo local de credenciales **fuera** de tus repositorios Git en `~/.config/qa-11x/.env` con permisos estrictos (`chmod 0600 ~/.config/qa-11x/.env`). `SEC-10` marca como `HIGH` cualquier archivo `.env` activo en el workspace con permisos superiores a `0600`, incluso si está en `.gitignore`.

### Pipeline CI / Headless (Regla Cero Offline)

Utiliza el patrón de wrapper CI Pure Thin-Repo por repositorio consumidor (`scripts/run-qa11x-cli.sh` — mantenido en cada repo consumidor, no empaquetado dentro de `qa-testing-blueprints`; en CI multi-forja usa `qa-11x-ci-adapters/core/qa-11x-ci-runner.sh`) invocando una versión pineada de `@sinfallas/mcp-qa-11x` dentro de `sinfallas/base-node-ionic:26@sha256:<DIGEST>` con `--network none`:

```bash
# Precargar CLI una sola vez en caché efímera en CI
./scripts/run-qa11x-cli.sh --prefetch-dir /tmp/qa11x-cli
export QA11X_CLI_CACHE_DIR=/tmp/qa11x-cli

# Ejecutar auditoría de seguridad offline y compuerta de certificación de 13+1 chequeos
./scripts/run-qa11x-cli.sh audit --mode security --project-path /app --fail-on high
./scripts/run-qa11x-cli.sh certify --project-path /app --offline --strict
```

Para plantillas CI solo verificación multi-plataforma (GitLab CI, Azure DevOps, Bitbucket, Forgejo/Gitea), consulta [`qa-11x-ci-adapters`](repos/qa-11x-ci-adapters.md).

### Acción Compuesta de PR para GitHub Actions (`qa-11x-pr-check`)

En repositorios de GitHub, invoca directamente la Composite Action endurecida en solo lectura (pineada por SHA-40 bajo `permissions: contents: read`):

```yaml
- uses: tecno-consultores/qa-11x/.github/actions/qa-11x-pr-check@<40-char-commit-sha>
  with:
    tier: auto              # starter | standard | enterprise | auto (.qa-11x.json)
    lang: auto              # en | es | auto
    base-ref: main
    comment-on-pr: "false"  # usa "true" solo con pull-requests: write
```

- **Niveles Proporcionales de Radio de Impacto AST (`outputs.blast-plan-tier`):** `docs-only` (~85 % ahorro), `pr-targeted` (~40–60 % ahorro), `nightly-full` y `full-regression`.
- **Salidas Nativas:** Publica `$GITHUB_STEP_SUMMARY`, comentario fijo opcional en PR, `verdict`, `sarif-path`, `verdict-sha` (`pr_verdict_attestation.json`) y salida de badge (`--badge`).

### Actualización y Reconciliación Multi-Repositorio

```bash
# Actualización quirúrgica del MCP (limpia cachés obsoletos de @sinfallas/mcp-qa-11x y resincroniza 13 skills)
npx -y @sinfallas/mcp-qa-11x@latest upgrade

# Escaneo dry-run seguro sobre un workspace multi-repo, luego aplicar y podar puentes redundantes
npx -y @sinfallas/mcp-qa-11x@latest reconcile-agents --scan-workspaces ~/ruta/a/repos
npx -y @sinfallas/mcp-qa-11x@latest reconcile-agents --scan-workspaces ~/ruta/a/repos --apply --prune-bridges
```

> Tras ejecutar `upgrade`, recarga o reinicia el servidor MCP en tu IDE para que los procesos `stdio` activos carguen la nueva versión. Si encuentras errores de permisos en contenedores, OOM, `pnpm` en `UID 10001` o guardia térmica `exit_code=75`, consulta [Solución de Problemas Docker (Regla Cero)](docker-troubleshooting.md).

### Organización / Equipo de Plataforma Multi-Repo

1. Pinea y certifica la flota de contenedores con [`qa-11x-fleet-sync`](repos/qa-11x-fleet-sync.md) (`fleet.lock.json`) y valida alineación con `mcp-qa-11x doctor --fleet-lock dist/fleet.lock.json`.
2. Genera paquetes de evidencia sin código fuente NIST OSCAL 1.1.3 y SLSA con [`qa-11x-compliance-bundle`](repos/qa-11x-compliance-bundle.md).
3. Consolida postura multi-tenant y tendencias SARIF en [`qa-11x-hub`](repos/qa-11x-hub.md) autoalojado.
4. Inspecciona compuertas locales, grafos AST y forense de sesiones dentro de tu IDE con [`qa-11x-ui`](repos/qa-11x-ui.md) (`SEP-1865`).

---

## 3. Códigos de Salida del CLI (`@sinfallas/mcp-qa-11x`)

| Código | Significado | Disparador Típico |
| :---: | :--- | :--- |
| `0` | **PASS / OK** | Auditoría/certificación aprobada, `--help` o aviso anti-bloqueo TTY (`QA-CLI-TTY-01`). |
| `1` | **FAIL / Bloqueadores** | Umbral `--fail-on` excedido, fallo de compuerta bloqueante o argumento CLI Node inválido. |
| `2` | **Error CLI / Ruta** | Error de argumentos o clave privada dentro del repo en scripts Python (`sarif_baseline.py`, `verify_pg_migration_safety.py`, `cosign_sidecar.py`). |
| `20` | **STRICT SKIPPED / N/A** | `certify --strict` cuando un chequeo devuelve `SKIPPED`, o `0` migraciones SQL en Gate 7 Squawk. |
| `30` | **RELEASE NO_GO** | `certify --release-gate` devolvió `NO_GO`. |
| `42` | **BREAKER-42** | Disyuntor activado tras fallos repetidos de certificación (obliga a depuración de causa raíz). |
| `75` | **EXIT_TEMPFAIL** | Guardia del host activada: temperatura `>= 85°C`, RAM libre `< 12%` o CrashLoop externo detectado. |

Ver referencia completa: [Herramientas MCP QA-11X y 14 Subcomandos CLI](../mcp/qa-11x-tools.md).

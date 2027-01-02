# Despliegue, Aprovisionamiento y SARIF 2.1.0

`@sinfallas/mcp-proxmox-rest` incluye artefactos de contenedor endurecidos para producción, autenticación HTTP multimodo, aprovisionamiento curado de LXC/VM sobre la API REST oficial `/api2/json`, exportaciones `0600` de cumplimiento y blueprints de invitados, integración opcional legacy con Semaphore REST y una CLI de `10` subcomandos.

---

## 1. Despliegue Endurecido Docker y Compose Non-Root

El [`Dockerfile`](https://github.com/tecno-consultores/mcp-proxmox-rest/blob/main/Dockerfile) y el [`docker-compose.yml`](https://github.com/tecno-consultores/mcp-proxmox-rest/blob/main/docker-compose.yml) de producción aplican endurecimiento estricto (Trivy `0` HIGH/CRITICAL):

- Imagen de compilación local multi-etapa (`mcp-proxmox-rest:local`) con etapa runtime fijada en `node:24-slim@sha256:<DIGEST>`: el `Dockerfile` usa estrictamente **non-root `USER 10001:10001`** por defecto, mientras `docker-compose.yml` soporta `user: '${PROXMOX_UID:-10001}:${PROXMOX_GID:-10001}'`, monta `${PROXMOX_CONFIG_HOST_DIR:-./config}:/config:ro` y carga `env_file: ${PROXMOX_ENV_FILE:-.env}` opcional (`required: false`) para montar inventarios locales `0600` con el UID/GID del host sin `chown` — verificado de extremo a extremo contra `docker-compose.yml` de producción sin modificar mediante `./scripts/qa.sh e2e` (contenedor replay TLS 1.3 + `docker inspect` + SDK MCP + aserciones BDD vivas).
- `read_only: true`, `cap_drop: [ALL]`, `no-new-privileges:true`, `/tmp` montado `noexec,nosuid` (`64m`), `mem_limit: 256m`, `pids_limit: 128`.
- Puerto enlazado solo a loopback `127.0.0.1:8787:8787`, montaje de directorio `:ro` `${PROXMOX_CONFIG_HOST_DIR:-./config}:/config:ro` y exención directa loopback-only en `GET /healthz` (socket loopback + `Host` loopback + cero cabeceras de reenvío) para que `HEALTHCHECK` pase incluso con `PROXMOX_HTTP_ALLOWED_HOSTS` / `PROXMOX_HTTP_ALLOWED_CIDRS` restringidos.
- Valores seguros por defecto: `PROXMOX_ALLOW_WRITES=false`, `PROXMOX_TOOLSET_PROFILE=sre-ro`, `PROXMOX_APPROVAL_MODE=code-only`.

---

## 2. Streamable HTTP Stateless y Autenticación (`serve --http`)

Arrancar `mcp-proxmox-rest serve --http` impone parseo fail-closed en todas las variables de entorno booleanas/puerto/timeout/ID (`EXIT_CONFIG = 2` ante valores inválidos en lugar de fallbacks silenciosos), prevalida longitud de bearer (`>= 32`), CIDRs, fortaleza PEM, sintaxis YAML RBAC, `PROXMOX_JWT_ALG` y `PROXMOX_PLAN_SIGNING_SECRET` obligatorio (cuando `PROXMOX_ALLOW_WRITES=true`), y **falla en cerrado** si no hay al menos un mecanismo de autenticación configurado — permitiendo **exclusivamente `PROXMOX_APPROVAL_MODE=code-only`** en HTTP sin estado (rechazando tanto `auto` como `elicitation-required` al arranque con `EXIT_CONFIG = 2`):

| Variable de Entorno | Mecanismo | Invariante de Seguridad |
| :--- | :--- | :--- |
| `PROXMOX_HTTP_TOKEN` | Token bearer estático | Mínimo `32` caracteres, comparación en tiempo constante (`timingSafeEqual`). |
| `PROXMOX_RBAC_TOKENS_FILE` | YAML RBAC `0600` | `role` por principal (`viewer`, `secops`, `operator`, `admin`), `scopes` y `toolset_profile`, acotados por techos de rol `ROLE_MAX_SCOPES` (`proxmox_plan_remediation` exige `proxmox:mutate`, excluida de `viewer`). |
| `PROXMOX_JWT_PUBLIC_KEY_FILE` (+ `PROXMOX_JWT_ISSUER`, `PROXMOX_JWT_AUDIENCE`, opcional `PROXMOX_JWT_ALG` por defecto `ES256`) | PEM local `ES256`/`RS256` | Verificación offline priorizando `sub` inmutable sobre `preferred_username` (preservando `displayName`), imponiendo RSA `>= 2048` / EC `P-256`, rechazo de cabecera `crit`, lista blanca estricta `typ` (`ALLOWED_JWT_TYPES`), `iat` y `nbf` numéricos, fallback `scope: ""` → `scopes[]`, techo `ROLE_MAX_SCOPES` y tolerancia `<= 30s`; sin llamadas JWKS externas. |
| `PROXMOX_OIDC_JWKS_URL`, `PROXMOX_JWT_ISSUER`, `PROXMOX_JWT_AUDIENCE`, `PROXMOX_JWT_ALG` (`RS256`\|`ES256`) | OIDC JWKS Multi-Tenant | Singleton persistente `OidcJwksVerifier` con prevalidación JWT previa a cualquier petición de red, deduplicación de estampida `inFlightFetch`, cooldown negativo acotado por `kid`, validación JWK `use` (`sig`)/`alg`, manejo fail-closed de llaves vacías preservando caché obsoleta, conector `undici` fijado por DNS + verificación `allowedCidrs`, tope `readStreamBounded` de 256 KiB, respaldo `stale-if-error` de `15m`, SSRF IPv6 128 bits/DNS, RSA `>= 2048` / EC `P-256`, techo `ROLE_MAX_SCOPES`, caché acotada (`<= 3600s`), tolerancia `<= 30s`, fail-closed (`OFFLINE_BLOCKED` → HTTP `401`) con `PROXMOX_OFFLINE=true` y publicación `authorization_servers` RFC 9728 en `/.well-known/oauth-protected-resource`. |

Endpoints HTTP, cabeceras OWASP OSHP, *rate-limit* y telemetría RED:
- **Cabeceras OWASP OSHP, `Origin`, SSRF Pre-DNS Unificado y Endurecimiento HTTP:** Emite `Strict-Transport-Security` solo sobre HTTPS más `Content-Security-Policy`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer` y `X-Frame-Options: DENY`, impone validación fail-closed del encabezado `Origin` contra `PROXMOX_HTTP_ALLOWED_HOSTS` / `PROXMOX_HTTP_PUBLIC_ORIGIN` (devolviendo HTTP `403 FORBIDDEN_ORIGIN` a orígenes de navegador no autorizados), aplica validación pre-DNS unificada `validateTargetUrlPreDns` con errores de URL malformada redactados en `restClient.ts`, `oidcJwks.ts` y `semaphore/client.ts` (rechazando estrictamente prefijos CIDR con barra final o no decimales como `10.10.0.1/`, `::1/`, `0x10`, y bloqueando `%` residual en `externalFetch.ts`), resuelve `X-Forwarded-For` de derecha a izquierda saltando `PROXMOX_HTTP_TRUSTED_PROXIES` (eliminando `::ffff:` sin distinguir mayúsculas para que cabeceras forjadas a la izquierda no evadan `allowedClientCidrs`, *rate limits* ni atribución IP en auditoría), junto a un *rate-limiter* LRU acotado por cliente (manteniendo MRU a atacantes bloqueados, `429`, `/healthz` exento), validación pre-parseo `Content-Type` (`415`), `headersTimeout`/`requestTimeout`/`keepAliveTimeout`/`connectionsCheckingInterval` en el constructor de Node 20+, manejo limpio `413` (`> 1 MiB`), sink de auditoría NDJSON persistente asíncrono `0600` (`O_APPEND | O_NOFOLLOW` vía `fileGuard`, con hook de error de `createNdjsonAuditSink` cableado a `mcp_proxmox_audit_errors_total` y drenaje esperado `auditSink.close()` al cerrar HTTP) y `closeAllConnections()` al apagar.
- `POST /mcp` — Endpoint JSON-RPC Streamable HTTP autenticado (`401` con cabecera `WWW-Authenticate` RFC 9728; `403` ante `Host`, `Origin` o CIDR no permitido; `413` en payloads `> 1 MiB`).
- `GET /metrics` — Endpoint autenticado de telemetría RED en formato Prometheus `0.0.4` que exige alcance `proxmox:audit` y expone `mcp_proxmox_http_requests_total`, `mcp_proxmox_http_errors_total`, `mcp_proxmox_http_request_duration_ms_sum`, `mcp_proxmox_http_request_duration_ms_count` y `mcp_proxmox_audit_errors_total`.
- `GET /healthz` — Sonda real de disponibilidad exenta de *rate-limit*, con exención directa loopback-only (socket loopback + `Host` loopback + cero cabeceras de reenvío) conectada al `HEALTHCHECK` de Dockerfile/Compose.
- `GET /.well-known/oauth-protected-resource` — Metadatos de recurso protegido OAuth RFC 9728.
- Variables HTTP, runtime y seguridad adicionales: `PROXMOX_HTTP_HOST`, `PROXMOX_HTTP_PORT`, `PROXMOX_HTTP_ALLOWED_HOSTS`, `PROXMOX_HTTP_ALLOWED_CIDRS`, `PROXMOX_HTTP_TRUSTED_PROXIES`, `PROXMOX_HTTP_PUBLIC_ORIGIN`, `PROXMOX_PLAN_SIGNING_SECRET`, `PROXMOX_STDIO_SCOPES`, `PROXMOX_TASK_TIMEOUT_MS`, `PROXMOX_BASELINE_DIR` (obligatoria para `proxmox_diff_config`), `PROXMOX_MANIFEST_DIR` (confina escrituras de `proxmox_export_guest_blueprint` y `export_manifest` en `proxmox_provision_guest` con `0700`/`0600` + `.sha256` `O_EXCL`), `PROXMOX_NVD_ENABLED`, `PROXMOX_NVD_API_KEY`, `SEMAPHORE_TLS_CA_FILE`, `tls_ca_file` (`0600`) por destino y `PROXMOX_EXPORT_DIR` (por defecto `$XDG_STATE_HOME/mcp-proxmox-rest/exports`).

---

## 3. Aprovisionamiento Directo Ola 3 (`proxmox_provision_guest` + `myapt`/`.deb`) y Semaphore Legacy Opcional

En **Ops-11X Ola 3**, Ansible y Semaphore **dejan de formar parte del stack canónico de Ops-11X**. La creación de huéspedes Proxmox en tierra y el endurecimiento Linux se ejecutan directamente sin `bpg/proxmox`, Golden Templates personalizadas ni tickets `root@pam`:

1. **Aprovisionar LXC o VM QEMU (`proxmox_provision_guest`, perfil `full`):** Evalúa la RAM disponible real de Linux (`memory.available` → `total - used` → `memory.free`) y aprovisiona sobre `PVEAPIToken` con Safe Mode v2 + `PlanStore` (soportando parámetros opcionales firmados por HMAC `swap_mb`/`nameserver` en LXC, `onboot`/`description` en LXC y QEMU, y `network.firewall=true` por defecto):
   - **LXC desde `ostemplate` oficial (`require_docker_features: true`):** Usa plantillas oficiales Ubuntu 26.04, inyecta `ssh-public-keys`, omite `features` (respetando la restricción de token de `PVE::LXC`), crea el contenedor apagado (`start: false`) y emite `manual_next_step` para que el humano active `Nesting + keyctl` en la UI de PVE y lo encienda.
   - **Clonado Curado de Plantilla LXC (`template_vmid`, mutuamente excluyente con `ostemplate`):** Clona una plantilla verificada (`template === 1`, `full: 1`, bloqueando `unprivileged === 0` salvo `approve_privileged_lxc: true`), hereda las llaves SSH horneadas en la plantilla (rechazando `ssh_public_keys` fail-closed), ejecuta `PUT /resize` grow-only sobre `rootfs` solo cuando `disk_gb` se pasa explícitamente, y omite `manual_next_step` (`start: true`) si la plantilla ya declara `nesting=1` y `keyctl=1` — sin enviar nunca `features` por `PVEAPIToken`.
   - **VM QEMU Cloud-Init:** Clona/configura con `sshkeys` URL-encoded + `ipconfig0` + `start: true` (100% desatendido).
   - **Verificación PBS Post-Creación:** Comprueba automáticamente la cobertura en Proxmox Backup Server.
2. **Endurecer el Huésped Linux vía Paquetes `.deb` Firmados:** Conecta por SSH (o `cloud-init`) y ejecuta el bootstrap Día 0 DEB822 nativo (`ppa:sinfallas/stuff`, huella OpenPGP v4 `6CBDF4AC1D98F36A67068B77AF4A89A7FBBEBFF2`) → `myapt` → `midocker` + `ops-11x-target-host` / `ops-11x-runner-host` (ver [Empaquetado Launchpad `.deb`](../ops-11x/packaging-launchpad.md)).

### Conector HTTPS REST Opcional Legacy / Terceros hacia Semaphore UI

Para entornos que aún operan una instancia existente de [`ansible-semaphore-compose`](https://github.com/tecno-consultores/ansible-semaphore-compose), `@sinfallas/mcp-proxmox-rest` conserva su conector HTTPS REST opt-in estrictamente como integración opcional de terceros:

```bash
SEMAPHORE_URL=https://semaphore.corp.local
SEMAPHORE_API_TOKEN=...
SEMAPHORE_PROJECT_ID=1
SEMAPHORE_ALLOWED_TEMPLATE_IDS=10,12
```

- `proxmox_semaphore_list_templates` devuelve **únicamente** los templates presentes en `SEMAPHORE_ALLOWED_TEMPLATE_IDS`.
- `proxmox_semaphore_run_template` rechaza cualquier template fuera de la lista blanca, exige un `target_id` explícito que coincida con un destino de inventario con `allow_writes: true` en `mode="apply"` (`dry_run=false`), preserva subrutas de proxy inverso, soporta `SEMAPHORE_TLS_CA_FILE` corporativa, propaga `PROXMOX_ALLOWED_CIDRS` / `PROXMOX_OFFLINE`, acota la caché anti-replay, soporta recibos duales Semaphore `v2.10+` (`params.dry_run` + `dry_run` de nivel superior), exige `dry_run_task_id` entero positivo seguro, reserva verificaciones en curso frente a *replay* TOCTOU concurrente (`inFlightDryRunTasks`), falla en cerrado ante timestamps vacíos/ausentes/no parseables y **exige un recibo previo `--check` (`dry_run: true`, `dry_run_task_id`)** antes de disparar un `apply` real.
- `proxmox_export_remediation_bundle` sigue emitiendo bundles mapeados por dominio (`PVE-SEC`, `PVE-HA`, `PVE-STOR`, `PBS-BAK`) para consumidores legacy.

---

## 4. Exportación Local `0600` SARIF 2.1.0 y Federación Ops/HostGrid

`proxmox_export_compliance_sarif` calcula los informes CIS del lado servidor (sin `cis_report` suministrado por el cliente), confina escrituras vía `realpath` dentro de `PROXMOX_EXPORT_DIR` y escribe atómicamente con `O_CREAT | O_EXCL | O_NOFOLLOW` en modo `0600`; junto al comando CLI `mcp-proxmox-rest export-compliance --output-dir <dir>`, genera:

- `<target>.sarif` (`0600`) + `<target>.sarif.sha256` (`0600`): **SARIF 2.1.0** con `partialFingerprints.primaryLocationLineHash`, 4 severidades (`CRITICAL`..`LOW`) y redacción recursiva `SEC-06` — listo para ingerirse en [`qa-11x-hub`](../qa-11x/repos/qa-11x-hub.md) y [`ops-11x`](../ops-11x/index.md).
- `<target>.federation.json` (`0600`) + `.sha256` (`0600`): Bundle de Federación Ops/[HostGrid](../hostgrid/index.md) v1 correlacionando FQDNs de hipervisores PVE con los agentes de parcheo Linux de [HostGrid](../hostgrid/index.md).

---

## 5. Ciclo de Vida CLI (`10` Subcomandos, `QA-CLI-TTY-01`)

La invocación interactiva sin argumentos muestra ayuda concisa y sale con `0` en `< 50 ms`; los flags con secretos en texto plano (`--token-secret`, `--password`, `--api-token`, `--secret`) se bloquean mediante `assertNoSecretCliFlags` en todos los subcomandos — incluidos `doctor --live` y `export-compliance` — con código de salida `6` (`EXIT_GUARDRAIL`).

| Subcomando | Propósito |
| :--- | :--- |
| `serve [--stdio \| --http] [--host H] [--port P] [--check]` | Inicia el servidor MCP en vivo o valida la configuración (`--check`). |
| `doctor [--live] [--offline]` | Reporta el campo `version` del paquete y la versión de Node (`>= 20.19.0` requerida), valida `PROXMOX_INVENTORY_FILE` (`0600`) y variables `token_secret_env` faltantes (código `6` si está degradado; funciona incluso sin `PROXMOX_INVENTORY_FILE`, reportando `inventory_status: "NOT_CONFIGURED"`) y ejecuta con `--live` sondas HTTPS `/api2/json/version` (código `4` si no responde) en paralelo con `docs_reachable` (`true` \| `false` \| `'skipped_offline'`) y verificación npm `update_check` con guardia SSRF (`up_to_date` \| `update_available` \| `error` \| `skipped_offline`, degradación fail-soft sin alterar el código de salida; cero egreso bajo `--offline` o `PROXMOX_OFFLINE=true`). |
| `init-inventory [--output ruta] [--force]` | Muestra o escribe directamente en disco una plantilla `0600` `proxmox.yaml` con credenciales separadas (requiere `--force` para sobrescribir un archivo existente). |
| `install-skill [--dir ruta]` | Copia el archivo completo empaquetado `< 20 KB` `assets/SKILL.md` para agentes IA. |
| `mcp-config` (`print-config`) | Emite fragmento JSON `mcpServers` listo para copiar (`print-config` registrado en `CLI_SUBCOMMANDS`). |
| `export-compliance --output-dir <dir> [--target id] [--offline-baseline]` | Ejecuta auditoría CIS viva del inventario por defecto (o línea base offline con `--offline-baseline` / sin inventario), escribiendo SARIF 2.1.0 `0600` + Bundle de Federación v1 + `.sha256`. |
| `export-blueprint --target <id> --vmid <id> [--type lxc\|qemu] [--output <file>]` | Exporta un blueprint JSON `guest-blueprint-v1` determinista y redactado `SEC-06` (`0600` + `.sha256`), reutilizable con `proxmox_provision_guest`. |
| `completion [bash\|zsh\|fish]` | Emite scripts ejecutables de autocompletado (`complete`, `#compdef`, `complete -c`). |
| `upgrade` / `uninstall` | Muestra instrucciones deterministas de ciclo de vida con `pnpm`. |

!!! info "Lista Blanca SSRF Externa para `doctor --live` (`assertAllowedNpmRegistryUrl`)"
    La comprobación opt-in de actualizaciones npm en `src/security/externalFetch.ts` restringe la lista blanca exclusivamente a `https://registry.npmjs.org/@sinfallas/mcp-proxmox-rest/latest` (`HTTPS :443`, validación DNS de IP pública, sin userinfo/traversal/query/fragment, tope incremental `<= 64 KiB`, timeout `<= 5000 ms`, `maxRedirects <= 1` validado y error redactado `<= 200` caracteres), emitiendo `upgrade_command` (`npx -y @sinfallas/mcp-proxmox-rest@latest --version`) cuando existe una versión más reciente y garantizando cero egreso externo bajo `--offline` o `PROXMOX_OFFLINE=true` (`update_check.status: "skipped_offline"`).

### Códigos de Salida Deterministas del CLI (`src/security/errors.ts`)

| Código | Constante | Significado y Disparador Típico |
| :---: | :--- | :--- |
| **`0`** | `EXIT_SUCCESS` | Comando, `--help`, `--check`, `doctor` o `export-compliance` completado correctamente. |
| **`2`** | `EXIT_CONFIG` | Argumentos CLI inválidos, subcomando desconocido, configuración malformada o modo de aprobación HTTP inválido (`PROXMOX_APPROVAL_MODE=auto`). |
| **`4`** | `EXIT_TRANSPORT` | Transporte HTTPS REST inalcanzable (p. ej. fallo de nodo en `doctor --live` o `CIRCUIT_OPEN`). |
| **`6`** | `EXIT_GUARDRAIL` | Guardia de seguridad fail-closed (`PERMISSION_DENIED`, `SYMLINK_FORBIDDEN`, `CLEARTEXT_SECRET_FORBIDDEN`, `HTTPS_REQUIRED`, `SSRF_BLOCKED`, `OFFLINE_BLOCKED`, `TLS_PIN_MISMATCH`, falta de auth en `serve --http` o inventario degradado en `doctor`). |

---

## 6. Distribución, Official MCP Registry y QA-11X Enterprise

- **Official MCP Registry (`server.json`):** Publicado en vivo como [`io.github.tecno-consultores/mcp-proxmox-rest`](https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.tecno-consultores/mcp-proxmox-rest) junto a [`@sinfallas/mcp-proxmox-rest`](https://www.npmjs.com/package/@sinfallas/mcp-proxmox-rest) en npmjs.
- **Pipeline de Lanzamiento 100% Local en Docker Regla Cero y CI Dividido en 4 Jobs:** Publicado exclusivamente desde un contenedor Docker local non-root endurecido mediante `scripts/publicar-mcp.sh` (parseo seguro de `.env` `0600` sin `source`, montaje de archivos secretos `0600` en lugar de env/CLI tokens, trap `EXIT` a nivel script que limpia directorios temporales de secretos ante error/`SIGINT`/`SIGTERM`, `pnpm publish` dentro de `sinfallas/base-node-ionic:26` + `mcp-publisher login github --token` aislado en contenedor y verificado por SHA-256 para el Official MCP Registry según `ADR-0006`), sin pipelines de publicación en CI/CD en la nube (`.github/workflows/release.yml` sustituido). Los scripts de captura (`scripts/capturar-fixtures-worker.mjs`) aplican *pinning* TLS SHA-256 real tras la conexión (`createPinnedHttpsAgent`, `maxCachedSessions: 0`) y separador `:` para tokens PBS/PDM. Un `Makefile` delgado delega exclusivamente en `./scripts/qa.sh`, y `.github/workflows/qa-11x-pr.yml` divide la verificación en 4 trabajos CI paralelos solo Docker (`qa`, `e2e` y `mutation` particionado).
- **Certificación QA-11X Enterprise y Pirámide Real de 4 Capas:** Suites unitarias Vitest e integración real sobre sockets/procesos (`>= 95%` líneas y ramas por archivo en los `55` archivos fuente con **`0` pragmas `/* v8 ignore */`**), **Stryker en 3 shards** (`security`, `proxmox`, `mcp-runtime`) sobre **`30` módulos críticos** (`>= 80%` MSI por archivo verificado por `scripts/verificar-stryker-por-archivo.mjs` vía `vitest.stryker.config.ts` `singleThread` + caché incremental CI), **Capa 1** E2E con `docker-compose.yml` de producción sin modificar (`node:24-slim@sha256:<DIGEST>`, `USER 10001:10001`, JWT ES256, `/config:ro`, `/healthz` loopback), **Capa 2** replay multi-protocolo TLS 1.3 (`PVE :8006`, `PBS :8007`, `PDM :8443`, `Semaphore :3000`, `apidoc.js` air-gap) barriendo las `30` herramientas RO/blueprints + BDD fail-closed + `PROXMOX_ALLOW_WRITES=true` en vivo (Safe Mode, rollback firewall, LXC y Semaphore), **Capa 3** sockets HTTPS reales con CA privada, timeouts, pinning DNS, estampida/rotación OIDC, `dist/cli.js` en subproceso + `SIGTERM`, `O_NOFOLLOW ELOOP` y contrato sin efectos secundarios de `dist/index.js`, **Capa 4** suite BATS (`0` ShellCheck), DAST PASS (`test/dast-audit.mjs`) + proveedor Promptfoo *red-team* sobre MCP SDK real (`3` escenarios / `11` aserciones), perfil Compose Chaos L12 (`docker-compose.chaos.yml`) + proxy Chaos con inyección real de fallos TCP (`tests/chaos/faultProxy.int.test.ts`), `scripts/verificar-arquitectura.mjs` (`0` violaciones, `0` ciclos AST), fixtures `apidoc.js` anidados de `92` endpoints PVE+PBS, `0` advertencias ESLint (`CC <= 5`), `0` hallazgos STIG/OWASP, `0` hallazgos Trivy HIGH/CRITICAL, FINOS CALM validado (`13` nodos / `12` relaciones / `3` controles), fixtures trimodales L13 y laboratorio Ground-Truth independiente [`tecno-consultores/mcp-proxmox-lab`](https://github.com/tecno-consultores/mcp-proxmox-lab) (`9` escenarios offline, incl. Escenario `05` Safe Mode `PlanStore`, Escenario `07` `proxmox_provision_guest`, Escenario `08` federación PDM 1.0 GA y Escenario `09` blueprints de invitados y tombstones pre-borrado, más verificación en vivo opt-in `./harness/run-lab.sh live` contra clústeres Proxmox reales — por defecto solo lectura de `21` controles con montaje `:ro` de secretos en `/run/live/*` y prueba opcional reversible `--allow-writes --test-vmid <id> [--ephemeral-clone-from <tpl>]`; ver [Laboratorios](../development/laboratories.md)).

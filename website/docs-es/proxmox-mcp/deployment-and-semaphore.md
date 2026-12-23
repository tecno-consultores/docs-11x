# Despliegue, Semaphore REST y SARIF 2.1.0

`@sinfallas/mcp-proxmox-rest` incluye artefactos de contenedor endurecidos para producción, autenticación HTTP multimodo, orquestación REST opt-in con Semaphore, exportaciones de cumplimiento `0600` y una CLI de `9` subcomandos.

---

## 1. Despliegue Endurecido Docker y Compose Non-Root

El [`Dockerfile`](https://github.com/tecno-consultores/mcp-proxmox-rest/blob/main/Dockerfile) y el [`docker-compose.yml`](https://github.com/tecno-consultores/mcp-proxmox-rest/blob/main/docker-compose.yml) de producción aplican endurecimiento estricto (Trivy `0` HIGH/CRITICAL):

- Imagen de compilación local multi-etapa (`mcp-proxmox-rest:local`) fijada por digests base inmutables `@sha256`, ejecutando estrictamente como **non-root UID `10001:10001`**.
- `read_only: true`, `cap_drop: [ALL]`, `no-new-privileges:true`, `/tmp` montado `noexec,nosuid` (`64m`), `mem_limit: 256m`, `pids_limit: 128`.
- Puerto enlazado solo a loopback `127.0.0.1:8787:8787` y montaje `:ro` para `/config/proxmox.yaml` (`0600`).
- Valores seguros por defecto: `PROXMOX_ALLOW_WRITES=false`, `PROXMOX_TOOLSET_PROFILE=sre-ro`, `PROXMOX_APPROVAL_MODE=code-only`.

---

## 2. Streamable HTTP Stateless y Autenticación (`serve --http`)

Arrancar `mcp-proxmox-rest serve --http` **falla en cerrado (exit code `6`)** si no hay al menos un mecanismo de autenticación configurado:

| Variable de Entorno | Mecanismo | Invariante de Seguridad |
| :--- | :--- | :--- |
| `PROXMOX_HTTP_TOKEN` | Token bearer estático | Mínimo `32` caracteres, comparación en tiempo constante (`timingSafeEqual`). |
| `PROXMOX_RBAC_TOKENS_FILE` | YAML RBAC `0600` | `role` por principal (`viewer`, `secops`, `operator`, `admin`), `scopes` y `toolset_profile`. |
| `PROXMOX_JWT_PUBLIC_KEY_FILE` (+ `PROXMOX_JWT_ISSUER`, `PROXMOX_JWT_AUDIENCE`, opcional `PROXMOX_JWT_ALG` por defecto `ES256`) | PEM local `ES256`/`RS256` | Verificación offline imponiendo RSA `>= 2048` / EC `P-256`, rechazo de cabecera `crit`, `nbf` numérico y tolerancia `<= 30s`; sin llamadas JWKS externas. |
| `PROXMOX_OIDC_JWKS_URL`, `PROXMOX_JWT_ISSUER`, `PROXMOX_JWT_AUDIENCE`, `PROXMOX_JWT_ALG` (`RS256`\|`ES256`) | OIDC JWKS Multi-Tenant | Singleton persistente `OidcJwksVerifier` (`v1.2.1`: cooldown anti-flood 30s, tope 256 KiB, SSRF IPv6 128 bits/DNS, RSA `>= 2048` / EC `P-256`), selección por `kid`, caché acotada (`<= 3600s`), tolerancia `<= 30s`, fail-closed (`OFFLINE_BLOCKED` → HTTP `401`) con `PROXMOX_OFFLINE=true` y publicación `authorization_servers` RFC 9728 en `/.well-known/oauth-protected-resource`. |

Endpoints HTTP, cabeceras OWASP OSHP, *rate-limit* y telemetría RED (`v1.2.1`):
- **Cabeceras OWASP OSHP y Endurecimiento HTTP:** Emite `Strict-Transport-Security`, `Content-Security-Policy`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer` y `X-Frame-Options: DENY` en todas las respuestas, junto a *rate-limiting* por cliente (`429`), validación pre-parseo `Content-Type` (`415`), timeouts anti-Slowloris, manejo limpio `413` (`> 1 MiB`) y auditoría NDJSON `0600` (`fileGuard` con `O_NOFOLLOW`).
- `POST /mcp` — Endpoint JSON-RPC Streamable HTTP autenticado (`401` con cabecera `WWW-Authenticate` RFC 9728; `403` ante `Host` o CIDR no permitido; `413` en payloads `> 1 MiB`).
- `GET /metrics` — Endpoint autenticado de telemetría RED en formato Prometheus `0.0.4` exponiendo `mcp_proxmox_http_requests_total`, `mcp_proxmox_http_errors_total`, `mcp_proxmox_http_request_duration_ms_sum` y `mcp_proxmox_http_request_duration_ms_count`.
- `GET /healthz` — Sonda real de disponibilidad conectada al `HEALTHCHECK` de Dockerfile/Compose.
- `GET /.well-known/oauth-protected-resource` — Metadatos de recurso protegido OAuth RFC 9728.
- Variables HTTP y de firma adicionales: `PROXMOX_HTTP_HOST`, `PROXMOX_HTTP_PORT`, `PROXMOX_HTTP_ALLOWED_HOSTS`, `PROXMOX_HTTP_ALLOWED_CIDRS` y `PROXMOX_PLAN_SIGNING_SECRET`.

---

## 3. Conector HTTPS REST Opt-In hacia Semaphore UI

En lugar de almacenar llaves privadas SSH o embeber `ansible-core` dentro del servidor MCP, `@sinfallas/mcp-proxmox-rest` delega la remediación de sistema operativo en [`ansible-semaphore-compose`](https://github.com/tecno-consultores/ansible-semaphore-compose) sobre HTTPS REST:

```bash
SEMAPHORE_URL=https://semaphore.corp.local
SEMAPHORE_API_TOKEN=...
SEMAPHORE_PROJECT_ID=1
SEMAPHORE_ALLOWED_TEMPLATE_IDS=10,12
```

- `proxmox_semaphore_list_templates` devuelve **únicamente** los templates presentes en `SEMAPHORE_ALLOWED_TEMPLATE_IDS`.
- `proxmox_semaphore_run_template` rechaza cualquier template fuera de la lista blanca y **exige un recibo previo `--check` (`dry_run: true`, `dry_run_task_id`)** antes de disparar un `apply` real.
- `proxmox_export_remediation_bundle` emite automáticamente **`4` playbooks curados de Semaphore mapeados por dominio** (`PVE-SEC`, `PVE-HA`, `PVE-STOR`, `PBS-BAK`) alineados con los hallazgos CIS detectados.

---

## 4. Exportación Local `0600` SARIF 2.1.0 y Federación Ops/HostGrid

`proxmox_export_compliance_sarif` y el comando CLI `mcp-proxmox-rest export-compliance --output-dir <dir>` generan:

- `<target>.sarif` (`0600`) + `<target>.sarif.sha256` (`0600`): **SARIF 2.1.0** con `partialFingerprints.primaryLocationLineHash`, 4 severidades (`CRITICAL`..`LOW`) y redacción recursiva `SEC-06` — listo para ingerirse en [`qa-11x-hub`](../qa-11x/repos/qa-11x-hub.md) y [`ops-11x`](../ops-11x/index.md).
- `<target>.federation.json` (`0600`) + `.sha256` (`0600`): Bundle de Federación Ops/[HostGrid](../hostgrid/index.md) v1 correlacionando FQDNs de hipervisores PVE con los agentes de parcheo Linux de [HostGrid](../hostgrid/index.md).

---

## 5. Ciclo de Vida CLI (`9` Subcomandos, `QA-CLI-TTY-01`)

La invocación interactiva sin argumentos muestra ayuda concisa y sale con `0` en `< 50 ms`; los flags con secretos en texto plano (`--token-secret`, `--password`, `--api-token`, `--secret`) se bloquean con exit code `6`.

| Subcomando | Propósito |
| :--- | :--- |
| `serve [--stdio \| --http] [--host H] [--port P] [--check]` | Inicia el servidor MCP en vivo o valida la configuración (`--check`). |
| `doctor [--live]` | Reporta la versión de Node (`>= 20.19.0` requerida por el paquete), valida `PROXMOX_INVENTORY_FILE` (`0600`) y variables `token_secret_env` faltantes (código `6` si está degradado) y ejecuta sondas HTTPS `/api2/json/version` opcionales con `--live` (código `4` si no responde) más `docs_reachable` (`true` \| `false` \| `'skipped_offline'`). |
| `init-inventory [--output ruta]` | Muestra o escribe directamente en disco una plantilla `0600` `proxmox.yaml` con credenciales separadas. |
| `install-skill [--dir ruta]` | Copia el archivo completo empaquetado `< 20 KB` `assets/SKILL.md` para agentes IA. |
| `mcp-config` (`print-config`) | Emite fragmento JSON `mcpServers` listo para copiar. |
| `export-compliance --output-dir <dir> [--target id] [--offline-baseline]` | Ejecuta auditoría CIS viva del inventario por defecto (o línea base offline con `--offline-baseline` / sin inventario), escribiendo SARIF 2.1.0 `0600` + Bundle de Federación v1 + `.sha256`. |
| `completion [bash\|zsh\|fish]` | Emite scripts ejecutables de autocompletado (`complete`, `#compdef`, `complete -c`). |
| `upgrade` / `uninstall` | Muestra instrucciones deterministas de ciclo de vida con `pnpm`. |

### Códigos de Salida Deterministas del CLI (`src/security/errors.ts`)

| Código | Constante | Significado y Disparador Típico |
| :---: | :--- | :--- |
| **`0`** | `EXIT_SUCCESS` | Comando, `--help`, `--check`, `doctor` o `export-compliance` completado correctamente. |
| **`1`** | `EXIT_RUNTIME` | Error inesperado en tiempo de ejecución. |
| **`2`** | `EXIT_CONFIG` | Argumentos CLI inválidos, subcomando desconocido o configuración malformada. |
| **`4`** | `EXIT_TRANSPORT` | Transporte HTTPS REST inalcanzable (p. ej. fallo de nodo en `doctor --live` o `CIRCUIT_OPEN`). |
| **`6`** | `EXIT_GUARDRAIL` | Guardia de seguridad fail-closed (`PERMISSION_DENIED`, `SYMLINK_FORBIDDEN`, `CLEARTEXT_SECRET_FORBIDDEN`, `HTTPS_REQUIRED`, `SSRF_BLOCKED`, `OFFLINE_BLOCKED`, `TLS_PIN_MISMATCH`, falta de auth en `serve --http` o inventario degradado en `doctor`). |

---

## 6. Distribución, Official MCP Registry y QA-11X Enterprise (`v1.2.1` GA)

- **Official MCP Registry (`server.json`):** Publicado en vivo como [`io.github.tecno-consultores/mcp-proxmox-rest`](https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.tecno-consultores/mcp-proxmox-rest) (`v1.2.1`) junto a [`@sinfallas/mcp-proxmox-rest@1.2.1`](https://www.npmjs.com/package/@sinfallas/mcp-proxmox-rest) en npmjs.
- **Pipeline de Lanzamiento 100% Local en Docker Regla Cero:** Publicado exclusivamente desde un contenedor Docker local non-root endurecido mediante `scripts/publicar-mcp.sh` (`pnpm publish` dentro de `sinfallas/base-node-ionic:26` + `mcp-publisher v1.8.16` verificado por SHA-256 para el Official MCP Registry), sin pipelines de publicación en CI/CD en la nube (`.github/workflows/release.yml` eliminado; solo QA de PR corre en `.github/workflows/qa-11x-pr.yml`).
- **Certificación QA-11X Enterprise (`v1.2.1` @ `2dacfec`):** `93/93` pruebas Vitest (`99.7%` líneas / `97.73%` ramas), **`80.54%` Stryker MSI**, `7/7` BATS, DAST PASS (`test/dast-audit.mjs`), Tool-Poisoning Modo 1 `$0` + LLM Red Team Promptfoo `5/5`, `0` ciclos AST (`src/proxmox -> security/policy.ts`), `0` advertencias ESLint (`CC <= 5`), `0` hallazgos STIG/OWASP, `0` hallazgos Trivy HIGH/CRITICAL, FINOS CALM `8/7/3`, perfil Compose chaos L12 (`docker-compose.chaos.yml`), fixtures trimodales L13 y laboratorio Ground-Truth independiente [`tecno-consultores/mcp-proxmox-lab`](https://github.com/tecno-consultores/mcp-proxmox-lab) (`v1.0.0`, `6/6` escenarios).

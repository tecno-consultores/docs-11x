# Docker Hub MCP (`@sinfallas/mcp-dockerhub-rest`)

- **Repositorio:** [`tecno-consultores/mcp-dockerhub-rest`](https://github.com/tecno-consultores/mcp-dockerhub-rest) ([GitHub Releases](https://github.com/tecno-consultores/mcp-dockerhub-rest/releases/latest)) · **npmjs:** [`@sinfallas/mcp-dockerhub-rest`](https://www.npmjs.com/package/@sinfallas/mcp-dockerhub-rest) (`Node >= 20.19.0`, MIT)
- **Official MCP Registry:** [`io.github.tecno-consultores/mcp-dockerhub-rest`](https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.tecno-consultores/mcp-dockerhub-rest) · **Laboratorio Ground-Truth:** [`tecno-consultores/mcp-dockerhub-lab`](https://github.com/tecno-consultores/mcp-dockerhub-lab) (`7/7` escenarios) · **Nivel:** `enterprise` · **Licencia:** **MIT**

Servidor Model Context Protocol (MCP) standalone *zero-trust* y gestor CLI de ciclo de vida con 13 subcomandos para **Docker Hub REST API v2** y **OCI Registry v2 / v1.1** — cubriendo el pilar de **Gobierno de Registros de Contenedores y Ciclo de Vida de Imágenes** dentro de Ops-11X con **cero `/var/run/docker.sock`, cero SSH, egreso exclusivo HTTPS `:443`**, solo lectura por defecto (`sre-ro`), inspección multi-registry OCI v1.1 opt-in, guardrails `D1`–`D8` y planes HMAC-SHA256 Safe Mode Híbrido.

---

## 1. Encaje Dentro de la Familia Ops-11X (Cero Solapamiento)

Integrado dentro de **Ops-11X** junto a [`HostGrid`](../hostgrid/index.md), `@sinfallas/mcp-dockerhub-rest` es el hermano arquitectónico dedicado a **registros OCI y ciclo de vida de imágenes** junto a [`@sinfallas/mcp-proxmox-rest`](../proxmox-mcp/index.md), [`@sinfallas/mcp-mikrotik-rest`](../mikrotik-mcp/index.md) y [`@sinfallas/mcp-nginx-proxy-manager`](../nginx-proxy-manager-mcp/index.md):

| Dominio Operativo | MCP Standalone Zero-Trust | Plano de Control / Destino |
| :--- | :--- | :--- |
| **IaC y Gates de Despliegue** | [`@sinfallas/mcp-ops-11x`](../mcp/ops-11x-tools.md) (`9` tools) | [`ops-11x`](../ops-11x/index.md) (OpenTofu solo nube + `.deb` nativos + GitLab/GitHub CD) |
| **Registro de Contenedores y OCI** | **`@sinfallas/mcp-dockerhub-rest` (`37` tools, `0` `docker.sock`, `0` SSH)** | **Docker Hub API v2 + OCI Registry v2 / v1.1 (`registry-1.docker.io` + registros opt-in)** |
| **Flota Linux Día 2** | [`hostgrid-mcp`](../hostgrid/security-and-mcp.md) (`10` tools, `GPL-3.0-only`) | [`HostGrid`](../hostgrid/index.md) |
| **Proxy Inverso Perimetral y TLS** | [`@sinfallas/mcp-nginx-proxy-manager`](../nginx-proxy-manager-mcp/index.md) (`40` tools, `0` SSH) | Flota Nginx Proxy Manager (`/api`, `v2.11–v2.17+`) |
| **Flota Virtualización (Proxmox)** | [`@sinfallas/mcp-proxmox-rest`](../proxmox-mcp/index.md) (`30` tools, `0` SSH) | Proxmox VE / PBS / PDM (`/api2/json`) + [`HostGrid`](../hostgrid/index.md) |
| **Flota de Red (MikroTik)** | [`@sinfallas/mcp-mikrotik-rest`](../mikrotik-mcp/index.md) (`30` tools, `0` SSH) | `RoSGrid` |

---

## 2. Cliente Dual Nativo y Fronteras de Confianza

`@sinfallas/mcp-dockerhub-rest` impone egreso exclusivo HTTPS `:443` sin acceso al demonio Docker del host (`/var/run/docker.sock` jamás montado ni invocado), cero SSH y un modelo declarativo FINOS CALM 1.2 (`7` nodos, `6` relaciones, `7` controles):

- **Cliente Docker Hub REST API v2 (`hubClient.ts`):** Cliente nativo `/v2/namespaces/{ns}/...` con `POST /v2/auth/token` *single-flight*, ciclo de vida completo `POST`/`DELETE` de Organization Access Tokens (`OAT`, `/v2/orgs/{org}/access-tokens`, `schemas/dockerhub-endpoints-v2.json`, `36` operaciones catalogadas), *backoff* `X-RateLimit-*` + `429 Retry-After`, *circuit breakers* por cuenta (`CLOSED -> OPEN -> HALF_OPEN`) y paginación acotada.
- **Cliente OCI Registry v2 / v1.1 (`ociClient.ts`):** Cliente nativo `auth.docker.io` / `registry-1.docker.io` (más GHCR/Zot/Harbor estrictamente opt-in vía `DOCKERHUB_OCI_EXTRA_REGISTRIES`, `DOCKERHUB_OCI_EXTRA_AUTH_REALMS`, `DOCKERHUB_OCI_EXTRA_BLOB_HOSTS` con validación fail-closed `SSRF_BLOCKED` sobre realms `WWW-Authenticate: Bearer` no autorizados y lista blanca de redirección de blobs firmados `cloudfront.docker.com`) para inspeccionar índices OCI multi-arquitectura, resolución de configuración en manifiestos hijos (`HUB-SEC-009`), digests de manifiestos, configuración/etiquetas (`maybeFetchConfig` enrutado por la resiliencia `401`/`429`/*circuit breaker* con degradación fail-soft), attestations SBOM/DSSE y Referrers OCI 1.1 (tope `<= 2 MiB`) y telemetría de límites `RateLimit-*`.
- **Pinning DNS Anti-TOCTOU y Corte de Flujo (`ssrfGuard.ts` + `ipRange.ts`):** Emplea `undici.Agent` con `connect.lookup` validador mantenido abierto hasta completar el consumo o cancelación del cuerpo de respuesta para bloquear rangos IPv4/IPv6 privados, loopback, link-local, TEST-NET, NAT64 y mapeados al conectar el socket (eliminando *DNS rebinding*); cancela los cuerpos de redirección antes de lanzar error en saltos prohibidos y elimina cabeceras `Authorization`/`Cookie` en redirecciones cross-origin (como redirecciones OCI `307` de blobs a CDNs firmados); alinea la composición de timeouts con `AbortSignal.any` en saltos directos; impone `OFFLINE_MODE_ACTIVE` antes de la resolución DNS en `createWebhook`; y aplica corte de flujo vía `ReadableStream.getReader()` en respuestas `Transfer-Encoding: chunked` que excedan `maxBodyBytes`.
- **Bloqueo Local Fail-Closed de Endpoints Retirados (`RETIRED_ENDPOINT_FORBIDDEN`):** `assertNotRetiredEndpoint` (`src/client/endpoints.ts`) normaliza codificación porcentual, mayúsculas/minúsculas, barras redundantes y barras invertidas localmente con **`0` egreso de red** para bloquear los endpoints de Image Management retirados por Docker Hub en dic-2023 (`/delete-images`, `/images-summary`, `/repositories/{repo}/images`, `/images/{digest}/tags`).
- **Redacción Recursiva de Secretos y Ordenación Determinista (`SEC-06` / `SEC-10`):** Limpia PATs/OATs, valores `Bearer` opacos, JWTs base64url con guion final, cabeceras de autenticación, llaves privadas y campos `account`/`hint` en sobres de error (`outputEnvelope.ts`) bajo techo estricto UTF-8 (`Buffer.byteLength <= maxBytes`, seguro para pares sustitutos), usando ordenación UTF-16 independiente del locale (`compareCodeUnits`) en Safe Mode, instantáneas, tags y poda antes de que cualquier sobre MCP, salida CLI o exportación SARIF `0600` salga del proceso.

---

## 3. Línea Base de Certificación QA-11X Enterprise

| Compuerta de Verificación | Estándar Verificado |
| :--- | :--- |
| **Suites Unitarias, Seguridad, L13 y L14** | Vitest + `InMemoryTransport` real de `@modelcontextprotocol/sdk` + `FakeDockerHubServer` local sin mocks (Hub API v2 + OCI Registry v2) + suites reales de subproceso, red, scripts, trimodales L13 y L14 PBT/metamórficas/con estado/fuzzing determinista (`tests/unit/propertyAndFuzz.test.ts`) |
| **Cobertura (`perFile: true`)** | **`>= 95%`** en líneas, sentencias, ramas y funciones exigido en cada archivo fuente individual (incluido `src/index.ts`) |
| **Pruebas de Mutación Stryker** | **`>= 80%` MSI** sobre **`29` módulos críticos** (seguridad, cliente, HTTP, sobres de salida y servicios) |
| **Calidad Estática y Cadena de Suministro** | `0` errores TypeScript, `0` advertencias ESLint (`CC <= 5`, Cognitiva `<= 5`, `max-params <= 4`, `max-depth <= 3`), `0` hallazgos STIG/OWASP, `0` HIGH/CRITICAL en `pnpm audit --prod` y Trivy |
| **Arquitectura y Laboratorio Ground-Truth** | FINOS CALM 1.2 válido (`7/6/7` servidor; `4/3/3` lab), smoke limpio desde npmjs y Registro Oficial MCP PASS (CLI symlink + stdio + Streamable HTTP `/healthz`/`/mcp`/`/metrics` `mcp_dockerhub_http_requests_total`/`SIGTERM`) y laboratorio independiente [`mcp-dockerhub-lab`](https://github.com/tecno-consultores/mcp-dockerhub-lab) (`7/7` escenarios offline `QA-LAB-11X-STD`, `--network none`, `--read-only`, `--cap-drop=ALL`, `flock` pre-sandbox, autopruebras BATS + Node `test/harness.test.mjs`, `--json <= 2 KB` PASS / `<= 8 KB` FAIL, Zero-Footprint SHA-256) |

---

## 4. Mapa de Documentación

- [Tools, Perfiles y Safe Mode](tools-and-profiles.md) — Catálogo completo de las `37` herramientas en `4` perfiles (`sre-ro`, `release-ops`, `admin-ops`, `full`), `4` recursos `dockerhub://`, `4` prompts `SEC-17` y planes HMAC-SHA256 Safe Mode Híbrido.
- [Guardrails D1–D8, SecOps y Ops-11X](guardrails-secops-and-ops11x.md) — Cadena de guardrails destructivos (`D1`–`D8`), `OPS-IMG-SYNTHETIC-DIGEST` y `OPS-BACKUP-BEFORE-MUTATE-01` (`hub_verify_ops11x_digest`), reglas `HUB-SEC-001..016`, instantáneas de drift `0600` y exportación SARIF 2.1.0.
- [Configuración Multi-Cuenta, Streamable HTTP y CLI](setup-http-and-cli.md) — Variables de cuenta única e inventario multi-cuenta YAML `0600`, Streamable HTTP Stateless endurecido (`Bearer` / RBAC YAML / JWT `ES256`–`RS256`, confinamiento `DOCKERHUB_DATA_DIR`, OWASP OSHP, `/metrics`) y los `13` subcomandos CLI orientados a agentes.

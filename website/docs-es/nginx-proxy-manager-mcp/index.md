# Nginx Proxy Manager MCP (`@sinfallas/mcp-nginx-proxy-manager`)

- **Repositorio:** [`tecno-consultores/mcp-nginx-proxy-manager`](https://github.com/tecno-consultores/mcp-nginx-proxy-manager) (`main @ ce6c4d2`, tag [`v1.0.0`](https://github.com/tecno-consultores/mcp-nginx-proxy-manager/releases/tag/v1.0.0)) · **npmjs:** [`@sinfallas/mcp-nginx-proxy-manager@1.0.0`](https://www.npmjs.com/package/@sinfallas/mcp-nginx-proxy-manager) (`Node >= 20.19.0`, MIT)
- **Official MCP Registry:** [`io.github.tecno-consultores/mcp-nginx-proxy-manager`](https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.tecno-consultores/mcp-nginx-proxy-manager) · **Nivel:** `enterprise` · **Licencia:** **MIT**

Servidor Model Context Protocol (MCP) standalone de confianza cero y gestor CLI de ciclo de vida de 9 subcomandos para flotas **Nginx Proxy Manager (`v2.11–v2.17+`)** sobre su API REST nativa (`/api`) — solo lectura por defecto, soporte multi-instancia, grounding oficial en `nginxproxymanager.com`, guardrails en capas `S1`–`S8` anti-autobloqueo, Safe Mode Híbrido y Streamable HTTP endurecido.

---

## 1. Posicionamiento dentro de la Familia Ops-11X (Cero Solapamiento)

Anidado dentro de **Ops-11X** junto a [`HostGrid`](../hostgrid/index.md), `@sinfallas/mcp-nginx-proxy-manager` es el hermano arquitectónico dedicado a **flotas de proxy inverso y TLS perimetral** junto a [`@sinfallas/mcp-proxmox-rest`](../proxmox-mcp/index.md) y [`@sinfallas/mcp-mikrotik-rest`](../mikrotik-mcp/index.md):

| Dominio Operativo | MCP Standalone de Confianza Cero | Plano de Control / Ejecutor Pesado |
| :--- | :--- | :--- |
| **IaC y Compuertas de Despliegue** | [`@sinfallas/mcp-ops-11x`](../mcp/ops-11x-tools.md) (`8` tools) | [`ops-11x`](../ops-11x/index.md) (`opentofu` + `ansible-semaphore-compose`) |
| **Flota Linux Día 2** | [`hostgrid-mcp`](../hostgrid/security-and-mcp.md) (`10` tools, `GPL-3.0-only`) | [`HostGrid`](../hostgrid/index.md) (`v0.3.0`) |
| **Proxy Inverso y TLS Perimetral** | **`@sinfallas/mcp-nginx-proxy-manager` (`39` tools, `0` SSH)** | **Flota Nginx Proxy Manager (`/api`, `v2.11–v2.17+`)** |
| **Flota de Virtualización (Proxmox)** | [`@sinfallas/mcp-proxmox-rest`](../proxmox-mcp/index.md) (`28` tools, `0` SSH) | `ansible-semaphore-compose` + [`HostGrid`](../hostgrid/index.md) |
| **Flota de Red (MikroTik)** | [`@sinfallas/mcp-mikrotik-rest`](../mikrotik-mcp/index.md) (`29` tools, `0` SSH) | `RoSGrid` |

---

## 2. Arquitectura y Fronteras de Confianza FINOS CALM

`@sinfallas/mcp-nginx-proxy-manager` se comunica exclusivamente mediante la API REST nativa de Nginx Proxy Manager (`/api`) — **cero SSH, cero acceso directo a SQLite/MySQL y cero ejecución de binarios Nginx en el host**. Su modelo declarativo FINOS CALM 1.2 (`architecture/mcp-nginx-proxy-manager.calm.json`) impone **`6` nodos, `5` relaciones y `3` controles**:

- **Cliente REST Multi-Instancia Adaptativo (`v2.11–v2.17+`):**
  - Soporta tanto **`http://`** como **`https://`** sin restricciones; al usar HTTPS exige validación TLS estricta con CA personalizada opcional (`NPM_TLS_CA_FILE`) o pinning TOFU SHA-256 de 64 hex (`NPM_TLS_FINGERPRINT_SHA256`).
  - Admite variables de entorno para instancia única (`NPM_URL`, `NPM_EMAIL`, `NPM_PASSWORD`) o inventario multi-instancia YAML/JSON con permisos `chmod 0600` y credenciales separadas `*_env` (`NPM_INVENTORY_FILE`).
  - **Autenticación y Resiliencia:** Login y renovación JWT *single-flight*, soporte opcional **TOTP 2FA RFC 6238** (`node:crypto`, cero dependencias extra), **Cloudflare Access Service Tokens**, **circuit breakers** por instancia y **mutex serializado de fusión `PUT`** por recurso para evitar pérdida de cambios concurrentes.
  - **Detección Automática de Versión:** Adapta automáticamente los payloads de Let's Encrypt entre `< 2.13` y `>= 2.13`, y conmuta desde lectura acotada en `log_dir` (`500` líneas / `50 MiB`, anti-symlink) a logs REST nativos en `>= 2.17` (`/api/logs/sources` y `/api/logs/tail`).
- **Redacción Fail-Closed (`SEC-06` / `SEC-10`):** Elimina recursivamente llaves privadas, credenciales DNS-01, contraseñas, semillas TOTP, códigos de respaldo y JWT antes de emitir cualquier sobre MCP o exportación SARIF.
- **Modo Air-Gap (`NPM_OFFLINE=true`):** Desactiva limpiamente las peticiones externas a `nginxproxymanager.com` y NIST NVD v2.0, recurriendo al índice offline curado, el manifiesto OpenAPI fijado `v2.17.1` (`70` operaciones) y avisos CVE offline.

---

## 3. Evidencia de Certificación QA-11X Enterprise (`v1.0.0` GA)

| Compuerta de Verificación | Evidencia Verificada (`main @ ce6c4d2`) |
| :--- | :--- |
| **Suites Unitarias, Seguridad y Protocolo** | `15/15` archivos de test (`55/55` tests) en Vitest + transporte real `InMemoryTransport` del SDK MCP |
| **Cobertura (`perFile: true`)** | **`99.59%`** líneas · **`97.39%`** ramas · **`99.63%`** funciones (`>= 95%` en cada archivo) |
| **Pruebas de Mutación Stryker** | **`91.10%` MSI** (`706/775` mutantes eliminados) en `10` módulos críticos (`fileGuard` `100%`, `outputEnvelope` `100%`, `totp` `97.14%`, `safeMode` `95.15%`) |
| **Seguridad Estática y Cadena de Suministro** | `0` hallazgos STIG/OWASP (`78` archivos), `0` HIGH/CRITICAL en Trivy (secretos/IaC/CVE) y `pnpm audit` |
| **Arquitectura y E2E en Vivo** | FINOS CALM válido (`6` nodos, `5` relaciones, `3` controles), E2E vivo en Docker efímero `jc21/nginx-proxy-manager` `v2.17.1` PASS (`scripts/test-live-npm-docker.sh`) y prueba smoke aislada de `.tgz` `--prod` PASS |

---

## 4. Mapa de Documentación

- [Tools, Perfiles y Safe Mode](tools-and-profiles.md) — Catálogo completo de las `39` herramientas en `4` perfiles (`sre-ro`, `proxy-ops`, `tls-ops`, `full`), `4` recursos `npm://`, `4` prompts `sop_*` y planes HMAC de Safe Mode Híbrido.
- [Guardrails S1–S8, SecOps y Docs Grounding](guardrails-secops-and-docs.md) — Guardrails anti-autobloqueo (`S1`–`S8` + `D13`), `20` verificaciones `NPM-SEC-001..020`, drift firmado Ed25519, CVEs, SARIF 2.1.0 local `0600` y grounding oficial en `nginxproxymanager.com`.
- [Flota, Streamable HTTP y CLI](setup-http-and-cli.md) — Configuración `stdio` e inventario multi-instancia `0600`, Streamable HTTP endurecido (`Bearer` / RBAC YAML / JWT `ES256`–`RS256`, OWASP OSHP, Prometheus `/metrics`) y los `9` subcomandos del CLI.

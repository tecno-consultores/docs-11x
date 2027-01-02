# Nginx Proxy Manager MCP (`@sinfallas/mcp-nginx-proxy-manager`)

- **Repositorio:** [`tecno-consultores/mcp-nginx-proxy-manager`](https://github.com/tecno-consultores/mcp-nginx-proxy-manager) ([GitHub Releases](https://github.com/tecno-consultores/mcp-nginx-proxy-manager/releases/latest)) · **npmjs:** [`@sinfallas/mcp-nginx-proxy-manager`](https://www.npmjs.com/package/@sinfallas/mcp-nginx-proxy-manager) (`Node >= 20.19.0`, MIT)
- **Official MCP Registry:** [`io.github.tecno-consultores/mcp-nginx-proxy-manager`](https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.tecno-consultores/mcp-nginx-proxy-manager) · **Nivel:** `enterprise` · **Licencia:** **MIT**

Servidor Model Context Protocol (MCP) standalone de confianza cero y gestor CLI de ciclo de vida de 9 subcomandos para flotas **Nginx Proxy Manager (`v2.11–v2.17+`)** sobre su API REST nativa (`/api`) — solo lectura por defecto, soporte multi-instancia, grounding oficial en `nginxproxymanager.com`, guardrails en capas `S1`–`S8` anti-autobloqueo, Safe Mode Híbrido y Streamable HTTP endurecido.

---

## 1. Posicionamiento dentro de la Familia Ops-11X (Cero Solapamiento)

Anidado dentro de **Ops-11X** junto a [`HostGrid`](../hostgrid/index.md), `@sinfallas/mcp-nginx-proxy-manager` es el hermano arquitectónico dedicado a **flotas de proxy inverso y TLS perimetral** junto a [`@sinfallas/mcp-proxmox-rest`](../proxmox-mcp/index.md) y [`@sinfallas/mcp-mikrotik-rest`](../mikrotik-mcp/index.md):

| Dominio Operativo | MCP Standalone de Confianza Cero | Plano de Control / Ejecutor Pesado |
| :--- | :--- | :--- |
| **IaC y Compuertas de Despliegue** | [`@sinfallas/mcp-ops-11x`](../mcp/ops-11x-tools.md) (`9` tools) | [`ops-11x`](../ops-11x/index.md) (OpenTofu nube + hosts `.deb` Launchpad) |
| **Flota Linux Día 2** | [`hostgrid-mcp`](../hostgrid/security-and-mcp.md) (`10` tools, `GPL-3.0-only`) | [`HostGrid`](../hostgrid/index.md) |
| **Proxy Inverso y TLS Perimetral** | **`@sinfallas/mcp-nginx-proxy-manager` (`40` tools, `0` SSH)** | **Flota Nginx Proxy Manager (`/api`, `v2.11–v2.17+`)** |
| **Flota de Virtualización (Proxmox)** | [`@sinfallas/mcp-proxmox-rest`](../proxmox-mcp/index.md) (`30` tools, `0` SSH) | [`Proxmox VE / PBS`](../proxmox-mcp/index.md) + [`HostGrid`](../hostgrid/index.md) |
| **Flota de Red (MikroTik)** | [`@sinfallas/mcp-mikrotik-rest`](../mikrotik-mcp/index.md) (`30` tools, `0` SSH) | `RoSGrid` |

---

## 2. Arquitectura y Fronteras de Confianza FINOS CALM

`@sinfallas/mcp-nginx-proxy-manager` se comunica exclusivamente mediante la API REST nativa de Nginx Proxy Manager (`/api`) — **cero SSH, cero acceso directo a SQLite/MySQL y cero ejecución de binarios Nginx en el host**. Su modelo declarativo FINOS CALM 1.2 (`architecture/mcp-nginx-proxy-manager.calm.json`) impone **`7` nodos, `6` relaciones y `3` controles**:

- **Cliente REST Multi-Instancia Adaptativo (`v2.11–v2.17+`):**
  - Soporta tanto **`http://`** como **`https://`** sin restricciones; al usar HTTPS, un manejador `connect` TLS personalizado en `undici` (`maxCachedSessions: 0`) verifica la huella TOFU SHA-256 de 64 hex del certificado hoja (`NPM_TLS_FINGERPRINT_SHA256`) **antes de enviar bytes HTTP**, admitiendo CA personalizada (`NPM_TLS_CA_FILE`) + TOFU simultáneamente junto a bloqueo SSRF IPv6 completo (hex-mapped `::ffff:7f00:1`, expandidas, NAT64, ULA, RFC 5737) y `Agent` DNS fijado (`createPinnedDnsAgent`).
  - Admite variables de entorno para instancia única (`NPM_URL`, `NPM_EMAIL`, `NPM_PASSWORD`) o inventario multi-instancia YAML/JSON con permisos `chmod 0600` y credenciales separadas `*_env` (`NPM_INVENTORY_FILE`).
  - **Autenticación y Resiliencia:** Login y renovación JWT *single-flight*, soporte opcional **TOTP 2FA RFC 6238** (`node:crypto`, cero dependencias extra), **Cloudflare Access Service Tokens**, **circuit breakers** por instancia, **mutex serializado de fusión `PUT`** preservando campos no modificados en actualizaciones parciales `npm_upsert_*` y descarga binaria `.zip` de certificados (`getBinary()`) confinada a `NPM_OUTPUT_DIR`.
  - **Detección Automática de Versión:** Adapta automáticamente los payloads de Let's Encrypt entre `< 2.13` y `>= 2.13`, expande `?expand=items,clients` en listas de acceso y conmuta desde lectura asíncrona `O_NOFOLLOW` acotada en `log_dir` (`500` líneas / `50 MiB`) a logs REST nativos en `>= 2.17` (`/api/logs/sources` y `/api/logs/tail`).
- **Redacción Fail-Closed (`SEC-06` / `SEC-10`):** Elimina recursivamente llaves privadas, credenciales DNS-01, contraseñas, semillas TOTP, códigos de respaldo y JWT antes de emitir cualquier sobre MCP o exportación SARIF.
- **Modo Air-Gap (`NPM_OFFLINE=true`):** Desactiva limpiamente las peticiones externas a `nginxproxymanager.com` y NIST NVD v2.0, recurriendo al índice offline curado, el manifiesto OpenAPI fijado `v2.17.1` (`70` operaciones, restringido a verbos HTTP válidos) y avisos CVE offline.

---

## 3. Estándares de Certificación QA-11X Enterprise y Contenedores

| Compuerta de Verificación | Estándar Obligatorio |
| :--- | :--- |
| **Tipado, Lint y Complejidad** | `tsc --noEmit` (`0` errores), `eslint --max-warnings 0` (`CC <= 5`, Cognitive `<= 5`), `prettier --check` |
| **Suites Unitarias, Seguridad, Protocolo e Integración Real** | Vitest + transporte real `InMemoryTransport` del SDK MCP + `tests/integration/realWorld.test.ts` (`make qa-integration` contra `jc21/nginx-proxy-manager` fijado), cobertura por archivo `>= 95%` en líneas/ramas/funciones (`perFile: true`) |
| **Pruebas de Mutación Stryker** | **`>= 80%` MSI** en `24` módulos críticos de seguridad |
| **Shell, Empaquetado y Smoke de Contenedor** | `ShellCheck` + BATS (`tests/bats/scripts.bats`, `make qa-bats`), prueba smoke de `.bin` `--prod` vía `pnpm pack`, `Dockerfile` no-root UID `10001` con `/app/output` + `HEALTHCHECK` vivo `/healthz` + `401`/`403` + `SIGTERM` (`make qa-docker-smoke`), `docker-compose.yml` con `config/npm-fleet.sample.yaml` + montaje `/app/output` y laboratorio Ground-Truth independiente [`tecno-consultores/mcp-nginx-proxy-manager-lab`](https://github.com/tecno-consultores/mcp-nginx-proxy-manager-lab) (`6/6` escenarios offline) |
| **Seguridad Estática y Arquitectura** | `0` hallazgos STIG/OWASP, `0` HIGH/CRITICAL en Trivy (secretos/IaC/CVE) y `pnpm audit --prod`, FINOS CALM válido (`7` nodos, `6` relaciones, `3` controles), `lefthook.yml`, `.agents/boundaries.json` y `scripts/actualizar-grafos-graphify.sh` |

---

## 4. Mapa de Documentación

- [Tools, Perfiles y Safe Mode](tools-and-profiles.md) — Catálogo completo de las `40` herramientas en `4` perfiles (`sre-ro`, `proxy-ops`, `tls-ops`, `full`), `4` recursos `npm://`, `4` prompts `sop_*` y planes HMAC de Safe Mode Híbrido.
- [Guardrails S1–S8, SecOps y Docs Grounding](guardrails-secops-and-docs.md) — Guardrails anti-autobloqueo (`S1`–`S8` + `D13`), `21` verificaciones `NPM-SEC-001..021`, drift firmado Ed25519, cruce CVEs NVD v2.0, SARIF 2.1.0 local `0600` confinado a `NPM_OUTPUT_DIR` y grounding oficial en `nginxproxymanager.com`.
- [Flota, Streamable HTTP y CLI](setup-http-and-cli.md) — Configuración `stdio` e inventario multi-instancia `0600`, Streamable HTTP endurecido (`MCP_HTTP_TOKEN` de mínimo privilegio, alcance `npm:audit`, RBAC YAML / JWT `ES256`–`RS256`, OWASP OSHP, Prometheus `/metrics`), variables de entorno y los `9` subcomandos CLI solo asíncronos.

# Preparación RouterOS v7, HTTP Sin Estado y Referencia CLI

`@sinfallas/mcp-mikrotik-rest` se conecta mediante la API HTTPS REST nativa de RouterOS v7.13+ (`/rest/*`), ofrece transporte Stateless Streamable HTTP endurecido para equipos NOC compartidos, incluye `Dockerfile` local `UID 10001` y un gestor CLI de `9` subcomandos.

---

## 1. Preparación de RouterOS v7.13+ (Mínimo Privilegio)

Genera un certificado TLS (`mcp-ca` + `mcp-https`), activa `www-ssl`, permite TCP `443` desde la IP de tu NOC, deshabilita servicios en texto claro (`telnet`, `ftp`, `www`, `api` binario legado) y crea grupos segregados:

```routeros
# RouterOS 7.13 – 7.23 (usa address=); en RouterOS >= 7.24 reemplaza address= por available-from=
/ip/service/set www-ssl disabled=no certificate=mcp-https tls-version=only-1.2 address=10.255.0.10/32
/ip/service/disable telnet,ftp,www,api
/ip/firewall/filter/add chain=input protocol=tcp dst-port=443 src-address=10.255.0.10/32 action=accept place-before=0 comment="Allow MCP HTTPS REST"

# Opción A — Solo Lectura + Auditoría CIS completa de 36 directivas (recomendado por defecto)
/user/group/add name=mcp-cis policy=rest-api,api,read,test,policy,!write,!sensitive,!reboot,!ftp,!ssh,!telnet,!winbox,!romon,!sniff,!local,!web,!password
/user/add name=mcp_cis group=mcp-cis address=10.255.0.10/32 password="<EXAMPLE_REDACTED>"

# Opción B — Escrituras Opt-In con Safe Mode 60s (nunca otorgar sensitive ni reboot)
/user/group/add name=mcp-rw policy=rest-api,api,read,write,policy,test,!sensitive,!reboot,!ftp,!ssh,!telnet,!winbox,!romon,!sniff,!local,!web,!password
/user/add name=mcp_rw group=mcp-rw address=10.255.0.10/32 password="<EXAMPLE_REDACTED>"
```

!!! info "¿Por qué `rest-api,api,...`?"
    La API REST de RouterOS v7 delega internamente en la capa de permisos `api`; omitir `api` devuelve `HTTP 500 std failure: not allowed (9)`. Como se ejecuta `/ip/service/disable api`, el puerto binario TCP `8728` permanece cerrado. Para certificados autofirmados, fija la huella SHA-256 de 64 hex con `tls_fingerprint_sha256` (TOFU) en lugar de deshabilitar la validación TLS.

---

## 2. Stateless Streamable HTTP (`POST /mcp`), RBAC, JWT Local y OTLP

Expone un endpoint NOC compartido endurecido (`127.0.0.1:3000` por defecto) con `GET /healthz` (restringido a CIDRs locales/privados: `127.0.0.1/32`, `::1/128`, RFC 1918, `fc00::/7`), `POST /mcp` y `GET /.well-known/oauth-protected-resource` (también servido en `GET /.well-known/oauth-protected-resource/mcp`, RFC 9728):

| Mecanismo Auth | Configuración | Invariante de Seguridad |
| :--- | :--- | :--- |
| **Bearer Estático** | `MCP_HTTP_BEARER_TOKEN` | `>= 32` caracteres, comparación en tiempo constante. |
| **RBAC Multi-Operador** | `MCP_HTTP_SCOPED_TOKENS_FILE` (`0600` YAML/JSON) | Solo referencias `token_env`; roles (`viewer`\|`operator`\|`secops`\|`admin`), `allowed_tags`, `allowed_roles`, `toolset_profile`. |
| **JWT Asimétrico Local** | `MCP_HTTP_JWT_PUBKEY_PATH` (PEM `ES256`/`RS256`) | Verificación offline exigiendo `MCP_HTTP_JWT_ISSUER`, `MCP_HTTP_JWT_AUDIENCE`, scopes `mikrotik:*` y `mcp_role`/`mikrotik_role` con **coherencia cruzada `mcp_role <-> scope`**; rechaza `alg: "none"` y `HS*`. |

### Controles HTTP y de Observabilidad Clave
- **Guardias de Red y Proxy:** Evalúa `MCP_HTTP_ALLOWED_CIDRS` antes de revelar rutas; enlaces no-loopback o tras proxy imponen validación estricta `isHostPermittedForBind` del encabezado `Host:` frente a `MCP_HTTP_PUBLIC_URL` (HTTP `400` en discrepancia) / `MCP_HTTP_ALLOWED_HOSTS`; `MCP_HTTP_TRUST_PROXY=true` requiere `MCP_HTTP_TRUSTED_PROXY_CIDRS` + `MCP_HTTP_TRUSTED_PROXY_HOPS` (`1..10`).
- **Rate Limits, Límite de Cuerpo y Log de Auditoría:** `415` pre-parseo para `Content-Type` no JSON, tope de `1 MiB` (`413`), límites atómicos normalizados a IPv6 `/64` (`60` lecturas/min, `15` mutaciones/min), `MCP_HTTP_REQUEST_TIMEOUT_MS` (`504`) y logs NDJSON `0600` a prueba de symlinks (`MCP_HTTP_AUDIT_LOG_PATH`, `MCP_HTTP_AUDIT_MAX_BYTES` por defecto `10485760`) con `principal_id` y rotación `.1`.
- **Trazas OTLP Cero Secretos (DNS-Pinned):** `MCP_OTLP_ENDPOINT` opt-in (con `MCP_OTLP_HEADERS` opcional separado por comas `k=v`, nunca registrado en logs) exporta **21** atributos saneados + `traceparent` W3C sin credenciales mediante agente `undici` con fijación DNS (`otlpExporter.ts`).
- **Contenedor Local Endurecido y Laboratorio Ground-Truth:** Construible localmente con `docker build -t mcp-mikrotik-rest:local .` (`UID 10001`, `--read-only`, `HEALTHCHECK /healthz`; publicador nativo `pnpm` + `qa-pack` vía `pnpm` con `playwright-core` y `@axe-core/playwright` pineados en `devDependencies` sobre la base Node 26 unificada). Certificado bajo QA-11X Enterprise (Vitest `>= 95%` líneas y ramas, Stryker full-repo `MSI >= 80%`, BATS, DAST, Caos, LLM Red Team `5/5`, CALM validado, ADRs `0001..0003`) y verificado externamente por [`tecno-consultores/mcp-mikrotik-lab`](https://github.com/tecno-consultores/mcp-mikrotik-lab) (`7` escenarios).
- **Verificación en Laboratorio CHR Vivo (`38` Escenarios, `LIVE_CHR_TESTING.md`):** `scripts/live-chr-suite.mjs` corre tanto offline con `--self-test-mock` (`MockRouterOsServer`) como contra dispositivos CHR RouterOS v7 reales usando `.local-lab/routers.csv` privado (`0600`, ignorado por Git), validando rollback idempotente `place-before`, `:do {} on-error={}` multipaso + auto-rollback `verify_ping_target`, `/rest/console/inspect`, `remote_syslog_siem` (`>= 7.18`), auto-remediación CIS, exportación SARIF/RoSGrid, trazas OTLP, RBAC HTTP y detección de manipulación Ed25519 — complementado por `scripts/smoke-npmjs-install.sh` en entorno limpio.

---

## 3. Gestor CLI de Ciclo de Vida (`9` Subcomandos)

La invocación interactiva en TTY muestra ayuda en lugar de quedar bloqueada; los **13** flags CLI de secretos en texto claro fallan cerrados con código `2`.

| Subcomando | Propósito |
| :--- | :--- |
| `serve [--transport stdio\|http] [--port 3000] [--read-only] [--stdio]` | Inicia el servidor MCP por `stdio` o Stateless Streamable HTTP. |
| `doctor [--offline] [--strict] [--json]` | Verifica inventario `0600`, HTTPS/TOFU, RouterOS `>= 7.13`, expiración TLS `/certificate`, cachés, deriva de IDEs y el objeto estructurado `update_check` con guardia SSRF (`up_to_date` \| `update_available` \| `error` \| `skipped_offline`) junto a `npmjs_latest` / `latest_version` (respetando `--offline` / `MIKROTIK_OFFLINE=true`). |
| `init-inventory [--output <file>] [--force]` | Crea una plantilla `0600` YAML o JSON de inventario de flota con credenciales separadas. |
| `install-skill [--target auto\|...] [--dry-run] [--json]` | Instala idempotentemente el `SKILL.md` empaquetado (`< 20 KB`) con sello de versión y guardia de erratas. |
| `mcp-config [--client <name\|auto\|all>] [--print\|--install]` *(alias `print-config`)* | Imprime o fusiona quirúrgicamente configuraciones JSONC en **21** clientes (respaldo `.bak`, `0600`). |
| `upgrade [--cache-only] [--target auto] [--offline] [--dry-run] [--json]` | Emite el reporte estructurado `update_check` con guardia SSRF (junto a `npmjs_latest` / `latest_version`), purga cachés obsoletos `~/.npm/_npx` con confinamiento anti-symlink y resincroniza skills instalados sin auto-actualizaciones silenciosas en memoria. |
| `uninstall [--scope global\|workspace\|all] [--client <name\|all>]` | Elimina limpiamente entradas MCP y skills en IDEs preservando inventarios de routers. |
| `completion <bash\|zsh\|fish>` | Genera autocompletado dinámico de shell por subcomando. |
| `export-compliance --format sarif\|rosgrid-bundle --output <file> [--router <id>] [--profile all\|base\|isp\|corp] [--online-cve] [--fail-on-critical]` | Genera reportes locales `0600` SARIF 2.1.0 o RoSGrid Federation Bundle v1 con digest SHA-256. |

!!! info "Lista Blanca SSRF Externa para `update_check` (`assertAllowedNpmRegistryUrl`)"
    Tanto `doctor` como `upgrade` restringen la consulta a npm en `src/security/ssrfGuard.ts` exclusivamente a `https://registry.npmjs.org/@sinfallas/mcp-mikrotik-rest/latest` (`HTTPS :443`, sin userinfo/traversal/query/fragment, IP pública fijada por DNS, tope `<= 64 KiB`, timeout `<= 5000 ms`, `maxRedirects <= 1` validado, comparación SemVer numérica estricta `major.minor.patch` y errores fail-soft redactados `<= 200` caracteres). Con `--offline` o `MIKROTIK_OFFLINE=true` garantiza cero egreso externo (`update_check.status: "skipped_offline"`).

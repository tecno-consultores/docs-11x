# Proxmox MCP (`@sinfallas/mcp-proxmox-rest`)

- **Repositorio:** [`tecno-consultores/mcp-proxmox-rest`](https://github.com/tecno-consultores/mcp-proxmox-rest) · **Portal de Producto:** [ops-11x.tecnoconsultores.net/es/proxmox](https://ops-11x.tecnoconsultores.net/es/proxmox) · **npmjs:** [`@sinfallas/mcp-proxmox-rest`](https://www.npmjs.com/package/@sinfallas/mcp-proxmox-rest) · **Official MCP Registry:** [`io.github.tecno-consultores/mcp-proxmox-rest`](https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.tecno-consultores/mcp-proxmox-rest)

Servidor Model Context Protocol (MCP) standalone *zero-trust* y gestor CLI de ciclo de vida para flotas **Proxmox VE 8.x/9.x** (`:8006`), **Proxmox Backup Server (PBS) 3.x/4.x** (`:8007`) y **Proxmox Datacenter Manager (PDM)** solo lectura (`kind: 'pdm'`, puerto HTTPS por defecto `:8443`, `PDMAPIToken`) sobre sus APIs HTTPS REST nativas (`/api2/json`).

- **Cero SSH / Cero Telnet / Cero WinRM** — se comunica exclusivamente por HTTPS REST autenticado (`TLS >= 1.2` + *pinning* SHA-256 TOFU opcional).
- **Federación Multi-Clúster Solo Lectura PDM 1.0 GA (`kind: 'pdm'`):** Soporta destinos Proxmox Datacenter Manager 1.0 GA en `:8443` mediante `PDMAPIToken` (`pdmCollector.ts`) sobre `/api2/json/{remotes,resources,ceph,sdn}` y telemetría local de tareas, prefijando nodos/almacenamientos/datastores PBS federados como `<remote>/<name>`, agregando salud Ceph en peor caso, emitiendo guías RBAC Auditor ante HTTP `403`, fallando permanentemente en cerrado ante `allow_writes: true` (`PERMISSION_DENIED`), sin telemetría sintética `+90d` y marcando las `30` directivas CIS como `NOT_APPLICABLE`.
- **Cero Base de Datos Externa / Cero Ansible Embebido** — proceso *stateless* con inventario YAML/JSON `0600` que referencia secretos exclusivamente mediante variables de entorno (`token_secret_env`) y una superficie de librería `src/index.ts` libre de efectos secundarios al importar (`PlanStore`, `SingleUseNonceStore`, `HttpSlidingWindowRateLimiter`, `createNdjsonAuditSink`, `RuntimeSecurityState`; entrada CLI aislada en `src/cli.ts` + `src/cli/runner.ts`).
- **30 Tools SRE orientadas a intención (`24` solo lectura/plan/export + `6` mutaciones Safe Mode *opt-in fail-closed*)** organizadas en **5 perfiles de herramientas**, incluyendo **Aprovisionamiento Curado de LXC y VM QEMU** (`proxmox_provision_guest` sobre la API REST oficial `/api2/json` usando `PVEAPIToken` con `export_manifest: true` opcional, soporte para plantillas/imágenes oficiales Ubuntu 26.04 y clonado curado de plantillas LXC vía `template_vmid` — reemplazando `bpg/proxmox` sin tickets `root@pam`), **Blueprints de Invitados y Tombstones Pre-Borrado** (`proxmox_export_guest_blueprint` emitiendo blueprints `proxmox_guest_manifest` v1 libres de secretos con payload reproducible de aprovisionamiento, sanitización de red RFC 5737/3849 `sanitize_network`, `decommission_gate` agnóstico PBS/vzdump, `drift_baseline` para `proxmox_diff_config` y persistencia `PROXMOX_MANIFEST_DIR` `0700`/`0600` + `.sha256` `O_EXCL`), **Grounding Oficial de la API REST y Admin Guide de Proxmox VE/PBS** (`proxmox_search_docs`, `proxmox_get_doc_topic` con respaldo *air-gap* en nodo PVE local `:8006`), `PlanStore` v3 en servidor (códigos Base32 de `128 bits` de `26` caracteres, vínculo `(domain, principalId)`, bloqueo tras `3` intentos, alcance `proxmox:mutate` en `proxmox_plan_remediation` y consumo post-compuertas `onApprovedConsume`), rollback determinista de firewall en 3 niveles (clúster, nodo e invitado, con `config_only_firewall` incondicional en `/firewall/` de invitados y verificación de `digest` refrescado) más fallback proactivo `config-only` (`GET .../feature?feature=snapshot`) en `PUT .../config`, aprobación fuera de banda (`code-only` en HTTP sin estado; `elicitInput` en `stdio` con estado), autenticación multi-tenant OIDC JWKS con cabeceras OWASP OSHP y `/metrics` RED de Prometheus, e integración opcional legacy con Semaphore REST.

---

## 1. Encaje en el Ecosistema (Cero Solapamiento)

| Dominio | MCP Standalone Zero-Trust | Plano de Control / Ejecutor Pesado |
| :--- | :--- | :--- |
| **Código y SDLC** | `@sinfallas/mcp-qa-11x` (`20` tools) | [`qa-11x-hub`](../qa-11x/repos/qa-11x-hub.md) |
| **IaC y Gates de Despliegue** | `@sinfallas/mcp-ops-11x` (`9` tools) | [`ops-11x`](../ops-11x/index.md) (OpenTofu solo nube + `.deb` nativos + GitLab/GitHub CD) |
| **Flota de Red (MikroTik)** | [`@sinfallas/mcp-mikrotik-rest`](../mikrotik-mcp/index.md) (`30` tools, 0 SSH) | `RoSGrid` |
| **Flota Virtualización (Proxmox)** | **`@sinfallas/mcp-proxmox-rest` (`30` tools, 0 SSH, aprovisionamiento curado LXC/VM y blueprints)** | **[`HostGrid`](../hostgrid/index.md) (flota Linux Día 2) + Semaphore REST opcional legacy** |

---

## 2. Seis Leyes Constitucionales y Arquitectura de Seguridad

Regido por los **ADRs `0001..0009`** (que cubren OIDC JWKS, paridad de capturas vivas, lista blanca de egreso docs/NVD, publicación Docker 100% local, Safe Mode v2, alcance Stryker curado en módulos críticos + E2E Compose y aprovisionamiento curado de LXC/VM con clonado de plantillas LXC sobre REST; ver [Gobernanza, Seguridad y Licencias](../integration/governance-security-and-licenses.md)), `@sinfallas/mcp-proxmox-rest` aplica seis invariantes arquitectónicas innegociables:

| Ley | Invariante Innegociable |
| :--- | :--- |
| **`PVE-ZERO-SSH-01`** | Se comunica exclusivamente por APIs HTTPS REST (PVE `:8006`, PBS `:8007`, PDM `:8443`, Semaphore REST opcional legacy). Cero clientes SSH, cero `ansible-core` embebido y cero bases de datos externas. |
| **`PVE-READONLY-DEFAULT-01`** | El servidor arranca en solo lectura (`PROXMOX_ALLOW_WRITES=false`). Las 6 herramientas de mutación son inaccesibles salvo que coincidan opt-in global, `allow_writes: true` por destino y alcance RBAC `proxmox:mutate` / `proxmox:semaphore`. |
| **`PVE-SAFEMODE-MUTATE-01`** | Toda mutación viva exige un `plan_id` firmado en servidor (`PlanStore` v3 con alcance `proxmox:mutate` en `proxmox_plan_remediation`, vínculo `(domain, principalId)`, bloqueo/invalidación tras `3` intentos fallidos, consumo post-compuertas `onApprovedConsume`, hidratación server-side de `plannedBody` y campos opcionales firmados `verify_endpoint`/`verify_field`/`verify_expected`), aprobación fuera de banda (código Base32 de `128 bits` y `26` caracteres `4-4-4-4-4-4-2` en `stderr` — único modo en HTTP sin estado — o MCP `elicitInput` en `stdio` con estado), evaluación de radio de impacto, validación autoritativa de etiquetas protegidas (`prod`/`protected`/`quorum`/`pinned`), snapshot previo preservado (`preSnapshotId` — mientras las mutaciones `/firewall/` en 3 niveles clúster/nodo/invitado aplican rollback determinista con verificación de `digest` refrescado, captura de `{ delete: "k1,k2" }` y `snapshot_mode: "config_only_firewall"` incondicional en `/firewall/` de invitados (`PUT .../firewall/options`, `POST .../firewall/rules`, `PUT .../firewall/rules/{pos}` sin `moveto`) sin invocar snapshots de disco VM/LXC incluso en ZFS/Ceph/LVM-thin, y `PUT .../config` usa sonda proactiva `GET .../feature?feature=snapshot` + fallback `config-only` (`cfg_*`) en storage sin snapshots), sonda posterior y manejo no destructivo de UPIDs indeterminados (`UPID_TIMEOUT` y `UPID_POLL_ERROR` transitorio devuelven ambos `applied: 'unknown'` sin rollback destructivo). |
| **`PVE-ZERO-CLEARTEXT-SECRETS-01`** | El inventario (`0600`) guarda únicamente nombres de variables de entorno (`token_secret_env`), nunca secretos en texto plano. Toda salida pasa por redacción recursiva (`SEC-06`). |
| **`PVE-IAC-DRIFT-AWARE-01`** | El aprovisionamiento curado en tierra corre nativamente vía `proxmox_provision_guest` sobre `/api2/json` oficial (`100%` `PVEAPIToken`, cero `bpg/proxmox`, cero Golden Templates propias); las cargas etiquetadas con metadatos OpenTofu/Terraform heredados (`managed-by:opentofu`, `terraform`, `iac`) siguen emitiendo advertencias explícitas de deriva antes de permitir mutación directa por API. |
| **`PVE-TOKEN-ECONOMY-01`** | Superficie compacta (`30` tools), `5` perfiles acotados (`PROXMOX_TOOLSET_PROFILE`), paginación estricta (`limit <= 100`), salida dual `content` + `structuredContent` validada por Zod `outputSchema` y cero inflado REST 1:1. |

### Detalles de Aplicación en Runtime

1. **Inventario `0600` con Credenciales Separadas y `fileGuard.ts` Endurecido (`O_NOFOLLOW`):** `PROXMOX_INVENTORY_FILE` exige permisos POSIX `0600` mediante `O_RDONLY | O_NOFOLLOW` + `fstatSync` atómico (`fileGuard.ts` con límite de `10 MiB`, verificación de propietario UID y `dev`/`ino` anti-TOCTOU, admitiendo nombres legítimos que inician con `..` dentro de directorios confinados), rechaza *symlinks* y campos de secretos en texto plano (`token_secret`, `password`, `api_token`) con salida *fail-closed* `6`, resuelve secretos únicamente desde `process.env[token_secret_env]` y exige `PROXMOX_BASELINE_DIR` obligatorio para diffs de drift.
2. **Solo HTTPS, Lista Blanca SSRF IPv6 de 128 Bits, CA Privada y Validación CN/SAN Nativa / TLS 1.3 TOFU:** Rechaza `http://`, credenciales embebidas en URL, caracteres de control, IPv6 *site-local* `fec0::/10` y destinos fuera de `PROXMOX_ALLOWED_CIDRS` mediante conectores `undici` fijados por DNS y filtro canónico IPv6/IPv4 de 128 bits (`ipv6Canonical.ts`, preservando `:443` explícito y cierre limpio `client.close()`); soporta CA privada corporativa opcional vía `tls_ca_file` (`0600`) por destino y `SEMAPHORE_TLS_CA_FILE`; los destinos sin pinning omiten `checkServerIdentity` personalizado para restaurar la validación nativa CN/SAN de Node.js (`CWE-297` cerrado), mientras los destinos pineados (`tls_fingerprint_sha256`) imponen `minVersion: 'TLSv1.2'`, `rejectUnauthorized: true` y huella SHA-256 de 64 hex con `buildConnector` real de `undici` junto a `maxCachedSessions: 0` para que la reanudación de tickets TLS 1.3 nunca vacíe `socket.getPeerCertificate()`.
3. **Circuit Breaker de 3 Fases por Destino:** Aísla nodos PVE/PBS caídos (`CLOSED -> OPEN -> HALF_OPEN`) mediante `TargetClientPool` — disparando estrictamente ante errores de red, timeouts y HTTP `5xx` (nunca `4xx`), permitiendo como máximo una sonda concurrente en `HALF_OPEN` y reportando `CIRCUIT_OPEN` explícitamente como `FAIL_CLOSED` en auditorías CIS.
4. **Redacción Recursiva de Secretos (`SEC-06`):** Redactor lineal O(N) que limpia **`41` subcadenas de claves sensibles + clave exacta `token` + patrones de cadena** incluyendo `PVEAPIToken`, `PBSAPIToken`, `PDMAPIToken`, valores secretos entrecomillados JSON/KV (`"password":"..."`, `api_key="..."`), credenciales userinfo en URL (`://user:pass@`), `PBSAuthCookie`/`PDMAuthCookie`, JWTs desnudos `eyJ...`, `x-auth-token`, `ticket`, parámetros de consulta ampliados (`token`, `ticket`, `api_key`, `apikey`, `secret`, `password`, `access_token`, `auth`), `Bearer`, cookies y bloques `-----BEGIN ... PRIVATE KEY-----` completos o truncados — redactando cuerpos de error **antes** de truncar a `200` caracteres y preservando objetos DAG compartidos sin falsos `"[CIRCULAR]"`.
5. **Solo Lectura por Defecto (`PROXMOX_ALLOW_WRITES=false`) y Triple Bloqueo Uniforme:** Toda mutación exige triple bloqueo explícito (flag global + `allow_writes: true` por destino + alcance RBAC), aplicado de forma uniforme tanto en Streamable HTTP como en stdio (`PROXMOX_STDIO_SCOPES`, por defecto `proxmox:read,proxmox:audit`).
6. **Grounding de Documentación Endurecido y Soporte *Air-Gap*:** Extracción JSON lineal O(N) balanceada sin `eval` (`docsSchemaParser`, `MAX_SCHEMA_DEPTH = 32`, manejo limpio de `<header>`/`&amp;`) para los esquemas `apidoc.js` oficiales de PVE (`486` rutas / `716` métodos) y PBS (`255` rutas / `374` métodos) más capítulos curados de la Admin Guide bajo validación estricta HTTPS `:443` DNS/SSRF, caché positiva `24h` / *cooldown* negativo `5m` con *in-flight coalescing*, respaldo *air-gap* en nodo PVE local (`:8006/pve-docs/api-viewer/apidoc.js`, `source: 'local_node'`) y bloqueo fail-closed bajo `PROXMOX_OFFLINE=true`.

---

## 3. Inicio Rápido (Homelab o Producción Solo Lectura)

=== "Docker Compose (Streamable HTTP)"

    ```bash
    git clone https://github.com/tecno-consultores/mcp-proxmox-rest.git
    cd mcp-proxmox-rest
    cp .env.example .env && chmod 0600 .env
    # Configura PVE_PROD_01_SECRET, PBS_MAIN_SECRET y PROXMOX_HTTP_TOKEN (>= 32 chars)
    mkdir -p config
    docker compose run --rm mcp-proxmox-rest init-inventory > config/proxmox.yaml
    chmod 0600 config/proxmox.yaml
    # Monta ${PROXMOX_CONFIG_HOST_DIR:-./config}:/config:ro y ${PROXMOX_ENV_FILE:-.env} opcional
    # Por defecto usa UID:GID 10001:10001; pasa el UID/GID del host para leer config 0600 local sin chown
    PROXMOX_UID=$(id -u) PROXMOX_GID=$(id -g) docker compose up -d --build
    ```

=== "Cliente MCP (`stdio`)"

    ```json
    {
      "mcpServers": {
        "proxmox-rest": {
          "command": "npx",
          "args": ["-y", "@sinfallas/mcp-proxmox-rest", "serve", "--stdio"],
          "env": {
            "PROXMOX_INVENTORY_FILE": "$HOME/.config/mcp-proxmox-rest/proxmox.yaml",
            "PROXMOX_TOOLSET_PROFILE": "sre-ro",
            "PROXMOX_ALLOW_WRITES": "false"
          }
        }
      }
    }
    ```

!!! warning "Valores Fail-Closed Estrictos y Lista de Migración"
    Al actualizar despliegues existentes verifica ocho comportamientos fail-closed: (1) `serve --http` sin estado permite **exclusivamente `PROXMOX_APPROVAL_MODE=code-only`** (`auto` y `elicitation-required` salen con `EXIT_CONFIG = 2`) e impone validación `Origin` fail-closed (`403 FORBIDDEN_ORIGIN`) frente a `PROXMOX_HTTP_ALLOWED_HOSTS` / `PROXMOX_HTTP_PUBLIC_ORIGIN`; (2) `proxmox_plan_remediation` ahora exige alcance **`proxmox:mutate`** (`PlanStore` v3 con código Base32 de `26` caracteres, vínculo `(domain, principalId)` y bloqueo tras `3` intentos); (3) `proxmox_semaphore_run_template` en `mode="apply"` exige `target_id` explícito con `allow_writes: true`; (4) `proxmox_diff_config` requiere `PROXMOX_BASELINE_DIR` y `PROXMOX_EXPORT_DIR` usa por defecto `$XDG_STATE_HOME/mcp-proxmox-rest/exports`; (5) variables de entorno inválidas (booleanos/puertos/timeouts/IDs) fallan en cerrado con `EXIT_CONFIG = 2`; (6) JWT prioriza `sub` con `iat` numérico y lista blanca estricta `typ`; (7) Docker Compose monta `${PROXMOX_CONFIG_HOST_DIR:-./config}:/config:ro` sobre `node:24-slim@sha256:<DIGEST>` con exención loopback-only en `/healthz`; y (8) `src/index.ts` es estrictamente libre de efectos secundarios al importar (`src/cli.ts` / `src/cli/runner.ts` ejecutan la CLI).

Verifica la preparación del entorno y genera un inventario `0600` sin bloquear (`npx -y @sinfallas/mcp-proxmox-rest` funciona tanto sin argumentos —auto-iniciando stdio sin TTY— como con `serve --stdio` explícito declarado en `packageArguments` de `server.json`, con detección de entrypoint segura ante symlinks mediante `fs.realpathSync`):

```bash
mcp-proxmox-rest init-inventory --output ~/.config/mcp-proxmox-rest/proxmox.yaml
mcp-proxmox-rest doctor --live
mcp-proxmox-rest serve --stdio --check
```

---

## Explora la Documentación de Proxmox MCP

- [Tools, Perfiles y Safe Mode](tools-and-profiles.md) — Catálogo completo de las `30` tools (incluidas `proxmox_export_guest_blueprint`, `proxmox_provision_guest`, `proxmox_search_docs` y `proxmox_get_doc_topic`), `5` perfiles, triple bloqueo de escritura y polling UPID acotado.
- [Auditoría CIS, CVEs, Drift y Migración VMware](cis-cve-and-migration.md) — `30` directivas CIS PVE+PBS, matching CVE offline/NVD, drift firmado Ed25519, blast radius y preparación VMware→Proxmox.
- [Despliegue, Aprovisionamiento y SARIF 2.1.0](deployment-and-semaphore.md) — Contenedor hardened UID `10001`, autenticación HTTP JWT/OIDC con cabeceras OWASP OSHP, flujo directo `proxmox_provision_guest` + `proxmox_export_guest_blueprint` + SSH `myapt`/`.deb` (Semaphore relegado a conector legacy opcional), exportaciones de cumplimiento, `9` subcomandos CLI (`doctor --live` + `docs_reachable`), certificación QA-11X Enterprise y `mcp-proxmox-lab` (`9/9`).

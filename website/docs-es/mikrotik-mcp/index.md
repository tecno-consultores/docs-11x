# MikroTik MCP (`@sinfallas/mcp-mikrotik-rest`)

- **Repositorio:** [`tecno-consultores/mcp-mikrotik-rest`](https://github.com/tecno-consultores/mcp-mikrotik-rest) · **Portal de Producto:** [ops-11x.tecnoconsultores.net/es/mikrotik](https://ops-11x.tecnoconsultores.net/es/mikrotik) · **npmjs:** [`@sinfallas/mcp-mikrotik-rest`](https://www.npmjs.com/package/@sinfallas/mcp-mikrotik-rest) (`Node >= 20.19.0`, MIT) · **Official MCP Registry:** [`io.github.tecno-consultores/mcp-mikrotik-rest`](https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.tecno-consultores/mcp-mikrotik-rest)

Servidor Model Context Protocol (MCP `2025-03-26` + extensiones `2026`) standalone *zero-trust* y gestor CLI de ciclo de vida para flotas **MikroTik RouterOS v7.13+** sobre la API HTTPS REST nativa (`/rest/*`).

- **Cero SSH / Cero Telnet / Cero Base de Datos Externa** — se comunica exclusivamente por HTTPS REST autenticado (`TLS >= 1.2`, *pinning* SHA-256 TOFU de 64 hex opcional y **mTLS** REST RouterOS v7 nativo con cert/key pareados `0600` anti-symlink).
- **30 Herramientas NOC y SecOps (`26` solo lectura por defecto + `4` mutaciones opt-in fail-closed Safe Mode 60s)** en **5 perfiles acotados**, junto a **9/10 prompts SOP** y **5/6 recursos `mikrotik://`** (incluidos 2 widgets HTML/SVG WCAG 2.1 AA con CSP SHA-256).
- **Safe Mode 60s Multipaso (`1..10` Ops), `15` Singletons Curados y 9 Blueprints Tipados** — rollback LIFO automático vía `/system/scheduler` anclado a `/rest/system/clock`, validación previa `/rest/console/inspect`, lista blanca booleana estricta `on-link` para prefijos IPv6 ND y **24** menús destructivos bloqueados permanentemente.

---

## 1. Encaje en el Ecosistema (Cero Solapamiento)

| Dominio | MCP Standalone Zero-Trust | Plano de Control / Ejecutor Pesado |
| :--- | :--- | :--- |
| **Código y SDLC** | `@sinfallas/mcp-qa-11x` (`20` tools) | [`qa-11x-hub`](../qa-11x/repos/qa-11x-hub.md) |
| **IaC y Gates de Despliegue** | [`@sinfallas/mcp-ops-11x`](../mcp/ops-11x-tools.md) (`9` tools) | [`ops-11x`](../ops-11x/index.md) (OpenTofu nube + hosts `.deb` Launchpad) |
| **Flota de Red (MikroTik)** | **`@sinfallas/mcp-mikrotik-rest` (`30` tools, 0 SSH)** | **`RoSGrid`** |
| **Flota Virtualización (Proxmox)** | [`@sinfallas/mcp-proxmox-rest`](../proxmox-mcp/index.md) (`30` tools, 0 SSH) | [`Proxmox VE / PBS`](../proxmox-mcp/index.md) + [`HostGrid`](../hostgrid/index.md) |

---

## 2. Arquitectura de Seguridad Zero-Trust

1. **Inventario `0600` con Credenciales Separadas y Contención de Symlinks/Traversal (`src/security/symlinkGuard.ts`):** `MIKROTIK_INVENTORY_FILE` (YAML/JSON) exige permisos `0600`, rechaza campos `password` en texto claro y **13** flags CLI de secretos (`--password`, `--token`, `--bearer`, `--secret`, `--api-key`, etc.) con salida *fail-closed* `2`, resolviendo credenciales únicamente vía `password_env` / `token_env`. El módulo base `symlinkGuard.ts` (`resolveSafeRootDir`, `resolveCanonicalSymlinkTarget`, `assertSafeTargetPath`, `hasRawTraversalSegment`) unifica la re-base léxica a real en `resolveContainedRealPath`, `saveGoldenSnapshot`, `writeComplianceExportFile`, `initInventory`, `installSkill` y `upgrade` — preservando raíces confiables enlazadas simbólicamente (`$HOME`, `cwd`/`PWD`, `os.tmpdir()`) mientras bloquea segmentos `..` crudos y symlinks ancestros externos en `HttpAuditLogger`; las rutas con enlaces simbólicos de inventario/CA/RBAC/llaves (como montajes Secret/ConfigMap en Kubernetes) exigen `MIKROTIK_ALLOW_SYMLINKS=true` explícito (desacoplado de `MIKROTIK_SKIP_PERMS_CHECK=true`).
2. **Solo HTTPS, mTLS REST Nativo, SSRF con `undici` DNS-Pinned y TLS TOFU:** Impone TLS 1.2+ con fijación por router `tls_fingerprint_sha256` y soporte opcional de certificados cliente mTLS REST RouterOS v7 pareados (`0600` anti-symlink en modos CA, TOFU y CA del sistema; nunca `NODE_TLS_REJECT_UNAUTHORIZED=0`), elimina corchetes IPv6 en TLS SNI (`RFC 6066`), valida reglas SSRF CIDR IPv4/IPv6 (`src/security/ipCidr.ts`) bloqueando prefijos IPv6 de transición/reservados (`::/96`, `64:ff9b:1::/48`, `::ffff:0:0:0/96`, `2002::/16`, `2001::/32`, `fec0::/10`, `100::/64`) y registros DNS no parseables en cerrado, mantiene abierto el agente `undici` DNS-pinned hasta consumir/cancelar el cuerpo (`ssrfGuard.ts`, `otlpExporter.ts`), valida *path traversal* crudo antes de normalizar URLs (`assertAllowedLlmsUrl` / `assertAllowedNvdUrl`) y aplica modo estricto *air-gap* (`MIKROTIK_OFFLINE=true`).
3. **Guardia Solo Lectura de 5 Barreras (`mikrotik_query_readonly`):** Bloquea **41** rutas REST sensibles (añadiendo `ppp/secret`, `radius`, `ip/ipsec/identity`, `ip/hotspot/user`, `interface/wifi/security`, `interface/wireless/security-profiles`), **44** verbos mutantes + **12** prefijos, exige `filters` explícitos en **5** tablas de alta cardinalidad (`ip/route`, `ipv6/route`, `routing/route`, `ip/firewall/connection`, `ipv6/firewall/connection`; `HIGH_CARDINALITY_FILTERS_REQUIRED`), impone paginación guiada `.proplist`/`.query`/`offset` + `next_offset`/`pagination_hint` y agregación en memoria `group_by` Zero-Trust en **13** tablas anti-OOM (incluyendo `ipv6/firewall/connection` e `ipv6/firewall/address-list` con paridad del atributo `'dynamic'` por defecto) y redacta recursivamente patrones sensibles (`pass`/`passwd`, `cak`/`cookie`/`set_cookie`, `camelCase`, Buffer, PEM, cookies, `tcp-md5-key`).
4. **Circuit Breaker por Router y Aislamiento de Desconexiones:** `RouterCircuitBreaker` (`CLOSED -> OPEN -> HALF_OPEN`) aísla routers inalcanzables sin detener el triaje de la flota, aislando `AbortError` estándar (`CLIENT_DISCONNECTED`) sin disparar el *circuit breaker* y preservando códigos HTTP `401`/`403` envueltos.
5. **Safe Mode 60s Desactivado por Defecto (Doble Bloqueo):** Las mutaciones no se registran por defecto (`--read-only`); habilitarlas exige `MIKROTIK_ENABLE_MUTATIONS=true` y `allow_writes: true` por router, más propuestas de un solo uso (TTL 5 min) vinculadas al principal (`PROPOSAL_PRINCIPAL_MISMATCH`), guardia fail-closed `NON_RECONSTRUCTIBLE_DELETE` en filas con atributos de script y rollback LIFO en 60s.

---

## 3. Inicio Rápido (Router Único o Flota Multi-Router)

=== "Cliente MCP (`stdio`, Flota Solo Lectura)"

    ```json
    {
      "mcpServers": {
        "mikrotik-rest": {
          "command": "npx",
          "args": ["-y", "@sinfallas/mcp-mikrotik-rest", "serve", "--read-only"],
          "env": {
            "MIKROTIK_INVENTORY_FILE": "~/.config/mcp-mikrotik-rest/routers.yaml",
            "MIKROTIK_TOOLSET_PROFILE": "full",
            "MIKROTIK_PASS_R1": "<EXAMPLE_REDACTED>"
          }
        }
      }
    }
    ```

=== "Modo Router Único (Variables de Entorno Solo Lectura)"

    ```bash
    # Configura credenciales exclusivamente por variables de entorno (nunca flags CLI)
    export MIKROTIK_HOST="192.168.88.1"
    export MIKROTIK_USERNAME="mcp_ro"
    export MIKROTIK_PASSWORD="<EXAMPLE_REDACTED>"
    # Opcional: huella SHA-256 de 64 hex para certificados RouterOS autofirmados (TOFU)
    export MIKROTIK_TLS_FINGERPRINT_SHA256="<64-hex-sha256>"

    npx -y @sinfallas/mcp-mikrotik-rest doctor
    npx -y @sinfallas/mcp-mikrotik-rest serve --stdio
    ```

=== "Inicialización CLI y Verificación"

    ```bash
    # Generar plantilla de inventario de flota 0600
    npx -y @sinfallas/mcp-mikrotik-rest init-inventory --output ~/.config/mcp-mikrotik-rest/routers.yaml

    # Verificar RouterOS >= 7.13, TLS TOFU y RBAC antes de conectar un IDE
    MIKROTIK_INVENTORY_FILE="$HOME/.config/mcp-mikrotik-rest/routers.yaml" \
      MIKROTIK_PASS_R1="..." npx -y @sinfallas/mcp-mikrotik-rest doctor

    # Instalar configuración MCP (21 clientes) y skill NOC empaquetado (< 20 KB)
    npx -y @sinfallas/mcp-mikrotik-rest mcp-config --client auto --install
    npx -y @sinfallas/mcp-mikrotik-rest install-skill --target auto
    ```

---

## Explora la Documentación de MikroTik MCP

- [Tools, Perfiles y Safe Mode](tools-and-profiles.md) — Catálogo completo de las `30` herramientas, `5` perfiles, `9` blueprints tipados, `9/10` prompts SOP, `5/6` recursos y Safe Mode 60s multipaso.
- [Auditoría CIS, CVEs y Drift](cis-cve-and-drift.md) — Benchmark canónico CIS RouterOS v7 de `36` directivas, inteligencia CVE NIST NVD v2.0, exportación local `0600` SARIF 2.1.0 / RoSGrid Federation Bundle v1 y drift firmado con Ed25519.
- [RouterOS, HTTP y CLI](setup-http-and-cli.md) — Preparación mínimo-privilegio de RouterOS v7 (`7.13–7.23` vs `>= 7.24`), transporte Stateless Streamable HTTP (`POST /mcp`, RBAC/JWT/RFC 9728/OTLP), contenedor local UID `10001` y `9` subcomandos CLI.

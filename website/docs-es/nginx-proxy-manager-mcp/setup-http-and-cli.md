# Configuración de Flota, Streamable HTTP y CLI de 9 Subcomandos

`@sinfallas/mcp-nginx-proxy-manager` funciona como servidor MCP local por `stdio`, servicio Stateless Streamable HTTP endurecido (`POST /mcp`) o herramienta CLI standalone de 9 subcomandos (`Node >= 20.19.0`, MIT).

- **npmjs:** [`@sinfallas/mcp-nginx-proxy-manager`](https://www.npmjs.com/package/@sinfallas/mcp-nginx-proxy-manager)
- **Official MCP Registry:** [`io.github.tecno-consultores/mcp-nginx-proxy-manager`](https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.tecno-consultores/mcp-nginx-proxy-manager)
- **GitHub Releases:** [`tecno-consultores/mcp-nginx-proxy-manager/releases/latest`](https://github.com/tecno-consultores/mcp-nginx-proxy-manager/releases/latest)

---

## 1. Inicio Rápido (`stdio` e Inventario Multi-Instancia `0600`)

=== "Instancia Única (`stdio`, Solo Lectura por Defecto)"

    ```json
    {
      "mcpServers": {
        "nginx-proxy-manager": {
          "command": "npx",
          "args": ["-y", "@sinfallas/mcp-nginx-proxy-manager@latest", "serve", "--stdio"],
          "env": {
            "NPM_URL": "http://127.0.0.1:81",
            "NPM_EMAIL": "mcp-agent@example.com",
            "NPM_PASSWORD": "<from-secret-manager>",
            "NPM_TOOLSET_PROFILE": "sre-ro",
            "NPM_ALLOW_WRITES": "false"
          }
        }
      }
    }
    ```

=== "Inventario Multi-Instancia `0600` (Credenciales Separadas)"

    Genera una plantilla `chmod 0600` (solo referencias `*_env` — cualquier secreto en texto plano dentro del YAML/JSON se rechaza *fail-closed*):

    ```bash
    npx -y @sinfallas/mcp-nginx-proxy-manager init-inventory \
      --output ~/.config/mcp-nginx-proxy-manager/npm-fleet.yaml
    ```

    ```yaml
    # chmod 0600 requerido — almacena únicamente nombres de variables *_env, nunca secretos en claro.
    default_instance: homelab
    instances:
      homelab:
        url: https://npm.example.com
        email: agent@example.com
        password_env: NPM_HOMELAB_PASSWORD
        allow_writes: false
        protected_domains:
          - npm.example.com
    ```

    Verifica configuración, permisos de archivo, sondas `/api` en vivo y grounding documental antes de abrir tu IDE:

    ```bash
    NPM_INVENTORY_FILE=~/.config/mcp-nginx-proxy-manager/npm-fleet.yaml \
      NPM_HOMELAB_PASSWORD="<from-secret-manager>" \
      npx -y @sinfallas/mcp-nginx-proxy-manager doctor --live
    ```

---

## 2. Stateless Streamable HTTP Endurecido (`serve --http`)

`serve --http` escucha en `127.0.0.1:3000` (`POST /mcp`) por defecto y **falla cerrado con código de salida `6`** a menos que se configure al menos un modo de autenticación:

| Control de Seguridad | Configuración y Comportamiento |
| :--- | :--- |
| **Autenticación (Fail-Closed Salida `6`)** | Elige: (1) Bearer estático `MCP_HTTP_TOKEN` (`>= 32` caracteres, comparación en tiempo constante `timingSafeEqual`), (2) YAML RBAC `chmod 0600` en `MCP_RBAC_TOKENS_FILE` con `token_env` y alcances (`npm:read` / `npm:mutate`), o (3) JWT PEM asimétrico local **`ES256`/`RS256`** (`MCP_JWT_PUBLIC_KEY_FILE`, `MCP_JWT_ALG`, `MCP_JWT_ISSUER`, `MCP_JWT_AUDIENCE`). |
| **Metadatos OAuth y Cabeceras** | Expone RFC 9728 `/.well-known/oauth-protected-resource` y emite cabeceras de seguridad OWASP OSHP en cada respuesta. |
| **Listas Host/CIDR y Rate Limits** | Aplica listas blancas `MCP_HTTP_ALLOWED_HOSTS` y `MCP_HTTP_ALLOWED_CIDRS`, rechaza tipos MIME inválidos (`415`) y cuerpos excesivos (`413`), y limita a **`60` lecturas/min** y **`15` mutaciones/min** (`429`). |
| **Salud y Telemetría** | `/healthz` solo privado y `/metrics` Prometheus autenticado (métricas RED + `npm_certificate_expiry_timestamp_seconds`). |
| **Registro de Auditoría Seguro** | Escribe registros NDJSON `0600` resistentes a symlinks (`O_NOFOLLOW`) en `MCP_HTTP_AUDIT_LOG_PATH`. |

```bash
MCP_HTTP_HOST=127.0.0.1 \
MCP_HTTP_PORT=3000 \
MCP_HTTP_TOKEN="$(openssl rand -hex 32)" \
MCP_HTTP_AUDIT_LOG_PATH=~/.config/mcp-nginx-proxy-manager/audit.ndjson \
NPM_INVENTORY_FILE=~/.config/mcp-nginx-proxy-manager/npm-fleet.yaml \
NPM_HOMELAB_PASSWORD="<from-secret-manager>" \
  npx -y @sinfallas/mcp-nginx-proxy-manager serve --http
```

---

## 3. Referencia Completa del CLI (`9` Subcomandos)

| Subcomando | Propósito |
| :--- | :--- |
| `serve [--stdio \| --http] [--host <ip>] [--port <n>] [--check]` | Inicia el servidor MCP en `stdio` o Stateless Streamable HTTP endurecido, o valida configuración (`--check`). |
| `doctor [--live] [--offline]` | Audita configuración, archivos `0600`, guardrails, sondas `/api` opcionales, `docs_reachable` (`true \| false \| 'skipped_offline'`) y verificación npm `update_check` en paralelo con guardia SSRF (`up_to_date \| update_available \| error \| skipped_offline`, fail-soft sin cambiar el código de salida; `--offline` / `NPM_OFFLINE=true` → `skipped_offline`). |
| `init-inventory [--output <ruta>]` | Imprime o crea una plantilla YAML `chmod 0600` de flota con credenciales separadas. |
| `install-skill [--dir <ruta>]` | Imprime o instala el runbook `SKILL.md` de confianza cero (`< 20 KB`). |
| `mcp-config` (`print-config`) | Imprime un bloque JSON listo para pegar en clientes MCP. |
| `export-compliance --output-dir <dir> [--instance <id>] [--offline-baseline]` | Ejecuta la auditoría de `20` controles y genera SARIF 2.1.0 local `0600` + `.sha256`. |
| `upgrade [--cache-only] [--dir <ruta>] [--offline] [--dry-run] [--json] [--help]` | Limpia cachés obsoletas `~/.npm/_npx` con confinamiento anti-symlink, resincroniza opcionalmente `SKILL.md` (`--dir`), emite `update_check`, muestra comandos explícitos (`npx`/`npm`/`pnpm`) y devuelve `reload_notice` para recargar el IDE (cero auto-instalación silenciosa). |
| `uninstall` | Muestra pasos limpios de desinstalación del paquete, inventario y configuración del cliente. |
| `completion [bash\|zsh\|fish]` | Genera scripts de autocompletado para Bash, Zsh o Fish. |

!!! info "Lista Blanca SSRF Externa para `update_check` (`assertAllowedNpmRegistryUrl`)"
    `doctor --live` y `upgrade` restringen la consulta npm en `src/security/ssrfGuard.ts` exclusivamente a `https://registry.npmjs.org/@sinfallas/mcp-nginx-proxy-manager/latest` (`HTTPS :443`, validación DNS de IP pública, tope `<= 64 KiB`, timeout `<= 5000 ms`, `maxRedirects <= 1` validado y errores fail-soft redactados `<= 200` caracteres). Con `--offline` o `NPM_OFFLINE=true` garantiza cero egreso externo (`update_check.status: "skipped_offline"`).

!!! warning "Higiene CLI (`QA-CLI-TTY-01` y Cero Flags de Secretos en Texto Plano)"
    Ejecutar el binario sin argumentos en una TTY interactiva muestra la ayuda y sale con código `0` inmediatamente (anti-cuelgue). Pasar flags de secretos en claro (`--password`, `--secret`, `--token`, `--totp-secret`, `--cf-secret`, `--api-token`) se rechaza *fail-closed* con **código de salida `6`** — utiliza siempre variables de entorno o un gestor de secretos.

Volver a [Visión General NPM MCP](index.md) · [Catálogo MCP (`135` Herramientas)](../mcp/index.md) · [Mapa del Ecosistema y `mcp_config.json`](../integration/ecosystem-map-and-setup.md).

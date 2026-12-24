# Configuración Multi-Cuenta, Streamable HTTP y CLI de 12 Comandos

`@sinfallas/mcp-dockerhub-rest` se ejecuta sobre **stdio** para agentes IA locales o como servidor **Streamable HTTP Stateless** endurecido, respaldado por variables de entorno de cuenta única o un inventario multi-cuenta YAML/JSON con permisos `chmod 0600`.

---

## 1. Configuración Stdio e Inventario Multi-Cuenta `0600`

=== "Cuenta Única (`stdio`, Solo Lectura por Defecto)"

    ```json
    {
      "mcpServers": {
        "dockerhub-rest": {
          "command": "npx",
          "args": ["-y", "@sinfallas/mcp-dockerhub-rest@latest", "serve", "--stdio"],
          "env": {
            "DOCKERHUB_USERNAME": "mi-org-bot",
            "DOCKERHUB_TOKEN": "<pat-u-oat-desde-entorno>",
            "DOCKERHUB_PROFILE": "sre-ro",
            "DOCKERHUB_ALLOW_WRITES": "false"
          }
        }
      }
    }
    ```

=== "Inventario Multi-Cuenta `0600` (Solo `*_env`)"

    Genera un inventario `0600` con credenciales separadas referenciando secretos estrictamente por nombre de variable de entorno (`*_env`, anti-symlink `O_NOFOLLOW` obligatorio):

    ```bash
    npx -y @sinfallas/mcp-dockerhub-rest@latest init-inventory \
      --output ~/.config/mcp-dockerhub-rest/accounts.yaml
    chmod 0600 ~/.config/mcp-dockerhub-rest/accounts.yaml
    ```

    Apunta `DOCKERHUB_INVENTORY_FILE` a `~/.config/mcp-dockerhub-rest/accounts.yaml` con `DOCKERHUB_PROFILE=sre-ro` y `DOCKERHUB_ALLOW_WRITES=false`.

---

## 2. Streamable HTTP Stateless Endurecido (`serve --transport http`)

Lanzar `mcp-dockerhub-rest serve --transport http` **falla en cerrado** si no existe un mecanismo de autenticación configurado:

- **Modos de Autenticación:** Token Bearer estático (`>= 32` caracteres, comparación en tiempo constante), YAML RBAC `0600` mapeando principales a roles/alcances/perfiles o verificación local de JWT PEM `ES256`/`RS256`.
- **Endurecimiento HTTP:** Listas blancas estrictas de `Host` y CIDRs de cliente, 6 cabeceras de seguridad OWASP OSHP, validación pre-parseo `Content-Type` (`415`), límite acotado de payload (`413`), *rate-limit* por cliente (`429`), sonda privada `/healthz`, métricas Prometheus autenticadas `/metrics` y log de auditoría NDJSON persistente `0600`.

---

## 3. Los 12 Subcomandos CLI Orientados a Agentes (`QA-CLI-TTY-01`)

La invocación interactiva sin argumentos imprime ayuda concisa y sale con `0` sin colgarse; los flags con secretos en texto claro fallan en cerrado con **código de salida `6`**. Todos los comandos operativos soportan `--json` y `--quiet-ok` (`<= 512 B` en PASS):

| Subcomando | Propósito |
| :--- | :--- |
| `serve [--stdio \| --transport http]` | Inicia el servidor MCP por stdio o Streamable HTTP Stateless endurecido. |
| `doctor [--offline \| --live] [--json]` | Valida versión de Node (`>= 20.19.0`), permisos `0600` del inventario, variables de entorno y conectividad viva opcional con Hub/OCI. |
| `init-inventory [--output ruta]` | Escribe una plantilla de inventario multi-cuenta `0600` (solo referencias `*_env`). |
| `install-skill [--dry-run] [--dir ruta]` | Instala el `SKILL.md` empaquetado de operador en los directorios de skills de los IDEs detectados. |
| `mcp-config` | Emite un bloque JSON `mcpServers` listo para copiar. |
| `export-compliance --output-dir <dir>` | Exporta el reporte de postura SARIF 2.1.0 `0600` redactado (`SEC-06`) + sidecar `.sha256`. |
| `repo` | Inspecciona o gestiona repositorios de Docker Hub (listado, detalle, metadatos y privacidad). |
| `tag` | Lista, inspecciona, compara manifiestos OCI o verifica tags `OPS-IMG-SYNTHETIC-DIGEST` + `N-1`. |
| `prune` | Genera o inspecciona planes Safe Mode de poda por política (`keep_last >= 2`, `D1`–`D3`, `D8`). |
| `audit` | Ejecuta auditorías de postura `HUB-SEC-001..016` y diffs de drift del namespace (`0600`). |
| `upgrade` | Muestra guía determinista de actualización y comprobación de caché sin mutar workspaces. |
| `completion [bash\|zsh\|fish]` | Emite scripts de autocompletado para shell. |

Volver a [Visión General Docker Hub MCP](index.md) · [Catálogo MCP (`173` Herramientas)](../mcp/index.md) · [Mapa del Ecosistema y `mcp_config.json`](../integration/ecosystem-map-and-setup.md).

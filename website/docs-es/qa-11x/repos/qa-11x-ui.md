# `qa-11x-ui` — Estudio Visual MCP `SEP-1865` Solo Lectura

- **Repositorio:** [`tecno-consultores/qa-11x-ui`](https://github.com/tecno-consultores/qa-11x-ui)
- **Paquete:** [`@sinfallas/qa-11x-ui`](https://www.npmjs.com/package/@sinfallas/qa-11x-ui) · MCP Registry: `io.github.tecno-consultores/qa-11x-ui` · Node.js `>= 24.0.0` (`pnpm >= 12.0.0` para contribuidores) · Licencia MIT

---

## Arquitectura y Diseño Sin Sobrecarga LLM

`qa-11x-ui` es una **MCP App SEP-1865 estrictamente de solo lectura** compilada en un **archivo HTML único `< 2 MiB`** (`2,097,152` bytes, Vue 3.5 + Vite 6 + `vite-plugin-singlefile`, bilingüe EN/ES, Dark/Light WCAG 2.1 AA) que ofrece 4 vistas interactivas dentro de Antigravity, VS Code y hosts MCP Apps:
1. **Compuertas y Flight Recorder:** `.qa-11x.json`, `certify_state.json` (`BREAKER-42`), `session_checkpoint.json`, `ACTIVE_TASK.md`, `pr_verdict_attestation.json`, `.cosign.bundle`, `ci_gate_result.json` y `mutation_summary.json`.
2. **Explorador AST Blast-Radius:** Clústeres paginados de `graphify-out/graph.json` (`max_nodes <= 250`, `hop_depth <= 4`), ciclos SCC Tarjan y violaciones de `.agents/boundaries.json`.
3. **Forense de Sesiones:** 5 dimensiones forenses, línea de tiempo de skills y estadísticas de tokens desde `.agents/.cache/forensics/case.json`.
4. **SARIF e Higiene de Gobernanza:** Conteos SARIF `R6` en 4 niveles, renderizado accesible nativo de `codeFlows`/`threadFlows` saneados sin código fuente (`SarifPanel.vue`, `sarifReader.ts`) con `<details>`/`<summary>` + `<ol>` y etiquetas EN/ES (`0` violaciones Axe WCAG 2.1 AA), inventario `qa-11x-ignore` (límite 400 archivos) y desglose `sarif-baseline.json` (Activo/Base/Expirado/Prohibido).

## Superficie Congelada SEP-1865 (`schemas/sep1865-server-contract.v1.schema.json`)

- **Recurso UI:** `ui://qa-11x/studio.html` (`text/html;profile=mcp-app`, arrays CSP vacíos `connectDomains/resourceDomains/frameDomains: []`).
- **Herramientas visibles al modelo (estrictamente `1`):** `open_qa11x_studio({ workspace_path?, initial_tab?: "gates"|"ast"|"forensics"|"sarif" })` — cero sobrecarga de contexto.
- **Herramientas solo-App (estrictamente `5`, `_meta.ui.visibility: ["app"]`):** `app_list_workspaces`, `app_load_workspace_state`, `app_load_ast_graph`, `app_load_session_forensics`, `app_load_sarif_summary`.

## Seguridad y CLI

- **Cero Escrituras y `O_NOFOLLOW`:** Impone confinamiento `QA11X_WORKSPACE_ROOTS` (`SEC-PATH-01`), ruta confinada `QA11X_UI_APP_HTML`, `O_RDONLY | O_NOFOLLOW`, tope de lectura `<= 10 MiB`, `MAX_JSON_DEPTH = 128`, rechazo estricto de claves JSON duplicadas, filtrado anti-prototype-pollution y redacción `SEC-06` (incl. valores JSON/KV entrecomillados) + `SEC-17`.
- **Compuerta de Higiene UI y Endurecimiento:** CSP SHA-256 estricto (hashes `closeBundle` reemplazando `'unsafe-inline'`), `0` `v-html`/`.innerHTML`, `0` recursos externos (`<script>`/`<link>`/`<img>`/`fetch(`), `connect-src 'none'`, endurecimiento de `preview-ui.sh` (symlinks/OSHP/`--read-only`), verificación SHA-256 real sobre sidecars `.cosign.bundle` (`C-02`), reglas de secretos no-baselinables y precedencia `R6` (`C-03`), saneamiento `NFKC`/caracteres invisibles (`SEC-17`), bundle de archivo único `< 2 MiB`, E2E Playwright+Axe en 3 viewports (`375/768/1440px`) + prueba viva SEP-1865 host-iframe en `127.0.0.1`, `lighthouserc.cjs`, `.agents/boundaries.json`, `graph.fixture.json` solo en `/tmp`, Stryker L08 (`MSI >= 80%`) y laboratorio offline `QA-LAB-11X-STD` de `5` escenarios.

### Detección de Actualizaciones (`doctor --live`) y Purga Segura `_npx` (`upgrade`)

El servidor MCP `stdio` y el bundle `ui://qa-11x/studio.html` permanecen **100% offline** sin tráfico de red saliente (preservando el contrato congelado `SEP-1865`: `1` herramienta visible al modelo, `5` cargadores solo-App y `_meta.ui.csp` vacío). Las personas operadoras pueden verificar disponibilidad local, consultar actualizaciones en npm o purgar cachés `npx` obsoletas explícitamente por CLI:

```bash
# Verificación local offline (por defecto: valida studio.html < 2 MiB y allowed_roots; cero llamadas de red/DNS)
qa-11x-ui doctor --json

# Comprobación opt-in anti-SSRF en npm (respeta --offline y QA_OFFLINE=1)
qa-11x-ui doctor --live

# Previsualizar o purgar de forma segura entradas ~/.npm/_npx de @sinfallas/qa-11x-ui (cero subprocesos)
qa-11x-ui upgrade --dry-run --json
qa-11x-ui upgrade
```

- **Guardas anti-SSRF (`doctor --live`):** Lista blanca exclusiva `GET https://registry.npmjs.org/@sinfallas/qa-11x-ui/latest` (`:443`) vía `assertAllowedNpmRegistryUrl` / `safeNpmRegistryFetch`, imponiendo validación DNS IPv4/IPv6 de IP pública (bloqueando RFC1918, loopback, link-local/IMDS, CGNAT, ULA, documentación, multicast, Teredo, 6to4, NAT64 e IPv6 con IPv4 embebida/mapeada) + conexión TLS fijada por IP con SNI, límite streaming `<= 64 KiB`, timeout `<= 5000 ms`, `maxRedirects <= 1` en lista blanca eliminando cabeceras sensibles, parseo JSON sin claves duplicadas, comparación SemVer numérica estricta `major.minor.patch`, degradación fail-open redactada (`<= 200` caracteres) y `upgrade_command: "npx -y @sinfallas/qa-11x-ui@latest upgrade"` cuando hay nueva versión.
- **Actualización segura (`upgrade`):** Nunca ejecuta subprocesos `npm`/`pnpm`/Docker ni escribe en workspaces observados; rechaza symlinks que escapen de `~/.npm/_npx` (`SEC-PATH-01`), purga únicamente entradas verificadas de `@sinfallas/qa-11x-ui` y recuerda recargar el servidor MCP en el IDE (o actualizar desde el gestor de plugins si se usa `.antigravity-plugin`).
- **Códigos de Salida CLI Deterministas:** `0` éxito/ayuda/versión, `1` fallo de ejecución/salud/seguridad, `2` subcomando u opción desconocida.

## Métodos de Instalación (Elige Uno)

`qa-11x-ui` requiere **Node.js `>= 24.0.0`** (cero Docker necesario en ejecución) y admite dos métodos de instalación según priorices **arranque offline y estabilidad** o **portabilidad sin instalación previa**:

| Método | Ideal para | Ventajas | Contrapartida |
| :--- | :--- | :--- | :--- |
| **Método 1 — Instalación Local Aislada (`node` directo)** *(Recomendado para uso diario)* | Uso diario en workstation, entornos offline/air-gapped, plugins de Antigravity | Arranque instantáneo, 100 % offline, versión fijada, evita sobrecarga/cachés duplicados de `npx`, aislado de `make clean` del repo | Re-ejecutar `npm install` en `~/.local/lib/qa-11x-ui` al actualizar |
| **Método 2 — Sin Instalación vía `npx`** | Pruebas rápidas, equipos limpios, plantillas compartidas de equipo | Cero instalación previa; idéntico entre sistemas operativos | Arranque en frío más lento; requiere red/caché npm la primera vez |

!!! info "Precedencia de Raíces de Workspace (`SEC-PATH-01`)"
    `QA11X_WORKSPACE_ROOTS` (o `--roots <dir1:dir2>`) habilita la inspección solo-lectura de **cualquier repositorio contenido dentro de esas carpetas raíz** y **tiene prioridad sobre `--workspace`**. Usa `QA11X_WORKSPACE_ROOTS` en estaciones multi-repo, o pasa únicamente `--workspace /ruta/al/repo` para confinar el servidor a un solo repositorio.

=== "Método 1 — Instalación Local Aislada (Recomendado)"

    Instala el paquete fijado una sola vez en un prefijo aislado del usuario (mantiene tu servidor MCP desacoplado de cualquier clon de desarrollo):

    ```bash
    mkdir -p "$HOME/.local/lib/qa-11x-ui"
    npm --prefix "$HOME/.local/lib/qa-11x-ui" install --no-save @sinfallas/qa-11x-ui@latest
    ```

    Punto de entrada a usar en la configuración de tu agente:

    - **Command:** `node` *(o ruta absoluta como `$HOME/.local/bin/node`)*
    - **Args:** `["$HOME/.local/lib/qa-11x-ui/node_modules/@sinfallas/qa-11x-ui/dist/server/index.js", "--stdio"]`

    *(Los contribuidores que desarrollen el propio `qa-11x-ui` pueden ejecutar `make build` y apuntar directamente a `<repo>/dist/server/index.js`.)*

=== "Método 2 — Sin Instalación vía `npx` (Fijado)"

    Sin pasos previos — invoca el paquete fijado directamente desde la configuración MCP de tu agente:

    - **Command:** `npx`
    - **Args:** `["-y", "@sinfallas/qa-11x-ui@latest", "--stdio"]`

    Verificación rápida por CLI (modo stdio no-TTY o verificación de versión):

    ```bash
    # Verificar versión / ayuda CLI (en TTY sin --stdio sale 0 bajo QA-CLI-TTY-01)
    npx -y @sinfallas/qa-11x-ui@latest --version

    # Ejecutar servidor stdio confinado a un workspace o a varias carpetas raíz
    npx -y @sinfallas/qa-11x-ui@latest --stdio --workspace /ruta/al/repo
    npx -y @sinfallas/qa-11x-ui@latest --stdio --roots /ruta/workspaces:/ruta/otros-repos
    ```

---

## Configuración en los Principales Agentes e IDEs de IA

!!! tip "Renderizado Visual SEP-1865 vs. Resumen de Texto"
    Los hosts MCP que implementan la extensión **MCP Apps (`SEP-1865`)** (como **Antigravity**, **VS Code** y clientes de escritorio compatibles con SEP-1865) renderizan el estudio interactivo de 4 pestañas (`ui://qa-11x/studio.html`) e invocan las 5 herramientas solo-App (`app_*`) directamente desde la interfaz con cero consumo de tokens del LLM. Los hosts MCP puramente CLI que aún no renderizan recursos HTML `ui://` (como **Codex CLI**, **Gemini CLI** o **Claude Code** en terminal) igualmente se conectan sin errores por stdio y reciben el resumen estructurado de postura devuelto por `open_qa11x_studio`.

Cada fragmento inferior muestra la ruta local aislada con `node` (Método 1) o el comando `npx` fijado (Método 2); intercámbialos según el método que prefieras en tu cliente:

=== "Antigravity"

    **Opción 1A — Plugin Nativo (`~/.gemini/config/plugins/qa-11x-ui/`, recomendado):** conserva los `suggestedPrompts` empaquetados y permite activar/desactivar el estudio desde el gestor de plugins de Antigravity manteniendo limpio `~/.gemini/config/mcp_config.json`.

    ```bash
    mkdir -p "$HOME/.gemini/config/plugins/qa-11x-ui"
    cp "$HOME/.local/lib/qa-11x-ui/node_modules/@sinfallas/qa-11x-ui/.antigravity-plugin/plugin.json" \
       "$HOME/.gemini/config/plugins/qa-11x-ui/plugin.json"
    ```

    Crea `~/.gemini/config/plugins/qa-11x-ui/mcp_config.json` (o añade el bloque a `~/.gemini/config/mcp_config.json` — fallback `~/.gemini/antigravity/mcp_config.json`):

    ```json
    {
      "mcpServers": {
        "qa-11x-ui": {
          "command": "node",
          "args": [
            "/ruta/a/home/.local/lib/qa-11x-ui/node_modules/@sinfallas/qa-11x-ui/dist/server/index.js",
            "--stdio"
          ],
          "env": {
            "QA11X_WORKSPACE_ROOTS": "/ruta/a/workspaces"
          }
        }
      }
    }
    ```

    *(Para el Método 2 `npx`, sustituye `"command"` por `"npx"` y `"args"` por `["-y", "@sinfallas/qa-11x-ui@latest", "--stdio"]`.)*

=== "VS Code (Copilot)"

    Añádelo en `.vscode/mcp.json` del workspace o en el `mcp.json` de usuario (`~/.config/Code/User/mcp.json` en Linux, `~/Library/Application Support/Code/User/mcp.json` en macOS, `%APPDATA%\Code\User\mcp.json` en Windows) — observa que VS Code usa la clave raíz `"servers"`:

    ```json
    {
      "servers": {
        "qa-11x-ui": {
          "type": "stdio",
          "command": "npx",
          "args": ["-y", "@sinfallas/qa-11x-ui@latest", "--stdio"],
          "env": {
            "QA11X_WORKSPACE_ROOTS": "${workspaceFolder}"
          }
        }
      }
    }
    ```

    *(Para el Método 1 local, cambia `"command"`/`"args"` a `"node"` + `["/ruta/a/home/.local/lib/qa-11x-ui/node_modules/@sinfallas/qa-11x-ui/dist/server/index.js", "--stdio"]`.)*

=== "Claude Code y Desktop"

    **Claude Code (comando CLI directo, escribe en `~/.claude.json`):**

    ```bash
    # Método 1 (node local offline)
    claude mcp add -s user qa-11x-ui \
      -e QA11X_WORKSPACE_ROOTS="/ruta/a/workspaces" -- \
      node "$HOME/.local/lib/qa-11x-ui/node_modules/@sinfallas/qa-11x-ui/dist/server/index.js" --stdio

    # Método 2 (npx fijado)
    claude mcp add -s user qa-11x-ui \
      -e QA11X_WORKSPACE_ROOTS="/ruta/a/workspaces" -- \
      npx -y @sinfallas/qa-11x-ui@latest --stdio
    ```

    **Claude Desktop** (`~/.config/Claude/claude_desktop_config.json` en Linux, `~/Library/Application Support/Claude/claude_desktop_config.json` en macOS, `%APPDATA%\Claude\claude_desktop_config.json` en Windows):

    ```json
    {
      "mcpServers": {
        "qa-11x-ui": {
          "command": "npx",
          "args": ["-y", "@sinfallas/qa-11x-ui@latest", "--stdio"],
          "env": {
            "QA11X_WORKSPACE_ROOTS": "/ruta/a/workspaces"
          }
        }
      }
    }
    ```

=== "Cursor y Windsurf"

    - **Cursor:** `~/.cursor/mcp.json` (global) o `.cursor/mcp.json` (proyecto)
    - **Windsurf:** `~/.codeium/windsurf/mcp_config.json`

    ```json
    {
      "mcpServers": {
        "qa-11x-ui": {
          "command": "npx",
          "args": ["-y", "@sinfallas/qa-11x-ui@latest", "--stdio"],
          "env": {
            "QA11X_WORKSPACE_ROOTS": "/ruta/a/workspaces"
          }
        }
      }
    }
    ```

    *(Para el Método 1 local offline, cambia `"command"`/`"args"` a `"node"` y la ruta instalada de `dist/server/index.js`.)*

=== "Codex CLI y Gemini CLI"

    **OpenAI Codex CLI** (`~/.codex/config.toml`):

    ```toml
    [mcp_servers.qa-11x-ui]
    command = "npx"
    args = ["-y", "@sinfallas/qa-11x-ui@latest", "--stdio"]

    [mcp_servers.qa-11x-ui.env]
    QA11X_WORKSPACE_ROOTS = "/ruta/a/workspaces"
    ```

    **Gemini CLI** (`~/.gemini/settings.json` o asistente CLI):

    ```bash
    # Método 2 (npx fijado) — o sustituye por `node <ruta>/dist/server/index.js --stdio` para Método 1
    gemini mcp add -e QA11X_WORKSPACE_ROOTS="/ruta/a/workspaces" \
      qa-11x-ui npx -y @sinfallas/qa-11x-ui@latest --stdio
    ```

=== "OpenCode, Cline, Roo Code y Zed"

    **OpenCode** (`~/.config/opencode/opencode.json`):

    ```json
    {
      "$schema": "https://opencode.ai/config.json",
      "mcp": {
        "qa-11x-ui": {
          "type": "local",
          "command": ["npx", "-y", "@sinfallas/qa-11x-ui@latest", "--stdio"],
          "environment": {
            "QA11X_WORKSPACE_ROOTS": "/ruta/a/workspaces"
          },
          "enabled": true
        }
      }
    }
    ```

    **Cline / Roo Code** (`cline_mcp_settings.json` / `mcp_settings.json`) utilizan el esquema estándar `"mcpServers"` mostrado en *Cursor y Windsurf*.

    **Zed Editor** (`~/.config/zed/settings.json`) utiliza `"context_servers"`:

    ```json
    {
      "context_servers": {
        "qa-11x-ui": {
          "command": "npx",
          "args": ["-y", "@sinfallas/qa-11x-ui@latest", "--stdio"],
          "env": {
            "QA11X_WORKSPACE_ROOTS": "/ruta/a/workspaces"
          }
        }
      }
    }
    ```

---

## Cómo Abrir el Estudio y Vista Previa Standalone

Una vez configurado, recarga los servidores MCP en tu IDE y pídelo en lenguaje natural en el chat (ej. *"Abre QA-11X Studio en la pestaña SARIF para `/ruta/al/repo`"*), lo que invoca la única herramienta visible al modelo:

```json
open_qa11x_studio({ "workspace_path": "/ruta/al/repo", "initial_tab": "gates" })
```

Para previsualizar el bundle HTML compilado en el navegador fuera de un host MCP (dentro de Docker no-root Rule Zero con guardia `< 2 MiB`):

```bash
./scripts/preview-ui.sh --check --json
PREVIEW_PORT=4173 ./scripts/preview-ui.sh
```

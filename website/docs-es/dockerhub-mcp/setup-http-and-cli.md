# Configuración Multi-Cuenta, Streamable HTTP y CLI de 13 Comandos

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

- **Modos de Autenticación y Compuerta `dockerhub:read`:** Token Bearer estático (`>= 32` caracteres, comparación en tiempo constante), YAML RBAC `0600` mapeando principales a roles/alcances/perfiles (con validación estricta de `scopes` como arreglo/cadena) o verificación local de JWT PEM `ES256`/`RS256` con exigencia de claim `nbf`. `POST /mcp` exige el alcance `dockerhub:read`, rechazando con `403 Forbidden` a principales solo-métricas (`dockerhub:metrics`) o sin alcances.
- **Endurecimiento HTTP y Bundles Persistentes de Cuenta:** Listas blancas estrictas de `Host` y CIDRs reales IPv4/IPv6 (`ipRange.ts`), rechazo HTTP `400 Bad Request` de arreglos batch JSON-RPC en `POST /mcp`, 6 cabeceras de seguridad OWASP OSHP, validación pre-parseo `Content-Type` (`415`), límite acotado de payload (`413`), *rate-limit* por cliente (`429`), sonda privada `/healthz`, métricas Prometheus autenticadas `/metrics`, log de auditoría NDJSON persistente `0600` y bundles persistentes a nivel servidor que conservan tokens JWT *single-flight*, medidores `/metrics` de cuotas y estado de *circuit breaker* entre peticiones.
- **Confinamiento Obligatorio `DOCKERHUB_DATA_DIR` (`pathConfinement.ts`):** Toda entrada/salida local de archivos sobre HTTP (`hub_export_compliance_sarif`, `hub_diff_namespace_state`, llaves Ed25519 y `baseline_file`) queda estrictamente confinada dentro de `DOCKERHUB_DATA_DIR`. Las peticiones fallan en cerrado con `GUARDRAIL_BLOCKED` si `DOCKERHUB_DATA_DIR` no está definida o si una ruta intenta escapar vía `..` o enlaces simbólicos; las escrituras locales exigen además alcance RBAC `dockerhub:mutate` o `dockerhub:admin`.

---

## 3. Los 13 Subcomandos CLI Orientados a Agentes (`QA-CLI-TTY-01`)

La invocación interactiva sin argumentos imprime ayuda concisa y sale con `0` sin colgarse (mientras `serve` sobre tuberías stdio no-TTY funciona sin `--stdio` explícito); la ejecución mediante binarios symlink se resuelve con `fs.realpathSync`; los flags con secretos en texto claro fallan en cerrado con **código de salida `6`**. Todos los comandos operativos soportan `--json` y `--quiet-ok` (`<= 512 B` en PASS):

| Subcomando | Propósito |
| :--- | :--- |
| `serve [--stdio \| --transport http]` | Inicia el servidor MCP por stdio (TTY o pipe no-TTY) o Streamable HTTP Stateless endurecido. |
| `doctor [--offline \| --live] [--json]` | Valida versión de Node (`>= 20.19.0`), permisos `0600` del inventario, variables de entorno y conectividad viva opcional con Hub/OCI. |
| `init-inventory [--output ruta]` | Escribe una plantilla de inventario multi-cuenta `0600` (solo referencias `*_env`). |
| `install-skill [--dry-run] [--dir ruta]` | Instala el `SKILL.md` empaquetado de operador en los directorios de skills de los IDEs detectados. |
| `mcp-config` | Emite un bloque JSON `mcpServers` listo para copiar. |
| `export-compliance --output-dir <dir>` | Exporta el reporte de postura SARIF 2.1.0 `0600` redactado (`SEC-06`) + sidecar `.sha256` portable por nombre base (admitiendo `baseline_file` y `ed25519_public_key_file` para evaluar la deriva `HUB-SEC-016`). |
| `repo` | Inspecciona o gestiona repositorios de Docker Hub (listado, detalle, metadatos y privacidad). |
| `tag` | Lista, inspecciona, compara manifiestos OCI, compara attestations SBOM/DSSE OCI 1.1 (`tag sbom-diff`) o verifica tags `OPS-IMG-SYNTHETIC-DIGEST` + `N-1`. |
| `prune` | Genera o inspecciona planes Safe Mode de poda por política (`keep_last >= 2`, `D1`–`D3`, `D8`). |
| `plan execute <archivo-plan>` | Ejecuta un plan Safe Mode HMAC-SHA256 portable entre procesos CLI independientes usando `DOCKERHUB_PLAN_SIGNING_SECRET` y el diario anti-replay `0600` (`DOCKERHUB_PLAN_JOURNAL_FILE`). |
| `audit` | Ejecuta auditorías de postura `HUB-SEC-001..016` y diffs de drift del namespace (`0600`); `audit --sarif` reenvía `baseline_file` / `ed25519_public_key_file` y sale con `5` cuando `summary.fail > 0`. |
| `upgrade` | Muestra guía determinista de actualización y comprobación de caché sin mutar workspaces. |
| `completion [bash\|zsh\|fish]` | Emite scripts de autocompletado para shell. |

!!! warning "Valores Estrictos de Endurecimiento (Lista Operativa)"
    Quienes automaticen `mcp-dockerhub-rest` deben considerar seis comportamientos fail-closed: (1) la E/S de archivos sobre Streamable HTTP exige `DOCKERHUB_DATA_DIR` (y `dockerhub:mutate`/`dockerhub:admin` para escrituras); (2) `POST /mcp` rechaza arreglos batch JSON-RPC con HTTP `400`; (3) `hub_delete_tag_plan` sobre un solo tag lanza `GUARDRAIL_BLOCKED` (salida `6`) en tags protegidos por `D2`/`D3`; (4) `HUB-SEC-016` verifica un `baseline_file` con hash/firma (reenviado en `hub_export_compliance_sarif`, `audit --sarif` y `export-compliance`) en lugar de aceptar un booleano `drift_detected`; (5) `audit --sarif` termina con código `5` cuando `summary.fail > 0`; y (6) `POST /mcp` exige `dockerhub:read`, devolviendo `403 Forbidden` a principales solo-métricas (`dockerhub:metrics`) o sin alcances RBAC.

Volver a [Visión General Docker Hub MCP](index.md) · [Catálogo MCP (`177` Herramientas)](../mcp/index.md) · [Mapa del Ecosistema y `mcp_config.json`](../integration/ecosystem-map-and-setup.md).

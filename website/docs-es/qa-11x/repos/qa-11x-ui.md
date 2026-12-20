# `qa-11x-ui` — Estudio Visual MCP `SEP-1865` Solo Lectura

- **Repositorio:** [`tecno-consultores/qa-11x-ui`](https://github.com/tecno-consultores/qa-11x-ui)
- **Paquete:** `@sinfallas/qa-11x-ui` **`v1.1.1`** · MCP Registry: `io.github.tecno-consultores/qa-11x-ui` · Node.js `>= 24.0.0` (`pnpm >= 12.0.0` para contribuidores) · Licencia MIT

---

## Arquitectura y Diseño Sin Sobrecarga LLM

`qa-11x-ui` es una **MCP App SEP-1865 estrictamente de solo lectura** compilada en un **archivo HTML único `< 2 MiB`** (`2,097,152` bytes, Vue 3.5 + Vite 6 + `vite-plugin-singlefile`, bilingüe EN/ES, Dark/Light WCAG 2.1 AA) que ofrece 4 vistas interactivas dentro de Antigravity, VS Code y hosts MCP Apps:
1. **Compuertas y Flight Recorder:** `.qa-11x.json`, `certify_state.json` (`BREAKER-42`), `session_checkpoint.json`, `ACTIVE_TASK.md`, `pr_verdict_attestation.json`, `.cosign.bundle`, `ci_gate_result.json` y `mutation_summary.json`.
2. **Explorador AST Blast-Radius:** Clústeres paginados de `graphify-out/graph.json` (`max_nodes <= 250`, `hop_depth <= 4`), ciclos SCC Tarjan y violaciones de `.agents/boundaries.json`.
3. **Forense de Sesiones:** 5 dimensiones forenses, línea de tiempo de skills y estadísticas de tokens desde `.agents/.cache/forensics/case.json`.
4. **SARIF e Higiene de Gobernanza:** Conteos SARIF `R6` en 4 niveles, inventario `qa-11x-ignore` (límite 400 archivos) y desglose `sarif-baseline.json` (Activo/Base/Expirado/Prohibido).

## Superficie Congelada SEP-1865 (`schemas/sep1865-server-contract.v1.schema.json`)

- **Recurso UI:** `ui://qa-11x/studio.html` (`text/html;profile=mcp-app`, arrays CSP vacíos `connectDomains/resourceDomains/frameDomains: []`).
- **Herramientas visibles al modelo (estrictamente `1`):** `open_qa11x_studio({ workspace_path?, initial_tab?: "gates"|"ast"|"forensics"|"sarif" })` — cero sobrecarga de contexto.
- **Herramientas solo-App (estrictamente `5`, `_meta.ui.visibility: ["app"]`):** `app_list_workspaces`, `app_load_workspace_state`, `app_load_ast_graph`, `app_load_session_forensics`, `app_load_sarif_summary`.

## Seguridad y CLI

- **Cero Escrituras y `O_NOFOLLOW`:** Impone confinamiento `QA11X_WORKSPACE_ROOTS` (`SEC-PATH-01`), `O_RDONLY | O_NOFOLLOW`, tope de lectura `<= 10 MiB`, rechazo estricto de claves JSON duplicadas, filtrado anti-prototype-pollution y redacción `SEC-06`/`SEC-17`.
- **Compuerta de Higiene UI y Endurecimiento Wave 5.5:** `0` `v-html`/`.innerHTML`, `0` recursos externos (`<script>`/`<link>`/`<img>`/`fetch(`), `connect-src 'none'`, verificación SHA-256 real sobre sidecars `.cosign.bundle` desacoplados (`C-02`), reglas de secretos no-baselinables y precedencia `R6` (`C-03`), saneamiento `NFKC`/caracteres invisibles (`SEC-17`), bundle de archivo único **`593.10 kB < 2 MiB`** y Stryker L08 **`MSI=84.45%`**.

```bash
# Ejecutar como servidor MCP stdio (soporta --workspace, --roots, --app-html <archivo>, -v|--version; en TTY sale 0 bajo QA-CLI-TTY-01)
npx -y @sinfallas/qa-11x-ui@latest --stdio --workspace /ruta/repo --roots /ruta/workspaces

# Previsualizar dist/app/studio.html compilado localmente en 127.0.0.1:4173 dentro de Docker no-root (guardia < 2 MiB)
./scripts/preview-ui.sh --check --json
PREVIEW_PORT=4173 ./scripts/preview-ui.sh
```

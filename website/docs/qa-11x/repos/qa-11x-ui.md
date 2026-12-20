# `qa-11x-ui` — Read-Only `SEP-1865` MCP Visual Studio

- **Repository:** [`tecno-consultores/qa-11x-ui`](https://github.com/tecno-consultores/qa-11x-ui)
- **Package:** `@sinfallas/qa-11x-ui` **`v1.1.1`** · MCP Registry: `io.github.tecno-consultores/qa-11x-ui` · Node.js `>= 24.0.0` (`pnpm >= 12.0.0` for contributors) · MIT License

---

## Architecture & Zero-LLM-Bloat Design

`qa-11x-ui` is a strictly read-only **SEP-1865 MCP App** bundled as a **single-file HTML studio `< 2 MiB`** (`2,097,152` bytes, Vue 3.5 + Vite 6 + `vite-plugin-singlefile`, bilingual EN/ES, Dark/Light WCAG 2.1 AA) rendering 4 interactive tabs directly inside Antigravity, VS Code, and MCP Apps hosts:
1. **Gates & Flight Recorder:** `.qa-11x.json`, `certify_state.json` (`BREAKER-42`), `session_checkpoint.json`, `ACTIVE_TASK.md`, `pr_verdict_attestation.json`, `.cosign.bundle`, `ci_gate_result.json`, and `mutation_summary.json`.
2. **AST Blast-Radius Explorer:** Paginated `graphify-out/graph.json` clusters (`max_nodes <= 250`, `hop_depth <= 4`), Tarjan SCC cycles, and `.agents/boundaries.json` violations.
3. **Session Forensics:** 5 forensic dimensions, skill timeline, and token stats from `.agents/.cache/forensics/case.json`.
4. **SARIF & Governance Hygiene:** `R6` 4-level SARIF counts, `qa-11x-ignore` inventory (400-file cap), and `sarif-baseline.json` Active/Baselined/Expired/Forbidden breakdown.

## Frozen SEP-1865 Tool Surface (`schemas/sep1865-server-contract.v1.schema.json`)

- **UI Resource:** `ui://qa-11x/studio.html` (`text/html;profile=mcp-app`, empty CSP arrays `connectDomains/resourceDomains/frameDomains: []`).
- **Model-Visible Tools (strictly `1`):** `open_qa11x_studio({ workspace_path?, initial_tab?: "gates"|"ast"|"forensics"|"sarif" })` — zero context bloat for LLMs.
- **App-Only Tools (strictly `5`, `_meta.ui.visibility: ["app"]`):** `app_list_workspaces`, `app_load_workspace_state`, `app_load_ast_graph`, `app_load_session_forensics`, `app_load_sarif_summary`.

## Security & CLI

- **Zero Writes & `O_NOFOLLOW`:** Enforces `QA11X_WORKSPACE_ROOTS` containment (`SEC-PATH-01`), `O_RDONLY | O_NOFOLLOW`, `<= 10 MiB` file read cap, strict duplicate JSON key rejection, prototype-pollution filtering, and `SEC-06`/`SEC-17` redaction.
- **UI Hygiene Gate & Wave 5.5 Hardening:** `0` `v-html`/`.innerHTML`, `0` external `<script>`/`<link>`/`<img>`/`fetch(`, `connect-src 'none'`, real SHA-256 verification on detached `.cosign.bundle` sidecars (`C-02`), non-baselinable secret rules & `R6` precedence (`C-03`), `NFKC`/invisible-char sanitization (`SEC-17`), single-file bundle **`593.10 kB < 2 MiB`**, and Stryker L08 **`MSI=84.45%`**.

```bash
# Run as MCP stdio server (supports --workspace, --roots, --app-html <file>, -v|--version; bare TTY exits 0 under QA-CLI-TTY-01)
npx -y @sinfallas/qa-11x-ui@latest --stdio --workspace /path/to/repo --roots /path/to/workspaces

# Preview compiled dist/app/studio.html locally on 127.0.0.1:4173 inside non-root Docker (< 2 MiB guard)
./scripts/preview-ui.sh --check --json
PREVIEW_PORT=4173 ./scripts/preview-ui.sh
```

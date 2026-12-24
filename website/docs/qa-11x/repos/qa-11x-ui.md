# `qa-11x-ui` — Read-Only `SEP-1865` MCP Visual Studio

- **Repository:** [`tecno-consultores/qa-11x-ui`](https://github.com/tecno-consultores/qa-11x-ui)
- **Package:** [`@sinfallas/qa-11x-ui`](https://www.npmjs.com/package/@sinfallas/qa-11x-ui) · MCP Registry: `io.github.tecno-consultores/qa-11x-ui` · Node.js `>= 24.0.0` (`pnpm >= 12.0.0` for contributors) · MIT License

---

## Architecture & Zero-LLM-Bloat Design

`qa-11x-ui` is a strictly read-only **SEP-1865 MCP App** bundled as a **single-file HTML studio `< 2 MiB`** (`2,097,152` bytes, Vue 3.5 + Vite 6 + `vite-plugin-singlefile`, bilingual EN/ES, Dark/Light WCAG 2.1 AA) rendering 4 interactive tabs directly inside Antigravity, VS Code, and MCP Apps hosts:
1. **Gates & Flight Recorder:** `.qa-11x.json`, `certify_state.json` (`BREAKER-42`), `session_checkpoint.json`, `ACTIVE_TASK.md`, `pr_verdict_attestation.json`, `.cosign.bundle`, `ci_gate_result.json`, and `mutation_summary.json`.
2. **AST Blast-Radius Explorer:** Paginated `graphify-out/graph.json` clusters (`max_nodes <= 250`, `hop_depth <= 4`), Tarjan SCC cycles, and `.agents/boundaries.json` violations.
3. **Session Forensics:** 5 forensic dimensions, skill timeline, and token stats from `.agents/.cache/forensics/case.json`.
4. **SARIF & Governance Hygiene:** `R6` 4-level SARIF counts, sanitized zero-source `codeFlows`/`threadFlows` (`SarifPanel.vue`, `sarifReader.ts`) rendered via native accessible `<details>`/`<summary>` + `<ol>` with EN/ES labels (`0` Axe WCAG 2.1 AA violations), `qa-11x-ignore` inventory (400-file cap), and `sarif-baseline.json` Active/Baselined/Expired/Forbidden breakdown.

## Frozen SEP-1865 Tool Surface (`schemas/sep1865-server-contract.v1.schema.json`)

- **UI Resource:** `ui://qa-11x/studio.html` (`text/html;profile=mcp-app`, empty CSP arrays `connectDomains/resourceDomains/frameDomains: []`).
- **Model-Visible Tools (strictly `1`):** `open_qa11x_studio({ workspace_path?, initial_tab?: "gates"|"ast"|"forensics"|"sarif" })` — zero context bloat for LLMs.
- **App-Only Tools (strictly `5`, `_meta.ui.visibility: ["app"]`):** `app_list_workspaces`, `app_load_workspace_state`, `app_load_ast_graph`, `app_load_session_forensics`, `app_load_sarif_summary`.

## Security & CLI

- **Zero Writes & `O_NOFOLLOW`:** Enforces `QA11X_WORKSPACE_ROOTS` containment (`SEC-PATH-01`), contained `QA11X_UI_APP_HTML`, `O_RDONLY | O_NOFOLLOW`, `<= 10 MiB` file read cap, `MAX_JSON_DEPTH = 128`, strict duplicate JSON key rejection, prototype-pollution filtering, and quoted JSON/KV `SEC-06` + `SEC-17` redaction.
- **UI Hygiene Gate & Hardening:** Strict SHA-256 CSP (`closeBundle` hashes replacing `'unsafe-inline'`), `0` `v-html`/`.innerHTML`, `0` external `<script>`/`<link>`/`<img>`/`fetch(`, `connect-src 'none'`, `preview-ui.sh` symlink/OSHP/`--read-only` hardening, real SHA-256 verification on detached `.cosign.bundle` sidecars (`C-02`), non-baselinable secret rules & `R6` precedence (`C-03`), `NFKC`/invisible-char sanitization (`SEC-17`), single-file bundle `< 2 MiB`, 3-viewport (`375/768/1440px`) Playwright+Axe E2E + live `127.0.0.1` SEP-1865 host-iframe test, `lighthouserc.cjs`, `.agents/boundaries.json`, `/tmp`-only `graph.fixture.json`, Stryker L08 (`MSI >= 80%`), and a `5`-scenario `QA-LAB-11X-STD` offline lab.

### Update Check (`doctor --live`) & Safe `_npx` Upgrade (`upgrade`)

The MCP `stdio` runtime and `ui://qa-11x/studio.html` bundle remain **100% offline** with zero outbound network traffic (preserving the frozen `SEP-1865` contract: `1` model-visible tool, `5` app-only loaders, empty `_meta.ui.csp`). Operators can explicitly inspect local readiness, check for npm updates, or purge stale `npx` caches via CLI:

```bash
# Offline local readiness check (default: verifies studio.html < 2 MiB and allowed_roots; zero network/DNS calls)
qa-11x-ui doctor --json

# Opt-in SSRF-guarded npm registry update check (respects --offline and QA_OFFLINE=1)
qa-11x-ui doctor --live

# Preview or safely purge stale ~/.npm/_npx entries for @sinfallas/qa-11x-ui (zero subprocesses)
qa-11x-ui upgrade --dry-run --json
qa-11x-ui upgrade
```

- **SSRF Controls (`doctor --live`):** Allowlists exclusively `GET https://registry.npmjs.org/@sinfallas/qa-11x-ui/latest` (`:443`) via `assertAllowedNpmRegistryUrl` / `safeNpmRegistryFetch`, enforcing IPv4/IPv6 public-IP DNS validation (blocking RFC1918, loopback, link-local/IMDS, CGNAT, ULA, documentation, multicast, Teredo, 6to4, NAT64, and IPv4-mapped/embedded IPv6) + IP-pinned TLS with SNI, `<= 64 KiB` streaming cap, `<= 5000 ms` timeout, `maxRedirects <= 1` allowlisted with sensitive headers stripped, duplicate-key-safe JSON parsing, strict numeric `major.minor.patch` comparison, fail-open redacted errors (`<= 200` chars), and `upgrade_command: "npx -y @sinfallas/qa-11x-ui@latest upgrade"` when a newer release exists.
- **Safe Upgrade (`upgrade`):** Never runs `npm`/`pnpm`/Docker subprocesses or modifies observed workspaces; rejects symlinks escaping `~/.npm/_npx` (`SEC-PATH-01`), removes only verified `@sinfallas/qa-11x-ui` cache entries, and reminds operators to reload the MCP server in their IDE (or update via the host plugin manager when installed via `.antigravity-plugin`).
- **Deterministic CLI Exit Codes:** `0` success/help/version, `1` runtime/health/security failure, `2` unknown subcommand or option.

## Installation Methods (Choose One)

`qa-11x-ui` requires **Node.js `>= 24.0.0`** (zero Docker required at runtime) and supports two installation methods depending on whether you prioritize **offline speed & stability** or **zero-install portability**:

| Method | Best For | Pros | Trade-off |
| :--- | :--- | :--- | :--- |
| **Method 1 — Isolated Local Install (`node` direct)** *(Recommended for daily use)* | Daily workstation use, offline/air-gapped hosts, Antigravity plugins | Instant startup, 100% offline, pinned version, avoids `npx` cache overhead/duplication, isolated from repo `make clean` | Re-run `npm install` in `~/.local/lib/qa-11x-ui` when upgrading |
| **Method 2 — Zero-Install `npx`** | Quick trials, clean workstations, shared team templates | Zero prior install step; works identically across OSes | Slower cold start; needs npm cache/network on first run |

!!! info "Workspace Root Precedence (`SEC-PATH-01`)"
    `QA11X_WORKSPACE_ROOTS` (or `--roots <dir1:dir2>`) allows read-only inspection of **any repository nested inside those root directories** and **takes precedence over `--workspace`**. Use `QA11X_WORKSPACE_ROOTS` for multi-repo workstations, or pass `--workspace /path/to/repo` alone to lock the server to a single repository.

=== "Method 1 — Isolated Local Install (Recommended)"

    Install the pinned package once into an isolated user prefix (keeps your MCP runtime completely decoupled from any source checkout):

    ```bash
    mkdir -p "$HOME/.local/lib/qa-11x-ui"
    npm --prefix "$HOME/.local/lib/qa-11x-ui" install --no-save @sinfallas/qa-11x-ui@latest
    ```

    Server entrypoint to use in your agent config:

    - **Command:** `node` *(or absolute path such as `$HOME/.local/bin/node`)*
    - **Args:** `["$HOME/.local/lib/qa-11x-ui/node_modules/@sinfallas/qa-11x-ui/dist/server/index.js", "--stdio"]`

    *(Contributors developing `qa-11x-ui` itself can instead run `make build` and point directly to `<repo>/dist/server/index.js`.)*

=== "Method 2 — Zero-Install `npx` (Pinned)"

    No pre-installation required — invoke the pinned package directly from your agent's MCP config:

    - **Command:** `npx`
    - **Args:** `["-y", "@sinfallas/qa-11x-ui@latest", "--stdio"]`

    CLI quick test (non-TTY stdio mode or single-repo check):

    ```bash
    # Verify version / CLI help (bare TTY exits 0 under QA-CLI-TTY-01)
    npx -y @sinfallas/qa-11x-ui@latest --version

    # Run stdio server scoped to one workspace or multiple root directories
    npx -y @sinfallas/qa-11x-ui@latest --stdio --workspace /path/to/repo
    npx -y @sinfallas/qa-11x-ui@latest --stdio --roots /path/to/workspaces:/path/to/more-repos
    ```

---

## Configuration Across Popular AI Coding Agents & IDEs

!!! tip "SEP-1865 Visual Rendering vs. Text Fallback"
    MCP hosts that implement the **MCP Apps (`SEP-1865`)** extension (such as **Antigravity**, **VS Code**, and SEP-1865-enabled desktop clients) render the interactive 4-tab studio (`ui://qa-11x/studio.html`) and invoke the 5 `app_*` read-only loaders directly from the UI with zero LLM token overhead. CLI-only MCP hosts that do not render `ui://` HTML yet (such as **Codex CLI**, **Gemini CLI**, or headless **Claude Code**) still connect cleanly over stdio and receive the structured posture summary returned by `open_qa11x_studio`.

Each snippet below shows either the isolated local `node` path (Method 1) or the pinned `npx` command (Method 2); swap between them as needed for your client:

=== "Antigravity"

    **Option 1A — Native Plugin (`~/.gemini/config/plugins/qa-11x-ui/`, recommended):** preserves the bundled `suggestedPrompts` and lets you toggle the studio from Antigravity's plugin manager while keeping `~/.gemini/config/mcp_config.json` clean.

    ```bash
    mkdir -p "$HOME/.gemini/config/plugins/qa-11x-ui"
    cp "$HOME/.local/lib/qa-11x-ui/node_modules/@sinfallas/qa-11x-ui/.antigravity-plugin/plugin.json" \
       "$HOME/.gemini/config/plugins/qa-11x-ui/plugin.json"
    ```

    Create `~/.gemini/config/plugins/qa-11x-ui/mcp_config.json` (or add the block to global `~/.gemini/config/mcp_config.json` — fallback `~/.gemini/antigravity/mcp_config.json`):

    ```json
    {
      "mcpServers": {
        "qa-11x-ui": {
          "command": "node",
          "args": [
            "/path/to/home/.local/lib/qa-11x-ui/node_modules/@sinfallas/qa-11x-ui/dist/server/index.js",
            "--stdio"
          ],
          "env": {
            "QA11X_WORKSPACE_ROOTS": "/path/to/workspaces"
          }
        }
      }
    }
    ```

    *(For Method 2 `npx`, replace `"command"` with `"npx"` and `"args"` with `["-y", "@sinfallas/qa-11x-ui@latest", "--stdio"]`.)*

=== "VS Code (Copilot)"

    Add to workspace `.vscode/mcp.json` or user `mcp.json` (`~/.config/Code/User/mcp.json` on Linux, `~/Library/Application Support/Code/User/mcp.json` on macOS, `%APPDATA%\Code\User\mcp.json` on Windows) — note VS Code uses the `"servers"` root key:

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

    *(For Method 1 local install, swap `"command"`/`"args"` to `"node"` + `["/path/to/home/.local/lib/qa-11x-ui/node_modules/@sinfallas/qa-11x-ui/dist/server/index.js", "--stdio"]`.)*

=== "Claude Code & Desktop"

    **Claude Code (CLI one-liner, writes to `~/.claude.json`):**

    ```bash
    # Method 1 (local offline node)
    claude mcp add -s user qa-11x-ui \
      -e QA11X_WORKSPACE_ROOTS="/path/to/workspaces" -- \
      node "$HOME/.local/lib/qa-11x-ui/node_modules/@sinfallas/qa-11x-ui/dist/server/index.js" --stdio

    # Method 2 (npx pinned)
    claude mcp add -s user qa-11x-ui \
      -e QA11X_WORKSPACE_ROOTS="/path/to/workspaces" -- \
      npx -y @sinfallas/qa-11x-ui@latest --stdio
    ```

    **Claude Desktop** (`~/.config/Claude/claude_desktop_config.json` on Linux, `~/Library/Application Support/Claude/claude_desktop_config.json` on macOS, `%APPDATA%\Claude\claude_desktop_config.json` on Windows):

    ```json
    {
      "mcpServers": {
        "qa-11x-ui": {
          "command": "npx",
          "args": ["-y", "@sinfallas/qa-11x-ui@latest", "--stdio"],
          "env": {
            "QA11X_WORKSPACE_ROOTS": "/path/to/workspaces"
          }
        }
      }
    }
    ```

=== "Cursor & Windsurf"

    - **Cursor:** `~/.cursor/mcp.json` (global) or `.cursor/mcp.json` (project)
    - **Windsurf:** `~/.codeium/windsurf/mcp_config.json`

    ```json
    {
      "mcpServers": {
        "qa-11x-ui": {
          "command": "npx",
          "args": ["-y", "@sinfallas/qa-11x-ui@latest", "--stdio"],
          "env": {
            "QA11X_WORKSPACE_ROOTS": "/path/to/workspaces"
          }
        }
      }
    }
    ```

    *(For Method 1 local offline install, replace `"command"`/`"args"` with `"node"` and the installed `dist/server/index.js` path.)*

=== "Codex CLI & Gemini CLI"

    **OpenAI Codex CLI** (`~/.codex/config.toml`):

    ```toml
    [mcp_servers.qa-11x-ui]
    command = "npx"
    args = ["-y", "@sinfallas/qa-11x-ui@latest", "--stdio"]

    [mcp_servers.qa-11x-ui.env]
    QA11X_WORKSPACE_ROOTS = "/path/to/workspaces"
    ```

    **Gemini CLI** (`~/.gemini/settings.json` or CLI helper):

    ```bash
    # Method 2 (npx pinned) — or substitute `node <path>/dist/server/index.js --stdio` for Method 1
    gemini mcp add -e QA11X_WORKSPACE_ROOTS="/path/to/workspaces" \
      qa-11x-ui npx -y @sinfallas/qa-11x-ui@latest --stdio
    ```

=== "OpenCode, Cline, Roo Code & Zed"

    **OpenCode** (`~/.config/opencode/opencode.json`):

    ```json
    {
      "$schema": "https://opencode.ai/config.json",
      "mcp": {
        "qa-11x-ui": {
          "type": "local",
          "command": ["npx", "-y", "@sinfallas/qa-11x-ui@latest", "--stdio"],
          "environment": {
            "QA11X_WORKSPACE_ROOTS": "/path/to/workspaces"
          },
          "enabled": true
        }
      }
    }
    ```

    **Cline / Roo Code** (`cline_mcp_settings.json` / `mcp_settings.json`) use the standard `"mcpServers"` schema shown under *Cursor & Windsurf*.

    **Zed Editor** (`~/.config/zed/settings.json`) uses `"context_servers"`:

    ```json
    {
      "context_servers": {
        "qa-11x-ui": {
          "command": "npx",
          "args": ["-y", "@sinfallas/qa-11x-ui@latest", "--stdio"],
          "env": {
            "QA11X_WORKSPACE_ROOTS": "/path/to/workspaces"
          }
        }
      }
    }
    ```

---

## Opening the Studio & Standalone Preview

Once configured, reload MCP servers in your IDE and ask your agent in natural language (e.g., *"Open QA-11X Studio on the SARIF tab for `/path/to/repo`"*), which calls the single model-visible tool:

```json
open_qa11x_studio({ "workspace_path": "/path/to/repo", "initial_tab": "gates" })
```

To preview the compiled single-file HTML bundle locally in a browser outside an MCP host (inside non-root Rule Zero Docker with `< 2 MiB` guard):

```bash
./scripts/preview-ui.sh --check --json
PREVIEW_PORT=4173 ./scripts/preview-ui.sh
```

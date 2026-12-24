# Multi-Account Setup, Streamable HTTP & 12-Command CLI

`@sinfallas/mcp-dockerhub-rest` runs over **stdio** for local AI coding agents or as a hardened **Stateless Streamable HTTP** server, backed by either single-account environment variables or a `chmod 0600` multi-account YAML/JSON inventory.

---

## 1. Stdio Configuration & `0600` Multi-Account Inventory

=== "Single-Account (`stdio`, Read-Only Default)"

    ```json
    {
      "mcpServers": {
        "dockerhub-rest": {
          "command": "npx",
          "args": ["-y", "@sinfallas/mcp-dockerhub-rest@latest", "serve", "--stdio"],
          "env": {
            "DOCKERHUB_USERNAME": "my-org-bot",
            "DOCKERHUB_TOKEN": "<pat-or-oat-from-env>",
            "DOCKERHUB_PROFILE": "sre-ro",
            "DOCKERHUB_ALLOW_WRITES": "false"
          }
        }
      }
    }
    ```

=== "Multi-Account `0600` Inventory (`*_env` Only)"

    Generate a split-credential `0600` inventory referencing secrets strictly by environment variable name (`*_env`, anti-symlink `O_NOFOLLOW` enforced):

    ```bash
    npx -y @sinfallas/mcp-dockerhub-rest@latest init-inventory \
      --output ~/.config/mcp-dockerhub-rest/accounts.yaml
    chmod 0600 ~/.config/mcp-dockerhub-rest/accounts.yaml
    ```

    Point `DOCKERHUB_INVENTORY_FILE` to `~/.config/mcp-dockerhub-rest/accounts.yaml` with `DOCKERHUB_PROFILE=sre-ro` and `DOCKERHUB_ALLOW_WRITES=false`.

---

## 2. Hardened Stateless Streamable HTTP (`serve --transport http`)

Launching `mcp-dockerhub-rest serve --transport http` **fails closed** unless an authentication mechanism is configured:

- **Authentication Modes:** Static Bearer token (`>= 32` chars, constant-time comparison), `0600` RBAC YAML mapping principals to roles/scopes/profiles, or local `ES256`/`RS256` JWT PEM verification.
- **HTTP Hardening:** Strict `Host` and client CIDR allowlists, 6 OWASP OSHP security headers, pre-parse `Content-Type` validation (`415`), bounded payload limit (`413`), per-client rate limiting (`429`), private `/healthz` liveness probe, authenticated Prometheus `/metrics`, and persistent `0600` NDJSON audit logging.

---

## 3. All 12 Agent-First CLI Subcommands (`QA-CLI-TTY-01`)

Bare interactive TTY invocation prints concise help and exits `0` without hanging; cleartext secret flags fail closed with **exit code `6`**. Every operational command supports `--json` and `--quiet-ok` (`<= 512 B` compact PASS):

| Subcommand | Purpose |
| :--- | :--- |
| `serve [--stdio \| --transport http]` | Launch the MCP server over stdio or hardened Stateless Streamable HTTP. |
| `doctor [--offline \| --live] [--json]` | Validate Node version (`>= 20.19.0`), `0600` inventory permissions, env bindings, and optional live Hub/OCI connectivity. |
| `init-inventory [--output path]` | Write a `0600` split-credential multi-account inventory template (`*_env` references only). |
| `install-skill [--dry-run] [--dir path]` | Install the bundled operator `SKILL.md` into detected IDE skill directories. |
| `mcp-config` | Emit a ready-to-paste `mcpServers` JSON snippet. |
| `export-compliance --output-dir <dir>` | Export `0600` `SEC-06`-redacted SARIF 2.1.0 posture report + `.sha256` sidecar. |
| `repo` | Inspect or manage Docker Hub repositories (list, get, metadata, privacy checks). |
| `tag` | List, inspect, compare OCI manifests, or verify `OPS-IMG-SYNTHETIC-DIGEST` + `N-1` tags. |
| `prune` | Generate or inspect Safe Mode policy-driven tag pruning plans (`keep_last >= 2`, `D1`–`D3`, `D8`). |
| `audit` | Execute `HUB-SEC-001..016` posture audits and namespace drift diffs (`0600` snapshots). |
| `upgrade` | Print deterministic upgrade guidance and cache checks without mutating workspaces. |
| `completion [bash\|zsh\|fish]` | Emit shell completion scripts. |

Back to [Docker Hub MCP Overview](index.md) · [MCP Catalog (`173` Tools)](../mcp/index.md) · [Ecosystem Map & `mcp_config.json`](../integration/ecosystem-map-and-setup.md).

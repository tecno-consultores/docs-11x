# Multi-Account Setup, Streamable HTTP & 13-Command CLI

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

- **Authentication Modes & `dockerhub:read` Scope Gate:** Static Bearer token (`>= 32` chars, constant-time comparison), `0600` RBAC YAML mapping principals to roles/scopes/profiles (with strict array/string `scopes` validation), or local `ES256`/`RS256` JWT PEM verification enforcing `nbf` claims. `POST /mcp` enforces `dockerhub:read`, rejecting metrics-only (`dockerhub:metrics`) or empty-scope RBAC principals with `403 Forbidden`.
- **HTTP Hardening & Persistent Account Bundles:** Strict `Host` and real IPv4/IPv6 CIDR client allowlists (`ipRange.ts`), HTTP `400 Bad Request` rejection of JSON-RPC batch arrays on `POST /mcp`, 6 OWASP OSHP security headers, pre-parse `Content-Type` validation (`415`), bounded payload limit (`413`), per-client rate limiting (`429`), private `/healthz` liveness probe, authenticated Prometheus `/metrics`, persistent `0600` NDJSON audit logging, and persistent server-level account bundles preserving JWT single-flight tokens, `/metrics` rate-limit gauges, and circuit-breaker state across requests.
- **Mandatory `DOCKERHUB_DATA_DIR` Confinement (`pathConfinement.ts`):** All local file I/O over HTTP (`hub_export_compliance_sarif`, `hub_diff_namespace_state`, Ed25519 keys, and `baseline_file`) is strictly confined inside `DOCKERHUB_DATA_DIR`. Requests fail closed with `GUARDRAIL_BLOCKED` if `DOCKERHUB_DATA_DIR` is unset or if any path escapes via `..` or symlinks; local file writes also require RBAC scope `dockerhub:mutate` or `dockerhub:admin`.

---

## 3. All 13 Agent-First CLI Subcommands (`QA-CLI-TTY-01`)

Bare interactive TTY invocation prints concise help and exits `0` without hanging (while non-TTY `serve` runs cleanly over stdio pipes without explicit `--stdio`); symlink bin invocations resolve via `fs.realpathSync`; cleartext secret flags fail closed with **exit code `6`**. Every operational command supports `--json` and `--quiet-ok` (`<= 512 B` compact PASS):

| Subcommand | Purpose |
| :--- | :--- |
| `serve [--stdio \| --transport http]` | Launch the MCP server over stdio (TTY or non-TTY pipe) or hardened Stateless Streamable HTTP. |
| `doctor [--offline \| --live] [--json]` | Validate Node version (`>= 20.19.0`), `0600` inventory permissions, env bindings, and optional live Hub/OCI connectivity. |
| `init-inventory [--output path]` | Write a `0600` split-credential multi-account inventory template (`*_env` references only). |
| `install-skill [--dry-run] [--dir path]` | Install the bundled operator `SKILL.md` into detected IDE skill directories. |
| `mcp-config` | Emit a ready-to-paste `mcpServers` JSON snippet. |
| `export-compliance --output-dir <dir>` | Export `0600` `SEC-06`-redacted SARIF 2.1.0 posture report + portable basename `.sha256` sidecar (accepting `baseline_file` and `ed25519_public_key_file` for `HUB-SEC-016` drift evaluation). |
| `repo` | Inspect or manage Docker Hub repositories (list, get, metadata, privacy checks). |
| `tag` | List, inspect, compare OCI manifests, diff OCI 1.1 SBOM/DSSE attestations (`tag sbom-diff`), or verify `OPS-IMG-SYNTHETIC-DIGEST` + `N-1` tags. |
| `prune` | Generate or inspect Safe Mode policy-driven tag pruning plans (`keep_last >= 2`, `D1`–`D3`, `D8`). |
| `plan execute <plan-file>` | Execute a portable HMAC-SHA256 Safe Mode plan across independent CLI processes using `DOCKERHUB_PLAN_SIGNING_SECRET` and the `0600` anti-replay journal (`DOCKERHUB_PLAN_JOURNAL_FILE`). |
| `audit` | Execute `HUB-SEC-001..016` posture audits and namespace drift diffs (`0600` snapshots); `audit --sarif` forwards `baseline_file` / `ed25519_public_key_file` and exits `5` when `summary.fail > 0`. |
| `upgrade` | Print deterministic upgrade guidance and cache checks without mutating workspaces. |
| `completion [bash\|zsh\|fish]` | Emit shell completion scripts. |

!!! warning "Strict Hardening Defaults (Operational Checklist)"
    Operators automating `mcp-dockerhub-rest` should account for six fail-closed defaults: (1) Streamable HTTP file I/O requires `DOCKERHUB_DATA_DIR` (and `dockerhub:mutate`/`dockerhub:admin` for writes); (2) `POST /mcp` rejects JSON-RPC batch arrays with HTTP `400`; (3) single-tag `hub_delete_tag_plan` throws `GUARDRAIL_BLOCKED` (exit `6`) on `D2`/`D3`-protected tags; (4) `HUB-SEC-016` verifies a signed/hashed `baseline_file` (forwarded across `hub_export_compliance_sarif`, `audit --sarif`, and `export-compliance`) instead of accepting a boolean `drift_detected`; (5) `audit --sarif` exits `5` when `summary.fail > 0`; and (6) `POST /mcp` requires `dockerhub:read`, returning `403 Forbidden` to metrics-only (`dockerhub:metrics`) or empty-scope RBAC principals.

Back to [Docker Hub MCP Overview](index.md) · [MCP Catalog (`177` Tools)](../mcp/index.md) · [Ecosystem Map & `mcp_config.json`](../integration/ecosystem-map-and-setup.md).

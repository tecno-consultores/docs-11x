# Fleet Setup, Streamable HTTP & 9-Subcommand CLI

`@sinfallas/mcp-nginx-proxy-manager` runs as a local `stdio` MCP server, a hardened Stateless Streamable HTTP service (`POST /mcp`), or a standalone 9-subcommand CLI lifecycle tool (`Node >= 20.19.0`, MIT).

- **npmjs:** [`@sinfallas/mcp-nginx-proxy-manager`](https://www.npmjs.com/package/@sinfallas/mcp-nginx-proxy-manager)
- **Official MCP Registry:** [`io.github.tecno-consultores/mcp-nginx-proxy-manager`](https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.tecno-consultores/mcp-nginx-proxy-manager)
- **GitHub Releases:** [`tecno-consultores/mcp-nginx-proxy-manager/releases/latest`](https://github.com/tecno-consultores/mcp-nginx-proxy-manager/releases/latest)

---

## 1. Quick Start (`stdio` & `0600` Multi-Instance Inventory)

=== "Single-Instance (`stdio`, Read-Only Default)"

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

=== "Multi-Instance `0600` Fleet Inventory (Split Credentials)"

    Generate a `chmod 0600` template (`*_env` references only — cleartext secrets inside YAML/JSON are rejected fail-closed):

    ```bash
    npx -y @sinfallas/mcp-nginx-proxy-manager init-inventory \
      --output ~/.config/mcp-nginx-proxy-manager/npm-fleet.yaml
    ```

    ```yaml
    # chmod 0600 required — store only *_env variable names, never cleartext secrets.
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

    Verify configuration, file permissions, live `/api` probes, and docs grounding before opening your IDE:

    ```bash
    NPM_INVENTORY_FILE=~/.config/mcp-nginx-proxy-manager/npm-fleet.yaml \
      NPM_HOMELAB_PASSWORD="<from-secret-manager>" \
      npx -y @sinfallas/mcp-nginx-proxy-manager doctor --live
    ```

---

## 2. Hardened Stateless Streamable HTTP (`serve --http`)

`serve --http` binds to `127.0.0.1:3000` (`POST /mcp`) by default and **fails closed with exit code `6`** unless at least one authentication mechanism is configured:

| Security Control | Configuration & Behavior |
| :--- | :--- |
| **Authentication (Fail-Closed Exit `6`)** | Choose: (1) Least-privilege Static Bearer `MCP_HTTP_TOKEN` (`>= 32` chars, constant-time `timingSafeEqual`, defaulting to `viewer` / `sre-ro` without `npm:audit` or `npm:mutate`; opt in explicitly via `MCP_HTTP_STATIC_ROLE=viewer\|secops\|operator\|admin` and `MCP_HTTP_STATIC_PROFILE=sre-ro\|proxy-ops\|tls-ops\|full`), (2) `chmod 0600` RBAC YAML `MCP_RBAC_TOKENS_FILE` referencing `token_env` with scopes (`npm:read` / `npm:audit` / `npm:mutate`), (3) local asymmetric **`ES256`/`RS256`** PEM JWT (`MCP_JWT_PUBLIC_KEY_FILE`, `MCP_JWT_ALG`, `MCP_JWT_ISSUER`, `MCP_JWT_AUDIENCE`), or (4) dynamic SSRF-pinned **OIDC/JWKS** rotation (`NPM_HTTP_JWT_JWKS_URL`, raw-URL traversal rejection, DNS-pinned `undici` transport, cooldown, `stale-if-error`, fail-closed under `NPM_OFFLINE=true`). Startup validates RBAC/JWT fail-closed. |
| **`npm:audit` Scope & Shared State** | Enforces `npm:audit` on `/metrics`, `npm_audit_security`, `npm_check_cves`, `npm_diff_config`, `npm_export_compliance_sarif`, and `npm_list_audit_log`. Shares `HybridSafeModePlanner` (optional `NPM_PLAN_SIGNING_SECRET >= 32`), `DocsIndexCache`, `NpmClient` map, and lazy `60s` TTL (`MCP_HTTP_CERT_METRICS_TTL_MS`) certificate expiry collector across HTTP requests with TTL eviction and JSON-RPC batch rate limiting. |
| **OAuth Metadata & Headers** | Serves RFC 9728 `/.well-known/oauth-protected-resource` and emits OWASP OSHP security headers on every response. |
| **Origin, Host & Rate Guards** | Enforces `MCP_HTTP_ALLOWED_HOSTS` (with bracketed `[::1]` IPv6 loopback allowlisting) and startup-validated `MCP_HTTP_ALLOWED_CIDRS` (rejecting malformed CIDRs and IPv4 `%zone` tokens, restricting `%zone` strictly to IPv6), rejects invalid media types (`415`) and oversized bodies (`413`), and enforces dual-bucket sliding-window rate limiting (`allowDual`) at **`60` reads/min** and **`15` mutations/min** (`429`, including JSON-RPC batches). |
| **Health & Telemetry** | Private-only `/healthz` and `npm:audit`-authenticated Prometheus `/metrics` (RED metrics + lazy `60s` TTL `npm_certificate_expiry_timestamp_seconds`). |
| **Tamper-Safe Audit Log** | Writes camelCase `HttpAuditRecord` (`targetId`, `principalId`) entries via an async non-blocking `O_APPEND \| O_NOFOLLOW \| O_NONBLOCK` `0600` NDJSON sink (`createNdjsonAuditSink` with `flush()` on shutdown) to `MCP_HTTP_AUDIT_LOG_PATH`, deliberately separated from `NPM_OUTPUT_DIR`-confined tool exports. |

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

## 3. Key Environment Variables & Containers

| Variable | Purpose & Guardrail |
| :--- | :--- |
| `NPM_OUTPUT_DIR` | **Required confinement root** for `npm_diff_config` (`save_golden`/`diff`), `npm_export_compliance_sarif`, and `npm_download_certificate` (`O_NOFOLLOW` atomic `0600` I/O; mounted at `/app/output` in `Dockerfile`/`docker-compose.yml`). |
| `NPM_BASELINE_PUBKEY_PATH` | Optional `0600` Ed25519 public key path used to verify signed drift baselines in `npm_diff_config`. |
| `NPM_PLAN_SIGNING_SECRET` | Optional `>= 32`-char secret pinning `HybridSafeModePlanner` HMAC-SHA256 signatures across HTTP restarts. |
| `NPM_ALLOW_PROTECTED_DOMAIN_OVERRIDE` | Opt-in override for `S1` protected domains when MCP traffic does not traverse the target host (replaces deprecated alias `NPM_ALLOW_SELF_MUTATION`, which emits a `stderr` deprecation warning). |
| `MCP_HTTP_STATIC_ROLE` / `MCP_HTTP_STATIC_PROFILE` | Explicit elevation for `MCP_HTTP_TOKEN` (`viewer\|secops\|operator\|admin` and `sre-ro\|proxy-ops\|tls-ops\|full`; defaults to read-only `viewer` / `sre-ro`). |
| `MCP_HTTP_CERT_METRICS_TTL_MS` | Cache TTL in milliseconds (default `60000`) for lazy `/metrics` `npm_certificate_expiry_timestamp_seconds` refreshes. |

- **Containers & Local QA:** The `Dockerfile` keeps immutable application files owned by `0:0` (`root:root`, read-only to non-root UID `10001`), creates `/app/output` (`0700`, `10001:10001`) in the runtime stage, and runs a live `/healthz` `HEALTHCHECK`; `docker-compose.yml` treats single-instance `NPM_URL`/`NPM_EMAIL`/`NPM_PASSWORD` as optional (`:-`) so `NPM_INVENTORY_FILE` fleet deployments work without dummy single-instance variables, aligns `HEALTHCHECK` dynamically with `process.env.MCP_HTTP_PORT || '3000'`, and mounts `config/npm-fleet.sample.yaml` plus `/app/output` out of the box (`.env.example` documents bracketed `[::1]` IPv6 loopback hosts). Repository verification includes `make qa-bats` (`tests/bats/scripts.bats`), `make qa-docker-smoke`, `make qa-integration` (`tests/integration/realWorld.test.ts`), offline chaos fault-injection (`make qa-chaos`, `tests/integration/chaosFaults.test.ts`), seeded property/fuzz security tests (`tests/security/propertiesAndFuzz.test.ts`), `--prod` tarball `stdio` MCP smoke, and offline **22-module Stryker mutation testing** (`make qa-mutation`, `>= 80%` MSI, including `src/config/inventory.ts` and `src/services/securityAudit.ts`).

---

## 4. Complete `9`-Subcommand Async-Only CLI Reference

`runCliAsync` is the sole CLI runner (`src/index.ts` re-exports `cli/updateCheck` and `cli/upgrade`; legacy synchronous `runCli` and `runUpgradeCommand` have been removed):

| Subcommand | Purpose |
| :--- | :--- |
| `serve [--stdio \| --http] [--host <ip>] [--port <n>] [--check]` | Launch `stdio` or hardened Stateless Streamable HTTP MCP server, or validate config plus `--host`/`--port` flags fail-closed (`--check`). |
| `doctor [--live] [--offline]` | Audit config, `0600` files, guardrails, optional live `/api` probes, `docs_reachable` (`true \| false \| 'skipped_offline'`), and parallel SSRF-guarded npm `update_check` (`up_to_date \| update_available \| error \| skipped_offline`, fail-soft without altering exit codes; `--offline` / `NPM_OFFLINE=true` → `skipped_offline`). |
| `init-inventory [--output <path>] [--force]` | Print or write (overwriting cleanly with `--force`) a `chmod 0600` split-credential fleet YAML template. |
| `install-skill [--dir <path>]` | Print or install the bundled `< 20 KB` zero-trust operator `SKILL.md` runbook. |
| `mcp-config` (`print-config`) | Print a ready-to-paste zero-trust MCP client JSON configuration snippet. |
| `export-compliance --output-dir <dir> [--instance <id>] [--from-snapshot <path>]` | Run the `21`-check audit live or offline against a real saved `chmod 0600` JSON snapshot (`--from-snapshot <path>`, replacing legacy `--offline-baseline`) and write local `0600` SARIF 2.1.0 + `.sha256` sidecar. |
| `upgrade [--cache-only] [--dir <path>] [--offline] [--dry-run] [--json] [--help]` | Safely purge stale `~/.npm/_npx` caches with anti-symlink confinement, optionally resync bundled `SKILL.md` (`--dir`; `--dir <path> --json` emits pure JSON), emit `update_check`, print explicit `npx`/`npm`/`pnpm` upgrade commands, and output `reload_notice` for IDE restart (zero silent background installs). |
| `uninstall` | Print clean removal steps for package, inventory, and client configuration. |
| `completion [bash\|zsh\|fish]` | Emit shell completion scripts for Bash, Zsh, or Fish. |

!!! info "External SSRF Allowlist for `update_check` (`assertAllowedNpmRegistryUrl`)"
    `doctor --live` and `upgrade` restrict npm update lookups in `src/security/ssrfGuard.ts` exclusively to `https://registry.npmjs.org/@sinfallas/mcp-nginx-proxy-manager/latest` (`HTTPS :443`, public-IP DNS validation, `<= 64 KiB` cap, `<= 5000 ms` timeout, `maxRedirects <= 1` allowlisted, fail-soft redacted errors `<= 200` chars). Passing `--offline` or `NPM_OFFLINE=true` guarantees zero external egress (`update_check.status: "skipped_offline"`).

!!! warning "CLI Hygiene (`QA-CLI-TTY-01` & Zero Cleartext Secret Flags)"
    Running the bare binary on an interactive TTY prints help and exits `0` immediately (anti-hang). Passing cleartext secret CLI flags (`--password`, `--secret`, `--token`, `--totp-secret`, `--cf-secret`, `--api-token`) is rejected fail-closed with **exit code `6`** — always supply secrets via environment variables or a secret manager.

Back to [NPM MCP Overview](index.md) · [MCP Catalog (`177` Tools)](../mcp/index.md) · [Ecosystem Map & `mcp_config.json`](../integration/ecosystem-map-and-setup.md).

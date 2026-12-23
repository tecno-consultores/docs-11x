# RouterOS v7 Setup, Stateless HTTP & CLI Reference

`@sinfallas/mcp-mikrotik-rest` connects over native RouterOS v7.13+ HTTPS REST (`/rest/*`), ships a hardened Stateless Streamable HTTP transport for shared NOC teams, provides a local `UID 10001` Dockerfile, and includes a `9`-subcommand CLI lifecycle manager.

---

## 1. Least-Privilege RouterOS v7.13+ Preparation

Generate a TLS certificate (`mcp-ca` + `mcp-https`), enable `www-ssl`, allow TCP `443` from your NOC IP, disable cleartext services (`telnet`, `ftp`, `www`, legacy binary `api`), and create segregated groups:

```routeros
# RouterOS 7.13 – 7.23 (uses address=); on RouterOS >= 7.24 replace address= with available-from=
/ip/service/set www-ssl disabled=no certificate=mcp-https tls-version=only-1.2 address=10.255.0.10/32
/ip/service/disable telnet,ftp,www,api
/ip/firewall/filter/add chain=input protocol=tcp dst-port=443 src-address=10.255.0.10/32 action=accept place-before=0 comment="Allow MCP HTTPS REST"

# Option A — Read-Only + Full 36-Directive CIS Audit (recommended default)
/user/group/add name=mcp-cis policy=rest-api,api,read,test,policy,!write,!sensitive,!reboot,!ftp,!ssh,!telnet,!winbox,!romon,!sniff,!local,!web,!password
/user/add name=mcp_cis group=mcp-cis address=10.255.0.10/32 password="<EXAMPLE_REDACTED>"

# Option B — Opt-In Safe Mode 60s Writes (never grant sensitive or reboot)
/user/group/add name=mcp-rw policy=rest-api,api,read,write,policy,test,!sensitive,!reboot,!ftp,!ssh,!telnet,!winbox,!romon,!sniff,!local,!web,!password
/user/add name=mcp_rw group=mcp-rw address=10.255.0.10/32 password="<EXAMPLE_REDACTED>"
```

!!! info "Why `rest-api,api,...`?"
    RouterOS v7 REST internally delegates to the API permission layer; omitting `api` returns `HTTP 500 std failure: not allowed (9)`. Because `/ip/service/disable api` is applied, legacy binary TCP port `8728` stays closed. For self-signed certificates, pin the 64-hex SHA-256 fingerprint via `tls_fingerprint_sha256` (TOFU) instead of disabling TLS validation.

---

## 2. Stateless Streamable HTTP (`POST /mcp`), RBAC, Local JWT & OTLP

Run a hardened shared NOC endpoint (`127.0.0.1:3000` by default) with `GET /healthz` (restricted to local/private CIDRs: `127.0.0.1/32`, `::1/128`, RFC 1918, `fc00::/7`), `POST /mcp`, and RFC 9728 `GET /.well-known/oauth-protected-resource` (also served at `GET /.well-known/oauth-protected-resource/mcp`):

| Auth Mechanism | Configuration | Security Invariant |
| :--- | :--- | :--- |
| **Static Bearer** | `MCP_HTTP_BEARER_TOKEN` | `>= 32` characters, constant-time comparison. |
| **Multi-Operator RBAC** | `MCP_HTTP_SCOPED_TOKENS_FILE` (`0600` YAML/JSON) | Split `token_env` references only; roles (`viewer`\|`operator`\|`secops`\|`admin`), `allowed_tags`, `allowed_roles`, `toolset_profile`. |
| **Local Asymmetric JWT** | `MCP_HTTP_JWT_PUBKEY_PATH` (`ES256`/`RS256` PEM) | Offline verification requiring `MCP_HTTP_JWT_ISSUER`, `MCP_HTTP_JWT_AUDIENCE`, explicit `mikrotik:*` scopes & `mcp_role`/`mikrotik_role` with **cross-consistency enforcement (`v2.0.1`)**; rejects `alg: "none"` and `HS*`. |

### Key HTTP & Observability Controls
- **Network & Proxy Guards:** Evaluates `MCP_HTTP_ALLOWED_CIDRS` before route disclosure; non-loopback or proxied binds enforce strict `isHostPermittedForBind` `Host:` validation against `MCP_HTTP_PUBLIC_URL` (HTTP `400` on mismatch) / `MCP_HTTP_ALLOWED_HOSTS`; `MCP_HTTP_TRUST_PROXY=true` requires `MCP_HTTP_TRUSTED_PROXY_CIDRS` + `MCP_HTTP_TRUSTED_PROXY_HOPS` (`1..10`).
- **Rate Limits, Body Cap & Audit Log:** Pre-parse `415` on non-JSON `Content-Type`, `1 MiB` body cap (`413`), IPv6 `/64`-normalized atomic rate limits (`60` reads/min, `15` mutations/min), `MCP_HTTP_REQUEST_TIMEOUT_MS` (`504`), and symlink-safe `0600` NDJSON audit logs (`MCP_HTTP_AUDIT_LOG_PATH`, `MCP_HTTP_AUDIT_MAX_BYTES` default `10485760`) with `principal_id` attribution and `.1` rotation.
- **Zero-Secret OTLP Tracing (DNS-Pinned):** Opt-in `MCP_OTLP_ENDPOINT` (with optional comma-separated `k=v` `MCP_OTLP_HEADERS`, never logged) exports **21** sanitized attributes + W3C `traceparent` with zero credentials over a DNS-pinned `undici` `Agent` (`otlpExporter.ts`).
- **Local Hardened Container & Ground-Truth Lab (`v2.0.1` @ `7e32358`):** Build locally with `docker build -t mcp-mikrotik-rest:local .` (`UID 10001`, `--read-only`, `/healthz` HEALTHCHECK; native `pnpm` publisher + `qa-pack` migrated to `pnpm` with `playwright-core` and `axe-core` pinned in `devDependencies` on the unified Node 26 digest). Certified under QA-11X Enterprise (`305/305` Vitest at `99.51%` lines / `97.24%` branches, `72`-file full-repo Stryker scope `MSI >= 80%`, `42/42` BATS, DAST `14/14`, Chaos `5/5`, LLM Red Team `5/5`, CALM `5/5/7`, ADRs `0001..0003`) and verified externally by [`tecno-consultores/mcp-mikrotik-lab`](https://github.com/tecno-consultores/mcp-mikrotik-lab) (`v1.0.0`, `7/7` scenarios).
- **Live CHR Lab Verification (`38` Scenarios, `LIVE_CHR_TESTING.md`):** Automated `scripts/live-chr-suite.mjs` runs both offline via `--self-test-mock` (`MockRouterOsServer`) and against real RouterOS v7 CHR devices using a private gitignored `.local-lab/routers.csv` (`0600`), verifying `place-before` idempotent rollback, multi-step `:do {} on-error={}` + `verify_ping_target` auto-rollback, `/rest/console/inspect`, `remote_syslog_siem` (`>= 7.18`), CIS auto-remediation, SARIF/RoSGrid export, OTLP spans, HTTP RBAC, and Ed25519 baseline tamper detection — complemented by clean-room `scripts/smoke-npmjs-install.sh`.

---

## 3. CLI Lifecycle Manager (`9` Subcommands)

Bare interactive TTY invocation prints help instead of hanging; all **13** cleartext secret flags fail closed with exit code `2`.

| Subcommand | Purpose |
| :--- | :--- |
| `serve [--transport stdio\|http] [--port 3000] [--read-only] [--stdio]` | Launch MCP server over `stdio` or Stateless Streamable HTTP. |
| `doctor [--offline] [--strict] [--json]` | Verify `0600` inventory, HTTPS/TOFU, RouterOS `>= 7.13`, TLS `/certificate` expiry, caches & IDE drift. |
| `init-inventory [--output <file>] [--force]` | Create a `0600` YAML or JSON split-credential fleet inventory template. |
| `install-skill [--target auto\|...] [--dry-run] [--json]` | Idempotently install bundled `< 20 KB` `SKILL.md` with version stamp & typo guard. |
| `mcp-config [--client <name\|auto\|all>] [--print\|--install]` *(alias `print-config`)* | Print or surgically merge JSONC-compatible MCP configs across **21** clients (`.bak` backup, `0600`). |
| `upgrade [--cache-only] [--target auto] [--offline] [--dry-run] [--json]` | Check npmjs, purge stale `~/.npm/_npx` caches, and resync installed skills. |
| `uninstall [--scope global\|workspace\|all] [--client <name\|all>]` | Cleanly remove IDE MCP entries and skills while preserving router inventories. |
| `completion <bash\|zsh\|fish>` | Emit subcommand-scoped dynamic shell completion scripts. |
| `export-compliance --format sarif\|rosgrid-bundle --output <file> [--router <id>] [--profile all\|base\|isp\|corp] [--online-cve] [--fail-on-critical]` | Write local `0600` SARIF 2.1.0 or RoSGrid Federation Bundle v1 report with SHA-256 digest. |

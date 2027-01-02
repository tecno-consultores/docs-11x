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

Run a hardened shared NOC endpoint (`127.0.0.1:3000` by default) with `GET`/`HEAD /healthz` (restricted to `loopback ∪ MCP_HTTP_ALLOWED_CIDRS` with a dedicated rate limit and excluded from OTLP traces), `POST /mcp`, and RFC 9728 `GET /.well-known/oauth-protected-resource` (also served at `GET /.well-known/oauth-protected-resource/mcp`):

| Auth Mechanism | Configuration | Security Invariant |
| :--- | :--- | :--- |
| **Static Bearer** | `MCP_HTTP_BEARER_TOKEN` | `>= 32` characters, constant-time comparison; throws startup `RbacConfigError` if weak (`< 32` chars) or containing control characters. |
| **Multi-Operator RBAC** | `MCP_HTTP_SCOPED_TOKENS_FILE` (`0600` YAML/JSON) | Split `token_env` references only; strict role-to-scope consistency across all 4 roles (`viewer`\|`secops`\|`operator`\|`admin`), `allowed_tags`, `allowed_roles`, `toolset_profile`. |
| **Local Asymmetric JWT** | `MCP_HTTP_JWT_PUBKEY_PATH` (`ES256`/`RS256` PEM) | Offline verification requiring `MCP_HTTP_JWT_ISSUER`, `MCP_HTTP_JWT_AUDIENCE`, explicit `mikrotik:*` scopes & `mcp_role`/`mikrotik_role` with **strict 4-role cross-consistency enforcement** (`viewer`, `secops`, `operator`, `admin`); rejects `alg: "none"` and `HS*`. |
| **Dynamic OIDC / JWKS** | `MCP_HTTP_JWT_JWKS_URL` (HTTPS `:443`) | DNS-pinned SSRF-guarded remote JWKS key rotation with cooldown, `stale-if-error` resilience, strict 4-role scope validation, and fail-closed `MIKROTIK_OFFLINE=true` cutoff. |

### Key HTTP & Observability Controls
- **Network, `Origin`, Symlink & Proxy Guards:** Evaluates `MCP_HTTP_ALLOWED_CIDRS` before route disclosure; enforces literal `isHostPermittedForBind` `Host` header validation (`400` on mismatch) and strict `MCP_HTTP_PUBLIC_URL` `Origin` matching (`403`, zero loopback fallback when `MCP_HTTP_PUBLIC_URL` is configured; non-browser clients omitting `Origin` remain accepted); throttles `GET`/`HEAD /healthz` across all status codes with RFC 6585 `Retry-After` on `429`; `MCP_HTTP_TRUST_PROXY=true` requires `MCP_HTTP_TRUSTED_PROXY_CIDRS` + `MCP_HTTP_TRUSTED_PROXY_HOPS` (`1..10`); Kubernetes Secret/ConfigMap symlink mounts require explicit `MIKROTIK_ALLOW_SYMLINKS=true` (decoupled from `MIKROTIK_SKIP_PERMS_CHECK=true`).
- **Rate Limits, Body Cap & Audit Log:** Pre-parse `415` on non-JSON `Content-Type`, `1 MiB` body cap (`413`), IPv6 `/64`-normalized atomic rate limits (`60` reads/min, `15` mutations/min, plus dedicated `/healthz` limit with RFC 6585 `Retry-After`), `MCP_HTTP_REQUEST_TIMEOUT_MS` (`504`), serialized `stdin.end` / HTTP shutdown drains (`>= 5000ms` grace, `4500ms` HTTP drain), and `HttpAuditLogger` `0600` NDJSON audit logs (`MCP_HTTP_AUDIT_LOG_PATH`, `MCP_HTTP_AUDIT_MAX_BYTES` default `10485760`) rejecting raw `..` traversal segments and external ancestor symlinks while operating strictly on canonicalized paths (preserving symlinked trusted roots `$HOME`/`cwd`/`os.tmpdir()` via `src/security/symlinkGuard.ts`) with `principal_id` attribution and `.1` rotation.
- **Zero-Secret OTLP Tracing (DNS-Pinned):** Opt-in `MCP_OTLP_ENDPOINT` (with optional comma-separated `k=v` `MCP_OTLP_HEADERS`, never logged or interpolated into `ConfigValidationError`) exports **21** sanitized attributes + W3C `traceparent` over a DNS-pinned `undici` `Agent` (`otlpExporter.ts`), without self-cyclic stdio root spans, tracking `droppedSpans` on failed shutdown drains, and using `BigInt`-safe JSON logging.
- **Local Hardened Container, Enterprise QA & Ground-Truth Lab:** Build locally with `docker build -t mcp-mikrotik-rest:local .` and verify with `scripts/qa-docker-smoke.sh` (`UID 10001`, `--read-only`, default stdio `CMD`, HTTP+stdio `/healthz` HEALTHCHECK, internal HTTPS mock RouterOS; unified Node 26 base). Certified under QA-11X Enterprise via `scripts/certify-11x.sh` (Vitest `>= 95%` per-file line+branch coverage, targeted core-module Stryker `MSI >= 80%` with `annotations.ts` un-excluded, ShellCheck + BATS, `playwright-core` + `@axe-core/playwright` WCAG 2.1 AA, Karate, Perf/DAST/Chaos, OWASP ZAP incl. `POST /mcp` `tools/call` probes, real `$0` offline Promptfoo provider + Mode 1 `30/10/6` assertions, CycloneDX 1.5 SBOM, FINOS CALM `5` nodes / `5` relationships / `7` controls, ADRs `0001..0003`) and verified externally by [`tecno-consultores/mcp-mikrotik-lab`](https://github.com/tecno-consultores/mcp-mikrotik-lab) (`8` scenarios).
- **Live CHR Lab Verification (`38` Scenarios, `LIVE_CHR_TESTING.md`):** Automated `scripts/live-chr-suite.mjs` runs both offline via `--self-test-mock` (`MockRouterOsServer`) and against real RouterOS v7 CHR devices using a private gitignored `.local-lab/routers.csv` (`0600`), verifying `place-before` idempotent rollback, multi-step `:do {} on-error={}` + `verify_ping_target` auto-rollback, `/rest/console/inspect`, `remote_syslog_siem` (`>= 7.18`), CIS auto-remediation, SARIF/RoSGrid export, OTLP spans, HTTP RBAC, and Ed25519 baseline tamper detection — complemented by clean-room `scripts/smoke-npmjs-install.sh`.

---

## 3. CLI Lifecycle Manager (`9` Subcommands)

Bare interactive TTY invocation prints help instead of hanging; all **13** cleartext secret flags fail closed with exit code `2`. Config and file-export helpers share bottom-layer `src/security/symlinkGuard.ts` + `pathGuard.ts` lexical-to-real root rebasing (supporting symlinked trusted roots `$HOME`/`cwd`/`os.tmpdir()` across `init-inventory`, `install-skill`, `upgrade`, `saveGoldenSnapshot`, and `writeComplianceExportFile` while rejecting raw `..` traversal and external symlinks), 0-byte JSON & UTF-8 BOM (`jsonc.ts`), and `[[array_of_tables]]` preservation in Codex TOML stripping.

| Subcommand | Purpose |
| :--- | :--- |
| `serve [--transport stdio\|http] [--port 3000] [--read-only] [--stdio]` | Launch MCP server over `stdio` or Stateless Streamable HTTP. |
| `doctor [--offline] [--strict] [--json]` | Verify `0600` inventory, HTTPS/TOFU & native REST mTLS (`MIKROTIK_TLS_CLIENT_CERT_FILE` / `MIKROTIK_TLS_CLIENT_KEY_FILE`), RouterOS `>= 7.13`, TLS `/certificate` expiry, informational `approval_mode`/`approval_hint` diagnostics, caches, IDE drift, and structured SSRF-guarded `update_check` (`up_to_date` \| `update_available` \| `error` \| `skipped_offline`) alongside `npmjs_latest` / `latest_version` (respecting `--offline` / `MIKROTIK_OFFLINE=true`). |
| `init-inventory [--output <file>] [--force]` | Atomically create a `0600` YAML or JSON split-credential fleet inventory template. |
| `install-skill [--target auto\|...] [--dry-run] [--json]` | Atomically and idempotently install bundled `< 20 KB` `SKILL.md` with version stamp & typo guard. |
| `mcp-config [--client <name\|auto\|all>] [--approval-mode auto\|code-only\|elicitation-required] [--print\|--install]` *(alias `print-config`)* | Print or surgically merge JSONC-compatible MCP configs across **21** clients (including `--approval-mode code-only` for headless/daemon stdio hosts + Bash/Zsh/Fish completion parity; `.bak` backup, `0600`). |
| `upgrade [--cache-only] [--target auto] [--offline] [--dry-run] [--json]` | Emit structured SSRF-guarded `update_check` (alongside `npmjs_latest` / `latest_version`), validate `--target` first, safely purge stale `~/.npm/_npx` caches while excluding the active executing package root with anti-symlink confinement, and resync installed skills without silent in-memory self-updates. |
| `uninstall [--scope global\|workspace\|all] [--client <name\|all>]` | Cleanly remove IDE MCP entries and skills while preserving router inventories (scoping `uninstall --client <name>` away from workspace `.agents/skills/`). |
| `completion <bash\|zsh\|fish>` | Emit subcommand-scoped dynamic shell completion scripts with full global flag parity across Bash, Zsh, and Fish. |
| `export-compliance --format sarif\|rosgrid-bundle --output <file> [--router <id>] [--profile all\|base\|isp\|corp] [--online-cve] [--fail-on-critical]` | Write local `0600` SARIF 2.1.0 or RoSGrid Federation Bundle v1 report with SHA-256 digest (`--fail-on-critical` exits `1` on empty fleet and `2` on critical/`offline`/`error`/`FAIL_CLOSED`). |

!!! warning "Strict Hardening Defaults & Migration Notes"
    Operators upgrading existing deployments should verify six fail-closed defaults: (1) `remote_syslog_siem` & `CIS-1.15` require **1 `/system/logging` rule per topic** (OR semantics) and reject multi-severity AND or `system,debug`/`account,debug`/`system,!system` rules; (2) `CIS-1.06` remediation requires explicit `management_cidr` or routes to `manual_required`, and `plan_cis_remediation` rejects `mgmt_interface_list="all"`; (3) Safe Mode proposals are bound to the planning `principal_id` (`PROPOSAL_PRINCIPAL_MISMATCH`) and reject script-bearing `DELETE` rows (`NON_RECONSTRUCTIBLE_DELETE`); (4) Kubernetes Secret/ConfigMap symlink mounts require `MIKROTIK_ALLOW_SYMLINKS=true` while `HttpAuditLogger` rejects raw `..` traversal; (5) Streamable HTTP enforces literal `Host` (`400`), strict `MCP_HTTP_PUBLIC_URL` `Origin` (`403`, zero loopback fallback), `/healthz` CIDR scoping + `Retry-After` on `429`, 4-role RBAC scope consistency, and startup `RbacConfigError` on weak `MCP_HTTP_BEARER_TOKEN`; and (6) `mikrotik_query_readonly` blocks `41` sensitive paths + `44` mutating verbs and enforces `13` anti-OOM tables (`5` mandatory-filter tables including `ipv6/firewall/connection`).

!!! info "External SSRF Allowlist for `update_check` (`assertAllowedNpmRegistryUrl`)"
    Both `doctor` and `upgrade` restrict npm update checks in `src/security/ssrfGuard.ts` exclusively to `https://registry.npmjs.org/@sinfallas/mcp-mikrotik-rest/latest` (`HTTPS :443`, no userinfo/traversal/query/fragment, DNS-pinned public IP, `<= 64 KiB` cap, `<= 5000 ms` timeout, `maxRedirects <= 1` allowlisted, strict numeric `major.minor.patch` comparison, and fail-soft redacted errors `<= 200` chars). Passing `--offline` or `MIKROTIK_OFFLINE=true` guarantees zero external egress (`update_check.status: "skipped_offline"`).

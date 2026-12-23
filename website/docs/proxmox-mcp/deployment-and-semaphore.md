# Deployment, Semaphore REST & SARIF 2.1.0

`@sinfallas/mcp-proxmox-rest` ships production-hardened container artifacts, multi-mode HTTP authentication, opt-in Semaphore REST orchestration, `0600` compliance exports, and a `9`-subcommand CLI.

---

## 1. Hardened Non-Root Docker & Compose Deployment

The production [`Dockerfile`](https://github.com/tecno-consultores/mcp-proxmox-rest/blob/main/Dockerfile) and [`docker-compose.yml`](https://github.com/tecno-consultores/mcp-proxmox-rest/blob/main/docker-compose.yml) enforce strict container hardening (Trivy `0` HIGH/CRITICAL):

- Multi-stage local-build image (`mcp-proxmox-rest:local`) pinned by immutable `@sha256` base digests, executing strictly as **non-root UID `10001:10001`**.
- `read_only: true`, `cap_drop: [ALL]`, `no-new-privileges:true`, `/tmp` mounted `noexec,nosuid` (`64m`), `mem_limit: 256m`, `pids_limit: 128`.
- Loopback-bound port `127.0.0.1:8787:8787` and read-only `:ro` bind mount for `0600` `/config/proxmox.yaml`.
- Safe defaults baked in: `PROXMOX_ALLOW_WRITES=false`, `PROXMOX_TOOLSET_PROFILE=sre-ro`, `PROXMOX_APPROVAL_MODE=code-only`.

---

## 2. Stateless Streamable HTTP & Authentication (`serve --http`)

Launching `mcp-proxmox-rest serve --http` **fails closed (exit code `6`)** unless at least one authentication mechanism is configured:

| Environment Variable | Mechanism | Security Invariant |
| :--- | :--- | :--- |
| `PROXMOX_HTTP_TOKEN` | Static bearer token | Minimum `32` characters, constant-time comparison (`timingSafeEqual`). |
| `PROXMOX_RBAC_TOKENS_FILE` | `0600` scoped RBAC YAML | Per-principal `role` (`viewer`, `secops`, `operator`, `admin`), `scopes`, and `toolset_profile`. |
| `PROXMOX_JWT_PUBLIC_KEY_FILE` (+ `PROXMOX_JWT_ISSUER`, `PROXMOX_JWT_AUDIENCE`, optional `PROXMOX_JWT_ALG` default `ES256`) | Local `ES256`/`RS256` PEM | Offline verification enforcing RSA `>= 2048` / EC `P-256`, `crit` header rejection, numeric `nbf`, and `<= 30s` clock skew; no external JWKS call required. |
| `PROXMOX_OIDC_JWKS_URL`, `PROXMOX_JWT_ISSUER`, `PROXMOX_JWT_AUDIENCE`, `PROXMOX_JWT_ALG` (`RS256`\|`ES256`) | Multi-Tenant OIDC JWKS | Singleton persistent `OidcJwksVerifier` (`v1.2.1`: 30s anti-flood cooldown, 256 KiB cap, 128-bit IPv6/DNS SSRF allowlist, RSA `>= 2048` / EC `P-256`), `kid`-based key selection, bounded cache TTL (`<= 3600s`), `<= 30s` clock skew, fail-closed (`OFFLINE_BLOCKED` → HTTP `401`) when `PROXMOX_OFFLINE=true`, and RFC 9728 `authorization_servers` advertisement on `/.well-known/oauth-protected-resource`. |

HTTP endpoints, OWASP OSHP headers, rate limiting & RED telemetry (`v1.2.1`):
- **OWASP OSHP Headers & HTTP Hardening:** Emits `Strict-Transport-Security`, `Content-Security-Policy`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, and `X-Frame-Options: DENY` on every response, paired with per-client rate limiting (`429`), pre-parse `Content-Type` validation (`415`), Slowloris timeouts, graceful `413` handling (`> 1 MiB`), and a symlink-safe `0600` NDJSON audit sink (`O_NOFOLLOW` `fileGuard`).
- `POST /mcp` — Authenticated stateless Streamable HTTP JSON-RPC endpoint (`401` with RFC 9728 `WWW-Authenticate` header on missing/bad auth; `403` on disallowed `Host` or client CIDR; `413` on payloads `> 1 MiB`).
- `GET /metrics` — Authenticated Prometheus `0.0.4` RED telemetry endpoint exposing `mcp_proxmox_http_requests_total`, `mcp_proxmox_http_errors_total`, `mcp_proxmox_http_request_duration_ms_sum`, and `mcp_proxmox_http_request_duration_ms_count`.
- `GET /healthz` — Real container liveness probe (wired into Dockerfile/Compose `HEALTHCHECK`).
- `GET /.well-known/oauth-protected-resource` — RFC 9728 OAuth protected resource metadata.
- Additional HTTP & signing env vars: `PROXMOX_HTTP_HOST`, `PROXMOX_HTTP_PORT`, `PROXMOX_HTTP_ALLOWED_HOSTS`, `PROXMOX_HTTP_ALLOWED_CIDRS`, and `PROXMOX_PLAN_SIGNING_SECRET`.

---

## 3. Opt-In Semaphore UI HTTPS REST Connector

Instead of storing SSH private keys or embedding `ansible-core` inside the MCP server, `@sinfallas/mcp-proxmox-rest` delegates host-level OS remediation to [`ansible-semaphore-compose`](https://github.com/tecno-consultores/ansible-semaphore-compose) over HTTPS REST:

```bash
SEMAPHORE_URL=https://semaphore.corp.local
SEMAPHORE_API_TOKEN=...
SEMAPHORE_PROJECT_ID=1
SEMAPHORE_ALLOWED_TEMPLATE_IDS=10,12
```

- `proxmox_semaphore_list_templates` returns **only** templates matching `SEMAPHORE_ALLOWED_TEMPLATE_IDS`.
- `proxmox_semaphore_run_template` rejects any non-allowlisted template ID fail-closed and **requires a prior `--check` (`dry_run: true`) `dry_run_task_id` receipt** before dispatching a live `apply` task.
- `proxmox_export_remediation_bundle` automatically emits **`4` curated domain-mapped Semaphore playbooks** (`PVE-SEC`, `PVE-HA`, `PVE-STOR`, `PBS-BAK`) aligned with detected CIS findings.

---

## 4. Local `0600` SARIF 2.1.0 & Ops/HostGrid Federation Export

`proxmox_export_compliance_sarif` and CLI `mcp-proxmox-rest export-compliance --output-dir <dir>` emit:

- `<target>.sarif` (`0600`) + `<target>.sarif.sha256` (`0600`): **SARIF 2.1.0** with `partialFingerprints.primaryLocationLineHash`, 4 severities (`CRITICAL`..`LOW`), and recursive `SEC-06` secret redaction — ready for ingestion by [`qa-11x-hub`](../qa-11x/repos/qa-11x-hub.md) and [`ops-11x`](../ops-11x/index.md).
- `<target>.federation.json` (`0600`) + `.sha256` (`0600`): Ops/[HostGrid](../hostgrid/index.md) Federation Bundle v1 correlating PVE hypervisor FQDN inventories with [HostGrid](../hostgrid/index.md) Linux patching agents.

---

## 5. CLI Lifecycle (`9` Subcommands, `QA-CLI-TTY-01`)

Bare interactive TTY invocation prints concise help and exits `0` in `< 50 ms`; cleartext secret flags (`--token-secret`, `--password`, `--api-token`, `--secret`) fail closed with exit code `6`.

| Subcommand | Purpose |
| :--- | :--- |
| `serve [--stdio \| --http] [--host H] [--port P] [--check]` | Start live MCP server or validate config (`--check`). |
| `doctor [--live]` | Reports Node version (`>= 20.19.0` required by package), validates `PROXMOX_INVENTORY_FILE` (`0600`) and missing `token_secret_env` vars (exit code `6` if degraded), and runs optional `--live` HTTPS `/api2/json/version` probes (exit code `4` if unreachable) plus `docs_reachable` (`true` \| `false` \| `'skipped_offline'`). |
| `init-inventory [--output path]` | Emit or write a `0600` split-credential `proxmox.yaml` template directly to disk. |
| `install-skill [--dir path]` | Copies the complete bundled `< 20 KB` `assets/SKILL.md` for AI agents. |
| `mcp-config` (`print-config`) | Output ready-to-paste `mcpServers` JSON snippet. |
| `export-compliance --output-dir <dir> [--target id] [--offline-baseline]` | Runs live inventory CIS audit by default (or offline baseline with `--offline-baseline` / no inventory), writing `0600` SARIF 2.1.0 + Federation Bundle v1 + `.sha256`. |
| `completion [bash\|zsh\|fish]` | Emits executable shell completion scripts (`complete`, `#compdef`, `complete -c`). |
| `upgrade` / `uninstall` | Print deterministic `pnpm` lifecycle instructions. |

### Deterministic CLI Exit Codes (`src/security/errors.ts`)

| Exit Code | Constant | Meaning & Typical Trigger |
| :---: | :--- | :--- |
| **`0`** | `EXIT_SUCCESS` | Command, `--help`, `--check`, `doctor`, or `export-compliance` succeeded cleanly. |
| **`1`** | `EXIT_RUNTIME` | Unexpected runtime or unhandled execution error. |
| **`2`** | `EXIT_CONFIG` | Invalid CLI arguments, unknown subcommand, or malformed configuration. |
| **`4`** | `EXIT_TRANSPORT` | Live HTTPS REST transport unreachable (e.g., `doctor --live` node failure or `CIRCUIT_OPEN`). |
| **`6`** | `EXIT_GUARDRAIL` | Fail-closed security guardrail (`PERMISSION_DENIED`, `SYMLINK_FORBIDDEN`, `CLEARTEXT_SECRET_FORBIDDEN`, `HTTPS_REQUIRED`, `SSRF_BLOCKED`, `OFFLINE_BLOCKED`, `TLS_PIN_MISMATCH`, missing auth on `serve --http`, or degraded `doctor` inventory). |

---

## 6. Distribution, Official MCP Registry & QA-11X Enterprise (`v1.2.1` GA)

- **Official MCP Registry (`server.json`):** Published live as [`io.github.tecno-consultores/mcp-proxmox-rest`](https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.tecno-consultores/mcp-proxmox-rest) (`v1.2.1`) alongside [`@sinfallas/mcp-proxmox-rest@1.2.1`](https://www.npmjs.com/package/@sinfallas/mcp-proxmox-rest) on npmjs.
- **100% Local Rule-Zero Docker Release Pipeline:** Published exclusively from a local hardened non-root Docker container via `scripts/publicar-mcp.sh` (`pnpm publish` inside `sinfallas/base-node-ionic:26` + SHA-256 verified `mcp-publisher v1.8.16` for the Official MCP Registry), with zero cloud CI/CD release workflows (`.github/workflows/release.yml` removed; only PR QA runs in `.github/workflows/qa-11x-pr.yml`).
- **QA-11X Enterprise Certification (`v1.2.1` @ `2dacfec`):** `93/93` Vitest tests (`99.7%` lines / `97.73%` branches), **`80.54%` Stryker MSI**, `7/7` BATS, DAST PASS (`test/dast-audit.mjs`), Mode 1 `$0` Tool-Poisoning + Promptfoo LLM Red Team `5/5`, `0` AST cycles (`src/proxmox -> security/policy.ts`), `0` ESLint warnings (`CC <= 5`), `0` STIG/OWASP findings, `0` Trivy HIGH/CRITICAL findings, FINOS CALM `8/7/3`, L12 chaos Compose profile (`docker-compose.chaos.yml`), L13 trimodal fixtures, and standalone Ground-Truth lab [`tecno-consultores/mcp-proxmox-lab`](https://github.com/tecno-consultores/mcp-proxmox-lab) (`v1.0.0`, `6/6` scenarios).

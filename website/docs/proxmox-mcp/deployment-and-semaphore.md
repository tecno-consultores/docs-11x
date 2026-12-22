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
| `PROXMOX_JWT_PUBLIC_KEY_FILE` (+ `PROXMOX_JWT_ISSUER`, `PROXMOX_JWT_AUDIENCE`, optional `PROXMOX_JWT_ALG` default `ES256`) | Local `ES256`/`RS256` PEM | Offline verification with `<= 30s` clock skew; no external JWKS call required. |
| `PROXMOX_OIDC_JWKS_URL`, `PROXMOX_JWT_ISSUER`, `PROXMOX_JWT_AUDIENCE`, `PROXMOX_JWT_ALG` (`RS256`\|`ES256`) | Multi-Tenant OIDC JWKS | HTTPS-only SSRF allowlist (`validateTargetUrl`), `kid`-based key selection, bounded in-memory cache TTL (`<= 3600s`), `<= 30s` clock skew, strict fail-closed (`OFFLINE_BLOCKED` → HTTP `401`) when `PROXMOX_OFFLINE=true`, and RFC 9728 `authorization_servers` advertisement on `/.well-known/oauth-protected-resource`. |

HTTP endpoints, OWASP OSHP headers & RED telemetry (`v1.2.0`):
- **OWASP OSHP Headers on Every Response:** `Strict-Transport-Security`, `Content-Security-Policy`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, and `X-Frame-Options: DENY`.
- `POST /mcp` — Authenticated stateless Streamable HTTP JSON-RPC endpoint (`401` with RFC 9728 `WWW-Authenticate` header on missing/bad auth; `403` on disallowed `Host` or client CIDR; `413` on payloads `> 1 MiB`).
- `GET /metrics` — Authenticated Prometheus `0.0.4` RED telemetry endpoint exposing `mcp_proxmox_http_requests_total`, `mcp_proxmox_http_errors_total`, `mcp_proxmox_http_request_duration_ms_sum`, and `mcp_proxmox_http_request_duration_ms_count`.
- `GET /healthz` — Lightweight JSON liveness probe.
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

---

## 6. Distribution, Official MCP Registry & QA-11X Enterprise (`v1.2.0` GA)

- **Official MCP Registry (`server.json`):** Published live as [`io.github.tecno-consultores/mcp-proxmox-rest`](https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.tecno-consultores/mcp-proxmox-rest) (`v1.2.0`) alongside [`@sinfallas/mcp-proxmox-rest@1.2.0`](https://www.npmjs.com/package/@sinfallas/mcp-proxmox-rest) on npmjs.
- **100% Local Rule-Zero Docker Release Pipeline:** Published exclusively from a local hardened non-root Docker container via `scripts/publicar-mcp.sh` (`pnpm publish` inside `sinfallas/base-node-ionic:26` + SHA-256 verified `mcp-publisher v1.8.16` for the Official MCP Registry), with zero cloud CI/CD release workflows (`.github/workflows/release.yml` removed; only PR QA runs in `.github/workflows/qa-11x-pr.yml`).
- **QA-11X Enterprise Certification (`v1.2.0`):** `41/41` EARS requirements `PASS`, `84/84` tests (`21` suites), `99.89%` line / `97.87%` branch / `99.65%` function coverage, `81.14%` Stryker MSI, `0` ESLint warnings (`CC <= 5`), `0` STIG/OWASP findings, `0` Trivy HIGH/CRITICAL findings, FINOS CALM `8/7/3`, L12 chaos Compose profile (`docker-compose.chaos.yml`), L13 trimodal fixtures, and isolated `--prod` `.tgz` tarball smoke verification.

# Security, DISA STIG V6R5, SIEM & `hostgrid-mcp` (`10` Tools)

HostGrid is hardened for regulated and air-gapped environments, combining DISA STIG V6R5 authentication controls, PostgreSQL-enforced WORM immutability, dual Syslog RFC 5424/5425 telemetry, and an RBAC-enforced MCP server.

---

## 1. DISA STIG V6R5 Controls & Fail-Fast Production Guard

- **Authentication & Lockout:** Minimum password length `>= 15` characters, constant-time Argon2id hashing with password reuse history (`HOSTGRID_PASSWORD_HISTORY_DEPTH=5`), automatic account lockout after `3` consecutive failed logins (`15` minutes, HTTP `423 Locked`), and `AU-2` audit logging of authentication failures.
- **Session Lifecycle:** Short-lived `15`-minute JWT access tokens with absolute session TTL (`sat`), sliding refresh (`POST /api/v1/auth/refresh`), server-side revocation (`revoked_tokens`, `token_version` bump on password change/reset), full client storage purge on `logout()`, and **`10`-minute privileged (`admin`/`approver`)** / `15`-minute standard Web Console inactivity auto-logout.
- **Offline TOTP MFA & Step-Up MFA:** Two-step RFC 6238 TOTP with replay prevention (`mfa_last_totp_step`), offline SVG QR generation (ISO/IEC 18004, zero external calls), `8` single-use recovery codes (regenerable via `/api/v1/auth/mfa/recovery-codes/regenerate`), and mandatory **Step-Up MFA** (`X-HostGrid-StepUp-Code`) on patch plan approvals/execution and Vault rotation.
- **Fail-Fast Production Boot, Proxy Anti-Spoofing & SSRF (`v0.3.1+`):** When `HOSTGRID_ENV=production`, startup fails closed if SQLite is configured, `HOSTGRID_VAULT_KEYRING_JSON` or `HOSTGRID_AUDIT_HMAC_KEY` (`>= 32` chars) is missing, or `HOSTGRID_UVICORN_WORKERS > 1` is paired with `HOSTGRID_RATE_LIMIT_BACKEND=memory`. Rate limiting resolves rightmost trusted-hop `XFF` (`HOSTGRID_TRUSTED_PROXY_CIDRS`), ignores `X-Forwarded-Proto` unless `trust_proxy_headers=True`, and webhook egress enforces `not addr.is_global` (unwrapping IPv4-mapped IPv6 and blocking CGNAT/cloud metadata). Both FastAPI and Nginx emit OWASP OSHP headers and restrict upstream proxying to `proxy_ssl_protocols TLSv1.3;`.

---

## 2. Cryptography, WORM Immutability & Supply Chain

| Control | Implementation Proof |
| :--- | :--- |
| **PostgreSQL WORM Audit Chain (HMAC-Keyed)** | Migration `0006` installs trigger `trg_audit_logs_worm_immutable` (`BEFORE UPDATE OR DELETE` on `audit_logs`); runtime uses `NOSUPERUSER NOBYPASSRLS` role `hostgrid_app` and `v0.3.1+` chains entries with **HMAC-SHA256** (`HOSTGRID_AUDIT_HMAC_KEY`) under `pg_advisory_xact_lock`, verifiable via `verify_worm_audit`. |
| **Vault AES-256-GCM Keyring** | `VaultCryptoEnvelope` encrypts webhook secrets and sensitive credentials with versioned `kid` keys, AAD binding, ephemeral buffer zeroization (`ephemeral_secret_buffer`), and live rotation via `/api/v1/vault/rotate-secrets`. |
| **Air-Gapped `.bundle` Integrity** | Supports Ed25519 asymmetric signatures and **HKDF-SHA256** host-derived HMAC (`salt=hostgrid-bundle-hmac-v1`). |
| **Portable Tool & Parser Hardening** | Portable Lynis tarballs enforce **fail-closed Ed25519** verification (`HOSTGRID_TOOL_BUNDLE_PUBKEY_B64`), SHA-256 checks, and streaming tar-bomb caps (`MAX_TAR_MEMBERS=2000` + decompressed byte ceiling) with synchronized `180s` upload/proxy timeouts before executing under `/opt/hostgrid/tools/`. Offline OVAL XML parsing uses `defusedxml` (anti-XXE). |
| **CycloneDX 1.5 SBOM & Base Images** | `make sbom` generates exact CycloneDX 1.5 SBOMs from frozen lockfiles (`uv.lock`, `package-lock.json`, `go.mod`, with optional Ed25519 signing; `hostgrid-sbom.cdx.json` + `SHA256SUMS` published in [GitHub Release `v0.3.2`](https://github.com/tecno-consultores/HostGrid/releases/tag/v0.3.2)). Hardened multi-arch `v0.3.2` images (`5ef1d44`: `golang:1.27.5-alpine3.25`, `alpine:3.25.1`, `python:3.12.16-alpine3.25`, `nginx:1.30.9-alpine` + `apk upgrade --no-cache`) pass Trivy OCI with `0 HIGH/CRITICAL` and zero `/var/run/docker.sock` mounts. |

---

## 3. Dual Logging & Post-Commit SIEM (RFC 5424 / RFC 5425)

1. **Container Logging:** `deploy/docker-compose.yml` defaults to bounded `json-file` rotation (`10m × 5`) so deployments start cleanly without a local Syslog daemon. Adding `deploy/docker-compose.syslog.yml` enables real RFC 5424 forwarding (`driver: syslog`, `syslog-format: rfc5424`, `tag: hostgrid/{{.Name}}`).
2. **Post-Commit SIEM Sink (`HOSTGRID_SYSLOG_SIEM_URL`):** `append_audit_log` hooks SQLAlchemy's `after_commit` with non-blocking asynchronous `threading.Condition` flushing (`syslog_sink.py`) so WORM security events are transmitted **only after PostgreSQL confirms `COMMIT`** (rolled-back transactions emit zero false alerts). Supports `udp://`, `tcp://`, and octet-counted **TLS 1.3 RFC 5425** (`tls://host:port` + `HOSTGRID_SYSLOG_CA_CERT`).
3. **Observability Metrics:** Exposes Prometheus `0.0.4` telemetry at `/metrics` (token-protected) and `/api/v1/ops/metrics` (authenticated `viewer+`), including `hostgrid_syslog_dropped_total` and outbox/job queue gauges aggregated across workers via `HOSTGRID_METRICS_MULTIPROC_DIR`.

---

## 4. `hostgrid-mcp` (`10` Tools — JSON-RPC 2.0 over RBAC)

HostGrid bundles an authenticated **MCP server** (`serverInfo: hostgrid-mcp`, `v0.3.2`, `GPL-3.0-only`) bound directly to domain services (`server/app/mcp/tools.py`).

### Transports & Authentication

- **HTTP Transport:** `POST /api/v1/mcp` with `Authorization: Bearer <HOSTGRID_JWT>`.
- **Stdio Transport:** `python3 -m app.mcp --stdio` (inside `server/` or via `docker compose exec -i -T server python3 -m app.mcp --stdio`) with `HOSTGRID_MCP_TOKEN=<HOSTGRID_JWT>` (inherits `HOSTGRID_DATABASE_URL` inside the container, or accepts it via env). Implements the `QA-CLI-TTY-01` anti-hang guard (invoking without `--stdio` on an interactive TTY prints help and exits `0`).

### Complete Tool Inventory (`9` Read-Only + `1` Governed Proposal)

| # | Tool Name | Mode | Required RBAC | Purpose |
| :-: | :--- | :---: | :--- | :--- |
| 1 | `list_hosts` | RO | `viewer+` | List monitored Linux hosts filtered by OS, EOL status, connectivity mode, and repo health. |
| 2 | `get_host_detail` | RO | `viewer+` | Fetch hardware/OS metadata, Capability Probe output, and latest snapshot summary. |
| 3 | `get_snapshot_drift` | RO | `viewer+` | Compute new, resolved, and persisted posture findings for a snapshot. |
| 4 | `list_snapshot_findings` | RO | `viewer+` | List normalized security findings filtered by severity and category. |
| 5 | `search_cves` | RO | `viewer+` | Reverse-search impacted fleet hosts by CVE identifier or package name. |
| 6 | `export_host_report` | RO | `viewer+` | Export latest host posture report in `json`, `sarif`, `markdown`, or `html`. |
| 7 | `list_eol_catalog` | RO | `viewer+` | Query offline Linux distribution End-of-Life reference entries. |
| 8 | `verify_worm_audit` | RO | `viewer+` | Verify full SHA-256 hash-chain integrity across the PostgreSQL WORM `audit_logs` table. |
| 9 | `list_patch_plans` | RO | `viewer+` | List governed patching plans and current state-machine status. |
| 10 | `propose_patch_plan` | **Mut (Draft)** | **`operator` / `admin`** | Create a governed `PatchPlan` draft (`canary_percent`, `max_wave_percent`, `safe_mode_enabled`, `max_failed_hosts`, `idempotency_key`). |

!!! warning "`OPS-DEPLOY-GATE-01` Alignment — AI Agents Never Execute Live Patches"
    `propose_patch_plan` can **only** create a governed plan draft. Executing packages on real Linux hosts always requires: (1) completed `REPO_PRECHECK` + `Dry-Run` with offline rollback prefetch, (2) human `Maker-Checker` approval (`approver != creator`) with live **Step-Up MFA**, and (3) a host agent explicitly running with `--allow-mutation`.

Next: [Quickstart & HA Deployment](quickstart-and-deployment.md) · [MCP Catalog (`135` Tools)](../mcp/index.md) · [Ecosystem Map & `mcp_config.json`](../integration/ecosystem-map-and-setup.md).

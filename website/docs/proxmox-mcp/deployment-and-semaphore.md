# Deployment, Guest Provisioning & SARIF 2.1.0

`@sinfallas/mcp-proxmox-rest` ships production-hardened container artifacts, multi-mode HTTP authentication, curated LXC/VM guest provisioning over official `/api2/json` REST APIs, `0600` compliance & guest blueprint exports, optional legacy Semaphore REST integration, and a `10`-subcommand CLI.

---

## 1. Hardened Non-Root Docker & Compose Deployment

The production [`Dockerfile`](https://github.com/tecno-consultores/mcp-proxmox-rest/blob/main/Dockerfile) and [`docker-compose.yml`](https://github.com/tecno-consultores/mcp-proxmox-rest/blob/main/docker-compose.yml) enforce strict container hardening (Trivy `0` HIGH/CRITICAL):

- Multi-stage local-build image (`mcp-proxmox-rest:local`) with runtime stage pinned to `node:24-slim@sha256:<DIGEST>`: `Dockerfile` defaults strictly to **non-root `USER 10001:10001`**, while `docker-compose.yml` supports `user: '${PROXMOX_UID:-10001}:${PROXMOX_GID:-10001}'`, mounts `${PROXMOX_CONFIG_HOST_DIR:-./config}:/config:ro`, and loads optional `env_file: ${PROXMOX_ENV_FILE:-.env}` (`required: false`) so operators mounting local `0600` inventories can match host UID/GID without `chown` — verified end-to-end against unmodified production `docker-compose.yml` by `./scripts/qa.sh e2e` (TLS 1.3 replay container + `docker inspect` + MCP SDK + live BDD assertions).
- `read_only: true`, `cap_drop: [ALL]`, `no-new-privileges:true`, `/tmp` mounted `noexec,nosuid` (`64m`), `mem_limit: 256m`, `pids_limit: 128`.
- Loopback-bound port `127.0.0.1:8787:8787`, read-only `:ro` directory mount `${PROXMOX_CONFIG_HOST_DIR:-./config}:/config:ro`, and direct loopback-only `GET /healthz` exemption (loopback socket + loopback `Host` + zero forwarding headers) so Docker `HEALTHCHECK` passes even when `PROXMOX_HTTP_ALLOWED_HOSTS` / `PROXMOX_HTTP_ALLOWED_CIDRS` restrict external traffic.
- Safe defaults baked in: `PROXMOX_ALLOW_WRITES=false`, `PROXMOX_TOOLSET_PROFILE=sre-ro`, `PROXMOX_APPROVAL_MODE=code-only`.

---

## 2. Stateless Streamable HTTP & Authentication (`serve --http`)

Launching `mcp-proxmox-rest serve --http` enforces fail-closed parsing on all boolean/port/timeout/ID env vars (`EXIT_CONFIG = 2` on invalid values instead of silent fallbacks), pre-validates bearer length (`>= 32`), CIDRs, PEM strength, RBAC YAML syntax, `PROXMOX_JWT_ALG`, and required `PROXMOX_PLAN_SIGNING_SECRET` (when `PROXMOX_ALLOW_WRITES=true`), and **fails closed** unless at least one authentication mechanism is configured — allowing **`PROXMOX_APPROVAL_MODE=code-only` exclusively** on stateless HTTP (rejecting both `auto` and `elicitation-required` at startup with `EXIT_CONFIG = 2`):

| Environment Variable | Mechanism | Security Invariant |
| :--- | :--- | :--- |
| `PROXMOX_HTTP_TOKEN` | Static bearer token | Minimum `32` characters, constant-time comparison (`timingSafeEqual`). |
| `PROXMOX_RBAC_TOKENS_FILE` | `0600` scoped RBAC YAML | Per-principal `role` (`viewer`, `secops`, `operator`, `admin`), `scopes`, and `toolset_profile`, capped by `ROLE_MAX_SCOPES` role ceilings (`proxmox_plan_remediation` requires `proxmox:mutate`, excluded from `viewer`). |
| `PROXMOX_JWT_PUBLIC_KEY_FILE` (+ `PROXMOX_JWT_ISSUER`, `PROXMOX_JWT_AUDIENCE`, optional `PROXMOX_JWT_ALG` default `ES256`) | Local `ES256`/`RS256` PEM | Offline verification prioritizing immutable `sub` over `preferred_username` (preserving `displayName`), enforcing RSA `>= 2048` / EC `P-256`, `crit` header rejection, strict `typ` allowlist (`ALLOWED_JWT_TYPES`), numeric `iat` & `nbf`, `scope: ""` fallthrough to `scopes[]`, `ROLE_MAX_SCOPES` ceiling, and `<= 30s` clock skew; no external JWKS call required. |
| `PROXMOX_OIDC_JWKS_URL`, `PROXMOX_JWT_ISSUER`, `PROXMOX_JWT_AUDIENCE`, `PROXMOX_JWT_ALG` (`RS256`\|`ES256`) | Multi-Tenant OIDC JWKS | Singleton persistent `OidcJwksVerifier` with JWT pre-validation before network fetch, `inFlightFetch` stampede deduplication, per-`kid` bounded negative cooldown, JWK `use` (`sig`)/`alg` validation, fail-closed empty-key handling preserving stale cache, DNS-pinned `undici` connector + `allowedCidrs` verification, `readStreamBounded` 256 KiB cap, `15m` `stale-if-error` fallback, 128-bit IPv6/DNS SSRF allowlist, RSA `>= 2048` / EC `P-256`, `ROLE_MAX_SCOPES` ceiling, bounded cache TTL (`<= 3600s`), `<= 30s` clock skew, fail-closed (`OFFLINE_BLOCKED` → HTTP `401`) when `PROXMOX_OFFLINE=true`, and RFC 9728 `authorization_servers` advertisement on `/.well-known/oauth-protected-resource`. |

HTTP endpoints, OWASP OSHP headers, rate limiting & RED telemetry:
- **OWASP OSHP Headers, `Origin`, Unified Pre-DNS SSRF & HTTP Hardening:** Emits HTTPS-only `Strict-Transport-Security` plus `Content-Security-Policy`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, and `X-Frame-Options: DENY`, enforces fail-closed `Origin` header validation against `PROXMOX_HTTP_ALLOWED_HOSTS` / `PROXMOX_HTTP_PUBLIC_ORIGIN` (returning HTTP `403 FORBIDDEN_ORIGIN` on disallowed browser origins), applies unified pre-DNS `validateTargetUrlPreDns` with redacted malformed-URL errors across `restClient.ts`, `oidcJwks.ts`, and `semaphore/client.ts` (strictly rejecting trailing-slash/non-decimal CIDR prefixes such as `10.10.0.1/`, `::1/`, `0x10`, and blocking residual `%` in `externalFetch.ts`), resolves `X-Forwarded-For` right-to-left skipping `PROXMOX_HTTP_TRUSTED_PROXIES` (case-insensitively stripping `::ffff:` so forged leftmost headers cannot spoof `allowedClientCidrs`, rate limits, or audit IP attribution), pairs a bounded LRU per-client rate limiter (keeping blocked attackers MRU, `429`, `/healthz` exempt), pre-parse `Content-Type` validation (`415`), Node 20+ constructor-level `headersTimeout`/`requestTimeout`/`keepAliveTimeout`/`connectionsCheckingInterval`, graceful `413` handling (`> 1 MiB`), async persistent `O_APPEND | O_NOFOLLOW` `0600` NDJSON audit sink (`fileGuard`, with `createNdjsonAuditSink` error hook wired to `mcp_proxmox_audit_errors_total` and awaited `auditSink.close()` on HTTP shutdown), and `closeAllConnections()` on shutdown.
- `POST /mcp` — Authenticated stateless Streamable HTTP JSON-RPC endpoint (`401` with RFC 9728 `WWW-Authenticate` header on missing/bad auth; `403` on disallowed `Host`, `Origin`, or client CIDR; `413` on payloads `> 1 MiB`).
- `GET /metrics` — Authenticated Prometheus `0.0.4` RED telemetry endpoint requiring `proxmox:audit` scope and exposing `mcp_proxmox_http_requests_total`, `mcp_proxmox_http_errors_total`, `mcp_proxmox_http_request_duration_ms_sum`, `mcp_proxmox_http_request_duration_ms_count`, and `mcp_proxmox_audit_errors_total`.
- `GET /healthz` — Real container liveness probe exempt from rate limiting, with direct loopback-only exemption (loopback socket + loopback `Host` + zero forwarding headers) wired into Dockerfile/Compose `HEALTHCHECK`.
- `GET /.well-known/oauth-protected-resource` — RFC 9728 OAuth protected resource metadata.
- Additional HTTP, runtime & security env vars: `PROXMOX_HTTP_HOST`, `PROXMOX_HTTP_PORT`, `PROXMOX_HTTP_ALLOWED_HOSTS`, `PROXMOX_HTTP_ALLOWED_CIDRS`, `PROXMOX_HTTP_TRUSTED_PROXIES`, `PROXMOX_HTTP_PUBLIC_ORIGIN`, `PROXMOX_PLAN_SIGNING_SECRET`, `PROXMOX_STDIO_SCOPES`, `PROXMOX_TASK_TIMEOUT_MS`, `PROXMOX_BASELINE_DIR` (mandatory for `proxmox_diff_config`), `PROXMOX_MANIFEST_DIR` (confines `proxmox_export_guest_blueprint` & `proxmox_provision_guest` `export_manifest` writes with `0700`/`0600` + `.sha256` `O_EXCL`), `PROXMOX_NVD_ENABLED`, `PROXMOX_NVD_API_KEY`, `SEMAPHORE_TLS_CA_FILE`, per-target `tls_ca_file` (`0600`), and `PROXMOX_EXPORT_DIR` (defaults to `$XDG_STATE_HOME/mcp-proxmox-rest/exports`).

---

## 3. Direct Wave 3 Provisioning (`proxmox_provision_guest` + `myapt`/`.deb`) & Optional Legacy Semaphore

Under **Ops-11X Wave 3**, Ansible and Semaphore are **no longer part of the canonical Ops-11X stack**. On-premise Proxmox guest creation and Linux hardening execute directly without `bpg/proxmox`, custom Golden Templates, or `root@pam` tickets:

1. **Provision LXC or QEMU VM (`proxmox_provision_guest`, `full` profile):** Evaluates true Linux RAM headroom (`memory.available` → `total - used` → `memory.free`) and provisions over `PVEAPIToken` with Safe Mode v2 + `PlanStore` (supporting optional HMAC-signed `swap_mb`/`nameserver` on LXC, `onboot`/`description` on LXC & QEMU, and `network.firewall=true` default):
   - **LXC from official `ostemplate` (`require_docker_features: true`):** Uses official Ubuntu 26.04 templates, injects `ssh-public-keys`, omits `features` (respecting Proxmox `PVE::LXC` token restriction), creates the container stopped (`start: false`), and emits a `manual_next_step` so the human enables `Nesting + keyctl` in the PVE UI and starts the guest.
   - **Curated LXC Template Clone (`template_vmid`, mutually exclusive with `ostemplate`):** Clones a verified template (`template === 1`, `full: 1`, blocking `unprivileged === 0` unless `approve_privileged_lxc: true`), inherits template-baked SSH keys (rejecting `ssh_public_keys` fail-closed), runs grow-only `rootfs` resize only when `disk_gb` is explicitly provided, and omits `manual_next_step` (`start: true`) whenever the template already declares `nesting=1` and `keyctl=1` — without ever sending `features` over `PVEAPIToken`.
   - **QEMU Cloud-Init VM:** Clones/configures with URL-encoded `sshkeys` + `ipconfig0` + `start: true` (100% hands-free).
   - **Post-Create PBS Check:** Verifies Proxmox Backup Server coverage automatically.
2. **Harden Linux Guest via Signed `.deb` Packages:** Connect via SSH (or `cloud-init`) and run the native DEB822 Day-0 bootstrap (`ppa:sinfallas/stuff`, OpenPGP v4 fingerprint `6CBDF4AC1D98F36A67068B77AF4A89A7FBBEBFF2`) → `myapt` → `midocker` + `ops-11x-target-host` / `ops-11x-runner-host` (see [Launchpad `.deb` Packaging](../ops-11x/packaging-launchpad.md)).

### Optional Legacy / Third-Party Semaphore UI HTTPS REST Connector

For environments that still maintain an existing [`ansible-semaphore-compose`](https://github.com/tecno-consultores/ansible-semaphore-compose) instance, `@sinfallas/mcp-proxmox-rest` retains its opt-in HTTPS REST connector as a strictly optional third-party integration:

```bash
SEMAPHORE_URL=https://semaphore.corp.local
SEMAPHORE_API_TOKEN=...
SEMAPHORE_PROJECT_ID=1
SEMAPHORE_ALLOWED_TEMPLATE_IDS=10,12
```

- `proxmox_semaphore_list_templates` returns **only** templates matching `SEMAPHORE_ALLOWED_TEMPLATE_IDS`.
- `proxmox_semaphore_run_template` rejects any non-allowlisted template ID fail-closed, requires an explicit `target_id` matching an inventory target with `allow_writes: true` on `mode="apply"` (`dry_run=false`), preserves reverse-proxy subpaths, supports corporate `SEMAPHORE_TLS_CA_FILE`, propagates `PROXMOX_ALLOWED_CIDRS` / `PROXMOX_OFFLINE`, bounds the anti-replay cache, supports Semaphore `v2.10+` dual `params.dry_run` + top-level `dry_run` receipts, enforces positive safe integer `dry_run_task_id`, reserves in-flight verification against concurrent replay TOCTOU (`inFlightDryRunTasks`), fails closed on empty/missing/unparseable task timestamps, and **requires a prior `--check` (`dry_run: true`) `dry_run_task_id` receipt** before dispatching a live `apply` task.
- `proxmox_export_remediation_bundle` continues to emit domain-mapped bundles (`PVE-SEC`, `PVE-HA`, `PVE-STOR`, `PBS-BAK`) for legacy consumers.

---

## 4. Local `0600` SARIF 2.1.0 & Ops/HostGrid Federation Export

`proxmox_export_compliance_sarif` computes CIS reports server-side (no client-supplied `cis_report`), confines writes via `realpath` within `PROXMOX_EXPORT_DIR`, and writes atomically with `O_CREAT | O_EXCL | O_NOFOLLOW` mode `0600`; alongside CLI `mcp-proxmox-rest export-compliance --output-dir <dir>`, it emits:

- `<target>.sarif` (`0600`) + `<target>.sarif.sha256` (`0600`): **SARIF 2.1.0** with `partialFingerprints.primaryLocationLineHash`, 4 severities (`CRITICAL`..`LOW`), and recursive `SEC-06` secret redaction — ready for ingestion by [`qa-11x-hub`](../qa-11x/repos/qa-11x-hub.md) and [`ops-11x`](../ops-11x/index.md).
- `<target>.federation.json` (`0600`) + `.sha256` (`0600`): Ops/[HostGrid](../hostgrid/index.md) Federation Bundle v1 correlating PVE hypervisor FQDN inventories with [HostGrid](../hostgrid/index.md) Linux patching agents.

---

## 5. CLI Lifecycle (`10` Subcommands, `QA-CLI-TTY-01`)

Bare interactive TTY invocation prints concise help and exits `0` in `< 50 ms`; cleartext secret flags (`--token-secret`, `--password`, `--api-token`, `--secret`) fail closed via `assertNoSecretCliFlags` across all commands — including direct `doctor --live` and `export-compliance` invocations — with exit code `6` (`EXIT_GUARDRAIL`).

| Subcommand | Purpose |
| :--- | :--- |
| `serve [--stdio \| --http] [--host H] [--port P] [--check]` | Start live MCP server or validate config (`--check`). |
| `doctor [--live] [--offline]` | Reports package `version` and Node version (`>= 20.19.0` required by package), validates `PROXMOX_INVENTORY_FILE` (`0600`) and missing `token_secret_env` vars (exit code `6` if degraded; works even without `PROXMOX_INVENTORY_FILE`, reporting `inventory_status: "NOT_CONFIGURED"`), and runs optional `--live` HTTPS `/api2/json/version` probes (exit code `4` if unreachable) in parallel with `docs_reachable` (`true` \| `false` \| `'skipped_offline'`) and SSRF-guarded npm `update_check` (`up_to_date` \| `update_available` \| `error` \| `skipped_offline`, fail-soft without altering probe exit codes; zero egress under `--offline` or `PROXMOX_OFFLINE=true`). |
| `init-inventory [--output path] [--force]` | Emit or write a `0600` split-credential `proxmox.yaml` template directly to disk (requires `--force` to overwrite an existing file). |
| `install-skill [--dir path]` | Copies the complete bundled `< 20 KB` `assets/SKILL.md` for AI agents. |
| `mcp-config` (`print-config`) | Output ready-to-paste `mcpServers` JSON snippet (`print-config` registered in `CLI_SUBCOMMANDS`). |
| `export-compliance --output-dir <dir> [--target id] [--offline-baseline]` | Runs live inventory CIS audit by default (or offline baseline with `--offline-baseline` / no inventory), writing `0600` SARIF 2.1.0 + Federation Bundle v1 + `.sha256`. |
| `export-blueprint --target <id> --vmid <id> [--type lxc\|qemu] [--output <file>]` | Exports a deterministic, `SEC-06`-redacted `guest-blueprint-v1` JSON blueprint (`0600` + `.sha256`) replayable with `proxmox_provision_guest`. |
| `completion [bash\|zsh\|fish]` | Emits executable shell completion scripts (`complete`, `#compdef`, `complete -c`). |
| `upgrade` / `uninstall` | Print deterministic `pnpm` lifecycle instructions. |

!!! info "External SSRF Allowlist for `doctor --live` (`assertAllowedNpmRegistryUrl`)"
    Opt-in npm update checks in `src/security/externalFetch.ts` allowlist exclusively `https://registry.npmjs.org/@sinfallas/mcp-proxmox-rest/latest` (`HTTPS :443`, public-IP DNS validation, no userinfo/traversal/query/fragment, `<= 64 KiB` streaming cap, `<= 5000 ms` timeout, `maxRedirects <= 1` allowlisted, redacted error `<= 200` chars), emitting `upgrade_command` (`npx -y @sinfallas/mcp-proxmox-rest@latest --version`) when a newer release exists and enforcing zero external egress under `--offline` or `PROXMOX_OFFLINE=true` (`update_check.status: "skipped_offline"`).

### Deterministic CLI Exit Codes (`src/security/errors.ts`)

| Exit Code | Constant | Meaning & Typical Trigger |
| :---: | :--- | :--- |
| **`0`** | `EXIT_SUCCESS` | Command, `--help`, `--check`, `doctor`, or `export-compliance` succeeded cleanly. |
| **`2`** | `EXIT_CONFIG` | Invalid CLI arguments, unknown subcommand, malformed configuration, or invalid HTTP approval mode (`PROXMOX_APPROVAL_MODE=auto`). |
| **`4`** | `EXIT_TRANSPORT` | Live HTTPS REST transport unreachable (e.g., `doctor --live` node failure or `CIRCUIT_OPEN`). |
| **`6`** | `EXIT_GUARDRAIL` | Fail-closed security guardrail (`PERMISSION_DENIED`, `SYMLINK_FORBIDDEN`, `CLEARTEXT_SECRET_FORBIDDEN`, `HTTPS_REQUIRED`, `SSRF_BLOCKED`, `OFFLINE_BLOCKED`, `TLS_PIN_MISMATCH`, missing auth on `serve --http`, or degraded `doctor` inventory). |

---

## 6. Distribution, Official MCP Registry & QA-11X Enterprise

- **Official MCP Registry (`server.json`):** Published live as [`io.github.tecno-consultores/mcp-proxmox-rest`](https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.tecno-consultores/mcp-proxmox-rest) alongside [`@sinfallas/mcp-proxmox-rest`](https://www.npmjs.com/package/@sinfallas/mcp-proxmox-rest) on npmjs.
- **100% Local Rule-Zero Docker Release Pipeline & 4-Job Split CI:** Published exclusively from a local hardened non-root Docker container via `scripts/publicar-mcp.sh` (safe `0600` `.env` parsing without `source`, mounted `0600` secret files instead of env/CLI tokens, script-level `EXIT` trap cleaning temporary secret directories on error/`SIGINT`/`SIGTERM`, `pnpm publish` inside `sinfallas/base-node-ionic:26` + container-isolated SHA-256 verified `mcp-publisher login github --token` for the Official MCP Registry per `ADR-0006`), with zero cloud CI/CD release workflows (`.github/workflows/release.yml` superseded). Capture scripts (`scripts/capturar-fixtures-worker.mjs`) enforce real post-connect SHA-256 TLS pinning (`createPinnedHttpsAgent`, `maxCachedSessions: 0`) and PBS/PDM `:` token separators. A thin `Makefile` delegates exclusively to `./scripts/qa.sh`, and `.github/workflows/qa-11x-pr.yml` splits verification into 4 parallel Docker-only CI jobs (`qa`, `e2e`, and sharded `mutation`).
- **QA-11X Enterprise Certification & 4-Layer Real-World Pyramid:** Vitest unit & real-socket/process integration suites (`>= 95%` per-file line+branch coverage across all `55` source files with **`0` `/* v8 ignore */` pragmas**), **3-shard Stryker mutation testing** (`security`, `proxmox`, `mcp-runtime`) across **`30` critical modules** (`>= 80%` MSI per file verified by `scripts/verificar-stryker-por-archivo.mjs` via `vitest.stryker.config.ts` `singleThread` + CI incremental cache), **Layer 1** unmodified production `docker-compose.yml` E2E (`node:24-slim@sha256:<DIGEST>`, `USER 10001:10001`, ES256 JWT, `/config:ro`, loopback `/healthz`), **Layer 2** multi-protocol TLS 1.3 replay (`PVE :8006`, `PBS :8007`, `PDM :8443`, `Semaphore :3000`, air-gap `apidoc.js`) sweeping all `30` RO/blueprint tools + fail-closed BDD + live `PROXMOX_ALLOW_WRITES=true` Safe Mode/firewall/LXC/Semaphore apply, **Layer 3** real HTTPS private-CA sockets, timeouts, DNS pinning, OIDC stampede/rotation, spawned `dist/cli.js` + `SIGTERM`, `O_NOFOLLOW ELOOP`, and side-effect-free `dist/index.js` contract tests, **Layer 4** BATS shell suite (`0` ShellCheck), DAST PASS (`test/dast-audit.mjs`) + real MCP SDK Promptfoo red-team provider (`3` scenarios / `11` assertions), L12 Chaos Compose (`docker-compose.chaos.yml`) + real TCP fault-injection proxy (`tests/chaos/faultProxy.int.test.ts`), `scripts/verificar-arquitectura.mjs` (`0` violations, `0` AST cycles), `92`-endpoint nested PVE+PBS `apidoc.js` fixtures, `0` ESLint warnings (`CC <= 5`), `0` STIG/OWASP findings, `0` Trivy HIGH/CRITICAL findings, FINOS CALM validated (`13` nodes / `12` relationships / `3` controls), L13 trimodal fixtures, and standalone Ground-Truth lab [`tecno-consultores/mcp-proxmox-lab`](https://github.com/tecno-consultores/mcp-proxmox-lab) (`9` offline scenarios, incl. Scenario `05` Safe Mode `PlanStore`, Scenario `07` `proxmox_provision_guest`, Scenario `08` PDM 1.0 GA federation, and Scenario `09` guest blueprints & pre-delete tombstones, plus opt-in `./harness/run-lab.sh live` verification against real Proxmox clusters — read-only `21`-check default with `:ro` `/run/live/*` secret mounting and optional reversible `--allow-writes --test-vmid <id> [--ephemeral-clone-from <tpl>]` probe; see [Laboratories](../development/laboratories.md)).

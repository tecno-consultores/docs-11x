# HostGrid — Day-2 Linux Fleet Control Plane

- **Repository:** [`tecno-consultores/HostGrid`](https://github.com/tecno-consultores/HostGrid) · **Product Portal:** [ops-11x.tecnoconsultores.net/hostgrid](https://ops-11x.tecnoconsultores.net/hostgrid)
- **Published Channels:** Docker Hub multi-arch (`linux/amd64`, `linux/arm64`, Trivy `0 HIGH/CRITICAL`) [`sinfallas/hostgrid-server`](https://hub.docker.com/r/sinfallas/hostgrid-server) · [`sinfallas/hostgrid-web`](https://hub.docker.com/r/sinfallas/hostgrid-web) · [`sinfallas/hostgrid-relay`](https://hub.docker.com/r/sinfallas/hostgrid-relay) · **Launchpad PPA (`ppa:sinfallas/stuff`)** (exclusive Linux `.deb` package builder for `hostgrid-agent` and `hostgrid-relay`, Go `1.22` buildd-verified across Ubuntu 20.04–26.04) · Static Go binaries (`amd64`/`arm64`/`386`), CycloneDX 1.5 SBOM (`hostgrid-sbom.cdx.json`), and `SHA256SUMS` via [GitHub Releases](https://github.com/tecno-consultores/HostGrid/releases/latest)
- **Tier:** `enterprise` · **License:** **`GPL-3.0-only`** *(distinct from MIT-licensed `ops-11x`, `qa-11x`, and standalone fleet MCPs)*

---

## Day-2 Linux Fleet Control Plane (100% Standalone)

**HostGrid** is an offline-first, centralized Linux fleet control plane for **security posture auditing, distro-aware CVE & End-of-Life (EOL) tracking, configuration drift detection, and governed canary patching** across production servers — including dark-site networks, air-gapped environments, and legacy/EOL Linux systems.

- **Complementary to Day-0/1 `Ops-11X`:** While [`ops-11x`](../ops-11x/index.md) governs Day-0/1 IaC provisioning, deployment gates, and host-role locks, **HostGrid** operates continuously on Day-2 Linux fleets. It runs **100% standalone** with zero dependency on `ops-11x`, and optionally interoperates via **SARIF 2.1.0** exports (`qa-11x-hub`) and the [`Proxmox MCP`](../proxmox-mcp/deployment-and-semaphore.md) **Ops/HostGrid Federation Bundle v1**.
- **Built-In `hostgrid-mcp` (`10` Tools):** Exposes `9` read-only fleet diagnostic/audit tools plus `1` RBAC-gated `propose_patch_plan` tool over HTTP (`POST /api/v1/mcp`) and authenticated stdio (`python3 -m app.mcp --stdio`), aligned with `OPS-DEPLOY-GATE-01`.

---

## 1. The 7 Architectural Invariants

| # | Invariant | Operational Guarantee |
| :-: | :--- | :--- |
| 1 | **Offline-First** | Monitored servers never require Internet access. The central Control Plane holds offline CVE feeds (OSV JSON, Trivy JSON, OVAL XML via `defusedxml`), EOL tables, and Ed25519-signed portable tools. |
| 2 | **Zero-Dependency Static Go Agent + POSIX Fallback** | `hostgrid-agent` compiles with Go `1.27` (`CGO_ENABLED=0`) for `linux/amd64`, `linux/arm64`, and `linux/386` (kernels `>= 3.2`) — zero Python, Node, or modern `glibc`. Kernels `2.6.x`, BusyBox, BSD, and Solaris use strict POSIX `agentless/collect_posix.sh`. |
| 3 | **Pull-Only TLS 1.3 / mTLS** | Agents open strictly outbound TLS 1.3 (HTTPS/mTLS) sessions toward the Control Plane or DMZ Relay; monitored hosts never expose inbound listening ports. |
| 4 | **Isolated Signed Tools (`/opt/hostgrid/tools/`)** | Host package managers (`apt`/`yum`) are never mutated to install auditors. Portable tools such as Lynis are verified via Ed25519 + SHA-256 and executed strictly under `/opt/hostgrid/tools/`. |
| 5 | **Distro-Aware CVEs & Offline EOL** | Agents extract native package SBOMs (`/var/lib/dpkg/status`, RPM DB, `apk`), and the server evaluates backport-aware distro advisories plus an updatable offline EOL catalog (`/api/v1/eol`). |
| 6 | **Capability Probe & Graceful Degradation** | Detects kernel, distribution, init system (`systemd`, `SysVinit`, `OpenRC`), and installed binaries; unsupported probes record `not_supported_on_os` and select classic collectors automatically. |
| 7 | **Governance by Design (Maker-Checker + Safe Mode + WORM)** | Enforces repository/GPG precheck, mandatory `Dry-Run` with offline rollback prefetch, dual-control `Maker-Checker` approval + Step-Up MFA, progressive canary waves, decoupled `Safe Mode` rollback, and a SHA-256 WORM audit chain enforced by PostgreSQL triggers. |

---

## 2. Hardening Highlights (Launchpad-Only Packaging, PG17 Concurrency, Zero-Socket Hardening & Zero-Redis HA)

- **Launchpad-Only Linux Packaging & GitHub Release Pipeline:** Linux `.deb` packages for `hostgrid-agent` and `hostgrid-relay` are built **exclusively on Launchpad.net** (`ppa:sinfallas/stuff`, Go `1.22` buildd-verified across Ubuntu 20.04–26.04; all local Linux package builders removed and guarded by BATS regression). Local and release builds produce static Go binaries (`make build-agent`, `make build-relay`), CycloneDX 1.5 SBOM (`make sbom`), and multi-arch Docker Hub images (`0 HIGH/CRITICAL` Trivy) published alongside `SHA256SUMS` on [GitHub Releases](https://github.com/tecno-consultores/HostGrid/releases/latest).
- **Zero `/var/run/docker.sock`, Direct `make` & Hardened Multi-Arch Images:** Zero `/var/run/docker.sock` mounts across QA and ops (replacing `pumba` with a non-root `UID 10001` Socketless Chaos Proxy; Docker-orchestrating targets run directly via host GNU `make` while `scripts/make-in-docker.sh` fails closed on Docker targets without mounting `docker.sock`), pinned multi-arch Alpine base images (`Go`, `Python`, `Nginx` + `apk upgrade --no-cache`) with `0 HIGH/CRITICAL` Trivy OCI findings, FINOS CALM 1.2 (`10` nodes, `12` relationships, `7` controls, OWASP ASVS 5.0), and the standalone Ground-Truth laboratory [`tecno-consultores/hostgrid-lab`](https://github.com/tecno-consultores/hostgrid-lab) (`7` scenarios).
- **PG17 Privilege Separation, Deadlock-Free WORM/Auth & Zero-Redis HA (`0001`–`0009`, `22/22` ORM tables, `73/73` endpoints):** Dedicated one-shot `db-migrate` init container + least-privilege `hostgrid_app` (`NOSUPERUSER NOBYPASSRLS`) runtime role, Alembic `0009_v032_indexes_and_cleanup` (removing redundant CVE index while keeping `uq_cve_eco_pkg_id` and adding 3 operational indexes on `rate_limit_hits`, `webhook_outbox`, `background_jobs`), deadlock-free HMAC-SHA256 WORM/Step-Up Vault rotation (`worm.py` flushing pending ORM work before `pg_advisory_xact_lock` + `FOR NO KEY UPDATE`; `vault_service.py` deterministically pre-locking `User` and `AlertWebhook` rows `ORDER BY id FOR NO KEY UPDATE` before `require_step_up_mfa`), savepoint (`begin_nested`) conflict-safe JTI revocation (`_try_insert_revoked_jti`), shared `UNLOGGED` `rate_limit_hits` with multi-worker fail-fast guard (`HOSTGRID_UVICORN_WORKERS > 1` rejects `memory`), rightmost trusted-hop `XFF` (`HOSTGRID_TRUSTED_PROXY_CIDRS`), multi-worker Prometheus counters (`HOSTGRID_METRICS_MULTIPROC_DIR`), live PG17 `backup-postgres.sh` → `restore-postgres.sh` round-trip proof, and k6 fleet load verification (`make qa-perf-fleet`).
- **Supply-Chain RBAC, Anti-SSRF, Console & Patching Hardening:** `POST /api/v1/bundles/register` enforces `admin`-only overwrite/reactivation of existing `(tool_name, version, arch)` (`403 Forbidden` + WORM `AU-2`), fail-closed Ed25519 verification (`HOSTGRID_TOOL_BUNDLE_PUBKEY_B64`), streaming tar-bomb cap (`MAX_TAR_MEMBERS=2000`) with synchronized `180s` upload/proxy timeout, `alerts_service.py` blocking RFC 6052 NAT64 (`64:ff9b::/96`), trailing-dot FQDNs, non-global ranges, and enforcing IDNA Punycode `ascii_host` across DNS/`Host`/TLS SNI, ISO/IEC 18004 V7–V10 offline QR fix + WCAG 2.2 AA (`0` `@axe-core/playwright` violations across Login, all `7` routes, and `/hosts/:hostId` tabs), configurable Nginx auth rate limits, `10m` privileged idle timeout (`admin`/`approver`) + absolute session TTL (`sat`), Zypper/DNF5/`apt-mark hold`/systemd `UMask=0022` patching hardening, and fail-closed `hostgrid-relay` cache quotas (`--max-cache-bytes`/`--max-cache-mb`).
- **Transactional Outbox, Async Fleet Rescans, Post-Commit SIEM & Real Debian Rollback:** Atomic `120s`-lease `webhook_outbox` (`FOR UPDATE SKIP LOCKED`, `in_progress`/`skipped_ssrf`), async `background_jobs` with `locked_at` heartbeat and `5.0s` shutdown grace window, batched retention pruning (`HOSTGRID_MIN_SNAPSHOTS_PER_HOST >= 5`), post-commit Syslog SIEM TLS 1.3 RFC 5425, and `SaveRollbackCacheWithPrefetch` verified end-to-end in `make test-patching-real` (real Debian SUID `04755` / `postinst` `0644` / `2.0.0 → 1.0.0` rollback).

---

## 3. Documentation Map

- [Architecture & Topologies](architecture-and-topologies.md) — 5 monorepo layers, LAN / DMZ Relay / Air-Gapped / Agentless POSIX topologies, PostgreSQL 17 HA (`22` ORM tables), and SARIF / Proxmox federation.
- [Governed Patching & RBAC](patching-and-governance.md) — `PatchPlan` state machine, package manager prefetch matrix, real Debian rollback proof, and 4 service-layer RBAC roles.
- [Security, DISA STIG & MCP (10)](security-and-mcp.md) — DISA STIG V6R5 controls, WORM trigger, Vault AES-256-GCM, TOTP/Step-Up MFA, Syslog RFC 5424/5425, and all `10` `hostgrid-mcp` tools.
- [Quickstart & HA Deployment](quickstart-and-deployment.md) — Docker Compose HA + Relay + Syslog overlays, PKI generation, Launchpad PPA `.deb` (`ppa:sinfallas/stuff`) + static binaries + `install-host.sh`, CLI reference, and QA-11X Enterprise certification targets.

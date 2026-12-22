# HostGrid (`v0.3.0`) — Day-2 Linux Fleet Control Plane

- **Repository:** [`tecno-consultores/HostGrid`](https://github.com/tecno-consultores/HostGrid) (`v0.3.0` tag @ `4acdbcb`, hardened base images on `main @ bbc1296`) · **Product Portal:** [ops-11x.tecnoconsultores.net/hostgrid](https://ops-11x.tecnoconsultores.net/hostgrid)
- **Published Channels:** Docker Hub multi-arch (`linux/amd64`, `linux/arm64`) [`sinfallas/hostgrid-server:0.3.0`](https://hub.docker.com/r/sinfallas/hostgrid-server) · [`sinfallas/hostgrid-web:0.3.0`](https://hub.docker.com/r/sinfallas/hostgrid-web) · [`sinfallas/hostgrid-relay:0.3.0`](https://hub.docker.com/r/sinfallas/hostgrid-relay) · Native `.deb`/`.rpm` + static Go binaries (`amd64`, `arm64`, `386`) + Ed25519-signed CycloneDX 1.5 SBOM & `SHA256SUMS` via [GitHub Releases](https://github.com/tecno-consultores/HostGrid/releases)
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

## 2. `v0.3.0` Highlights (Day-2 HA & Zero-Redis Scale)

- **Zero-Redis PostgreSQL 17 HA (`0007`–`0008`, `22/22` ORM tables):** Shared `UNLOGGED` `rate_limit_hits` table serialized via `pg_advisory_xact_lock` (`HOSTGRID_RATE_LIMIT_BACKEND=memory|postgres`), advisory-locked Alembic migrations (`0001..0008`), multi-worker Prometheus counters (`HOSTGRID_METRICS_MULTIPROC_DIR`), dedicated `--profile worker` service, and k6 fleet load verification (`make qa-perf-fleet`: `20` concurrent agents × `250` packages across `2` Uvicorn workers).
- **Transactional Outbox, Async Fleet Rescans & Dry-Run Retention (`0007`):** Transactional `webhook_outbox` (`FOR UPDATE SKIP LOCKED`, exponential backoff `5s → 30s → 2m → 10m → 30m → dead_letter`), async `background_jobs` (`POST /api/v1/cves/rescan-fleet?async_mode=true` returning `202 Accepted` in 20-host batches, tracked at `/api/v1/ops/jobs*`), and batched retention pruning (`POST /api/v1/ops/maintenance/prune?dry_run=true|false`, preserving `HOSTGRID_MIN_SNAPSHOTS_PER_HOST >= 5`).
- **Post-Commit Syslog SIEM & TLS 1.3 (RFC 5425):** Emits WORM audit events strictly after confirmed PostgreSQL `COMMIT` (discarding rolled-back transactions), supporting `udp://`, `tcp://`, and octet-counted TLS 1.3 `tls://` with `HOSTGRID_SYSLOG_CA_CERT` and Prometheus `hostgrid_syslog_dropped_total`.
- **Active Offline Rollback Prefetch & Real Debian Verification:** `SaveRollbackCacheWithPrefetch` prefetches rollback packages across `apt`, `dnf`, `zypper`, and `apk`, reports `rollback_coverage` (`full_offline`, `partial_offline`, `online_only`), and passes unmocked Debian upgrade + `dpkg -i` rollback (`2.0.0 → 1.0.0`) in `make test-patching-real`.
- **Zero-CVE Multi-Arch Base Images (`main @ bbc1296`):** Hardened pins (`golang:1.27.5-alpine3.25`, `alpine:3.25.1`, `python:3.12.16-alpine3.25`, `nginx:1.30.9-alpine` + `apk upgrade --no-cache`) delivering `0 HIGH/CRITICAL` findings in Trivy OCI scans.

---

## 3. Documentation Map

- [Architecture & Topologies](architecture-and-topologies.md) — 5 monorepo layers, LAN / DMZ Relay / Air-Gapped / Agentless POSIX topologies, PostgreSQL 17 HA (`22` ORM tables), and SARIF / Proxmox federation.
- [Governed Patching & RBAC](patching-and-governance.md) — `PatchPlan` state machine, package manager prefetch matrix, real Debian rollback proof, and 4 service-layer RBAC roles.
- [Security, DISA STIG & MCP (10)](security-and-mcp.md) — DISA STIG V6R5 controls, WORM trigger, Vault AES-256-GCM, TOTP/Step-Up MFA, Syslog RFC 5424/5425, and all `10` `hostgrid-mcp` tools.
- [Quickstart & HA Deployment](quickstart-and-deployment.md) — Docker Compose HA + Relay + Syslog overlays, PKI generation, `.deb`/`.rpm` + `install-host.sh`, CLI reference, and QA-11X Enterprise certification targets.

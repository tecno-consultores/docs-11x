# HostGrid — Day-2 Linux Fleet Control Plane

- **Repository:** [`tecno-consultores/HostGrid`](https://github.com/tecno-consultores/HostGrid) · **Product Portal:** [ops-11x.tecnoconsultores.net/hostgrid](https://ops-11x.tecnoconsultores.net/hostgrid)
- **Published Channels:** Docker Hub multi-arch (`linux/amd64`, `linux/arm64`, Trivy `0 HIGH/CRITICAL`) [`sinfallas/hostgrid-server`](https://hub.docker.com/r/sinfallas/hostgrid-server) · [`sinfallas/hostgrid-web`](https://hub.docker.com/r/sinfallas/hostgrid-web) · [`sinfallas/hostgrid-relay`](https://hub.docker.com/r/sinfallas/hostgrid-relay) · Static Go binaries (`amd64`/`arm64`/`386`), native `.deb`/`.rpm`, CycloneDX 1.5 SBOM (`hostgrid-sbom.cdx.json`), and `SHA256SUMS` via [GitHub Releases](https://github.com/tecno-consultores/HostGrid/releases/latest)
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

## 2. Hardening Highlights (Release Pipeline, Zero-Socket Hardening, PG17 Privilege Separation & Zero-Redis HA)

- **Full-Stack E2E CI & GitHub Release Pipeline:** Bind-mounts `$TMP_DIR` across ephemeral PKI/Lynis bundle containers in `scripts/integration-e2e.sh` and wires `HOSTGRID_E2E_AUDIT_HMAC_KEY` → `HOSTGRID_AUDIT_HMAC_KEY` in `deploy/docker-compose.integration.yml` and `Makefile`, publishing static Go binaries, `.deb`/`.rpm`, CycloneDX 1.5 SBOM, and `SHA256SUMS` via [GitHub Releases](https://github.com/tecno-consultores/HostGrid/releases/latest) alongside multi-arch Docker Hub images (`0 HIGH/CRITICAL` Trivy).
- **Zero `/var/run/docker.sock` & Hardened Multi-Arch Images:** Zero `/var/run/docker.sock` mounts across QA and ops (replacing `pumba` with a non-root `UID 10001` Socketless Chaos Proxy and socketless `scripts/make-in-docker.sh`), pinned multi-arch Alpine base images (`Go`, `Python`, `Nginx` + `apk upgrade --no-cache`) with `0 HIGH/CRITICAL` Trivy OCI findings, and the standalone Ground-Truth laboratory [`tecno-consultores/hostgrid-lab`](https://github.com/tecno-consultores/hostgrid-lab) (`7` scenarios).
- **PG17 Privilege Separation, HMAC WORM & Zero-Redis HA (`0007`–`0008`, `22/22` ORM tables):** Dedicated one-shot `db-migrate` init container + least-privilege `hostgrid_app` (`NOSUPERUSER NOBYPASSRLS`) runtime role, HMAC-SHA256 keyed WORM chain (`HOSTGRID_AUDIT_HMAC_KEY`), shared `UNLOGGED` `rate_limit_hits` serialized via `pg_advisory_xact_lock` with multi-worker fail-fast guard (`HOSTGRID_UVICORN_WORKERS > 1` rejects `memory`), rightmost trusted-hop `XFF` (`HOSTGRID_TRUSTED_PROXY_CIDRS`), multi-worker Prometheus counters (`HOSTGRID_METRICS_MULTIPROC_DIR`), and k6 fleet load verification (`make qa-perf-fleet`: `20` concurrent agents × `250` packages across `2` Uvicorn workers).
- **Supply-Chain, SSRF, Session & UI Hardening:** Fail-closed Ed25519 verification (`HOSTGRID_TOOL_BUNDLE_PUBKEY_B64`), streaming tar-bomb decompression cap (`MAX_TAR_MEMBERS=2000`) with synchronized `180s` upload/proxy timeout, `not addr.is_global` SSRF guard (IPv4-mapped IPv6 unwrap), `10m` privileged idle timeout (`admin`/`approver`) + absolute session TTL (`sat`), acyclic Python CVE modules (`cve/ecosystems.py`), non-blocking `syslog_sink` flush, and WCAG 2.2 AA touch targets (`pointer-coarse:min-h-[44px]`).
- **Transactional Outbox, Async Fleet Rescans, Post-Commit SIEM & Real Debian Rollback:** Transactional `webhook_outbox` (`FOR UPDATE SKIP LOCKED`), async `background_jobs`, batched retention pruning (`HOSTGRID_MIN_SNAPSHOTS_PER_HOST >= 5`), post-commit Syslog SIEM TLS 1.3 RFC 5425, and `SaveRollbackCacheWithPrefetch` verified end-to-end in `make test-patching-real` (`2.0.0 → 1.0.0`).

---

## 3. Documentation Map

- [Architecture & Topologies](architecture-and-topologies.md) — 5 monorepo layers, LAN / DMZ Relay / Air-Gapped / Agentless POSIX topologies, PostgreSQL 17 HA (`22` ORM tables), and SARIF / Proxmox federation.
- [Governed Patching & RBAC](patching-and-governance.md) — `PatchPlan` state machine, package manager prefetch matrix, real Debian rollback proof, and 4 service-layer RBAC roles.
- [Security, DISA STIG & MCP (10)](security-and-mcp.md) — DISA STIG V6R5 controls, WORM trigger, Vault AES-256-GCM, TOTP/Step-Up MFA, Syslog RFC 5424/5425, and all `10` `hostgrid-mcp` tools.
- [Quickstart & HA Deployment](quickstart-and-deployment.md) — Docker Compose HA + Relay + Syslog overlays, PKI generation, `.deb`/`.rpm` + `install-host.sh`, CLI reference, and QA-11X Enterprise certification targets.

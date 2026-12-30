# HostGrid Architecture & Deployment Topologies

HostGrid separates data collection, DMZ transport, relational state, background execution, and operator UI into **5 monorepo layers** plus packaging and hardened deployment overlays.

---

## 1. Monorepo Architecture (`5` Core Layers)

| Directory | Stack / Runtime | Responsibility |
| :--- | :--- | :--- |
| **`agent/`** | Go `1.27` static (`CGO_ENABLED=0`) for `amd64`, `arm64`, `386` (Go `1.22` Launchpad PPA buildd-compatible) | Zero-dependency host agent: Capability Probe, package SBOM (incl. `apt-mark hold` / `Status: hold ok installed`), network (IPv6 `%zone` stripping before brackets), sysctl/service/repo collectors (incl. DEB822 `.sources`), isolated Ed25519 Lynis runner, air-gapped `.bundle` exporter, pull-only `patch-jobs` daemon (`ctx.Err()` break, DNF5 `var/cache/libdnf5`, SysVinit destructive-script blocklist, strict CLI positional rejection), and Safe Mode rollback executor. |
| **`relay/`** | Go `1.27` static (`CGO_ENABLED=0`) for `amd64`, `arm64` (Go `1.22` Launchpad PPA buildd-compatible) | Hardened DMZ reverse proxy (`hostgrid-relay`) with fail-closed TLS 1.3/mTLS, strict agent-endpoint allow-list, disk-streaming bundle cache (`http.ServeContent`, `singleflight`, dual fail-closed LRU quota flags `--max-cache-bytes`/`HOSTGRID_RELAY_MAX_CACHE_BYTES` `536870912` & `--max-cache-mb`/`HOSTGRID_RELAY_MAX_CACHE_MB` `512` rejecting `<= 0` or conflicting values, `?arch=`, `AuthCacheTTL=30s`), strict CLI positional rejection, and **zero Ed25519 private keys**. |
| **`agentless/`** | Strict POSIX `/bin/sh` (`collect_posix.sh`) | Zero-binary collector verified in BusyBox `ash` for legacy kernels (`2.6.x`), BusyBox, BSD, and Solaris appliances — portable `awk` `json_escape` (`mawk`/`nawk`/`gawk`/`busybox awk`), BSD IPv6 `netstat -an` dot-port parsing (`::1.22`), stanza-aware INI `.repo` parsing, and `apt-mark hold` detection; uploads JSON to `POST /api/v1/snapshots/import-agentless` (`AgentlessIngestRequest.environment = None` default preserves operator-patched host environments). |
| **`server/`** | Python `3.12+`, FastAPI, SQLAlchemy 2.0, PostgreSQL 17 | Central Control Plane: **9 Alembic migrations (`0001..0009`)** with **`22/22` ORM table parity** and **`73/73` endpoints**, dedicated `db-migrate` init container + `hostgrid_app` (`NOSUPERUSER NOBYPASSRLS`) runtime role, acyclic offline CVE engine (`cve/ecosystems.py`, OSV JSON, Trivy JSON, OVAL XML via `defusedxml`), offline EOL catalog (last-wins batch deduplication in `eol/service.py`; `PATCH /hosts/{id}` environment changes recompute `include_eol=True` + drift), governed patching state machine, `hostgrid-mcp` (`10` tools), deadlock-free HMAC-keyed WORM trigger audit log, and 4 report exporters (`json`, `sarif`, `markdown`, `html`). |
| **`web/`** | React 18 + TypeScript + Vite + Tailwind behind Nginx `1.30.9` Alpine | Security operations console (`tmpfs /tmp:size=96M`, `client_max_body_size 55m` + synchronized `180s` upload/proxy timeout supporting 50 MB `.bundle` uploads, configurable auth rate limits `HOSTGRID_NGINX_AUTH_RATE_PER_MIN` / `HOSTGRID_NGINX_AUTH_BURST`, strict `1..65535` upstream port validation), **7 paginated views** (`/`, `/hosts/:hostId`, `/cves`, `/import`, `/governance`, `/telemetry`, `/operations`), `AbortSignal` on `getPatchPlan`, wave-keyed `PatchPlanQueue` counts, Page-1 `HOST_SELECTOR_LIMIT` slice in `CreatePatchPlanForm`, ISO/IEC 18004 V7–V10 offline QR (`QrCodeSvg.tsx`), **`0` `@axe-core/playwright` WCAG 2.2 AA violations** (Login, all 7 routes, `/hosts/:hostId` tabs, `.hg-skip-link` `#0369a1` 5.71:1, open `<details>`, `tabIndex={0}` scrollable `<pre>`, `text-slate-400`/`placeholder-slate-400` contrast, native `<dialog>` modals, `44px` coarse-pointer targets), and `10m` privileged (`admin`/`approver`) / `15m` standard inactivity auto-logout. |

Supporting directories:
- **`tools-packaging/`:** `build_lynis_bundle.sh` builds minimal portable Lynis tarballs with canonical JSON manifests and Base64 Ed25519 signatures.
- **`deploy/`:** Hardened `docker-compose.yml` (`--profile worker`, `--profile relay`), `docker-compose.syslog.yml` (RFC 5424), `generate-pki.sh`, `install-host.sh` (`systemd` + `SysVinit`), and `logrotate` policies.

---

## 2. The 4 Supported Deployment Topologies

```text
  [1] LAN Direct (TLS 1.3 / mTLS)            [2] DMZ / Closed Subnet (Relay mTLS)
  Linux Host (hostgrid-agent) ──TLS 1.3──▶   Linux Host ──mTLS──▶ hostgrid-relay ──mTLS──▶ Control Plane
  (outbound pull-only, 0 open ports)                              (allow-list + LRU cache,  (FastAPI + PG17
                                                                   0 Ed25519 private keys)   + Web + Worker)

  [3] Air-Gapped Transfer (.bundle)          [4] Extreme Legacy (Agentless POSIX)
  Host ──scan --offline-export──▶ .bundle    Legacy/BSD/2.6 ──collect_posix.sh──▶ host.json
  (Ed25519 or HKDF-SHA256 HMAC, <=50 MB)     ──POST /api/v1/snapshots/import-agentless──▶ Control Plane
  ──Web /import or API──▶ Control Plane
```

1. **LAN Direct TLS 1.3:** Agents enroll via single-use tokens (`hg_enroll_*`), store `0600` credentials in `/etc/hostgrid/agent.json`, and poll over outbound TLS 1.3 (optional HTTP CONNECT `--proxy` / `HTTPS_PROXY`).
2. **DMZ Relay mTLS (`hostgrid-relay`):** Enforces fail-closed inbound TLS 1.3 (`--allow-insecure-http` restricted to loopback only), proxies strictly allow-listed agent endpoints, and caches verified tool bundles on disk using `singleflight` deduplication and `?arch=noarch|amd64|arm64|386` disambiguation.
3. **Air-Gapped `.bundle`:** `hostgrid-agent scan --offline-export` creates a signed `.bundle` (`tar.gz` with `manifest.json` and `manifest.sig` using Ed25519 or HKDF-SHA256 HMAC, up to 50 MB via Nginx `tmpfs /tmp:size=96M`) imported offline through `/import` or the REST API.
4. **Legacy Agentless POSIX:** `ssh -T root@legacy-host < agentless/collect_posix.sh > host.json` collects posture without installing any Go binary, then ingests via `POST /api/v1/snapshots/import-agentless`.

---

## 3. PostgreSQL 17 Day-2 HA & Multi-Worker Scale (`0001..0009`)

HostGrid achieves multi-worker high availability **purely on PostgreSQL 17 with zero Redis or KeyDB dependency**:

| Capability | Migration / Mechanism | Operational Behavior |
| :--- | :--- | :--- |
| **Schema, Indexes & ORM Parity** | Alembic `0001`–`0009` (`22/22` tables, `73/73` endpoints) | Full parity between `server/app/db/models.py` and PostgreSQL 17 (`0009_v032_indexes_and_cleanup` removes redundant CVE index while keeping `uq_cve_eco_pkg_id` and adds 3 operational indexes on `rate_limit_hits`, `webhook_outbox`, and `background_jobs`). |
| **Shared Rate Limiter & Proxy Guard** | `0008_v030_pg_rate_limit` (`UNLOGGED`) | `PostgresRateLimiter` serializes per-bucket sliding windows via `pg_advisory_xact_lock` without WAL overhead (`HOSTGRID_RATE_LIMIT_BACKEND=memory\|postgres`), fails fast when `HOSTGRID_UVICORN_WORKERS > 1` uses `memory`, and resolves client IPs via rightmost trusted-hop `XFF` (`HOSTGRID_TRUSTED_PROXY_CIDRS`). |
| **PG17 Privilege Separation & Restore** | `db-migrate` + `role_bootstrap.py` + `scripts/restore-postgres.sh` | One-shot `db-migrate` applies Alembic `0001..0009` and provisions least-privilege runtime role `hostgrid_app` (`NOSUPERUSER NOBYPASSRLS`) used by `server` and `worker`; `scripts/restore-postgres.sh` separates `ROLE_GRANTS_SQL` (`psql -q -c`) from `WORM_VERIFY_SQL` (`psql -qtAc`), verified by live PG17 `backup-postgres.sh` → `restore-postgres.sh` round-trip in `scripts/test-postgres.sh`. |
| **Deadlock-Free WORM & Transactional Outbox** | `0007` + `worm.py` + `vault_service.py` + `webhook_outbox` | `worm.py` flushes pending ORM work before `pg_advisory_xact_lock(hashtext('hostgrid_worm_audit'))` with `FOR NO KEY UPDATE` on parent rows, and `vault_service.py` pre-locks `User`/`AlertWebhook` (`ORDER BY id FOR NO KEY UPDATE`) before `require_step_up_mfa` to prevent live PG17 AB-BA deadlocks; `webhook_outbox` uses an atomic `120s` lease claim (`FOR UPDATE SKIP LOCKED`, `in_progress`/`skipped_ssrf`) to avoid duplicate deliveries and never holds DB transactions open across outbound HTTP I/O (`5s → 30s → 2m → 10m → 30m → dead_letter`). |
| **Async Background Jobs** | `0007` + `0009` + `python3 -m app.worker` | `POST /api/v1/cves/rescan-fleet?async_mode=true` returns `202 Accepted` and processes 20-host batches without N+1 queries (`GET /api/v1/ops/jobs*`), refreshes `job.locked_at` heartbeat during progress updates (clearing `locked_at` on completion), cooperates with a `5.0s` shutdown grace window releasing cancelled jobs back to `"pending"`, and runs scheduled `ops.retention_prune`. |
| **Multi-Worker Coordination** | `pg_advisory_lock` + `--profile worker` | `server/alembic/env.py` serializes migrations under `pg_advisory_lock(hashtext('hostgrid_alembic_migrate'))`; setting `HOSTGRID_UVICORN_WORKERS > 1` disables the embedded worker in favor of the dedicated `--profile worker` container and aggregates Prometheus metrics atomically via `HOSTGRID_METRICS_MULTIPROC_DIR`. |
| **Batched Retention Prune** | `POST /api/v1/ops/maintenance/prune` | Supports `?dry_run=true\|false`, purges aged snapshots, `alert_deliveries`, and `idempotency_records` while preserving `HOSTGRID_MIN_SNAPSHOTS_PER_HOST >= 5` per host using composite index `ix_snapshots_host_ingested_at`. |
| **Fleet Load Verification** | `make qa-perf-fleet` (`k6-fleet`) | Enrolls `20` concurrent agents submitting heartbeats + `250`-package snapshots against `2` Uvicorn workers with `HOSTGRID_RATE_LIMIT_BACKEND=postgres`, asserting intact WORM hash chain at completion. |

---

## 4. Cross-Ecosystem Federation (Zero Coupling)

- **Proxmox MCP → HostGrid:** [`@sinfallas/mcp-proxmox-rest`](../proxmox-mcp/deployment-and-semaphore.md) exports local `0600` **Ops/HostGrid Federation Bundle v1** (`<target>.federation.json` + `.sha256`) correlating Proxmox VE hypervisor FQDNs with HostGrid Linux patching inventories.
- **HostGrid → QA-11X Hub / Ops-11X:** HostGrid exports per-host **SARIF 2.1.0** reports (`GET /api/v1/reports/hosts/{host_id}?format=sarif` or `export_host_report` MCP tool) consumable by [`qa-11x-hub`](../qa-11x/repos/qa-11x-hub.md) and [`ops-11x`](../ops-11x/index.md) compliance pipelines without sharing credentials.

Next: [Governed Patching & RBAC](patching-and-governance.md) · [Security, DISA STIG & MCP (10)](security-and-mcp.md).

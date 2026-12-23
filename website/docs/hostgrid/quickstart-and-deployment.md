# HostGrid Quickstart, CLI Reference & HA Deployment

HostGrid requires **only Docker Engine + Docker Compose v2** on the operator/control-plane host — zero host installations of Go, Python, Node.js, OpenSSL, or GNU `make` are needed when invoking socketless `./scripts/make-in-docker.sh <target>` (zero `/var/run/docker.sock` mount).

---

## 1. Control Plane Quickstart (HA Worker + Optional DMZ Relay & Syslog)

### Step 1 — Configure Environment & Secrets (`deploy/.env`)

```bash
git clone https://github.com/tecno-consultores/HostGrid.git
cd HostGrid
cp deploy/.env.example deploy/.env

# Generate unique 32-byte cryptographic secrets (never commit deploy/.env)
openssl rand -hex 32   # POSTGRES_PASSWORD
openssl rand -hex 32   # HOSTGRID_JWT_SECRET
```

For multi-worker production HA on PostgreSQL 17 (zero Redis), set inside `deploy/.env`:
- `HOSTGRID_ENV=production`
- `HOSTGRID_RATE_LIMIT_BACKEND=postgres`
- `HOSTGRID_UVICORN_WORKERS=2` *(auto-disables the embedded worker so `--profile worker` handles outbox/jobs exclusively)*
- `HOSTGRID_VAULT_KEYRING_JSON=...` *(mandatory fail-fast in production)*
- `HOSTGRID_AUDIT_HMAC_KEY=...` *(mandatory `>= 32` chars in production for HMAC-SHA256 WORM chain)*

### Step 2 — Generate Internal PKI (TLS 1.3 / mTLS + Ed25519)

```bash
./scripts/make-in-docker.sh generate-pki \
  PKI_ARGS="--server-san DNS:controlplane.internal --relay-san DNS:relay.dmz"
```

### Step 3 — Launch Control Plane (Docker Hub Images `:0.3.2`)

Published multi-arch (`linux/amd64`, `linux/arm64`, Trivy `0 HIGH/CRITICAL`) images with verified digests:
- [`sinfallas/hostgrid-server:0.3.2`](https://hub.docker.com/r/sinfallas/hostgrid-server) (`sha256:b79217d83fe82dda8b364f7caec509702f7b0366c1166c7df8156e31d32fb0cb`)
- [`sinfallas/hostgrid-web:0.3.2`](https://hub.docker.com/r/sinfallas/hostgrid-web) (`sha256:5542b23887982ff7a3e6654e572100adfeb863b83efd0f37564ac15b1a4a4957`)
- [`sinfallas/hostgrid-relay:0.3.2`](https://hub.docker.com/r/sinfallas/hostgrid-relay) (`sha256:22c684d2ecb61ff26fc126c28a7015f45a5dfb04589472be0768b1b35589d89f`)

```bash
# Base Control Plane + PostgreSQL 17 + Web Console + dedicated HA Worker + DMZ Relay
docker compose --env-file deploy/.env \
  -f deploy/docker-compose.yml \
  --profile worker --profile relay up -d

# Optional: add centralized RFC 5424 container logging + post-commit SIEM sink
# (set HOSTGRID_SYSLOG_ADDRESS & HOSTGRID_SYSLOG_SIEM_URL=tls://siem.internal:6514 in deploy/.env)
docker compose --env-file deploy/.env \
  -f deploy/docker-compose.yml \
  -f deploy/docker-compose.syslog.yml \
  --profile worker --profile relay up -d
```

---

## 2. Installing Native Binaries / `.deb` / `.rpm` on Linux Hosts

Build static binaries and native Linux packages offline in Docker (or download the `17` published release assets — static Go binaries, `.deb`/`.rpm`, CycloneDX 1.5 SBOM `hostgrid-sbom.cdx.json`, and `SHA256SUMS` — from [GitHub Release `v0.3.2`](https://github.com/tecno-consultores/HostGrid/releases/tag/v0.3.2)):

```bash
./scripts/make-in-docker.sh build-agent     # dist/agent/ (amd64, arm64, 386)
./scripts/make-in-docker.sh build-relay     # dist/relay/ (amd64, arm64)
./scripts/make-in-docker.sh package-linux   # dist/packages/ (.deb & .rpm + SHA256SUMS)
```

Install automatically with `systemd` or `SysVinit` detection via `deploy/install-host.sh`:

```bash
# Monitored Linux server (supports systemd & SysVinit)
sudo ./deploy/install-host.sh --role agent --binary ./dist/agent/hostgrid-agent-linux-amd64

# DMZ Relay node (creates hostgrid user, /var/cache/hostgrid-relay, systemd unit)
sudo ./deploy/install-host.sh --role relay --binary ./dist/relay/hostgrid-relay-linux-amd64
```

---

## 3. Agent, Relay & Agentless CLI Reference

### `hostgrid-agent` Subcommands

| Subcommand | Default Behavior & Key Flags |
| :--- | :--- |
| **`enroll`** | Enrolls host using a single-use token and writes `0600` `/etc/hostgrid/agent.json`: `--server`, `--token`, `--mode lan\|relay`, `--env`, `--ca-cert`, optional mTLS (`--client-cert`, `--client-key`) and HTTP CONNECT `--proxy`. |
| **`scan`** | Single posture + SBOM scan (`--config /etc/hostgrid/agent.json`, `--skip-lynis`) or air-gapped export (`--offline-export /tmp/host.bundle --env prod --lynis-dir /opt/hostgrid/tools/lynis/3.1.4`). |
| **`run`** | Pull daemon (read-only default): runs initial scan, heartbeats, scheduled scans, and 60s `patch-jobs` polling. Pass `--allow-mutation=true --patch-interval 2m` to apply approved canary waves, or `--patch-interval 0` to disable polling. |
| **`patch`** | On-demand governed patch runner (`apt`, `dnf`, `yum`, `zypper`, `apk`): read-only precheck + `Dry-Run` + rollback prefetch by default; requires explicit `--allow-mutation` to apply approved waves with Safe Mode rollback. |
| **`rotate-credential`** | Autonomous host credential rotation against the Control Plane without re-enrollment. |
| **`version`** | Prints static binary version (`hostgrid-agent 0.3.2`). |

### `hostgrid-relay` & `agentless/collect_posix.sh`

```bash
# Fail-closed TLS 1.3 + mTLS DMZ Relay (LRU 512 MiB disk cache, zero Ed25519 private keys)
./hostgrid-relay \
  --listen :8443 \
  --upstream https://controlplane.internal:8443 \
  --cache-dir /var/cache/hostgrid-relay \
  --max-cache-bytes 536870912 \
  --tls-cert /etc/hostgrid/certs/relay.crt \
  --tls-key /etc/hostgrid/certs/relay.key \
  --client-ca /etc/hostgrid/certs/agents-ca.pem \
  --upstream-ca /etc/hostgrid/certs/server-ca.pem \
  --upstream-client-cert /etc/hostgrid/certs/relay-client.crt \
  --upstream-client-key /etc/hostgrid/certs/relay-client.key

# Legacy / BusyBox / BSD / Solaris agentless POSIX collector -> POST /api/v1/snapshots/import-agentless
ssh -T root@legacy-host < agentless/collect_posix.sh > host.json
```

---

## 4. Offline QA-11X Enterprise Certification Targets

Every verification layer runs offline inside serialized non-root Docker containers via `./scripts/make-in-docker.sh <target>` (or `make <target>`):

| Target | Pyramid Layer & Verification Scope |
| :--- | :--- |
| `make qa-lint` | L01–L02: `gofmt`, `go vet`, `golangci-lint` (`CC <= 5`), `ruff`, `mypy --strict`, `tsc`, `eslint`, `shellcheck`, Compose validation, and secret scan. |
| `make qa-unit` | L03: `104` `pytest` (`95.22%`), Go `9/9` pkgs (`agent/` + `relay/`), `72/72` `vitest` (`98.92%`, `>= 95%` branches), and `30/30` BATS/kcov. |
| `make qa-parity` | L04: Live PostgreSQL 17 integration, Alembic `0001..0008` upgrade/downgrade (`22/22` tables), and WORM immutability trigger proof. |
| `make qa-contracts` | L05: AST topology boundaries, `0` orphan UI views, API ↔ UI parity, and ORM ↔ Alembic parity. |
| `make qa-bdd` | L06: Karate Labs black-box API & UI business-flow contracts against ephemeral Control Plane. |
| `make qa-e2e-browser` | L07: Real Chromium Playwright + `@axe-core/playwright` (`0` WCAG 2.2 AA violations across 6 routes, STIG lockout `423`, 45 MB Nginx upload). |
| `make qa-mutation` | L08: Real mutation testing (`Mutmut` in `server/` + `Stryker` in `web/`, `MSI >= 80%`). |
| `make test-e2e-stack` | L09: Full-stack Docker TLS 1.3/mTLS (PG17 + Server + Web + Relay + Agent + live patching + RFC 5424 Syslog collector). |
| `make test-patching-real` | Real unmocked Debian `apt-get` upgrade, Safe Mode failure detection, and `dpkg -i` rollback (`2.0.0 → 1.0.0`). |
| `make qa-perf-fleet` | L10: k6 concurrent fleet ingestion (`20` agents × `250` packages, `2` Uvicorn workers, PG `UNLOGGED` rate limiter, WORM check). |
| `make scan-trivy` | L11: Trivy IaC, FS, and OCI scan (`0 HIGH/CRITICAL`). |
| `make qa-chaos` | L12: Prometheus observability + non-root **Socketless Chaos Proxy** (`UID 10001`, zero `/var/run/docker.sock`) + load + HMAC WORM integrity verification. |
| `make certify` | Strict local QA-11X Enterprise certification gate (CALM `10/10/7`) + `make sbom` (Ed25519-signed CycloneDX 1.5), complemented by standalone Ground-Truth lab [`tecno-consultores/hostgrid-lab`](https://github.com/tecno-consultores/hostgrid-lab) (`v1.0.0`, `7/7` scenarios). |

Back to: [HostGrid Overview](index.md) · [Ops-11X Overview](../ops-11x/index.md) · [Ecosystem Map & Easy Install](../integration/ecosystem-map-and-setup.md).

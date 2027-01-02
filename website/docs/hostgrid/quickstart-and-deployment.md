# HostGrid Quickstart, CLI Reference & HA Deployment

HostGrid requires **only Docker Engine + Docker Compose v2 + host GNU `make`** on the operator/control-plane host — zero host installations of Go, Python, Node.js, or OpenSSL are needed. Docker-orchestrating targets run directly via host `make` (never mounting `/var/run/docker.sock`), while `scripts/make-in-docker.sh` executes pure non-Docker targets (`help`) socketless and fails closed on Docker-orchestrating targets.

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
make generate-pki \
  PKI_ARGS="--server-san DNS:controlplane.internal --relay-san DNS:relay.dmz"
```

### Step 3 — Launch Control Plane (Docker Hub Multi-Arch Images)

Published multi-arch (`linux/amd64`, `linux/arm64`, Trivy `0 HIGH/CRITICAL`) images (resolve live production digests via `docker buildx imagetools inspect <image>`):
- [`sinfallas/hostgrid-server`](https://hub.docker.com/r/sinfallas/hostgrid-server) (`sinfallas/hostgrid-server@sha256:<DIGEST>`)
- [`sinfallas/hostgrid-web`](https://hub.docker.com/r/sinfallas/hostgrid-web) (`sinfallas/hostgrid-web@sha256:<DIGEST>`)
- [`sinfallas/hostgrid-relay`](https://hub.docker.com/r/sinfallas/hostgrid-relay) (`sinfallas/hostgrid-relay@sha256:<DIGEST>`)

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

## 2. Installing Launchpad PPA `.deb` Packages & Static Binaries on Linux Hosts

Linux `.deb` packages for `hostgrid-agent` and `hostgrid-relay` are built **exclusively on Launchpad.net** (`ppa:sinfallas/stuff`, `debhelper-compat (= 12)`, `Multi-Arch: foreign`, Go `1.22` buildd-verified across Ubuntu 20.04–26.04 with offline `go test ./...` using `-buildvcs=false` — zero local Linux package builders):
- `hostgrid-relay` ships its canonical `relay.env.example` (all 6 relay tuning env vars) under `/usr/share/hostgrid-relay/relay.env.example` (Debian Policy §12.3 compliant for minimal/cloud images using `path-exclude=/usr/share/doc/*`, plus a documentation copy in `/usr/share/doc/hostgrid-relay/examples/relay.env.example`) and seeds `/etc/hostgrid/relay.env` (`0640 root:hostgrid`) with symlink guards.
- Both systemd units harden `ConditionPathExists` and `StartLimit*` (preserving agent `UMask=0022`), `hostgrid-agent` SysVinit uses `$remote_fs` + `/run/hostgrid-agent.pid` + `force-reload`, and package upgrades preserve existing service enablement.

```bash
# Ubuntu / Debian hosts via Launchpad PPA (exclusive Linux .deb channel;
# see Ops-11X Launchpad Packaging for Day-0 DEB822 bootstrap of ppa:sinfallas/stuff)
sudo myapt ppa add sinfallas/stuff
sudo myapt install hostgrid-agent   # or hostgrid-relay
```

For non-Debian distributions or air-gapped hosts, build static Go binaries offline in Docker (or download static Go binaries, CycloneDX 1.5 SBOM `hostgrid-sbom.cdx.json`, and `SHA256SUMS` from [GitHub Releases](https://github.com/tecno-consultores/HostGrid/releases/latest)):

```bash
make build-agent     # dist/agent/ (amd64, arm64, 386)
make build-relay     # dist/relay/ (amd64, arm64)
make sbom            # CycloneDX 1.5 SBOM (hostgrid-sbom.cdx.json)
```

Install static binaries automatically with `systemd` or `SysVinit` detection (`UMask=0022`, preserving `/etc/hostgrid` `0750 root:hostgrid` on co-located relay hosts while keeping `/opt/hostgrid/tools` `0700`) via `deploy/install-host.sh`:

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
| **`version`** | Prints static binary version (`hostgrid-agent <version>`). |

### `hostgrid-relay` & `agentless/collect_posix.sh`

Both `hostgrid-agent` and `hostgrid-relay` reject unexpected positional CLI arguments fail-closed. `hostgrid-relay` supports dual fail-closed cache quota flags `--max-cache-bytes`/`HOSTGRID_RELAY_MAX_CACHE_BYTES` (default `536870912` bytes) and `--max-cache-mb`/`HOSTGRID_RELAY_MAX_CACHE_MB` (default `512` MiB), rejecting `<= 0` or conflicting values:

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

Every verification layer runs offline inside serialized non-root Docker containers directly via host GNU `make <target>`:

| Target | Pyramid Layer & Verification Scope |
| :--- | :--- |
| `make qa-lint` | L01–L02: `gofmt`, `go vet`, `golangci-lint` (`CC <= 5`), `ruff`, `mypy --strict`, `tsc`, `eslint --max-warnings 0`, `shellcheck`, Compose validation, and secret scan. |
| `make qa-unit` | L03 + L14: `pytest` (`>= 95%` coverage) + Hypothesis PBT (`test_property_based_l14.py`), Go `agent/` + `relay/` tests & `Fuzz*` suites, `vitest` (`>= 95%` branches), and BATS/kcov (`>= 95%`, incl. Launchpad-only packaging regression). |
| `make qa-parity` | L04: Live PostgreSQL 17 integration, Alembic `0001..0009` upgrade/downgrade (`22/22` tables, `73/73` endpoints), WORM immutability trigger proof, and live `backup-postgres.sh` → `restore-postgres.sh` round-trip (`scripts/test-postgres.sh`). |
| `make qa-contracts` | L05: AST topology boundaries, `0` orphan UI views, API ↔ UI parity, and ORM ↔ Alembic parity. |
| `make qa-bdd` | L06: Karate Labs black-box API & UI business-flow contracts against ephemeral Control Plane. |
| `make qa-e2e-browser` | L07: Real Chromium Playwright + `@axe-core/playwright` (`0` WCAG 2.2 AA violations across Login, all `7` routes, and `/hosts/:hostId` tabs, STIG lockout `423`, 45 MB Nginx upload). |
| `make qa-mutation` | L08: Real mutation testing (`Mutmut` across `7` critical `server/` modules + `Stryker` in `web/`, `MSI >= 80%`). |
| `make test-e2e-stack` | L09: Full-stack Docker TLS 1.3/mTLS (PG17 + Server + Web + Relay + Agent + live patching + RFC 5424 Syslog collector). |
| `make test-patching-real` | Real unmocked Debian `apt-get` upgrade, SUID `04755` / `postinst` `0644` under `UMask=0022`, Safe Mode failure detection, and `dpkg -i` rollback (`2.0.0 → 1.0.0`). |
| `make qa-perf-fleet` | L10: k6 concurrent fleet ingestion (`20` agents × `250` packages, `2` Uvicorn workers, PG `UNLOGGED` rate limiter, WORM check). |
| `make scan-trivy` | L11: Trivy IaC, FS, and OCI scan (`0 HIGH/CRITICAL`). |
| `make qa-chaos` | L12: Prometheus observability + non-root **Socketless Chaos Proxy** (`UID 10001`, zero `/var/run/docker.sock`) + load + HMAC WORM integrity verification. |
| `make certify` | Strict local QA-11X Enterprise certification gate (FINOS CALM 1.2 `10/12/7`, OWASP ASVS 5.0) + `make sbom` (Ed25519-signed CycloneDX 1.5), complemented by standalone Ground-Truth lab [`tecno-consultores/hostgrid-lab`](https://github.com/tecno-consultores/hostgrid-lab) (`7/7` scenarios; see [Laboratories Guide](../development/laboratories.md)). |

Back to: [HostGrid Overview](index.md) · [Ops-11X Overview](../ops-11x/index.md) · [Ecosystem Map & Easy Install](../integration/ecosystem-map-and-setup.md).

# Security, Disaster Recovery, `< 15s` Rollback & Anti-SSRF Drift

---

## 1. Secrets Custody (`SOPS + age`, Protected CI Secrets & `0600` Runtime Env)

- Declarative secrets committed in `<client>-ops` are encrypted with `SOPS + age` (`ENC[AES256_GCM,...]`).
- Runtime SSH deployment keys reside strictly in **protected CI/Environment secrets** (GitLab Protected Variables or GitHub Actions Environments) restricted on the target host by SSH **`ForceCommand` (`ops-11x-deploy-gate`)**, while application runtime credentials live in host-local `0600` environment files outside Git.
- Zero `.env` files, private keys, or API tokens ever live in application repos or CI logs (`OPS-ZERO-CLEARTEXT-SECRETS-01`).

---

## 2. SSH Forced-Command Gate (`ops-11x-deploy-gate`)

Deployed via `ops-11x-target-host` (`/etc/ssh/sshd_config.d/90-ops-11x-deploy-gate.conf`):
- Confines `Match User ops-deploy` to `ForceCommand /usr/local/lib/ops-11x/deploy-gate` with `PermitUserRC no`, disabling TTY, user environment, TCP/stream/agent/X11 forwarding, and password auth (`AuthenticationMethods publickey`).
- **Least-Privilege `sudoers` Model (Zero `docker` Group):** `ops-deploy` is never added to the `docker` group; container operations execute exclusively through `/etc/sudoers.d/90-ops-11x-deploy-gate` (`0440`) invoking `/usr/local/lib/ops-11x/deploy-gate-exec`.
- **3 Allowlisted Commands & Strict Confinement:** Accepts **only** `deploy <app> <sha256>`, `rollback <app> <sha256>`, and Profile C **`deploy-zstd <app> <sha256>`** (streaming over `stdin` capped at `OPS11X_MAX_ARCHIVE_BYTES`), verifies signatures fail-closed via `cosign verify-blob`, serializes switchovers via `flock` in `LOCK_DIR=/run/ops-11x`, enforces a `compose-root` allowlist (`/srv:/opt:/etc/ops-11x`), and keeps `--remove-orphans` strictly opt-in (`OPS11X_REMOVE_ORPHANS=1`).
- Rejects shell metacharacters, `..`, symlink ancestors, unregistered apps (`/etc/ops-11x/apps.d/<slug>.env`, with `.conf` fallback, provisioned idempotently via `ops-11x-host-init init-app`), or uncertified `fleet.lock.json` entries with **`exit 126`**, logging every decision to `logger`/syslog and `/var/log/ops-11x/deploy-gate.jsonl` (`0660 root:ops-deploy`).

---

## 3. PBS Coverage, Optional Restic Timer, PG17 DR Drill & `< 15s` Rollback

- **Backup Coverage (`OPS-BACKUP-BEFORE-MUTATE-01`):**
  - **On-Prem Proxmox:** [`@sinfallas/mcp-proxmox-rest`](../proxmox-mcp/index.md) verifies live **Proxmox Backup Server (PBS)** coverage after every guest creation (`proxmox_provision_guest` + `proxmox_audit_backup_coverage`).
  - **Host-Level Encrypted Restic:** `ops-11x-target-host` ships an optional disabled-by-default `systemd` timer (`/usr/lib/systemd/system/ops-11x-restic-backup.timer` + `/usr/local/lib/ops-11x/ops-11x-restic-backup`) for consistent logical dumps (`pg_dump -Fc` / `mysqldump --single-transaction`) shipped to encrypted off-host Restic storage (`7d/4w/6m` retention).
- **Disposable PG17 DR Verification (`scripts/run-dr-restore-drill.sh` + `engine/dr_restore.py`):**
  - Spawns serialized non-root (`999:999`) PostgreSQL 17 on a Docker `--internal` network (0 `docker.sock`), dumps, destroys source, restores into a fresh PG17 instance, and asserts SHA-256 dataset & row-count parity.
  - `engine/dr_restore.py` validates `ops-dr-report.schema.json` (`1.0.0`): `checksum_match == true`, `row_count_source == row_count_restored >= 1`, `container_destroyed == true`, `max_age_hours <= 168`, `max_rto_seconds <= 300`, and `SEC-06` cleanliness.
- **`< 15s` Rollback & Fail-Closed Gate:** `engine/deploy_gate.py` enforces **fail-closed Cosign verification** whenever `.cosign.bundle` exists without `OPS11X_COSIGN_PUBLIC_KEY` or `OPS11X_COSIGN_CERT_IDENTITY` + `OPS11X_COSIGN_CERT_OIDC_ISSUER` (with `OPS11X_COSIGN_BIN` & `OPS11X_PYTHON_BIN` executable allowlist checks), defaults **`OPS11X_REQUIRE_HMAC=true`** (unconditionally enforced in `production`), requires a verifiable fresh cryptographic **`--dr-receipt`** JSON report on stateful topologies in both CLI and MCP (`dr_receipt_path`, rejecting bare `--backup-verified` self-attestation), uses `0600` `--hmac-key-file` / `--fleet-hmac-key-file` and confined `--output` (`O_NOFOLLOW`, `0o600`), and requires a distinct retained `N-1` `sha256:<64-hex>` digest so `runbook_gen.py` emits exact `shlex.quote`-escaped `rollback <app> <n-1-digest>` commands.

---

## 4. Anti-SSRF Drift & Post-Deploy Verification (`audit_drift.py` & `verify_deploy.py`)

- **Drift Detection (`ops-11x drift`):** Evaluates offline `observed-state` snapshots by default (`allow_live_ro: false`). Opt-in live read-only HTTPS `HEAD` checks (`timeout <= 5s`, locale-invariant `ssl.cert_time_to_seconds()`, HTTP status validation, and DNS timeout) pin the TCP socket to a pre-validated IP (`_PinnedHTTPSConnection`), enforcing HTTPS-only + strict port allowlist (`80,443`, extensible via `OPS11X_DRIFT_ALLOW_PORTS`) and blocking embedded credentials, loopback, link-local/cloud metadata, ULA, multicast, IPv6-mapped IPv4, NAT64, and unallowlisted RFC1918/CGNAT ranges (`OPS11X_DRIFT_ALLOW_CIDRS`). Emits `SEC-06` redacted SARIF 2.1.0 across **10 drift rules** (`OPS-DRIFT-TLS`, `HSTS`, `XCTO`, `XFO`, `REFERRER`, `PERMS`, `CSP`, `SERVER`, `TOFU`, `ANSIBLE`).
- **Post-Deploy Verification (`ops-11x verify-deploy` / `verify_live_deployment`):** Strictly read-only verifier sharing the same SSRF IP-pinned HTTPS transport (`allow_live_ro: false` default) that checks container health, active `@sha256:` + retained `N-1` rollback digest, HTTP/HTTPS `200` + TLS + OWASP OSHP headers, zero exposed datastore ports (`0.0.0.0`/`::`), and PBS/Restic backup receipts — outputting compact `--json` and an optional ready-to-paste Markdown closure summary (`--markdown-out`).

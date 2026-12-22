# Security, Disaster Recovery, `< 15s` Rollback & Anti-SSRF Drift

---

## 1. Secrets Custody (`SOPS + age` & Semaphore Vault)

- Declarative secrets committed in `<client>-ops` are encrypted with `SOPS + age` (`ENC[AES256_GCM,...]`).
- Runtime SSH deployment keys and SOPS private decryption keys reside **exclusively inside Semaphore Vault** (injected transiently to `/run/semaphore-sops/*` with `mode: "0400"` and `no_log: true`) or behind SSH forced-command custody.
- Zero `.env` files, private keys, or API tokens ever live in application repos or CI logs (`OPS-ZERO-CLEARTEXT-SECRETS-01`).

---

## 2. SSH Forced-Command Gate (`ops-11x-deploy-gate`)

Deployed via `packaging/deb-payloads/ops-11x-target-host/` (`/etc/ssh/sshd_config.d/90-ops-11x-deploy-gate.conf`):
- Confines `Match User ops-deploy` to `ForceCommand /usr/local/lib/ops-11x/deploy-gate`, disabling TTY, user environment, TCP/stream/agent/X11 forwarding, and password auth (`AuthenticationMethods publickey`).
- **Strict Grammar & Confinement (`v1.1.0`):** Accepts **only** `^(deploy|rollback) ([a-z0-9][a-z0-9-]{0,62}) (sha256:[a-f0-9]{64})$`, serializes switchovers via `flock` (`util-linux`), enforces a `compose-root` allowlist (`/srv:/opt:/etc/ops-11x`), and keeps `--remove-orphans` strictly opt-in (`OPS11X_REMOVE_ORPHANS=1`).
- Rejects shell metacharacters, `..`, symlink ancestors, unregistered apps (`/etc/ops-11x/apps.d/<app>.conf`), or uncertified `fleet.lock.json` entries with **`exit 126`**, logging every decision to `/var/log/ops-11x/deploy-gate.jsonl` (`0660 root:ops-deploy` inside `root:ops-deploy` `/var/log/ops-11x`).

---

## 3. Restic Backups, PG17 DR Drill & `< 15s` Deterministic Rollback

- **Pre-Deploy Backup (`OPS-BACKUP-BEFORE-MUTATE-01`):** `restic-pre-deploy.sh` creates a consistent logical dump (`pg_dump -Fc` or `mysqldump --single-transaction`) and ships it to encrypted off-host Restic storage (`7d/4w/6m` retention) prior to stateful mutations.
- **Disposable PG17 DR Verification (`scripts/run-dr-restore-drill.sh` + `engine/dr_restore.py`):**
  - Spawns serialized non-root (`999:999`) PostgreSQL 17 on a Docker `--internal` network (0 `docker.sock`), dumps, destroys source, restores into a fresh PG17 instance, and asserts SHA-256 dataset & row-count parity.
  - `engine/dr_restore.py` validates `ops-dr-report.schema.json` (`1.0.0`): `checksum_match == true`, `row_count_source == row_count_restored >= 1`, `container_destroyed == true`, `max_age_hours <= 168`, `max_rto_seconds <= 300`, and `SEC-06` cleanliness.
- **`< 15s` Rollback & Fail-Closed Gate (`v1.1.2`):** `engine/deploy_gate.py` enforces **fail-closed Cosign verification** whenever `.cosign.bundle` exists without `OPS11X_COSIGN_PUBLIC_KEY` or `OPS11X_COSIGN_CERT_IDENTITY` + `OPS11X_COSIGN_CERT_OIDC_ISSUER` (with `OPS11X_COSIGN_BIN` & `OPS11X_PYTHON_BIN` executable allowlist checks), defaults **`OPS11X_REQUIRE_HMAC=true`** (unconditionally enforced in `production`), requires a verifiable fresh cryptographic **`--dr-receipt`** JSON report on stateful topologies in both CLI and MCP (`dr_receipt_path`, rejecting bare `--backup-verified` self-attestation), uses `0600` `--hmac-key-file` / `--fleet-hmac-key-file` and confined `--output` (`O_NOFOLLOW`, `0o600`), and requires a distinct retained `N-1` `sha256:<64-hex>` digest so `runbook_gen.py` emits exact `shlex.quote`-escaped `rollback <app> <n-1-digest>` commands.

---

## 4. Anti-SSRF Drift Detection (`engine/audit_drift.py` + `engine/_drift_ssrf.py`)

- Evaluates offline `observed-state` snapshots by default (`allow_live_ro: false`).
- Opt-in live read-only HTTPS `HEAD` checks (`timeout <= 5s`) pin the TCP socket to a pre-validated IP (`_PinnedHTTPSConnection`) preventing DNS rebinding TOCTOU:
  - HTTPS-only with strict port allowlist (defaults `80,443`, extensible via `OPS11X_DRIFT_ALLOW_PORTS`); rejects embedded URL credentials, loopback (`127.0.0.0/8`, `::1`), link-local/cloud metadata (`169.254.0.0/16`, `100.100.100.200/32`, `metadata.google.internal`), ULA (`fc00::/7`), unspecified, multicast, IPv6-mapped IPv4, and NAT64 / `::/96` prefixes.
  - Default-denies RFC1918 & CGNAT `100.64.0.0/10` unless explicitly allowlisted via `OPS11X_DRIFT_ALLOW_CIDRS` (blocks `/0` wildcards) or `/32`/`/128` node IPs in `client-topology.yaml`.
- Emits `SEC-06` redacted SARIF 2.1.0 across **10 drift rules:** `OPS-DRIFT-TLS` (TLS < 1.2 or cert `< 14d`), `HSTS`, `XCTO`, `XFO`, `REFERRER`, `PERMS`, `CSP`, `SERVER`, `TOFU`, and `ANSIBLE`. *(Note: the orphaned `scripts/audit-edge.sh` helper was removed in `v1.1.0`; edge/TLS/OSHP verification is consolidated in `ops-11x drift`.)*

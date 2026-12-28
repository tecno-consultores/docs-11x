# `myapt` Commands, Dual-UX, Security & HostGrid Boundary

Complete CLI reference, semantic exit codes, DevSecOps threat model, and the zero-code-coupling Day-0/Day-1 vs. Day-2 boundary with **[HostGrid](../hostgrid/patching-and-governance.md)**.

---

## 1. Global Flags & Dual-UX Contract (`schema_version: "1.0"`)

- **Common Options:** `--config PATH`, `--version`, `--help`, `--no-color`.
- **AI / Automation Options:** `--json` (or global env `MYAPT_JSON=1`), `--pretty`, `--quiet-ok` (`<= 512 B` PASS envelope), `--max-bytes N` (default `4096`, deterministic `truncated: true`), `--dry-run`.
- **Default Human Output:** Compact `3–6` line summary with zero raw `dpkg` noise on success; full diagnostic logs rotate under `/var/log/myapt/` (`0640`) and are surfaced only on failure (*Pass-Quiet / Fail-Verbose*).

---

## 2. Subcommand Reference

### Read-Only Commands (`0` Mutations — Permitted under `MYAPT_READ_ONLY=1`)

| Subcommand | Key Flags | Purpose |
| :--- | :--- | :--- |
| `myapt capabilities` | `[--command PREFIX]` | Machine-readable discovery of subcommands, flags, exit codes, and `[safety]`/`[ppa]`/`[hostgrid]` policy. |
| `myapt context` | `[--max-bytes 4096]` | Single-call node snapshot (`<= 4 KB`): `distro`, `codename`, `arch`, `dpkg_healthy`, `dpkg_zstd_supported`, `active_locks`, `repos_count`, `upgradable`, `security_upgradable`, `held_count`, `reboot_required`, `hostgrid_enrolled`, `disk_free_mb`. |
| `myapt doctor` | — | Health diagnostics (`apt-get`, `dpkg --audit`, `zstd` support, locks, keyrings, `Trusted: yes` check, free disk `>= 256 MiB`, HostGrid status, proxy) reporting `PASS`/`WARN`/`FAIL`/`SKIPPED`. |
| `myapt plan <op> [pkgs...]` | `<install\|upgrade\|remove\|purge>`, `[--full]`, `[--security-only]`, `[--no-recommends]` | Structured `apt-get -s` simulation (`to_install`, `to_upgrade`, `to_remove`, `download_bytes`, `disk_delta_bytes`, `guarded_removals`). |
| `myapt search <query>` | `[--limit 20]`, `[--installed-only]` | Compact package search (`name`, `version`, `installed`, `summary`). |
| `myapt policy <pkg...>` | `[--limit 50]` | Installed vs. candidate versions and repository origin per package. |
| `myapt list` | `[--upgradable\|--installed\|--manual\|--security\|--held]`, `[--limit 50]` | Filtered package listing capped to `--max-bytes`; `--held` queries `dpkg-query` read-only with Multi-Arch sorting (`name`, `version`, `arch`) and remains permitted under `MYAPT_READ_ONLY=1` and HostGrid enrollment. |
| `myapt ppa list` | — | Lists DEB822 Launchpad PPAs (`owner/ppa`, `suite`, `key_file`, `managed_by_myapt`, `enabled`). |
| `myapt repo list` | — | Lists APT sources (`.sources` + `.list`) with URI, suite, signature status, and `signed_by`. |
| `myapt agent-init` | `[--format agents-md\|claude\|cursor]`, `[--check]`, `[--check --write PATH]` | Emits or checks compact AI agent instruction blocks (`<= 2048 B`) strictly read-only (`0` mutations; `--check` remains read-only even when combined with `--write PATH`). |

### Lifecycle, Native DEB822 Repo & Onboarding Commands (Blocked by `MYAPT_READ_ONLY=1` with `exit 6`)

| Subcommand | Key Flags | Purpose |
| :--- | :--- | :--- |
| `myapt update` | `[--quiet-ok]` | Non-interactive silent APT index refresh reporting `upgradable` and `security_upgradable`. |
| `myapt install <pkgs...>` | `[--update]`, `[--clean]`, `[--no-recommends]`, `[--download-only]`, `[--allow-removals]`, `[--allow-protected]`, `[--quiet-ok]` | Plans, enforces guardrails, downloads concurrently in stdlib with `SHA-256` verification, and installs quietly (single-call provisioning via `--update --clean`; no separate `bootstrap` subcommand). |
| `myapt upgrade` | `[--full]`, `[--security-only]`, `[--allow-removals]`, `[--allow-protected]`, `[--allow-managed-host]`, `[--quiet-ok]` | Upgrades packages (blocked with `exit 6` when `hostgrid_enrolled: true` unless `--allow-managed-host` is explicitly authorized). |
| `myapt remove <pkgs...>` | `[--purge]`, `[--autoremove]`, `[--yes]`, `[--allow-protected]`, `[--allow-managed-host]`, `[--quiet-ok]` | Removes packages while guarding protected services and requiring `--yes` in non-TTY sessions. |
| `myapt autoremove` | `[--purge]`, `[--yes]`, `[--allow-protected]`, `[--allow-managed-host]`, `[--quiet-ok]` | Purges orphaned dependencies under identical safety and HostGrid guardrails. |
| `myapt clean` | `[--autoclean]`, `[--quiet-ok]` | Cleans `/var/cache/apt/archives/` and reports `freed_bytes`. |
| `myapt fix` | `[--allow-removals]`, `[--allow-protected]`, `[--allow-managed-host]`, `[--quiet-ok]` | Repairs interrupted package state (`dpkg --configure -a` + `apt-get -f install`) with bounded diagnostics (blocked with `exit 6` when `hostgrid_enrolled: true` unless `--allow-managed-host`). |
| `myapt hold <pkgs...>` | `[--allow-managed-host]`, `[--dry-run]`, `[--quiet-ok]` | Marks installed packages as held via non-interactive `apt-mark hold` (idempotent `already_in_state`; fails closed with `exit 2` and `data["missing"]` with `0` mutations if any package is uninstalled/invalid; blocked under `MYAPT_READ_ONLY=1`, `[safety].read_only = true`, non-root `euid != 0`, and HostGrid Day-2 governance unless `--allow-managed-host`). |
| `myapt unhold <pkgs...>` | `[--allow-managed-host]`, `[--dry-run]`, `[--quiet-ok]` | Removes hold mark from installed packages via non-interactive `apt-mark unhold` under identical fail-closed installed validation and HostGrid Day-2 guardrails. |
| `myapt ppa add <owner/ppa>` | `[--suite CODENAME]`, `[--no-update]`, `[--quiet-ok]` | Adds Launchpad PPAs in native DEB822 + `/etc/apt/keyrings/myapt-*.asc` (`0644`) directly over global HTTPS (`GLOBAL_HTTPS_POLICY`, never inheriting `[download].proxy`) with `Release` probe (`ubuntu_autodetect` / `non_ubuntu_probe` incl. Debian `13` `trixie` & Ubuntu `26.04` `resolute`), `dpkg zstd` check, and pure-stdlib OpenPGP v4 Tag 6 + CRC-24 verification. |
| `myapt ppa remove <owner/ppa>` | `[--keep-key]`, `[--quiet-ok]` | Removes `myapt`-managed `.sources` (and `.asc` unless `--keep-key`). |
| `myapt repo add <name>` | `--uri`, `--suite`, `--components`, `--key-url` + `--key-fingerprint` (or `--key-file` with optional `[--key-fingerprint FPR]`), `[--arch]`, `[--no-update]`, `[--quiet-ok]` | Adds third-party signed HTTPS repositories (Docker, PostgreSQL, NodeSource) in DEB822 format directly over global HTTPS (`GLOBAL_HTTPS_POLICY`, never inheriting `[download].proxy`). |
| `myapt repo remove <name>` | `[--keep-key]`, `[--quiet-ok]` | Removes `myapt`-managed custom repository entries. |
| `myapt init` | `[--force]` | Generates `/etc/myapt/config.toml` (`0644`) without overwriting unless `--force` is passed. |
| `myapt agent-init --write PATH` | `[--format agents-md\|claude\|cursor]` *(without `--check`)* | Writes or updates the compact AI agent instruction block (`<= 2048 B`) on disk (mutating; blocked by `MYAPT_READ_ONLY=1` with `exit 6`). |

---

## 3. Semantic Exit Codes

| Exit Code | Meaning | Expected AI Agent Action |
| :---: | :--- | :--- |
| **`0`** | Success | Proceed to the next step. |
| **`1`** | APT / `dpkg` execution error or lock timeout | Read `errors[]`, `hints[]`, and (only if needed) `log_path`; do not retry blindly. |
| **`2`** | Invalid CLI usage, invalid package/PPA syntax, uninstalled target in `hold`/`unhold` (`data["missing"]`), insecure `config.toml`, suite `404`, or `dpkg zstd` incompatibility | Fix arguments, permissions, or `--suite`; consult `myapt capabilities --json`. |
| **`4`** | Network, TLS, anti-SSRF, Launchpad API, keyserver, HTTP timeout, `SHA-256`/`SHA-512` digest mismatch, or OpenPGP RFC 4880 armor/Tag 0/non-first Tag 6/v4 fingerprint rejection | **Abort without installing**; report sanitized errors and `hints[]`. |
| **`5`** | Partial/missing managed entry, failed `doctor` checks, existing `config.toml` without `--force`, failed post-repo-add `update`, or `agent-init --check` drift | Inspect `data` to resolve the specific item. |
| **`6`** | Blocked by safety or HostGrid guardrail (`MYAPT_READ_ONLY=1`, `[safety].read_only = true`, non-root `euid != 0`, unexpected removal, protected package incl. `pkg:<arch>`, `/etc/hostgrid/agent.json`, or missing `--yes` in non-TTY) | **Stop and ask the user.** Never pass `--allow-removals`, `--allow-protected`, `--allow-managed-host`, or `--yes` without explicit authorization. |

---

## 4. Security Controls & HostGrid Day-2 Boundary (`OPS-DEPLOY-GATE-01`)

### DevSecOps Hardening
- **No Shell Injection & Process-Group Isolation:** Executes subprocesses via `subprocess.Popen(..., shell=False)` with `stdin=subprocess.DEVNULL`, `start_new_session=True`, and process-group `SIGTERM -> SIGKILL` cleanup with a bounded `5s` output drain, combined with strict Debian package/PPA regex rejecting leading `-` option injection and Multi-Arch protected-package matching (`pkg:<arch>`, e.g. `libc6:amd64`).
- **Differentiated Anti-SSRF & Proxy Policy Boundary (Curia `D-01` / `OPT-B`):** Unconditionally blocks `169.254.0.0/16` (cloud IMDS), `fe80::/10` (IPv6 link-local), reserved IPv6, NAT64 (`64:ff9b::/96`), 6to4 (`2002::/16`), Teredo unwrapped addresses, RFC 2765 SIIT (`::ffff:0:0:0/96`), deprecated IPv4-compatible (`::/96`), and non-canonical IPv4 literals. `myapt ppa add` and `myapt repo add` **never inherit `[download].proxy`** and connect strictly and directly to global HTTPS origins (`GLOBAL_HTTPS_POLICY`); RFC1918/ULA/CGNAT/loopback LAN mirrors and proxies (`[download].proxy` / `apt.conf`) remain scoped exclusively to `downloader.py` and `apt-get` (`split=1`). Hardened HTTP transport enforces `_StrictProxyHandler` (ignoring env `no_proxy` bypass, preventing double-proxy wrapping, keeping `Proxy-Authorization` unredirected), strips cross-origin `Authorization` on redirects, constructs a fresh `Request` per retry, and pins TCP sockets to validated IPs while preserving TLS SNI.
- **Config, Logs & Packaging Safety:** `/etc/myapt/config.toml` opens with `O_NOFOLLOW | O_NONBLOCK`, enforces a `1 MiB` read cap, regular-file check, world-writable rejection (`mode & 0o002 != 0`), and root-owner/non-group-writable checks when run as `root`; mirror filenames reject `/` and `..` traversal; logs rotate via `O_NOFOLLOW | O_EXCL` (`0640`) under `/var/log/myapt` (`0750` via `execute_after_dh_fixperms` + `dpkg-statoverride`, with `${DPKG_ROOT:-}` and `! -L` guards in `postinst`/`postrm`).
- **Credential Redaction (`SEC-06`):** Proxy credentials (`http://user:pass@proxy:3142`) and auth headers are redacted from `stdout`, `stderr`, JSON envelopes, and rotated `0640` logs.
- **Non-Interactive LXC Safety:** Sets `DEBIAN_FRONTEND=noninteractive`, `NEEDRESTART_MODE=l`, `DPkg::Lock::Timeout=60`, and fails fast (`exit 6`) when `euid != 0`.

### Day-0/Day-1 (`myapt`, `MIT`) vs. Day-2 (`HostGrid`, `GPL-3.0-only`)

Enforcing zero code coupling across license zones (`MIT` ↔ `GPL-3.0-only`):

| Touchpoint | `myapt` (`MIT` — Day 0 / Day 1) | `HostGrid` (`GPL-3.0-only` — Day 2) |
| :--- | :--- | :--- |
| **DEB822 Repositories** | Writes `/etc/apt/sources.list.d/myapt-*.sources` with `Signed-By: /etc/apt/keyrings/myapt-*.asc` (`0644`), never `Trusted: yes`. | `hostgrid-agent` audits `.sources` and validates signed keyring compliance (`HasTrustedKeyring == true`, `HasUnsignedRepoDirective == false`). |
| **Post-Enrollment Guardrail** | Detects `/etc/hostgrid/agent.json` via fail-closed `os.stat()` (hardened against `EACCES` fail-open): reports `"hostgrid_enrolled": true`, **blocks `upgrade`, `remove`, `autoremove`, `fix`, `hold`, and `unhold` (`exit 6`)** with a hint toward `propose_patch_plan` (or explicit `--allow-managed-host`), while keeping `install` and all read-only commands (incl. `list --held`) allowed. | Runs `REPO_PRECHECK` → `DRY_RUN` + offline rollback prefetch → `Maker-Checker` + Step-Up MFA → canary waves → `Safe Mode` rollback. |

---

## 5. AI Agent Snippets (`myapt agent-init --format agents-md`)

```bash
# Single-call node orientation (<= 4 KB)
myapt context --json

# Dry-run before mutating
myapt plan install nginx ca-certificates --json

# Single-call update + parallel stdlib download + install + clean (<= 512 B PASS)
myapt install --update --clean nginx ca-certificates --quiet-ok --json

# Native DEB822 Launchpad PPA (zero software-properties-common or gnupg)
myapt ppa add ondrej/php --quiet-ok --json

# Read-only subagent confinement (any mutating op fails closed with exit 6)
MYAPT_READ_ONLY=1 myapt doctor --json
MYAPT_READ_ONLY=1 myapt list --held --json
```

Related: [`myapt` Overview](index.md) · [Frozen Contracts (`myapt` ↔ `HostGrid`)](../integration/contracts.md) · [HostGrid Governed Patching](../hostgrid/patching-and-governance.md) · [Ground-Truth Laboratories (`myapt-lab`)](../development/laboratories.md).

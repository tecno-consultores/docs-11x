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
| `myapt context` | `[--max-bytes 4096]` | Single-call node snapshot (`<= 4 KB`): `distro`, `codename`, `arch`, `dpkg_healthy`, `dpkg_zstd_supported`, `active_locks`, `repos_count`, `upgradable`, `security_upgradable`, `reboot_required`, `hostgrid_enrolled`, `disk_free_mb`. |
| `myapt doctor` | — | Health diagnostics (`apt-get`, `dpkg --audit`, `zstd` support, locks, keyrings, `Trusted: yes` check, free disk `>= 256 MiB`, HostGrid status, proxy) reporting `PASS`/`WARN`/`FAIL`/`SKIPPED`. |
| `myapt plan <op> [pkgs...]` | `<install\|upgrade\|remove\|purge>`, `[--security-only]` | Structured `apt-get -s` simulation (`to_install`, `to_upgrade`, `to_remove`, `download_bytes`, `disk_delta_bytes`, `guarded_removals`). |
| `myapt search <query>` | `[--limit 20]`, `[--installed-only]` | Compact package search (`name`, `version`, `installed`, `summary`). |
| `myapt policy <pkg...>` | — | Installed vs. candidate versions and repository origin per package. |
| `myapt list` | `[--upgradable\|--installed\|--manual\|--security]`, `[--limit 50]` | Filtered package listing capped to `--max-bytes`. |
| `myapt ppa list` | — | Lists DEB822 Launchpad PPAs (`owner/ppa`, `suite`, `key_file`, `managed_by_myapt`, `enabled`). |
| `myapt repo list` | — | Lists APT sources (`.sources` + `.list`) with URI, suite, signature status, and `signed_by`. |

### Lifecycle, Native DEB822 Repo & Onboarding Commands (Blocked by `MYAPT_READ_ONLY=1` with `exit 6`)

| Subcommand | Key Flags | Purpose |
| :--- | :--- | :--- |
| `myapt update` | `[--quiet-ok]` | Non-interactive silent APT index refresh reporting `upgradable` and `security_upgradable`. |
| `myapt install <pkgs...>` | `[--update]`, `[--clean]`, `[--no-recommends]`, `[--download-only]`, `[--allow-removals]`, `[--allow-protected]`, `[--quiet-ok]` | Plans, enforces guardrails, downloads concurrently in stdlib with `SHA-256` verification, and installs quietly (single-call provisioning via `--update --clean`; no separate `bootstrap` subcommand). |
| `myapt upgrade` | `[--full]`, `[--security-only]`, `[--allow-removals]`, `[--allow-protected]`, `[--allow-managed-host]`, `[--quiet-ok]` | Upgrades packages (blocked with `exit 6` when `hostgrid_enrolled: true` unless `--allow-managed-host` is explicitly authorized). |
| `myapt remove <pkgs...>` | `[--purge]`, `[--autoremove]`, `[--yes]`, `[--allow-protected]`, `[--allow-managed-host]`, `[--quiet-ok]` | Removes packages while guarding protected services and requiring `--yes` in non-TTY sessions. |
| `myapt autoremove` | `[--purge]`, `[--yes]`, `[--allow-protected]`, `[--allow-managed-host]`, `[--quiet-ok]` | Purges orphaned dependencies under identical safety and HostGrid guardrails. |
| `myapt clean` | `[--autoclean]`, `[--quiet-ok]` | Cleans `/var/cache/apt/archives/` and reports `freed_bytes`. |
| `myapt fix` | `[--quiet-ok]` | Repairs interrupted package state (`dpkg --configure -a` + `apt-get -f install`) with bounded diagnostics. |
| `myapt ppa add <owner/ppa>` | `[--suite CODENAME]`, `[--no-update]`, `[--quiet-ok]` | Adds Launchpad PPAs in native DEB822 + `/etc/apt/keyrings/myapt-*.asc` (`0644`) with `Release` probe, `dpkg zstd` check, and pure-stdlib OpenPGP v4 Tag 6 + CRC-24 verification. |
| `myapt ppa remove <owner/ppa>` | `[--keep-key]`, `[--quiet-ok]` | Removes `myapt`-managed `.sources` (and `.asc` unless `--keep-key`). |
| `myapt repo add <name>` | `--uri`, `--suite`, `--components`, `--key-url` + `--key-fingerprint` (or `--key-file`), `[--arch]`, `[--no-update]`, `[--quiet-ok]` | Adds third-party signed HTTPS repositories (Docker, PostgreSQL, NodeSource) in DEB822 format. |
| `myapt repo remove <name>` | `[--keep-key]`, `[--quiet-ok]` | Removes `myapt`-managed custom repository entries. |
| `myapt init` | `[--force]` | Generates `/etc/myapt/config.toml` (`0644`) without overwriting unless `--force` is passed. |
| `myapt agent-init` | `[--format agents-md\|claude\|cursor]`, `[--check]`, `[--write PATH]` | Emits or checks compact AI agent instruction blocks (`<= 2048 B`). |

---

## 3. Semantic Exit Codes

| Exit Code | Meaning | Expected AI Agent Action |
| :---: | :--- | :--- |
| **`0`** | Success | Proceed to the next step. |
| **`1`** | APT / `dpkg` execution error | Read `errors[]`, `hints[]`, and (only if needed) `log_path`; do not retry blindly. |
| **`2`** | Invalid CLI usage, invalid package/PPA syntax, insecure `config.toml`, suite `404`, or `dpkg zstd` incompatibility | Fix arguments, permissions, or `--suite`; consult `myapt capabilities --json`. |
| **`4`** | Network, TLS, anti-SSRF, Launchpad API, keyserver, HTTP timeout, `SHA-256`, or OpenPGP v4 fingerprint mismatch | **Abort without installing**; report sanitized errors and `hints[]`. |
| **`5`** | Lock timeout, missing managed entry, or `agent-init --check` drift | Inspect `data` to resolve the specific item. |
| **`6`** | Blocked by safety or HostGrid guardrail (`MYAPT_READ_ONLY=1`, non-root `euid != 0`, unexpected removal, protected package, `/etc/hostgrid/agent.json`, or missing `--yes` in non-TTY) | **Stop and ask the user.** Never pass `--allow-removals`, `--allow-protected`, `--allow-managed-host`, or `--yes` without explicit authorization. |

---

## 4. Security Controls & HostGrid Day-2 Boundary (`OPS-DEPLOY-GATE-01`)

### DevSecOps Hardening
- **No Shell Injection:** `subprocess.run(..., shell=False)` plus strict Debian package/PPA regex rejecting leading `-` option injection and shell metacharacters.
- **Differentiated Anti-SSRF:** `169.254.0.0/16` (cloud IMDS) and `fe80::/10` (IPv6 link-local) are blocked unconditionally; `ppa add` / `repo add` require public global IPs; RFC1918 addresses are permitted exclusively in the package downloader for LAN mirrors and `apt-cacher-ng` proxies (`split=1`).
- **Config & Path Safety:** `/etc/myapt/config.toml` is opened with `O_NOFOLLOW` and rejected when world-writable (`mode & 0o002 != 0`); mirror filenames reject `/` and `..` traversal.
- **Credential Redaction (`SEC-06`):** Proxy credentials (`http://user:pass@proxy:3142`) and auth headers are redacted from `stdout`, `stderr`, JSON envelopes, and rotated `0640` logs.
- **Non-Interactive LXC Safety:** Sets `DEBIAN_FRONTEND=noninteractive`, `NEEDRESTART_MODE=l`, `DPkg::Lock::Timeout=60`, and fails fast (`exit 6`) when `euid != 0`.

### Day-0/Day-1 (`myapt`, `MIT`) vs. Day-2 (`HostGrid`, `GPL-3.0-only`)

Enforcing zero code coupling across license zones (`MIT` ↔ `GPL-3.0-only`):

| Touchpoint | `myapt` (`MIT` — Day 0 / Day 1) | `HostGrid` (`GPL-3.0-only` — Day 2) |
| :--- | :--- | :--- |
| **DEB822 Repositories** | Writes `/etc/apt/sources.list.d/myapt-*.sources` with `Signed-By: /etc/apt/keyrings/myapt-*.asc` (`0644`), never `Trusted: yes`. | `hostgrid-agent` audits `.sources` and validates signed keyring compliance (`HasTrustedKeyring == true`, `HasUnsignedRepoDirective == false`). |
| **Post-Enrollment Guardrail** | Detects `/etc/hostgrid/agent.json`: reports `"hostgrid_enrolled": true`, **blocks `upgrade`, `remove`, and `autoremove` (`exit 6`)** with a hint toward `propose_patch_plan` (or explicit `--allow-managed-host`), while keeping `install` and all read-only commands allowed. | Runs `REPO_PRECHECK` → `DRY_RUN` + offline rollback prefetch → `Maker-Checker` + Step-Up MFA → canary waves → `Safe Mode` rollback. |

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
```

Related: [`myapt` Overview](index.md) · [Frozen Contracts (`myapt` ↔ `HostGrid`)](../integration/contracts.md) · [HostGrid Governed Patching](../hostgrid/patching-and-governance.md) · [Ground-Truth Laboratories (`myapt-lab`)](../development/laboratories.md).

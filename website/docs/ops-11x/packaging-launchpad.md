# Launchpad.net Manual `.deb` Packaging (`packaging/deb-payloads/`)

Under **Local Sovereignty (`QA-GIT-GATE-01`)**, Ops-11X (like `qa-11x-fleet-sync` and `qa-11x-compliance-bundle`) ships **verified packaging payloads and `MANIFEST.json` contracts** for strictly manual GPG signing and publication on **Launchpad.net** (`ppa:sinfallas/stuff`). Automated APT publishers and signing keys never live in the repository or CI.

!!! warning "Remote Linux Servers Only (Not for Developer Workstations)"
    `ops-11x-target-host` and `ops-11x-runner-host` are **host-role hardening packages** intended exclusively for **remote Linux production targets** and **dedicated 1-LXC Dual-Forge LAN Runner Hubs**. Do **not** install them on a developer laptop or AI agent workstation — use [`ops-11x` on PyPI](quickstart.md) (`uv tool install ops-11x`), [`@sinfallas/mcp-ops-11x`](../mcp/ops-11x-tools.md), or the offline Docker toolbox `sinfallas/base-ops-11x` locally instead.

---

## 0. Day-0 Native DEB822 Bootstrap (`ppa:sinfallas/stuff`)

Signed `Architecture: all` packages for **Ubuntu 24.04 LTS (`noble`)** and **Ubuntu 26.04 LTS (`resolute`)** are published live at [`https://launchpad.net/~sinfallas/+archive/ubuntu/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) (with Debian 12 payloads tracked in Git under `packaging/deb-payloads/`). Wave 3 replaces `add-apt-repository` (`software-properties-common`) with native DEB822 `.sources` + pinned OpenPGP v4 fingerprint **`6CBDF4AC1D98F36A67068B77AF4A89A7FBBEBFF2`** → [`myapt`](../myapt/index.md):

```bash
# Day-0 bootstrap (zero software-properties-common, zero gnupg)
sudo install -d -m 0755 /etc/apt/keyrings
curl -fsSL "https://keyserver.ubuntu.com/pks/lookup?op=get&search=0x6CBDF4AC1D98F36A67068B77AF4A89A7FBBEBFF2" \
  | sudo tee /etc/apt/keyrings/sinfallas-stuff.asc >/dev/null
printf 'Types: deb\nURIs: https://ppa.launchpadcontent.net/sinfallas/stuff/ubuntu\nSuites: %s\nComponents: main\nSigned-By: /etc/apt/keyrings/sinfallas-stuff.asc\n' \
  "$(. /etc/os-release && printf '%s' "${VERSION_CODENAME}")" \
  | sudo tee /etc/apt/sources.list.d/sinfallas-stuff.sources >/dev/null
sudo apt-get update && sudo apt-get install -y myapt

# Ops-11X remote server role packages (never install both role packages on the same host)
sudo myapt install midocker ops-11x-target-host   # Production targets (Conflicts: gitlab-runner)
sudo myapt install midocker ops-11x-runner-host   # 1-LXC Dual-Forge LAN Runner Hub (0 docker.sock)

# Standalone CLI packages (MIT / GPL-2.0-only)
sudo myapt install mygit qa-11x-fleet-sync qa-11x-compliance-bundle
```

*(Note: **[`myapt`](../myapt/index.md)** is distributed exclusively as an `Architecture: all` `.deb` on `ppa:sinfallas/stuff` under Guard `G5` — zero `aria2`, `software-properties-common`, or `gnupg` dependencies — and manages subsequent PPAs and third-party HTTPS repositories natively in DEB822 format.)*

---

## 1. Verified Wave 3 Packages (`Architecture: all`, `debhelper-compat (= 13)`, `Standards-Version: 4.7.0`)

All Launchpad packages target **Ubuntu 24.04 LTS (`noble`)** and **Ubuntu 26.04 LTS (`resolute`)** (with Debian 12 payloads in Git) and pass offline `lintian` verification without redundant `Essential: yes` dependencies (`coreutils`, `util-linux`):

### `ops-11x-target-host` (MIT · Launchpad PPA)
- **Target Machine:** Remote production application/database servers only (replaces Ansible host-hardening roles).
- **`debian/control` Dependencies:** `bash (>= 5.0)`, `ca-certificates`, `openssh-server`, `passwd`, `python3`, `sudo`, `ufw | nftables`, `zstd` (`Recommends: midocker | docker.io | docker-ce-cli, restic`).
- **Structural Separation:** Retains **`Conflicts: gitlab-runner`** and **`Breaks: gitlab-runner`**, preventing co-location of host `gitlab-runner` packages on production target hosts at the `dpkg` layer.
- **Hardening & Capabilities:**
  - Restricted SSH `ForceCommand` deploy gate migrated to FHS-compliant **`/usr/lib/ops-11x/deploy-gate`** (retaining `/usr/local/lib/ops-11x/` transition symlinks, defaulting `USE_SUDO_EXEC=auto` for non-root `ops-deploy`; service home at `/var/lib/ops-11x` with `AuthorizedKeysFile /etc/ops-11x/ops-deploy.authorized_keys` safely migrating legacy `/home/ops-deploy/.ssh/authorized_keys` on upgrade, `/etc/ssh/sshd_config.d/90-ops-11x-deploy-gate.conf` with `PermitUserRC no`, password locked via `usermod -p '*'` preserving OpenSSH publickey auth) using **`/etc/sudoers.d/90-ops-11x-deploy-gate` (`0440`, `env_keep` for `OPS11X_DEPLOY_TIMEOUT`, omitting `Defaults:ops-deploy !requiretty` for Ubuntu 26.04 LTS `resolute` `visudo-rs` compatibility) + `/usr/lib/ops-11x/deploy-gate-exec`** — removing `ops-deploy` from the privileged `docker` group entirely. Supports all **3 allowlisted commands** (`deploy`, `rollback`, and Profile C **`deploy-zstd`** streaming over `stdin` bounded by `OPS11X_MAX_ARCHIVE_BYTES`, isolating staging in disk-backed `/var/lib/ops-11x/staging` inside `flock`, validating `IMAGE_REPO` in `deploy-gate-exec`, `zstd -dc --`, and internal `DEPLOY_TIMEOUT`), fail-closed `cosign verify-blob`, `/usr/lib/tmpfiles.d/ops-11x.conf` split lock directories (`/run/ops-11x/deploy` `0770 root:ops-deploy` and `/run/ops-11x/backup` `0700 root:root`), `flock` serialization covering `record_state_file`, fail-closed symlinked `LOCK_DIR` & symlink-ancestor rejection, `OPS11X_COMPOSE_ROOTS` allowlist (`/srv:/opt:/etc/ops-11x`), `logger`/syslog emission, and `0660 root:ops-deploy` JSONL audit log (`/var/log/ops-11x/deploy-gate.jsonl`).
  - CIS SSH & `sysctl` hardening drop-ins, hardened `/etc/docker/daemon.json.ops11x`, and isolated Docker network `ops11x_data_internal`.
  - Idempotent **`ops-11x-host-init`** (`init-app`) CLI writing the unified app contract at `/etc/ops-11x/apps.d/<slug>.env` (preserving `.conf` fallback).
  - Optional disabled-by-default encrypted **Restic** backup timer installed under DEP17 paths `/usr/lib/systemd/system/` (`dh_installsystemd --no-enable --no-start`, `RuntimeDirectoryPreserve=yes` on `ops-11x-restic-backup.service`, canonical `/usr/lib/ops-11x/ops-11x-restic-backup` with `umask 0077`, rejecting embedded PostgreSQL URI passwords and symlinked MySQL defaults files), supporting cloud storage env vars (`AWS_*`, `B2_*`, `AZURE_*`, `RESTIC_REST_*`), `PGPASSFILE`, `mysqldump`, unified `ops-dr-report.schema.json` receipts, and zero overwrite under `--dry-run`.
  - **Single-Host Containerized Runner Fallback:** Ships a hardened containerized runner template invoking `ops-11x-deploy-gate` over `host-gateway` for small single-host NAT deployments without installing the `gitlab-runner` `.deb`.

### `ops-11x-runner-host` (MIT · Launchpad PPA)
- **Target Machine:** Dedicated **1-LXC Dual-Forge LAN Runner Hub** behind client NAT (outbound HTTPS `443` only, zero inbound ports).
- **`debian/control` Dependencies:** `bash (>= 5.0)`, `ca-certificates`, `zstd` (`Recommends: midocker | docker.io | docker-ce-cli, gitlab-runner`, explicit **`Conflicts: ops-11x-target-host`** and **`Breaks: ops-11x-target-host`** matching `MANIFEST.json`).
- **Dual-Forge Capabilities:**
  - Hardened GitLab Runner Docker-executor template (`/etc/ops-11x/runner/config.toml.template`) using modern `--token glrt-...` authentication (`concurrent = 1`, `sinfallas/base-ops-11x@sha256:<DIGEST>`, `privileged = false`, `disable_entrypoint_overwrite = true`, `cap_drop = ["ALL"]`, `no-new-privileges:true`, `DOCKER_BUILDKIT=1`, `OPS11X_ARTIFACT_COMPRESS=zstd`, `QA_OFFLINE=1`, zero `shell` executor, zero `docker.sock`).
  - Hardened containerized **GitHub Actions** self-hosted runner compose template (`github-runner.compose.yml.template`, preserving custom `LABELS`) using pinned `myoung34/github-runner` (`EPHEMERAL=true` + PAT/App JIT support) and optional disabled-by-default `systemd` unit under DEP17 `/usr/lib/systemd/system/`.
  - Dual-UX **`ops-11x-runner-register`** CLI detecting `amd64`/`arm64` dynamically, rejecting `..` path traversal, writing compose configs atomically, hardening `ops-11x-github-runner.service`, adding clean `debian/postrm` purge handling, and passing `CI_SERVER_TOKEN` via environment (never CLI args) for both GitLab and GitHub Actions (including GitHub organization URLs).

### `midocker` (`GPL-2.0-only` · Launchpad PPA)
- **Role:** Modernized Docker Engine metapackage decoupled from `precicd` (`Pre-Depends: ca-certificates, dbus-user-session, uidmap, wget`), modernized to `debhelper-compat (= 13)` / `Standards-Version: 4.7.0` with DEP-5 `GPL-2` `debian/copyright` and `Multi-Arch: foreign`.
- **Hardened `postinst` & Retained Plugins:** Restricts human (`UID >= 1000`) `docker` group provisioning strictly to initial installs (`[ -z "$2" ]`, removing the legacy blanket `/home/*` `usermod` loop), provisions default JSON log rotation in `/etc/docker/daemon.json`, and explicitly retains **`docker-ce`**, **`docker-ce-cli`**, **`containerd.io`**, **`docker-compose-plugin`**, **`docker-buildx-plugin`**, **`docker-model-plugin`**, **`cagent`**, and **`docker-sbx`** in `Depends:`.

*(Fleet-wide Launchpad PPA hygiene across `31` packages enforces `groff -man -ww` manpages, Bash/Zsh/Fish vendor completions, `Multi-Arch: foreign` where compatible, `debian/watch` v4, and DEP-8 `debian/tests/control` + `smoke` autopkgtests.)*

!!! note "Deprecated Legacy Packages (`precicd` & `cicd`)"
    Legacy `precicd` (`inicio -i instalar`) and `cicd` (`deploy`/`rundeploy`, host `gitlab-runner` shell executor + `sudo ALL`) are **deprecated** for new deployments and replaced by `myapt` + `midocker` + `ops-11x-target-host` + `ops-11x-runner-host`.

---

## 2. Offline Verification Gate (`make qa-payloads`)

`make qa-payloads` certifies all payloads offline inside `sinfallas/base-bash-qa`:
- `shellcheck -x` and `shfmt -i 2 -ci -d` on `deploy-gate`, helper CLIs, and `postinst.sh`.
- `MANIFEST.json` structural parity and `100755` executable bits (`QA-GIT-MODE-01`).
- BATS suites + rootless `kcov >= 95%` line coverage (`.agents/.cache/coverage/bash.xml`).

# Launchpad.net Manual `.deb` Packaging (`packaging/deb-payloads/`)

Under **Local Sovereignty (`QA-GIT-GATE-01`)**, Ops-11X (like `qa-11x-fleet-sync` and `qa-11x-compliance-bundle`) ships **verified packaging payloads and `MANIFEST.json` contracts** for strictly manual GPG signing and publication on **Launchpad.net** (`ppa:sinfallas/stuff`). Automated APT publishers and signing keys never live in the repository or CI.

!!! warning "Remote Linux Servers Only (Not for Developer Workstations)"
    `ops-11x-target-host` and `ops-11x-runner-host` are **host-role hardening packages** intended exclusively for **remote Linux production targets** and **dedicated GitLab CI runner servers**. Do **not** install them on a developer laptop or AI agent workstation — use [`ops-11x@1.0.3` on PyPI](quickstart.md) (`uv tool install ops-11x`), [`@sinfallas/mcp-ops-11x@1.0.4`](../mcp/ops-11x-tools.md), or the offline Docker toolbox `sinfallas/base-ops-11x:1.0.2` locally instead.

---

## 0. Live Official Ubuntu PPA (`ppa:sinfallas/stuff`)

Signed `Architecture: all` packages for **Ubuntu 24.04 LTS (`noble`)** and **Ubuntu 26.04 LTS (`resolute`)** are published live at [`https://launchpad.net/~sinfallas/+archive/ubuntu/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) (with Debian 12 payloads tracked in Git under `packaging/deb-payloads/`):

```bash
sudo add-apt-repository ppa:sinfallas/stuff
sudo apt update

# Ops-11X remote server role packages (never install both on the same host)
sudo apt install ops-11x-target-host   # Remote production target hosts (Conflicts: gitlab-runner)
sudo apt install ops-11x-runner-host   # Dedicated CI runner hosts (isolated BuildKit+zstd, 0 docker.sock)

# QA-11X standalone CLI packages
sudo apt install qa-11x-fleet-sync qa-11x-compliance-bundle
```

---

## 1. Verified Payloads (`schema_version: "1.0.0"`, `Architecture: all`)

Both Ops-11X payloads target **Ubuntu 24.04 LTS (`noble`)** and **Ubuntu 26.04 LTS (`resolute`)** on Launchpad PPA, plus **Debian 12 (`bookworm`)** payloads in Git:

### `ops-11x-target-host`
- **Target Machine:** Remote production application/database servers only.
- **Dependencies:** `ca-certificates`, `openssh-server`, `ufw | nftables`.
- **Structural Separation:** Declares **`Conflicts: gitlab-runner`** and **`Breaks: gitlab-runner`**, preventing co-location of build runners on production target hosts at the `dpkg` layer.
- **`postinst.sh`:** Creates locked `ops-deploy` system user, creates `0750`/`0700` directories, and installs hardened `daemon.json` if absent.
- **Installed Files (`4`):**
  - `/usr/local/lib/ops-11x/deploy-gate` (`0755`) — Restricted SSH `ForceCommand` gate (`ops-11x-deploy-gate`).
  - `/etc/ops-11x/authorized_keys.template` (`0640` `root:ops-deploy`).
  - `/etc/ssh/sshd_config.d/90-ops-11x-deploy-gate.conf` (`0644`).
  - `/etc/docker/daemon.json.ops11x` (`0644`).

### `ops-11x-runner-host`
- **Target Machine:** Dedicated remote GitLab CI runner servers only.
- **Dependencies:** `zstd`, `ca-certificates` (`Recommends: gitlab-runner`, `Conflicts: []`).
- **Installed File (`1`):**
  - `/etc/ops-11x/runner/config.toml.template` (`0640`) — Hardened isolated Docker executor (`concurrent = 1`, `sinfallas/base-ops-11x@sha256:0a3ca53f4d3c371195ce002e504e7619558ca041c9c12fc8c712d091f3e43349`, `privileged = false`, `cap_drop = ["ALL"]`, `security_opt = ["no-new-privileges:true"]`, `DOCKER_BUILDKIT=1`, `OPS11X_ARTIFACT_COMPRESS=zstd`, `QA_OFFLINE=1`, zero `shell` executor, zero `docker.sock`).

!!! tip "Single-Host Fallback"
    For small single-server environments where runner and target must share hardware temporarily, install `ops-11x-runner-host` and deploy `deploy-gate` + `90-ops-11x-deploy-gate.conf` individually without installing `ops-11x-target-host` (`Conflicts: gitlab-runner`).

---

## 2. Offline Verification Gate (`make qa-payloads`)

`make qa-payloads` certifies all payloads offline inside `sinfallas/base-bash-qa`:
- `shellcheck -x` and `shfmt -i 2 -ci -d` on `deploy-gate` and `postinst.sh`.
- `MANIFEST.json` structural parity and `100755` executable bits (`QA-GIT-MODE-01`).
- BATS suites + rootless `kcov >= 95%` line coverage (`.agents/.cache/coverage/bash.xml`).

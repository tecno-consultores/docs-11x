# Launchpad.net Manual `.deb` Packaging (`packaging/deb-payloads/`)

Under **Local Sovereignty (`QA-GIT-GATE-01`)**, Ops-11X (like `qa-11x-fleet-sync` and `qa-11x-compliance-bundle`) ships **verified packaging payloads and `MANIFEST.json` contracts** for strictly manual GPG signing and publication on **Launchpad.net** (or Debian Salsa). Automated APT publishers and signing keys never live in the repository or CI.

---

## 1. Verified Payloads (`schema_version: "1.0.0"`, `version: "1.0.1-1"`, `Architecture: all`)

Both payloads target `ubuntu-24.04` and `debian-12`:

### `ops-11x-target-host`
- **Dependencies:** `ca-certificates`, `openssh-server`, `ufw | nftables`.
- **Structural Separation:** Declares **`Conflicts: gitlab-runner`** and **`Breaks: gitlab-runner`**, preventing co-location of build runners on production target hosts at the `dpkg` layer.
- **`postinst.sh`:** Creates locked `ops-deploy` system user, creates `0750`/`0700` directories, and installs hardened `daemon.json` if absent.
- **Installed Files (`4`):**
  - `/usr/local/lib/ops-11x/deploy-gate` (`0755`) — Restricted SSH forced-command gate.
  - `/etc/ops-11x/authorized_keys.template` (`0640` `root:ops-deploy`).
  - `/etc/ssh/sshd_config.d/90-ops-11x-deploy-gate.conf` (`0644`).
  - `/etc/docker/daemon.json.ops11x` (`0644`).

### `ops-11x-runner-host`
- **Dependencies:** `zstd`, `ca-certificates` (`Recommends: gitlab-runner`, `Conflicts: []`).
- **Installed File (`1`):**
  - `/etc/ops-11x/runner/config.toml.template` (`0640`) — Hardened Docker executor (`concurrent = 1`, `sinfallas/base-ops-11x@sha256:fbaad34a...`, `privileged = false`, `cap_drop = ["ALL"]`, `security_opt = ["no-new-privileges:true"]`, `DOCKER_BUILDKIT=1`, `OPS11X_ARTIFACT_COMPRESS=zstd`, `QA_OFFLINE=1`, zero `shell` executor, zero `docker.sock`).

!!! tip "Single-Host Fallback"
    For small single-server environments where runner and target must share hardware temporarily, install `ops-11x-runner-host` and deploy `deploy-gate` + `90-ops-11x-deploy-gate.conf` individually without installing `ops-11x-target-host` (`Conflicts: gitlab-runner`).

---

## 2. Offline Verification Gate (`make qa-payloads`)

`make qa-payloads` certifies all payloads offline inside `sinfallas/base-bash-qa`:
- `shellcheck -x` and `shfmt -i 2 -ci -d` on `deploy-gate` and `postinst.sh`.
- `MANIFEST.json` structural parity and `100755` executable bits (`QA-GIT-MODE-01`).
- BATS suites + rootless `kcov >= 95%` line coverage (`.agents/.cache/coverage/bash.xml`).

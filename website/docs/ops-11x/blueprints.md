# Sovereign Blueprints (`blueprints/`)

All Ops-11X infrastructure templates enforce immutable `@sha256:` image digests, non-root `read_only: true` containers, `cap_drop: [ALL]`, SOPS+age secrets, and zero direct datastore exposure (`OPS-ZERO-EXPOSURE-01`). Under **Wave 3**, legacy `blueprints/ansible-semaphore/`, `deploy-semaphore-manual.yml`, and `blueprints/opentofu/modules/proxmox/` (`bpg/proxmox`) are removed in favor of native `.deb` host packages (`myapt` + `midocker` + `ops-11x-{target,runner}-host`), Proxmox provisioning via [`@sinfallas/mcp-proxmox-rest`](../proxmox-mcp/index.md), and cloud-only OpenTofu.

---

## 1. Native `.deb` Host Hardening & Runtime Roles (Replacing Ansible/Semaphore)

Baseline Linux host configuration moves from Ansible playbooks into signed, versioned `.deb` packages on `ppa:sinfallas/stuff` (see [Launchpad `.deb` Packaging](packaging-launchpad.md)):
- **CIS Hardening & Firewall (`ops-11x-target-host`):** Deploys hardened SSH (`PermitRootLogin no`, `PasswordAuthentication no`, `MaxAuthTries 3`, zero forwarding), kernel `sysctl` (`tcp_syncookies=1`, `kptr_restrict=2`, `yama.ptrace_scope=2`), UFW/nftables baseline, and restricted SSH `ForceCommand` (`ops-11x-deploy-gate`).
- **Hardened Docker (`midocker` + `ops-11x-target-host`):** Installs Docker Engine + official plugins (`compose`, `buildx`, `docker-model-plugin`, `cagent`, `docker-sbx`), configures `/etc/docker/daemon.json` (`live-restore: true`, `no-new-privileges: true`, `icc: false`, Unix socket only), creates `ops11x_data_internal` (`internal: true`), and registers apps idempotently via `ops-11x-host-init` (`init-app`).
- **Encrypted Backups (`ops-11x-target-host` + PBS):** Ships an optional disabled-by-default `systemd` timer (`ops-11x-restic-backup`) for pre-deploy/scheduled logical dumps (`pg_dump -Fc` / `mysqldump --single-transaction`) into encrypted Restic storage, complemented by Proxmox Backup Server (PBS) coverage checks via `mcp-proxmox-rest`.
- **Day-2 Fleet Patching & Drift:** Handled exclusively by [`HostGrid`](../hostgrid/index.md) (`GPL-3.0-only`) without Ansible.
- **Sovereign AI Gateway & Greenmask Anonymization:** Compose blueprints enforce hardened `Ollama` + `Bifrost` (blocking `LiteLLM` and wildcard bindings) and read-only Greenmask (`Apache-2.0`) staging anonymization (`OPS-PII-002`).

---

## 2. Hardened Production Compose & `observability-lite` (`<= 1 GB RAM`)

- **`blueprints/compose-prod/`:** Non-root app (`1001:1001`, `@${OPS11X_IMAGE_DIGEST}`, external edge network `ops11x_edge: external: true`), `postgres:17-alpine` (`999:999`, `POSTGRES_*` secret mounts, `internal: true`), and `eqalpha/keydb` (file-mounted secret with zero `REDISCLI_AUTH` in `environment:`, `user default off`, pre-hashed SHA-256 ACLs, disabled `FLUSHALL`/`FLUSHDB`/`CONFIG`/`DEBUG`).
- **`blueprints/observability-lite/` (`928 MiB <= 1024 MiB` total declared `mem_limit`):**
  - `victoriametrics` (`128m`, `127.0.0.1:8428`, `%{VAR}` env expansion, 30d retention; `FROM scratch` static binary without `/bin/sh` or `wget` — verified via host loopback `http://127.0.0.1:8428/health` instead of a non-functional container `CMD-SHELL wget` healthcheck, `REQ-087`)
  - `victorialogs` (`128m`, `127.0.0.1:9428`, 14d retention; `FROM scratch` static binary verified via host loopback `http://127.0.0.1:9428/health`, `REQ-087`)
  - `glitchtip` (`384m`, `127.0.0.1:8000`, `WEB_CONCURRENCY=1`, `CACHE_URL=locmem://`, zero Redis, Sentry-SDK compatible, active container `healthcheck:`)
  - `crowdsec` (`192m`, `127.0.0.1:8080`, `DISABLE_ONLINE_API=true`, parent log directories mounted strictly `:ro`, active container `healthcheck:`)
  - `beszel-hub` (`96m`, `127.0.0.1:8090`, active container `/beszel health` `healthcheck:`)

---

## 3. Dual-Forge CD Blueprints: GitLab CI & GitHub Actions

Ops-11X supports both **GitLab CI** (`blueprints/gitlab-cd-components/`) and **GitHub Actions** (`blueprints/github-cd-workflows/`) with zero `shell` executor and zero `/var/run/docker.sock`:

- **GitLab CD (`--forge gitlab_ci`, `--ci-mode standalone|include`):**
  - **3 Build Profiles (`moby/buildkit` pinned with `entrypoint: [""]` & registry auth):** Profile A (`gitlab-registry`), Profile B (`zot-registry`), Profile C (`zero-registry-zstd` `.tar.zst`).
  - **Gates & Triggers:** `ops-11x-qa-gate.yml` (opt-in cryptographic `QA-11X` verdict + `fleet.lock` + verifiable `--dr-receipt "${OPS11X_DR_RECEIPT_PATH}" --backup-verified` + fail-closed `OPS11X_REQUIRE_HMAC=1` delegating to `ops-11x` CLI, rejecting bare `--backup-verified` self-attestation) and `deploy-ssh-forced-command.yml` (`0600` SSH deploy key via `OPS11X_DEPLOY_SSH_KEY_FILE`, `$CI_COMMIT_REF_PROTECTED == "true"`, `when: manual`; legacy `deploy-semaphore-manual.yml` removed). `--ci-mode standalone` emits a self-contained `.gitlab-ci.yml` for single-repo clients without needing a separate templates mirror.
- **GitHub Actions CD (`blueprints/github-cd-workflows/`, `--forge github_actions`):**
  - Full dual-forge parity pinning `runs-on: ubuntu-24.04` (replacing mutable `ubuntu-latest`), enforcing `--dr-receipt "${OPS11X_DR_RECEIPT_PATH}" --backup-verified` and fail-closed `OPS11X_REQUIRE_HMAC=1` across QA gates: `ops-11x-qa-gate.yml`, `app-repo-consumer.github-actions.yml`, `profile-a-ghcr.yml` (GitHub Container Registry `ghcr.io` immutable `@sha256:` build), `profile-b-zot.yml`, `profile-c-zero-registry-zstd.yml`, and `deploy-ssh-forced-command.yml` (protected GitHub `environment: production` manual approval → SSH `ForceCommand` `ops-11x-deploy-gate`, compatible with 1-LXC LAN Runner Hub outbound HTTPS `443`, `0` findings under `ops-11x audit` & `actionlint`).

---

## 4. Cloud-Only OpenTofu (`blueprints/opentofu/`)

OpenTofu remains the canonical IaC engine **strictly for public clouds with official providers**, while on-premise Proxmox provisioning runs over the official `/api2/json` REST API in [`@sinfallas/mcp-proxmox-rest`](../proxmox-mcp/index.md):

- **Managed Remote State (`>= 1.8.0`):** GitLab HTTP state (`TF_HTTP_*`) or encrypted S3/Azure Blob backend templates (`backend-s3.tf.template`, `backend-azurerm.tf.template`) with locking.
- **Official Cloud Provider Modules + Native DEB822 `cloud-init`:** `aws` (IMDSv2 required, encrypted `gp3` + `aws_volume_attachment`, explicit egress rules, no public IP, deny-by-default SG) and `azure` (Ubuntu `resolute` image support, HCL `validation {}` blocks, SSH key-only, ordered NSG priorities + `DenyAllInbound`, private disks + `azurerm_virtual_machine_data_disk_attachment`), sizing `cpu >= 8`, neutral outputs `hosts_inventory_ini` / `hosts_json` (zero Ansible/Semaphore), paired with `cloud-init-deb822-myapt.yaml.tftpl` (downloading the keyring before writing `.sources`, pinned `ppa:sinfallas/stuff` OpenPGP v4 fingerprint `6CBDF4AC1D98F36A67068B77AF4A89A7FBBEBFF2`, installing `myapt` with zero `software-properties-common` and zero Ansible), plus `ssh_existing` for pre-existing Linux hosts. *(Community `modules/proxmox/` / `bpg/proxmox` removed in Wave 3.)*
- **3 Rego v1 OPA/Conftest Policies (`policies/`):** `no_public_datastores.rego` (`5432/6379/3306`, `ip_protocol`, `protocol == "all"`, `aws_rds_cluster_instance` & managed-DB checks), `require_encryption_and_imds.rego`, and `block_destructive_stateful.rego` (`prevent_destroy = true`, excluding `delete` false positives), verified offline via `mock_provider` `.tftest.hcl` suites and `tflint`.

---

## 5. Unified Declarative Model (`client-topology.yaml`, `schema_version: "2.0"`)

Client topology data stays decoupled from templates and supports both `schema_version: "2.0"` (Wave 3) and preserved `"1.0"`:

```yaml
# Conceptual example in <client>-ops/topology/prod.yaml (zero cleartext secrets)
schema_version: "2.0"
client: "acme-corp"
environment: "production"
provider: "proxmox"                 # proxmox | ssh_existing | aws | azure
provisioner: "mcp-proxmox-rest"     # mcp-proxmox-rest (on-prem) | opentofu (aws/azure)

artifact_delivery:
  profile: "ghcr"                   # gitlab_registry | ghcr | zot | zero_registry_zstd
  deploy_transport: "ssh_forced_command"
  require_qa11x_verdict: true       # set false in 100% standalone mode without QA-11X

proxy:
  engine: "traefik"                 # traefik | nginx | nginx_proxy_manager
  tls_mode: "letsencrypt"           # letsencrypt | corporate_ca | internal

backup:
  engine: "restic"                  # restic | pbs
  target: "sftp://backup-nas.internal/backups/acme"  # sftp | s3 | azure | r2 | pbs
  verify_restore_cron: "0 4 * * 0"

nodes:
  - name: "ops-runner-hub-01"
    roles: ["runner"]
    spec: { cpu: 4, ram_mb: 8192, disk_gb: 80, vlan: 20 }
  - name: "app-prod-01"
    roles: ["target_host", "traefik", "postgres17"]
    spec: { cpu: 8, ram_mb: 16384, disk_gb: 200, vlan: 30 }
```

- **Standalone vs. Bridged:** Set `require_qa11x_verdict: false` to run `ops-11x` completely standalone, or `true` to require signed QA-11X attestations (`pr_verdict_attestation.json` + `fleet.lock.json`) before deployment.

---

## 6. Ratified Wave 3 Architectural Decisions

| # | Design Area | Ratified Decision |
| :-: | :--- | :--- |
| 1 | **Host Topology** | Primary separated (`1-LXC Dual-Forge LAN Runner Hub` ≠ `Prod Target Host`, outbound HTTPS `443` only, zero inbound NAT ports) + isolated containerized single-host runner fallback calling `ops-11x-deploy-gate` over `host-gateway` (**never** host `shell` executor or `gitlab-runner` `.deb` on prod). |
| 2 | **Trigger & Custody** | Protected GitLab CI (`when: manual`) or GitHub Actions Environment approval → **SSH `ForceCommand` (`ops-11x-deploy-gate`)** with keys held in protected CI secrets (`0600` runtime env files on target). Ansible & Semaphore removed from the canonical stack. |
| 3 | **Image Delivery** | 4 immutable `@sha256:` profiles: **GitLab Container Registry**, **GitHub Container Registry (`ghcr`)**, lightweight **`Zot` OCI** (air-gapped), and **Zero-Registry (`BuildKit` + `zstd`)**. |
| 4 | **Infra Provisioning** | **Proxmox VE** via official `/api2/json` REST API ([`@sinfallas/mcp-proxmox-rest`](../proxmox-mcp/index.md), zero `bpg/proxmox`, official Ubuntu 26.04 templates/cloud images); **AWS & Azure** via **OpenTofu** (official providers + DEB822 `myapt` `cloud-init`); **Existing Linux Host (`ssh_existing`)**. |
| 5 | **State & Secrets** | Managed Terraform/OpenTofu remote state (cloud-only) + **`SOPS + age`** in Git + protected CI secrets & host `0600` env files. |
| 6 | **OS & `.deb` Packaging** | **Ubuntu 24.04/26.04 LTS + Debian 12**; Day-0 native DEB822 bootstrap + `myapt` + `midocker` + `ops-11x-{target,runner}-host` on `ppa:sinfallas/stuff` (deprecating `precicd`/`cicd`). |
| 7 | **Internal Stack** | Thin TypeScript MCP (`@sinfallas/mcp-ops-11x`, `9` tools) + pure Python stdlib engine (`ops-11x`) + Bash/BATS + slimmed `sinfallas/base-ops-11x` (`13` binaries, zero Ansible). |
| 8 | **Reverse Proxy & TLS** | Standard **Traefik**, **Nginx Proxy Manager** (governed via [`@sinfallas/mcp-nginx-proxy-manager`](../nginx-proxy-manager-mcp/index.md)), or optional **Nginx** with TLS 1.2+/1.3 + 6 OSHP headers. |
| 9 | **Backups & DR** | **Proxmox Backup Server (PBS)** coverage checks + optional encrypted **Restic** `systemd` timer (`ops-11x-target-host`) + disposable PG17 DR drill (`ops-11x dr-verify`) + post-deploy check (`ops-11x verify-deploy`). |
| 10 | **Forge Flexibility** | Dual-forge parity: **GitLab CI** (`--ci-mode standalone|include`) and **GitHub Actions** (`blueprints/github-cd-workflows/`). |
| 11 | **License & Governance** | `tecno-consultores/ops-11x` is **100% MIT Open Source**; Day-2 Linux patching belongs to [`HostGrid`](../hostgrid/index.md) (`GPL-3.0-only`); `midocker` & `mygit` are `GPL-2.0-only` (see [Governance, Security & Licenses](../integration/governance-security-and-licenses.md)). |
| 12 | **External Tooling** | Adopts **`Gitleaks`** (MIT), **`OPS-GL-*`**, **`Squawk`** (PG17), **`Greenmask`** (Apache-2.0), **`observability-lite/`** (`< 1 GB RAM`), and opt-in **`Ollama` + `Bifrost`** — permanently banning **`LiteLLM Proxy`** (`OPS-AI-001`). |

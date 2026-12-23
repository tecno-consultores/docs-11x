# Sovereign Blueprints (`blueprints/`)

All Ops-11X infrastructure templates enforce immutable `@sha256:` image digests, non-root `read_only: true` containers, `cap_drop: [ALL]`, SOPS+age secrets, and zero direct datastore exposure (`OPS-ZERO-EXPOSURE-01`).

---

## 1. Ansible & Semaphore (`blueprints/ansible-semaphore/`, 11 Roles)

Master playbook `site.yml` (`hosts: ops11x_targets`) orchestrates 11 hardened roles:
- **`cis_hardening`:** Installs `ufw`, `unattended-upgrades`, `auditd`; deploys hardened SSH (`PermitRootLogin no`, `PasswordAuthentication no`, `MaxAuthTries 3`, zero forwarding), kernel `sysctl` (`tcp_syncookies=1`, `kptr_restrict=2`, `yama.ptrace_scope=2`), and deny-by-default UFW (SSH + `443/tcp` only).
- **`docker_hardened`:** Configures `/etc/docker/daemon.json` (`live-restore: true`, `no-new-privileges: true`, `icc: false`, Unix socket only) and creates `ops11x_data_internal` (`internal: true`).
- **`traefik_proxy` & `nginx_proxy`:** Traefik (`65532:65532`, `--api.dashboard=false`, `exposedbydefault=false`) via isolated read-only `docker-socket-proxy` (`CONTAINERS=1`, `POST=0`, `EXEC=0`, `SECRETS=0`, `BUILD=0`) OR per-app `file_provider` (`/etc/ops-11x/routes.d`), enforcing TLS 1.2+ (`sniStrict: true`), 6 OWASP OSHP headers, and stripped `Server` header. Optional `nginx_proxy` enforces `server_tokens off` and loopback upstreams.
- **`restic_backup`:** Automated pre-deploy `pg_dump -Fc` / `mysqldump --single-transaction` -> encrypted Restic (`7d/4w/6m` retention) + weekly DR drill.
- **`gitlab_registry` & `zot_registry` (Profile B Air-Gapped OCI):** Zot (`UID 10001`, `192m`, `127.0.0.1:5000`, `distSpecVersion: 1.1.0`, `dedupe: true`, GC, SOPS `0400` htpasswd, `/metrics`).
- **`pg_anonymize` (Greenmask Apache-2.0):** Zero PostgreSQL server extensions; dumps read-only (`default_transaction_read_only=on`) with referential 30-day subsetting and deterministic transformers (`RandomEmail`, `RandomPerson`, `Hash` with SOPS seed, `Masking`, `RandomIp`), verifies prod/staging DNS separation via `getent ahosts`, and runs `OPS-PII-002` leak verification (`exit 3` on leak) before restoring to staging.
- **`crowdsec_traefik` & `beszel_agent`:** CrowdSec (`:ro` access/auth logs only, zero `docker.sock`, zero `source: docker`) + Traefik bouncer; Beszel agent (`65532:65532`, `48m`, `127.0.0.1:45876`, SOPS SSH pubkey, rejects wildcard binds).
- **`ai_gateway`:** Renders hardened `Ollama` + `Bifrost` stack while blocking `LiteLLM` and wildcard bindings.

---

## 2. Hardened Production Compose & `observability-lite` (`<= 1 GB RAM`)

- **`blueprints/compose-prod/`:** Non-root app (`1001:1001`, `@${OPS11X_IMAGE_DIGEST}`), `postgres:17-alpine` (`999:999`, `internal: true`), and `eqalpha/keydb` (`user default off`, pre-hashed SHA-256 ACLs, disabled `FLUSHALL`/`FLUSHDB`/`CONFIG`/`DEBUG`).
- **`blueprints/observability-lite/` (`928 MiB <= 1024 MiB` total declared `mem_limit`):**
  - `victoriametrics` (`128m`, `127.0.0.1:8428`, 30d retention)
  - `victorialogs` (`128m`, `127.0.0.1:9428`, 14d retention)
  - `glitchtip` (`384m`, `127.0.0.1:8000`, `CACHE_URL=locmem://`, zero Redis, Sentry-SDK compatible)
  - `crowdsec` (`192m`, `127.0.0.1:8080`, `DISABLE_ONLINE_API=true`, strictly `:ro` logs)
  - `beszel-hub` (`96m`, `127.0.0.1:8090`)

---

## 3. GitLab CD Components (`blueprints/gitlab-cd-components/`, 7 Templates)

Implements the **3-Layer GitLab Trust Boundary** (App Repo -> read-only `ops-11x-templates` -> Ops-only `<client>-ops`):
- **3 Build Profiles (all using pinned `moby/buildkit`, zero `shell` executor, zero `docker.sock`):** Profile A (`gitlab-registry`), Profile B (`zot-registry`), Profile C (`zero-registry-zstd` producing SHA-256 verified `.tar.zst` archives).
- **Gates & Triggers:** `ops-11x-qa-gate.yml` (opt-in cryptographic `QA-11X` verdict + `fleet.lock` gate — in `v1.1.0`, ~220 lines of duplicated inline Python crypto were removed so the component delegates directly to the `ops-11x` CLI), `deploy-semaphore-manual.yml`, and `deploy-ssh-forced-command.yml` (both require `$CI_COMMIT_REF_PROTECTED == "true"` and `when: manual`).

---

## 4. Unified OpenTofu (`blueprints/opentofu/`)

- **GitLab Managed HTTP State (`>= 1.8.0`):** `POST`/`DELETE` locking, credentials strictly via `TF_HTTP_*`.
- **4 Provider Modules + Shared Inventory Output:** `proxmox` (`bpg/proxmox`), `aws` (IMDSv2 required, encrypted `gp3`, no public IP, deny-by-default SG), `azure` (SSH key-only, `DenyAllInbound` NSG, private disks), and `ssh_existing` — all emitting identical Ansible inventory via `modules/inventory_output/`.
- **3 Rego v1 OPA/Conftest Policies (`policies/`):** `no_public_datastores.rego` (`5432/6379/3306`), `require_encryption_and_imds.rego`, and `block_destructive_stateful.rego` (`prevent_destroy = true`), verified offline via 4 `mock_provider` `.tftest.hcl` suites.

---

## 5. Unified Declarative Model (`client-topology.yaml`) & Standalone vs. Bridged Mode

To eliminate per-client script rewrites, client topology data is decoupled from shared OpenTofu modules and Ansible roles:

```yaml
# Conceptual example in <client>-ops/topology/prod.yaml (zero cleartext secrets)
schema_version: "1.0"
client: "acme-corp"
environment: "production"
provider: "proxmox"               # proxmox | ssh_existing | aws | azure

artifact_delivery:
  profile: "gitlab_registry"      # gitlab_registry | zot | zero_registry_zstd
  require_qa11x_verdict: true     # set false in 100% standalone mode without QA-11X

proxy:
  engine: "traefik"               # traefik | nginx
  tls_mode: "corporate_ca"        # letsencrypt | corporate_ca | internal

backup:
  engine: "restic"
  target: "sftp://backup-nas.internal/backups/acme"  # sftp | s3 | azure | r2
  verify_restore_cron: "0 4 * * 0"                   # weekly ephemeral Docker restore drill

nodes:
  - name: "ops-ctrl-01"
    roles: ["runner", "semaphore"]
    spec: { cpu: 4, ram_mb: 8192, disk_gb: 80, vlan: 20 }
  - name: "app-prod-01"
    roles: ["target_host", "traefik", "postgres17"]
    spec: { cpu: 8, ram_mb: 16384, disk_gb: 200, vlan: 30 }
```

- **Multi-Provider Inventory Parity:** `proxmox` (`bpg/proxmox`), `ssh_existing` (bare-metal, VMware, Hyper-V, or VPS), `aws`, and `azure` all emit the identical Ansible inventory contract so **Semaphore + Ansible execute the exact same playbooks unchanged**.
- **Standalone vs. Bridged:** Set `require_qa11x_verdict: false` to run `ops-11x` completely standalone, or `true` to require signed QA-11X attestations (`pr_verdict_attestation.json` + `fleet.lock.json`) before deployment.

---

## 6. 12 Ratified Architectural Decisions

| # | Design Area | Ratified Decision |
| :-: | :--- | :--- |
| 1 | **Host Topology** | Primary separated (`VM/LXC Runner+Semaphore` ≠ `VM/LXC Prod`) + hardened single-server Linux fallback (`Docker executor` + SSH forced-command, **never** host `shell executor`). |
| 2 | **Trigger & Custody** | Protected GitLab CI (`when: manual`) → **Semaphore API** (single custodian of SSH/SOPS keys), with **SSH forced-command** (`ops-11x-deploy-gate`) fallback for smaller setups. |
| 3 | **Image Delivery** | 3 immutable `@sha256:` profiles: **A)** GitLab Container Registry, **B)** lightweight `Zot` OCI (~50 MB RAM, air-gapped), **C)** Zero-Registry (`BuildKit` + `docker save \| zstd`). |
| 4 | **Infra Providers** | Core 4: **Proxmox VE** (`bpg/proxmox`), **Existing Linux Host (`ssh_existing`)**, **AWS**, and **Azure**. |
| 5 | **State & Secrets** | **GitLab Managed Terraform State** (optional S3/Azure Blob) + **`SOPS + age`** in Git + **Semaphore Vault** for execution keys. |
| 6 | **OS & `.deb` Payloads** | **Ubuntu LTS + Debian Stable**; `ops-11x` verifies payloads under `packaging/deb-payloads/`, while operators package and publish `.deb` builds manually on Launchpad.net. |
| 7 | **Internal Stack** | TypeScript/Node thin MCP (`@sinfallas/mcp-ops-11x`) + pure Python stdlib engine (`ops-11x`) + Bash/BATS + single toolbox image `sinfallas/base-ops-11x`. |
| 8 | **Reverse Proxy & TLS** | Standard **Traefik** (via read-only socket proxy or per-app file provider, Let's Encrypt or corporate CA, OSHP headers, Prometheus) + optional **Nginx** profile. |
| 9 | **Backups & DR** | Encrypted **Restic** (SFTP/S3/Azure/R2) + consistent logical dumps (`pg_dump`/`mysqldump`) + automated weekly ephemeral Docker restore drill from Semaphore. |
| 10 | **Client GitLab Repos** | Strict **3-layer separation**: (1) read-only `ops-11x-templates`, (2) Ops-only `<client>-ops`, (3) app repos (`include:` + safe variables only). |
| 11 | **License & Governance** | `tecno-consultores/ops-11x` is **100% MIT Open Source** (see [Governance, Security & Licenses](../integration/governance-security-and-licenses.md)). |
| 12 | **External Tooling** | Adopts **`Gitleaks`** (MIT offline `--redact`), **`OPS-GL-*`** GitLab static rules, **`Squawk`** (PG17), **`Greenmask`** (Apache-2.0 anonymizer), **`observability-lite/`** (`< 1 GB RAM`), and opt-in **`Ollama` + `Bifrost`** (Go Apache-2.0) — permanently rejecting **`LiteLLM Proxy`** (`OPS-AI-001`). |

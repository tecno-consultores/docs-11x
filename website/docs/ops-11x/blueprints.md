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

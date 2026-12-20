# Blueprints Soberanos (`blueprints/`)

Todas las plantillas de Ops-11X imponen digests `@sha256:` inmutables, contenedores no-root `read_only: true`, `cap_drop: [ALL]`, secretos SOPS+age y cero exposición directa de bases de datos (`OPS-ZERO-EXPOSURE-01`).

---

## 1. Ansible y Semaphore (`blueprints/ansible-semaphore/`, 11 Roles)

El playbook maestro `site.yml` (`hosts: ops11x_targets`) orquesta 11 roles endurecidos:
- **`cis_hardening`:** Instala `ufw`, `unattended-upgrades`, `auditd`; aplica SSH endurecido (`PermitRootLogin no`, `PasswordAuthentication no`, `MaxAuthTries 3`, sin forwarding), `sysctl` (`tcp_syncookies=1`, `kptr_restrict=2`, `yama.ptrace_scope=2`) y UFW deny-by-default (solo SSH y `443/tcp`).
- **`docker_hardened`:** Configura `/etc/docker/daemon.json` (`live-restore: true`, `no-new-privileges: true`, `icc: false`, solo socket Unix) y crea `ops11x_data_internal` (`internal: true`).
- **`traefik_proxy` y `nginx_proxy`:** Traefik (`65532:65532`, `--api.dashboard=false`, `exposedbydefault=false`) vía `docker-socket-proxy` solo lectura (`CONTAINERS=1`, `POST=0`, `EXEC=0`, `SECRETS=0`, `BUILD=0`) o `file_provider` (`/etc/ops-11x/routes.d`), con TLS 1.2+ (`sniStrict: true`), 6 cabeceras OWASP OSHP y eliminación de cabecera `Server`. `nginx_proxy` opcional impone `server_tokens off` y upstreams loopback.
- **`restic_backup`:** Volcado pre-despliegue `pg_dump -Fc` / `mysqldump --single-transaction` -> Restic cifrado (`7d/4w/6m`) + simulacro DR semanal.
- **`gitlab_registry` y `zot_registry` (Perfil B OCI Air-Gapped):** Zot (`UID 10001`, `192m`, `127.0.0.1:5000`, `distSpecVersion: 1.1.0`, `dedupe: true`, GC, htpasswd SOPS `0400`, `/metrics`).
- **`pg_anonymize` (Greenmask Apache-2.0):** Cero extensiones en servidor PostgreSQL; volcado solo lectura (`default_transaction_read_only=on`), subsetting referencial de 30 días, transformadores deterministas (`RandomEmail`, `RandomPerson`, `Hash` con semilla SOPS, `Masking`, `RandomIp`), verificación DNS prod!=staging (`getent ahosts`) y auditoría `OPS-PII-002` (`exit 3` si hay fuga) antes de restaurar en staging.
- **`crowdsec_traefik` y `beszel_agent`:** CrowdSec (logs `:ro` únicamente, cero `docker.sock`, cero `source: docker`) + bouncer Traefik; agente Beszel (`65532:65532`, `48m`, `127.0.0.1:45876`, clave pública SSH SOPS, rechaza wildcard binds).
- **`ai_gateway`:** Despliega `Ollama` + `Bifrost` endurecidos bloqueando `LiteLLM` y enlaces wildcard.

---

## 2. Compose Prod Endurecido y `observability-lite` (`<= 1 GB RAM`)

- **`blueprints/compose-prod/`:** App no-root (`1001:1001`, `@${OPS11X_IMAGE_DIGEST}`), `postgres:17-alpine` (`999:999`, `internal: true`) y `eqalpha/keydb` (`user default off`, ACLs SHA-256 pre-hasheados, `FLUSHALL`/`FLUSHDB`/`CONFIG`/`DEBUG` deshabilitados).
- **`blueprints/observability-lite/` (`928 MiB <= 1024 MiB` suma total `mem_limit`):**
  - `victoriametrics` (`128m`, `127.0.0.1:8428`, retención 30d)
  - `victorialogs` (`128m`, `127.0.0.1:9428`, retención 14d)
  - `glitchtip` (`384m`, `127.0.0.1:8000`, `CACHE_URL=locmem://`, sin Redis, compatible Sentry-SDK)
  - `crowdsec` (`192m`, `127.0.0.1:8080`, `DISABLE_ONLINE_API=true`, solo logs `:ro`)
  - `beszel-hub` (`96m`, `127.0.0.1:8090`)

---

## 3. Componentes GitLab CD (`blueprints/gitlab-cd-components/`, 7 Plantillas)

Implementa la **Frontera de Confianza GitLab de 3 Capas** (Repo App -> `ops-11x-templates` solo lectura -> `<cliente>-ops` solo Ops):
- **3 Perfiles de Build (todos con `moby/buildkit` pineado, cero ejecutor `shell`, cero `docker.sock`):** Perfil A (`gitlab-registry`), Perfil B (`zot-registry`) y Perfil C (`zero-registry-zstd` con `.tar.zst` verificados por SHA-256).
- **Compuertas y Disparadores:** `ops-11x-qa-gate.yml` (compuerta criptográfica opt-in de veredicto `QA-11X` + `fleet.lock` — en `v1.1.0` se eliminaron ~220 líneas de criptografía Python inline duplicada para delegar directamente al CLI `ops-11x`), `deploy-semaphore-manual.yml` y `deploy-ssh-forced-command.yml` (exigen `$CI_COMMIT_REF_PROTECTED == "true"` y `when: manual`).

---

## 4. OpenTofu Unificado (`blueprints/opentofu/`)

- **Estado HTTP Gestionado por GitLab (`>= 1.8.0`):** Bloqueo `POST`/`DELETE`, credenciales exclusivamente vía `TF_HTTP_*`.
- **4 Módulos de Proveedor + Salida de Inventario Compartida:** `proxmox` (`bpg/proxmox`), `aws` (IMDSv2 obligatorio, `gp3` cifrado, sin IP pública, SG deny-by-default), `azure` (solo clave SSH, NSG `DenyAllInbound`, discos privados) y `ssh_existing`, emitiendo inventario Ansible idéntico vía `modules/inventory_output/`.
- **3 Políticas OPA/Conftest Rego v1 (`policies/`):** `no_public_datastores.rego` (`5432/6379/3306`), `require_encryption_and_imds.rego` y `block_destructive_stateful.rego` (`prevent_destroy = true`), verificadas offline con 4 suites `mock_provider` `.tftest.hcl`.

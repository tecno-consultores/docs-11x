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

---

## 5. Modelo Declarativo Unificado (`client-topology.yaml`) y Modo Standalone vs. Puenteado

Para eliminar reescrituras de scripts por cliente, los datos de topología se desacoplan completamente de los módulos OpenTofu y roles Ansible compartidos:

```yaml
# Ejemplo conceptual en <cliente>-ops/topology/prod.yaml (cero secretos en texto claro)
schema_version: "1.0"
client: "acme-corp"
environment: "production"
provider: "proxmox"               # proxmox | ssh_existing | aws | azure

artifact_delivery:
  profile: "gitlab_registry"      # gitlab_registry | zot | zero_registry_zstd
  require_qa11x_verdict: true     # usar false en modo 100% standalone sin QA-11X

proxy:
  engine: "traefik"               # traefik | nginx
  tls_mode: "corporate_ca"        # letsencrypt | corporate_ca | internal

backup:
  engine: "restic"
  target: "sftp://backup-nas.internal/backups/acme"  # sftp | s3 | azure | r2
  verify_restore_cron: "0 4 * * 0"                   # simulacro semanal DR en Docker efímero

nodes:
  - name: "ops-ctrl-01"
    roles: ["runner", "semaphore"]
    spec: { cpu: 4, ram_mb: 8192, disk_gb: 80, vlan: 20 }
  - name: "app-prod-01"
    roles: ["target_host", "traefik", "postgres17"]
    spec: { cpu: 8, ram_mb: 16384, disk_gb: 200, vlan: 30 }
```

- **Paridad de Inventario Multi-Proveedor:** `proxmox` (`bpg/proxmox`), `ssh_existing` (bare-metal, VMware, Hyper-V o VPS), `aws` y `azure` emiten el mismo contrato de inventario Ansible para que **Semaphore + Ansible ejecuten los mismos playbooks sin cambiar una línea**.
- **Standalone vs. Puenteado:** Configura `require_qa11x_verdict: false` para operar `ops-11x` 100 % independiente, o `true` para exigir atestaciones firmadas de QA-11X (`pr_verdict_attestation.json` + `fleet.lock.json`) antes de desplegar.

---

## 6. Las 12 Decisiones Arquitectónicas Ratificadas

| # | Área de Diseño | Decisión Ratificada |
| :-: | :--- | :--- |
| 1 | **Topología de Hosts** | Separación primaria (`VM/LXC Runner+Semaphore` ≠ `VM/LXC Prod`) + fallback endurecido de servidor único (`Docker executor` + SSH forced-command, **nunca** `shell executor`). |
| 2 | **Disparo y Custodia** | GitLab CI protegido (`when: manual`) → **API Semaphore** (custodio único de llaves SSH/SOPS), con fallback **SSH forced-command** (`ops-11x-deploy-gate`) para clientes pequeños. |
| 3 | **Entrega de Imágenes** | 3 perfiles inmutables `@sha256:`: **A)** GitLab Container Registry, **B)** `Zot` OCI ligero (~50 MB RAM, air-gapped), **C)** Zero-Registry (`BuildKit` + `docker save \| zstd`). |
| 4 | **Proveedores Infra** | Núcleo de 4: **Proxmox VE** (`bpg/proxmox`), **Host Linux Existente (`ssh_existing`)**, **AWS** y **Azure**. |
| 5 | **Estado y Secretos** | **GitLab Managed Terraform State** (S3/Azure Blob opcional) + **`SOPS + age`** en Git + **Semaphore Vault** para llaves de ejecución. |
| 6 | **SO y Payloads `.deb`** | **Ubuntu LTS + Debian Stable**; `ops-11x` verifica payloads bajo `packaging/deb-payloads/` y el operador empaqueta y publica manualmente los `.deb` en Launchpad.net. |
| 7 | **Stack Interno** | Adaptador MCP TypeScript/Node fino (`@sinfallas/mcp-ops-11x`) + motor Python stdlib puro (`ops-11x`) + Bash/BATS + imagen única `sinfallas/base-ops-11x`. |
| 8 | **Proxy Inverso y TLS** | **Traefik** estándar (vía socket proxy solo lectura o file provider por app, Let's Encrypt o CA corporativa, cabeceras OSHP, Prometheus) + perfil opcional **Nginx**. |
| 9 | **Respaldos y DR** | **Restic** cifrado (SFTP/S3/Azure/R2) + volcados lógicos consistentes (`pg_dump`/`mysqldump`) + simulacro semanal automático de restauración en Docker efímero desde Semaphore. |
| 10 | **Repos GitLab Cliente** | Separación estricta en **3 capas**: (1) `ops-11x-templates` solo lectura, (2) `<cliente>-ops` solo Ops, (3) repos app (`include:` + solo variables seguras). |
| 11 | **Licencia y Gobernanza** | `tecno-consultores/ops-11x` es **100 % MIT Open Source** (ver [Gobernanza, Seguridad y Licencias](../integration/governance-security-and-licenses.md)). |
| 12 | **Herramientas Externas** | Adopta **`Gitleaks`** (MIT offline `--redact`), reglas estáticas GitLab **`OPS-GL-*`**, **`Squawk`** (PG17), **`Greenmask`** (anonimizador Apache-2.0), **`observability-lite/`** (`< 1 GB RAM`) y **`Ollama` + `Bifrost`** opt-in (Go Apache-2.0) — prohibiendo permanentemente **`LiteLLM Proxy`** (`OPS-AI-001`). |

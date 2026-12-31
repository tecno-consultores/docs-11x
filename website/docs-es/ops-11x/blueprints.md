# Blueprints Soberanos (`blueprints/`)

Todas las plantillas de Ops-11X imponen digests `@sha256:` inmutables, contenedores no-root `read_only: true`, `cap_drop: [ALL]`, secretos SOPS+age y cero exposición directa de bases de datos (`OPS-ZERO-EXPOSURE-01`). En la **Ola 3**, se eliminan los legados `blueprints/ansible-semaphore/`, `deploy-semaphore-manual.yml` y `blueprints/opentofu/modules/proxmox/` (`bpg/proxmox`) en favor de paquetes `.deb` nativos (`myapt` + `midocker` + `ops-11x-{target,runner}-host`), aprovisionamiento Proxmox vía [`@sinfallas/mcp-proxmox-rest`](../proxmox-mcp/index.md) y OpenTofu exclusivamente en nube pública.

---

## 1. Endurecimiento Linux Nativo vía `.deb` (Reemplazo de Ansible/Semaphore)

La configuración base de hosts Linux pasa de playbooks Ansible a paquetes `.deb` firmados y versionados en `ppa:sinfallas/stuff` (ver [Empaquetado Launchpad `.deb`](packaging-launchpad.md)):
- **Endurecimiento CIS y Firewall (`ops-11x-target-host`):** Instala SSH endurecido (`PermitRootLogin no`, `PasswordAuthentication no`, `MaxAuthTries 3`, sin forwarding), `sysctl` (`tcp_syncookies=1`, `kptr_restrict=2`, `yama.ptrace_scope=2`), baseline UFW/nftables y compuerta SSH `ForceCommand` (`ops-11x-deploy-gate`).
- **Docker Endurecido (`midocker` + `ops-11x-target-host`):** Instala Docker Engine + plugins oficiales (`compose`, `buildx`, `docker-model-plugin`, `cagent`, `docker-sbx`), configura `/etc/docker/daemon.json` (`live-restore: true`, `no-new-privileges: true`, `icc: false`, solo socket Unix), crea `ops11x_data_internal` (`internal: true`) y registra aplicaciones de forma idempotente mediante `ops-11x-host-init` (`init-app`).
- **Respaldos Cifrados (`ops-11x-target-host` + PBS):** Incluye un timer `systemd` opcional deshabilitado por defecto (`ops-11x-restic-backup`) para volcados lógicos (`pg_dump -Fc` / `mysqldump --single-transaction`) hacia Restic cifrado, complementado con verificación de cobertura Proxmox Backup Server (PBS) vía `mcp-proxmox-rest`.
- **Parcheo y Drift de Día 2:** Operado exclusivamente por [`HostGrid`](../hostgrid/index.md) (`GPL-3.0-only`) sin Ansible.
- **Sovereign AI Gateway y Anonimización Greenmask:** Los blueprints Compose imponen `Ollama` + `Bifrost` endurecidos (bloqueando `LiteLLM` y enlaces wildcard) y anonimización de staging en solo lectura con Greenmask (`Apache-2.0`, `OPS-PII-002`).

---

## 2. Compose Prod Endurecido y `observability-lite` (`<= 1 GB RAM`)

- **`blueprints/compose-prod/`:** App no-root (`1001:1001`, `@${OPS11X_IMAGE_DIGEST}`, red perimetral externa `ops11x_edge: external: true`), `postgres:17-alpine` (`999:999`, montajes secretos `POSTGRES_*`, `internal: true`) y `eqalpha/keydb` (secreto montado por archivo sin `REDISCLI_AUTH` en `environment:`, `user default off`, ACLs SHA-256 pre-hasheados, `FLUSHALL`/`FLUSHDB`/`CONFIG`/`DEBUG` deshabilitados).
- **`blueprints/observability-lite/` (`928 MiB <= 1024 MiB` suma total `mem_limit`):**
  - `victoriametrics` (`128m`, `127.0.0.1:8428`, expansión de entorno `%{VAR}`, retención 30d; binario estático `FROM scratch` sin `/bin/sh` ni `wget` — verificado vía loopback del host `http://127.0.0.1:8428/health` en lugar de un healthcheck de contenedor `CMD-SHELL wget` no funcional, `REQ-087`)
  - `victorialogs` (`128m`, `127.0.0.1:9428`, retención 14d; binario estático `FROM scratch` verificado vía loopback del host `http://127.0.0.1:9428/health`, `REQ-087`)
  - `glitchtip` (`384m`, `127.0.0.1:8000`, `WEB_CONCURRENCY=1`, `CACHE_URL=locmem://`, sin Redis, compatible Sentry-SDK, `healthcheck:` activo en contenedor)
  - `crowdsec` (`192m`, `127.0.0.1:8080`, `DISABLE_ONLINE_API=true`, directorios padre de logs montados estrictamente `:ro`, `healthcheck:` activo en contenedor)
  - `beszel-hub` (`96m`, `127.0.0.1:8090`, `healthcheck:` activo `/beszel health` en contenedor)

---

## 3. Blueprints CD Dual-Forge: GitLab CI y GitHub Actions

Ops-11X soporta tanto **GitLab CI** (`blueprints/gitlab-cd-components/`) como **GitHub Actions** (`blueprints/github-cd-workflows/`) con cero ejecutor `shell` y cero `/var/run/docker.sock`:

- **GitLab CD (`--forge gitlab_ci`, `--ci-mode standalone|include`):**
  - **3 Perfiles de Build (`moby/buildkit` pineado con `entrypoint: [""]` y autenticación de registro):** Perfil A (`gitlab-registry`), Perfil B (`zot-registry`) y Perfil C (`zero-registry-zstd` `.tar.zst`).
  - **Compuertas y Disparadores:** `ops-11x-qa-gate.yml` (compuerta criptográfica opt-in de veredicto `QA-11X` + `fleet.lock` + `--dr-receipt "${OPS11X_DR_RECEIPT_PATH}" --backup-verified` verificable + `OPS11X_REQUIRE_HMAC=1` *fail-closed* delegando al CLI `ops-11x`, rechazando auto-atestación con `--backup-verified` aislado) y `deploy-ssh-forced-command.yml` (clave SSH `0600` vía `OPS11X_DEPLOY_SSH_KEY_FILE`, `$CI_COMMIT_REF_PROTECTED == "true"` y `when: manual`; se eliminó el legado `deploy-semaphore-manual.yml`). `--ci-mode standalone` emite un `.gitlab-ci.yml` autocontenido para clientes de un solo repo sin necesidad de espejo de plantillas.
- **GitHub Actions CD (`blueprints/github-cd-workflows/`, `--forge github_actions`):**
  - Paridad completa Dual-Forge fijando `runs-on: ubuntu-24.04` (reemplazando `ubuntu-latest` mutable), imponiendo `--dr-receipt "${OPS11X_DR_RECEIPT_PATH}" --backup-verified` y `OPS11X_REQUIRE_HMAC=1` *fail-closed* en las compuertas QA: `ops-11x-qa-gate.yml`, `app-repo-consumer.github-actions.yml`, `profile-a-ghcr.yml` (build inmutable `@sha256:` en GitHub Container Registry `ghcr.io`), `profile-b-zot.yml`, `profile-c-zero-registry-zstd.yml` y `deploy-ssh-forced-command.yml` (aprobación manual en GitHub `environment: production` protegido → SSH `ForceCommand` `ops-11x-deploy-gate`, compatible con 1-LXC LAN Runner Hub saliente por HTTPS `443`, `0` hallazgos bajo `ops-11x audit` y `actionlint`).

---

## 4. OpenTofu Exclusivo para Nube (`blueprints/opentofu/`)

OpenTofu permanece como motor IaC canónico **estrictamente para nubes públicas con providers oficiales**, mientras el aprovisionamiento on-premise en Proxmox opera sobre la API REST oficial `/api2/json` mediante [`@sinfallas/mcp-proxmox-rest`](../proxmox-mcp/index.md):

- **Estado Remoto Gestionado (`>= 1.8.0`):** Estado HTTP GitLab (`TF_HTTP_*`) o plantillas de backend cifrado S3/Azure Blob (`backend-s3.tf.template`, `backend-azurerm.tf.template`) con bloqueo.
- **Módulos Oficiales de Nube + `cloud-init` DEB822 Nativo:** `aws` (IMDSv2 obligatorio, `gp3` cifrado + `aws_volume_attachment`, reglas explícitas de egress, sin IP pública, SG deny-by-default) y `azure` (soporte Ubuntu `resolute`, bloques HCL `validation {}`, solo clave SSH, prioridades NSG ordenadas + `DenyAllInbound`, discos privados + `azurerm_virtual_machine_data_disk_attachment`), dimensionado `cpu >= 8`, salidas neutras `hosts_inventory_ini` / `hosts_json` (cero Ansible/Semaphore), integrados con `cloud-init-deb822-myapt.yaml.tftpl` (descargando el keyring antes de escribir `.sources`, huella OpenPGP v4 fijada `6CBDF4AC1D98F36A67068B77AF4A89A7FBBEBFF2` de `ppa:sinfallas/stuff`, instalando `myapt` sin `software-properties-common` ni Ansible), más `ssh_existing` para hosts Linux preexistentes. *(El módulo comunitario `modules/proxmox/` / `bpg/proxmox` fue eliminado en Ola 3.)*
- **3 Políticas OPA/Conftest Rego v1 (`policies/`):** `no_public_datastores.rego` (`5432/6379/3306`, validando `ip_protocol`, `protocol == "all"`, `aws_rds_cluster_instance` y BD gestionadas), `require_encryption_and_imds.rego` y `block_destructive_stateful.rego` (`prevent_destroy = true`, excluyendo falsos positivos de `delete`), verificadas offline con suites `mock_provider` `.tftest.hcl` y `tflint`.

---

## 5. Modelo Declarativo Unificado (`client-topology.yaml`, `schema_version: "2.0"`)

Los datos de topología del cliente permanecen desacoplados de las plantillas y soportan `schema_version: "2.0"` (Ola 3) junto con `"1.0"` preservado:

```yaml
# Ejemplo conceptual en <cliente>-ops/topology/prod.yaml (cero secretos en texto claro)
schema_version: "2.0"
client: "acme-corp"
environment: "production"
provider: "proxmox"                 # proxmox | ssh_existing | aws | azure
provisioner: "mcp-proxmox-rest"     # mcp-proxmox-rest (en tierra) | opentofu (aws/azure)

artifact_delivery:
  profile: "ghcr"                   # gitlab_registry | ghcr | zot | zero_registry_zstd
  deploy_transport: "ssh_forced_command"
  require_qa11x_verdict: true       # usar false en modo 100% standalone sin QA-11X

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

- **Standalone vs. Puenteado:** Configura `require_qa11x_verdict: false` para operar `ops-11x` 100 % independiente, o `true` para exigir atestaciones firmadas de QA-11X (`pr_verdict_attestation.json` + `fleet.lock.json`) antes de desplegar.

---

## 6. Decisiones Arquitectónicas Ratificadas (Ola 3)

| # | Área de Diseño | Decisión Ratificada |
| :-: | :--- | :--- |
| 1 | **Topología de Hosts** | Separación primaria (`1-LXC Dual-Forge LAN Runner Hub` ≠ `Host Destino Prod`, solo HTTPS `443` saliente, cero puertos entrantes en NAT) + fallback contenedorizado aislado en host único invocando `ops-11x-deploy-gate` por `host-gateway` (**nunca** `shell` executor ni `.deb` `gitlab-runner` en producción). |
| 2 | **Disparo y Custodia** | GitLab CI protegido (`when: manual`) o aprobación de GitHub Actions Environment → **SSH `ForceCommand` (`ops-11x-deploy-gate`)** con llaves en secretos CI protegidos (y archivos env `0600` en destino). Ansible y Semaphore salen del stack canónico. |
| 3 | **Entrega de Imágenes** | 4 perfiles inmutables `@sha256:`: **GitLab Container Registry**, **GitHub Container Registry (`ghcr`)**, **`Zot` OCI** ligero (air-gapped) y **Zero-Registry (`BuildKit` + `zstd`)**. |
| 4 | **Aprovisionamiento Infra** | **Proxmox VE** vía API REST oficial `/api2/json` ([`@sinfallas/mcp-proxmox-rest`](../proxmox-mcp/index.md), cero `bpg/proxmox`, plantillas/imágenes oficiales Ubuntu 26.04); **AWS y Azure** vía **OpenTofu** (providers oficiales + `cloud-init` DEB822 `myapt`); **Host Linux Existente (`ssh_existing`)**. |
| 5 | **Estado y Secretos** | Estado remoto gestionado OpenTofu (solo nube) + **`SOPS + age`** en Git + secretos CI protegidos y archivos env `0600` en el host. |
| 6 | **SO y Paquetes `.deb`** | **Ubuntu 24.04/26.04 LTS + Debian 12**; bootstrap Día 0 DEB822 nativo + `myapt` + `midocker` + `ops-11x-{target,runner}-host` en `ppa:sinfallas/stuff` (deprecando `precicd`/`cicd`). |
| 7 | **Stack Interno** | Adaptador MCP TypeScript fino (`@sinfallas/mcp-ops-11x`, `9` tools) + motor Python stdlib puro (`ops-11x`) + Bash/BATS + imagen adelgazada `sinfallas/base-ops-11x` (`13` binarios, cero Ansible). |
| 8 | **Proxy Inverso y TLS** | **Traefik**, **Nginx Proxy Manager** (gobernado por [`@sinfallas/mcp-nginx-proxy-manager`](../nginx-proxy-manager-mcp/index.md)) o **Nginx** opcional con TLS 1.2+/1.3 + 6 cabeceras OSHP. |
| 9 | **Respaldos y DR** | Verificación de cobertura **Proxmox Backup Server (PBS)** + timer `systemd` **Restic** cifrado opcional (`ops-11x-target-host`) + simulacro DR PG17 (`ops-11x dr-verify`) + verificación post-deploy (`ops-11x verify-deploy`). |
| 10 | **Flexibilidad de Forja** | Paridad Dual-Forge: **GitLab CI** (`--ci-mode standalone|include`) y **GitHub Actions** (`blueprints/github-cd-workflows/`). |
| 11 | **Licencia y Gobernanza** | `tecno-consultores/ops-11x` es **100 % MIT Open Source**; el parcheo Linux Día 2 pertenece a [`HostGrid`](../hostgrid/index.md) (`GPL-3.0-only`); `midocker` y `mygit` son `GPL-2.0-only` (ver [Gobernanza, Seguridad y Licencias](../integration/governance-security-and-licenses.md)). |
| 12 | **Herramientas Externas** | Adopta **`Gitleaks`** (MIT), **`OPS-GL-*`**, **`Squawk`** (PG17), **`Greenmask`** (Apache-2.0), **`observability-lite/`** (`< 1 GB RAM`) y **`Ollama` + `Bifrost`** opt-in — prohibiendo permanentemente **`LiteLLM Proxy`** (`OPS-AI-001`). |

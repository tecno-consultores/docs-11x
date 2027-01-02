# Empaquetado Manual `.deb` en Launchpad.net (`packaging/deb-payloads/`)

Bajo **Soberanía Local (`QA-GIT-GATE-01`)**, Ops-11X (al igual que `qa-11x-fleet-sync` y `qa-11x-compliance-bundle`) distribuye **payloads verificados y contratos `MANIFEST.json`** para firma GPG y publicación estrictamente manual en **Launchpad.net** (`ppa:sinfallas/stuff`). Nunca existen publicadores APT automáticos ni llaves GPG en el repositorio o CI.

!!! warning "Solo Servidores Linux Remotos (No para Estaciones de Desarrollo)"
    `ops-11x-target-host` y `ops-11x-runner-host` son **paquetes de endurecimiento por rol de servidor** destinados exclusivamente a **hosts destino de producción remotos** y **1-LXC Dual-Forge LAN Runner Hubs dedicados**. **No** los instales en tu equipo local ni en la estación del agente IA — en local usa [`ops-11x` en PyPI](quickstart.md) (`uv tool install ops-11x`), [`@sinfallas/mcp-ops-11x`](../mcp/ops-11x-tools.md) o la caja Docker offline `sinfallas/base-ops-11x`.

---

## 0. Bootstrap Día 0 DEB822 Nativo (`ppa:sinfallas/stuff`)

Los paquetes firmados `Architecture: all` para **Ubuntu 24.04 LTS (`noble`)** y **Ubuntu 26.04 LTS (`resolute`)** están publicados en vivo en [`https://launchpad.net/~sinfallas/+archive/ubuntu/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) (con payloads Debian 12 versionados en Git bajo `packaging/deb-payloads/`). La Ola 3 sustituye `add-apt-repository` (`software-properties-common`) por `.sources` DEB822 nativo + huella OpenPGP v4 fijada **`6CBDF4AC1D98F36A67068B77AF4A89A7FBBEBFF2`** → [`myapt`](../myapt/index.md):

```bash
# Bootstrap Día 0 (cero software-properties-common, cero gnupg)
sudo install -d -m 0755 /etc/apt/keyrings
curl -fsSL "https://keyserver.ubuntu.com/pks/lookup?op=get&search=0x6CBDF4AC1D98F36A67068B77AF4A89A7FBBEBFF2" \
  | sudo tee /etc/apt/keyrings/sinfallas-stuff.asc >/dev/null
printf 'Types: deb\nURIs: https://ppa.launchpadcontent.net/sinfallas/stuff/ubuntu\nSuites: %s\nComponents: main\nSigned-By: /etc/apt/keyrings/sinfallas-stuff.asc\n' \
  "$(. /etc/os-release && printf '%s' "${VERSION_CODENAME}")" \
  | sudo tee /etc/apt/sources.list.d/sinfallas-stuff.sources >/dev/null
sudo apt-get update && sudo apt-get install -y myapt

# Paquetes de rol para servidores remotos Ops-11X (nunca instalar ambos roles en la misma máquina)
sudo myapt install midocker ops-11x-target-host   # Destinos de producción (Conflicts: gitlab-runner)
sudo myapt install midocker ops-11x-runner-host   # 1-LXC Dual-Forge LAN Runner Hub (0 docker.sock)

# Paquetes CLI independientes (MIT / GPL-2.0-only)
sudo myapt install mygit qa-11x-fleet-sync qa-11x-compliance-bundle
```

*(Nota: **[`myapt`](../myapt/index.md)** se distribuye exclusivamente como paquete `.deb` `Architecture: all` en `ppa:sinfallas/stuff` bajo Guardia `G5` — sin dependencias sobre `aria2`, `software-properties-common` ni `gnupg` — y gestiona de forma nativa en formato DEB822 todos los PPAs y repositorios HTTPS terceros posteriores.)*

---

## 1. Paquetes Verificados Ola 3 (`Architecture: all`, `debhelper-compat (= 13)`, `Standards-Version: 4.7.0`)

Todos los paquetes de Launchpad apuntan a **Ubuntu 24.04 LTS (`noble`)** y **Ubuntu 26.04 LTS (`resolute`)** (con payloads Debian 12 en Git) y superan `lintian` offline sin dependencias redundantes `Essential: yes` (`coreutils`, `util-linux`):

### `ops-11x-target-host` (MIT · Launchpad PPA)
- **Máquina Destino:** Únicamente servidores remotos de aplicaciones/bases de datos en producción (reemplaza roles Ansible de endurecimiento).
- **Dependencias `debian/control`:** `bash (>= 5.0)`, `ca-certificates`, `openssh-server`, `passwd`, `python3`, `sudo`, `ufw | nftables`, `zstd` (`Recommends: midocker | docker.io | docker-ce-cli, restic`).
- **Separación Estructural:** Mantiene **`Conflicts: gitlab-runner`** y **`Breaks: gitlab-runner`**, impidiendo a nivel `dpkg` co-ubicar el paquete `gitlab-runner` en servidores de producción.
- **Endurecimiento y Capacidades:**
  - Compuerta SSH `ForceCommand` restringida migrada a la ruta FHS **`/usr/lib/ops-11x/deploy-gate`** (conservando enlaces simbólicos de transición en `/usr/local/lib/ops-11x/`, con `USE_SUDO_EXEC=auto` por defecto para `ops-deploy` no-root; home de servicio en `/var/lib/ops-11x` con `AuthorizedKeysFile /etc/ops-11x/ops-deploy.authorized_keys` migrando de forma segura `/home/ops-deploy/.ssh/authorized_keys` en actualizaciones, `/etc/ssh/sshd_config.d/90-ops-11x-deploy-gate.conf` con `PermitUserRC no`, contraseña bloqueada vía `usermod -p '*'` preservando autenticación OpenSSH por clave pública) respaldada por **`/etc/sudoers.d/90-ops-11x-deploy-gate` (`0440`, `env_keep` para `OPS11X_DEPLOY_TIMEOUT`, eliminando `Defaults:ops-deploy !requiretty` para compatibilidad con `visudo-rs` en Ubuntu 26.04 LTS `resolute`) + `/usr/lib/ops-11x/deploy-gate-exec`** — eliminando por completo la pertenencia del usuario `ops-deploy` al grupo `docker`. Admite exactamente **3 comandos autorizados** (`deploy`, `rollback` y Perfil C **`deploy-zstd`** por `stdin` acotado a `OPS11X_MAX_ARCHIVE_BYTES`, aislando el staging en disco en `/var/lib/ops-11x/staging` dentro de `flock`, validando `IMAGE_REPO` en `deploy-gate-exec`, `zstd -dc --` y `DEPLOY_TIMEOUT` interno), verificación fail-closed `cosign verify-blob`, directorios de bloqueo separados vía `/usr/lib/tmpfiles.d/ops-11x.conf` (`/run/ops-11x/deploy` `0770 root:ops-deploy` y `/run/ops-11x/backup` `0700 root:root`), serialización `flock` cubriendo `record_state_file`, rechazo *fail-closed* de `LOCK_DIR` symlink y ancestros symlink, allowlist `OPS11X_COMPOSE_ROOTS` (`/srv:/opt:/etc/ops-11x`), registro en `logger`/syslog y log JSONL `0660 root:ops-deploy` (`/var/log/ops-11x/deploy-gate.jsonl`).
  - Drop-ins CIS de SSH y `sysctl`, `/etc/docker/daemon.json.ops11x` endurecido y red Docker aislada `ops11x_data_internal`.
  - CLI idempotente **`ops-11x-host-init`** (`init-app`) que escribe el contrato unificado de aplicaciones en `/etc/ops-11x/apps.d/<slug>.env` (conservando fallback `.conf`).
  - Timer opcional deshabilitado por defecto de respaldos cifrados **Restic** instalado en rutas DEP17 `/usr/lib/systemd/system/` (`dh_installsystemd --no-enable --no-start`, `RuntimeDirectoryPreserve=yes` en `ops-11x-restic-backup.service`, binario canónico `/usr/lib/ops-11x/ops-11x-restic-backup` con `umask 0077`, rechazando contraseñas embebidas en URI PostgreSQL y symlinks en defaults MySQL), con variables cloud (`AWS_*`, `B2_*`, `AZURE_*`, `RESTIC_REST_*`), `PGPASSFILE`, `mysqldump`, recibos unificados `ops-dr-report.schema.json` y cero sobrescritura bajo `--dry-run`.
  - **Fallback Contenedorizado en Host Único:** Incluye plantilla de runner contenedorizado aislado que invoca `ops-11x-deploy-gate` por `host-gateway` para despliegues pequeños detrás de NAT sin instalar el `.deb` `gitlab-runner`.

### `ops-11x-runner-host` (MIT · Launchpad PPA)
- **Máquina Destino:** **1-LXC Dual-Forge LAN Runner Hub** dedicado detrás de NAT de cliente (solo HTTPS `443` saliente, cero puertos entrantes).
- **Dependencias `debian/control`:** `bash (>= 5.0)`, `ca-certificates`, `zstd` (`Recommends: midocker | docker.io | docker-ce-cli, gitlab-runner`, **`Conflicts: ops-11x-target-host`** y **`Breaks: ops-11x-target-host`** explícitos en paridad con `MANIFEST.json`).
- **Capacidades Dual-Forge:**
  - Plantilla endurecida de ejecutor Docker para GitLab Runner (`/etc/ops-11x/runner/config.toml.template`) con autenticación moderna `--token glrt-...` (`concurrent = 1`, `sinfallas/base-ops-11x@sha256:<DIGEST>`, `privileged = false`, `disable_entrypoint_overwrite = true`, `cap_drop = ["ALL"]`, `no-new-privileges:true`, `DOCKER_BUILDKIT=1`, `OPS11X_ARTIFACT_COMPRESS=zstd`, `QA_OFFLINE=1`, cero ejecutor `shell`, cero `docker.sock`).
  - Plantilla Compose endurecida para runner autoalojado de **GitHub Actions** (`github-runner.compose.yml.template`, preservando `LABELS` personalizadas) usando imagen pineada `myoung34/github-runner` (soporte `EPHEMERAL=true` + PAT/App JIT) y unidad `systemd` opcional deshabilitada por defecto en ruta DEP17 `/usr/lib/systemd/system/`.
  - CLI Dual-UX **`ops-11x-runner-register`** detectando `amd64`/`arm64` dinámicamente, rechazando traversal `..`, escribiendo archivos compose de forma atómica, endureciendo `ops-11x-github-runner.service`, añadiendo limpieza `debian/postrm` y pasando `CI_SERVER_TOKEN` por entorno (nunca por argumentos CLI) para GitLab y GitHub Actions (incluidas URLs de organizaciones GitHub).

### `midocker` (`GPL-2.0-only` · Launchpad PPA)
- **Rol:** Metapaquete modernizado de Docker Engine desacoplado de `precicd` (`Pre-Depends: ca-certificates, dbus-user-session, uidmap, wget`), actualizado a `debhelper-compat (= 13)` / `Standards-Version: 4.7.0` con `debian/copyright` DEP-5 `GPL-2` y `Multi-Arch: foreign`.
- **`postinst` Endurecido y Plugins Retenidos:** Restringe el alta automática de usuarios humanos (`UID >= 1000`) en el grupo `docker` únicamente a instalaciones iniciales (`[ -z "$2" ]`, eliminando el bucle legado sobre `/home/*`), configura rotación de logs JSON en `/etc/docker/daemon.json` y **retiene explícitamente** **`docker-ce`**, **`docker-ce-cli`**, **`containerd.io`**, **`docker-compose-plugin`**, **`docker-buildx-plugin`**, **`docker-model-plugin`**, **`cagent`** y **`docker-sbx`** en `Depends:`.

*(La higiene de la flota completa en Launchpad PPA cubre `31` paquetes con páginas `man` validadas con `groff -man -ww`, autocompletados Bash/Zsh/Fish, `Multi-Arch: foreign` en paquetes compatibles, `debian/watch` v4 y pruebas autopkgtest DEP-8 `debian/tests/control` + `smoke`.)*

!!! note "Paquetes Legacy Deprecados (`precicd` y `cicd`)"
    Los paquetes legados `precicd` (`inicio -i instalar`) y `cicd` (`deploy`/`rundeploy`, ejecutor `shell` de `gitlab-runner` + `sudo ALL`) quedan **deprecados** para despliegues nuevos y son reemplazados por `myapt` + `midocker` + `ops-11x-target-host` + `ops-11x-runner-host`.

---

## 2. Compuerta de Verificación Offline (`make qa-payloads`)

`make qa-payloads` certifica todos los payloads offline dentro de `sinfallas/base-bash-qa`:
- `shellcheck -x` y `shfmt -i 2 -ci -d` sobre `deploy-gate`, CLIs auxiliares y `postinst.sh`.
- Integridad de `MANIFEST.json` y bits ejecutables `100755` (`QA-GIT-MODE-01`).
- Suites BATS + `kcov` sin privilegios `>= 95%` de cobertura de líneas (`.agents/.cache/coverage/bash.xml`).

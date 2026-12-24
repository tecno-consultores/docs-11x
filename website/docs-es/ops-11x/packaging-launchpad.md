# Empaquetado Manual `.deb` en Launchpad.net (`packaging/deb-payloads/`)

Bajo **Soberanía Local (`QA-GIT-GATE-01`)**, Ops-11X (al igual que `qa-11x-fleet-sync` y `qa-11x-compliance-bundle`) distribuye **payloads verificados y contratos `MANIFEST.json`** para firma GPG y publicación estrictamente manual en **Launchpad.net** (`ppa:sinfallas/stuff`). Nunca existen publicadores APT automáticos ni llaves GPG en el repositorio o CI.

!!! warning "Solo Servidores Linux Remotos (No para Estaciones de Desarrollo)"
    `ops-11x-target-host` y `ops-11x-runner-host` son **paquetes de endurecimiento por rol de servidor** destinados exclusivamente a **hosts destino de producción remotos** y **servidores dedicados de runners GitLab CI**. **No** los instales en tu equipo local ni en la estación del agente IA — en local usa [`ops-11x` en PyPI](quickstart.md) (`uv tool install ops-11x`), [`@sinfallas/mcp-ops-11x`](../mcp/ops-11x-tools.md) o la caja Docker offline `sinfallas/base-ops-11x`.

---

## 0. PPA Oficial de Ubuntu en Vivo (`ppa:sinfallas/stuff`)

Los paquetes firmados `Architecture: all` para **Ubuntu 24.04 LTS (`noble`)** y **Ubuntu 26.04 LTS (`resolute`)** están publicados en vivo en [`https://launchpad.net/~sinfallas/+archive/ubuntu/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) (con payloads Debian 12 versionados en Git bajo `packaging/deb-payloads/`):

```bash
sudo add-apt-repository ppa:sinfallas/stuff
sudo apt update

# Paquetes de rol para servidores remotos Ops-11X (nunca instalar ambos en la misma máquina)
sudo apt install ops-11x-target-host   # Servidores destino de producción (Conflicts: gitlab-runner)
sudo apt install ops-11x-runner-host   # Servidores dedicados de runners CI (BuildKit+zstd aislado, 0 docker.sock)

# CLIs paralelos de APT y Git de Ops-11X (MIT / GPL-2.0-only)
sudo apt install myapt mygit

# Paquetes CLI independientes de QA-11X
sudo apt install qa-11x-fleet-sync qa-11x-compliance-bundle
```

*(Nota: **[`myapt`](../myapt/index.md)** se distribuye exclusivamente como paquete `.deb` `Architecture: all` en `ppa:sinfallas/stuff` bajo Guardia `G5` — sin dependencias sobre `aria2`, `software-properties-common` ni `gnupg` — y gestiona de forma nativa en formato DEB822 todos los PPAs y repositorios HTTPS terceros posteriores.)*

---

## 1. Payloads Verificados (`schema_version: "1.0.0"`, `Architecture: all`)

Ambos payloads de Ops-11X apuntan a **Ubuntu 24.04 LTS (`noble`)** y **Ubuntu 26.04 LTS (`resolute`)** en Launchpad PPA, además de payloads para **Debian 12 (`bookworm`)** en Git:

### `ops-11x-target-host` (Launchpad PPA)
- **Máquina Destino:** Únicamente servidores remotos de aplicaciones/bases de datos en producción.
- **Dependencias `debian/control` en Launchpad:** `bash (>= 5.0)`, `ca-certificates`, `coreutils`, `openssh-server`, `passwd`, `python3`, `ufw | nftables`, **`util-linux`** (`flock`) *(el `MANIFEST.json` del repo declara el mínimo `ca-certificates`, `openssh-server`, `ufw | nftables`)*.
- **Separación Estructural:** Declara **`Conflicts: gitlab-runner`** y **`Breaks: gitlab-runner`**, impidiendo a nivel `dpkg` co-ubicar runners de compilación en servidores de producción.
- **`postinst.sh`:** Crea el usuario de sistema bloqueado `ops-deploy`, mantiene `/var/log/ops-11x` con propiedad `root:ops-deploy`, precrea `/var/log/ops-11x/deploy-gate.jsonl` (`0660 root:ops-deploy`), crea directorios `0750`/`0700` e instala `daemon.json` endurecido si no existe.
- **Archivos Instalados (`4`):**
  - `/usr/local/lib/ops-11x/deploy-gate` (`0755`) — Compuerta SSH `ForceCommand` restringida (`ops-11x-deploy-gate`) con serialización `flock`, rechazo de ancestros symlink, allowlist de `compose-root` (`OPS11X_COMPOSE_ROOTS`: `/srv:/opt:/etc/ops-11x`) y `--remove-orphans` opt-in (`OPS11X_REMOVE_ORPHANS=1`).
  - `/etc/ops-11x/authorized_keys.template` (`0640` `root:ops-deploy`).
  - `/etc/ssh/sshd_config.d/90-ops-11x-deploy-gate.conf` (`0644`).
  - `/etc/docker/daemon.json.ops11x` (`0644`).

### `ops-11x-runner-host` (Launchpad PPA)
- **Máquina Destino:** Únicamente servidores remotos dedicados a runners GitLab CI.
- **Dependencias `debian/control` en Launchpad:** `bash (>= 5.0)`, `ca-certificates`, `coreutils`, `zstd` (`Recommends: docker.io | docker-ce-cli, gitlab-runner`, `Conflicts: []`) *(el `MANIFEST.json` del repo declara el mínimo `zstd`, `ca-certificates`)*.
- **Archivo Instalado (`1`):**
  - `/etc/ops-11x/runner/config.toml.template` (`0640`, origen `files/config.toml.template`) — Ejecutor Docker aislado y endurecido (`concurrent = 1`, `sinfallas/base-ops-11x@sha256:<DIGEST>`, `privileged = false`, `cap_drop = ["ALL"]`, `security_opt = ["no-new-privileges:true"]`, `DOCKER_BUILDKIT=1`, `OPS11X_ARTIFACT_COMPRESS=zstd`, `QA_OFFLINE=1`, cero ejecutor `shell`, cero `docker.sock`).

!!! tip "Fallback en Servidor Único"
    En entornos pequeños de servidor único donde runner y destino comparten máquina temporalmente, instala `ops-11x-runner-host` y despliega `deploy-gate` + `90-ops-11x-deploy-gate.conf` manualmente sin instalar `ops-11x-target-host` (`Conflicts: gitlab-runner`).

---

## 2. Compuerta de Verificación Offline (`make qa-payloads`)

`make qa-payloads` certifica todos los payloads offline dentro de `sinfallas/base-bash-qa`:
- `shellcheck -x` y `shfmt -i 2 -ci -d` sobre `deploy-gate` y `postinst.sh`.
- Integridad de `MANIFEST.json` y bits ejecutables `100755` (`QA-GIT-MODE-01`).
- Suites BATS + `kcov` sin privilegios `>= 95%` de cobertura de líneas (`.agents/.cache/coverage/bash.xml`).

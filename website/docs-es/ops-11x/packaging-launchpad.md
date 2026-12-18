# Empaquetado Manual `.deb` en Launchpad.net (`packaging/deb-payloads/`)

Bajo **Soberanía Local (`QA-GIT-GATE-01`)**, Ops-11X (al igual que `qa-11x-fleet-sync` y `qa-11x-compliance-bundle`) distribuye **payloads verificados y contratos `MANIFEST.json`** para firma GPG y publicación estrictamente manual en **Launchpad.net** (o Debian Salsa). Nunca existen publicadores APT automáticos ni llaves GPG en el repositorio o CI.

---

## 1. Payloads Verificados (`schema_version: "1.0.0"`, `version: "1.0.1-1"`, `Architecture: all`)

Ambos payloads apuntan a `ubuntu-24.04` y `debian-12`:

### `ops-11x-target-host`
- **Dependencias:** `ca-certificates`, `openssh-server`, `ufw | nftables`.
- **Separación Estructural:** Declara **`Conflicts: gitlab-runner`** y **`Breaks: gitlab-runner`**, impidiendo a nivel `dpkg` co-ubicar runners de compilación en servidores de producción.
- **`postinst.sh`:** Crea el usuario de sistema bloqueado `ops-deploy`, directorios `0750`/`0700` e instala `daemon.json` endurecido si no existe.
- **Archivos Instalados (`4`):**
  - `/usr/local/lib/ops-11x/deploy-gate` (`0755`) — Compuerta SSH forced-command restringida.
  - `/etc/ops-11x/authorized_keys.template` (`0640` `root:ops-deploy`).
  - `/etc/ssh/sshd_config.d/90-ops-11x-deploy-gate.conf` (`0644`).
  - `/etc/docker/daemon.json.ops11x` (`0644`).

### `ops-11x-runner-host`
- **Dependencias:** `zstd`, `ca-certificates` (`Recommends: gitlab-runner`, `Conflicts: []`).
- **Archivo Instalado (`1`):**
  - `/etc/ops-11x/runner/config.toml.template` (`0640`) — Ejecutor Docker endurecido (`concurrent = 1`, `sinfallas/base-ops-11x@sha256:fbaad34a...`, `privileged = false`, `cap_drop = ["ALL"]`, `security_opt = ["no-new-privileges:true"]`, `DOCKER_BUILDKIT=1`, `OPS11X_ARTIFACT_COMPRESS=zstd`, `QA_OFFLINE=1`, cero ejecutor `shell`, cero `docker.sock`).

!!! tip "Fallback en Servidor Único"
    En entornos pequeños de servidor único donde runner y destino comparten máquina temporalmente, instala `ops-11x-runner-host` y despliega `deploy-gate` + `90-ops-11x-deploy-gate.conf` manualmente sin instalar `ops-11x-target-host` (`Conflicts: gitlab-runner`).

---

## 2. Compuerta de Verificación Offline (`make qa-payloads`)

`make qa-payloads` certifica todos los payloads offline dentro de `sinfallas/base-bash-qa`:
- `shellcheck -x` y `shfmt -i 2 -ci -d` sobre `deploy-gate` y `postinst.sh`.
- Integridad de `MANIFEST.json` y bits ejecutables `100755` (`QA-GIT-MODE-01`).
- Suites BATS + `kcov` sin privilegios `>= 95%` de cobertura de líneas (`.agents/.cache/coverage/bash.xml`).

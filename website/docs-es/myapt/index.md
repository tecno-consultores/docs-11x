# Visión General de `myapt` CLI

**CLI APT paralela, eficiente en tokens y sin dependencias externas para agentes IA y aprovisionamiento Debian / Ubuntu / Proxmox LXC en Ops-11X.**

- **Repositorio:** [`tecno-consultores/myapt`](https://github.com/tecno-consultores/myapt) · **Lanzamientos:** [GitHub Releases](https://github.com/tecno-consultores/myapt/releases/latest)
- **Distribución:** Exclusivamente `.deb` (`Architecture: all`, `Multi-Arch: foreign`, `python3-wheel`, `Development Status :: 4 - Beta`) construido solo en Launchpad PPA [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) (Ubuntu `24.04` `noble` y `26.04` `resolute`, Guardia `G5`; verificado en Debian `12` / `13` (`trixie`) y Proxmox `8+` con Python `>= 3.11`; sin PyPI, `.pyz` ni jobs `.deb` en GitHub Actions)
- **Laboratorio Ground-Truth:** [`tecno-consultores/myapt-lab`](https://github.com/tecno-consultores/myapt-lab) (`QA-LAB-11X-STD`, `6` grupos de escenarios `A–F`, Zero-Footprint SHA-256)
- **Familia y Licencia:** **Ops-11X** (zona `MIT`) — hermano APT de [`mygit`](../mygit/index.md) y complemento de aprovisionamiento Día 0/Día 1 para [`HostGrid`](../hostgrid/index.md) (parcheo gobernado Día 2, `GPL-3.0-only`, cero código compartido)

---

## 1. ¿Por Qué `myapt`?

Los flujos crudos con `apt` / `apt-get` / `add-apt-repository` consumen miles de tokens de ventana de contexto con ruido de `dpkg`, se bloquean en prompts interactivos de `debconf`/`needrestart` dentro de contenedores sin TTY y arrastran dependencias pesadas (`aria2`, `software-properties-common`, `gnupg`) en nodos Linux mínimos y contenedores Proxmox LXC. `myapt` resuelve los cuatro problemas en Python `>= 3.11` stdlib puro:

| Capacidad | Garantía Arquitectónica |
| :--- | :--- |
| **Python `3.11+` Stdlib Puro (`dependencies = []`)** | Cero dependencias Python externas y cero necesidad de instalar `aria2`, `software-properties-common` o `gnupg`. Empaquetado como un único `.deb` `Architecture: all` (`Multi-Arch: foreign`) construido exclusivamente en Launchpad con `/etc/myapt/config.toml` (`0644`), `/var/log/myapt` (`0750` vía `execute_after_dh_fixperms` + `dpkg-statoverride --root="${DPKG_ROOT}"` respetando overrides del operador, ramas explícitas en maintainer scripts y guardias `${DPKG_ROOT:-}` y `! -L` en `postinst`/`postrm`) y `0` prompts `debconf`. |
| **Dual-UX Agent-First (`Pass-Quiet / Fail-Verbose`)** | Resumen humano ultracompacto de `3–6` líneas por defecto (cero ruido crudo de `dpkg` en éxito; bitácoras completas rotadas con `O_NOFOLLOW \| O_EXCL` en `/var/log/myapt/` `0640`), JSON minificado `--json` / `MYAPT_JSON=1` (`schema_version: "1.0"`), `--quiet-ok` (`<= 512 B`), truncamiento determinista `--max-bytes` (`truncated: true`), `held_count` en `myapt context`, `myapt list --held` de solo lectura, `myapt hold`/`unhold` y aprovisionamiento en una sola llamada con `myapt install --update --clean <pkgs...>`. |
| **Descarga Paralela Stdlib + Staging Atómico en Mismo FS** | Resuelve URIs con `apt-get -o Acquire::ForceHash=sha256 --print-uris`, descarga en paralelo con HTTP `Range` (`>= 2 MiB`, fallback automático `200 OK`), hace staging `0700` en `/var/cache/apt/archives/.myapt-staging-<pid>/` (mismo filesystem para evitar `EXDEV`, sin tocar `partial/`), verifica tamaño y `SHA-256`/`SHA-512`, aplica `chmod 0644` + `os.replace()` atómico, soporta mirrors/proxies LAN RFC1918/ULA/CGNAT/loopback (`[download].proxy` / `apt.conf`, acotados exclusivamente a `downloader.py` y `apt-get`, `split=1`), crea un `Request` nuevo por reintento, fija sockets TCP preservando TLS SNI y cae automáticamente a `apt-native` ante `auth.conf.d` o ausencia de hash fuerte. |
| **Gestor Nativo DEB822 de PPAs y Repos (OpenPGP v4 Stdlib)** | Conecta directa y estrictamente a orígenes HTTPS globales (`GLOBAL_HTTPS_POLICY`, Curia `D-01` `OPT-B` — nunca hereda `[download].proxy`), sondea `HEAD dists/<suite>/Release` (`200 OK`), aplica `ubuntu_autodetect` (incl. Ubuntu `26.04` `resolute`) u orden configurable `non_ubuntu_probe` (`["focal", "jammy", "noble"]`) en Debian `12`/`13` (`trixie`) y Proxmox, comprueba soporte `zstd` en `dpkg` y valida RFC 4880 ASCII Armor + CRC-24 + rechazo de Tag 0 / primer paquete distinto de Tag 6 + huella SHA-1 del primer paquete Tag 6 v4 en Python stdlib antes de escribir `/etc/apt/keyrings/myapt-*.asc` y `/etc/apt/sources.list.d/myapt-*.sources` (`0644`, `Signed-By:`, nunca `Trusted: yes`). |
| **Guardrails DevSecOps y Frontera HostGrid Día 2** | `subprocess.Popen(..., shell=False)` con `stdin=subprocess.DEVNULL`, `start_new_session=True` y limpieza por grupo de procesos `SIGTERM -> SIGKILL`, regex Debian estricta, coincidencia Multi-Arch de paquetes protegidos (`pkg:<arch>`), `O_NOFOLLOW \| O_NONBLOCK` + tope `1 MiB` + verificación de archivo regular y dueño root/no escribible por grupo en `/etc/myapt/config.toml`, anti-SSRF endurecido (bloqueando IPv6 reservado, NAT64, 6to4, Teredo, SIIT, IPv4-compat y literales IPv4 no canónicos), redacción de credenciales proxy, `MYAPT_READ_ONLY=1`, fail-fast no-root (`euid != 0`) y detección *fail-closed* `os.stat()` de `/etc/hostgrid/agent.json` bloqueando `upgrade`, `remove`, `autoremove`, `fix`, `hold` y `unhold` (`OPS-DEPLOY-GATE-01`). |

---

## 2. Instalación y Arranque Día 0 en LXC

`myapt` se distribuye exclusivamente como paquete `.deb` firmado en el Launchpad PPA [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) (Ubuntu `24.04` `noble` y `26.04` `resolute`, Guardia `G5`):

### Host Ubuntu Existente (con `ppa:sinfallas/stuff` configurado)

```bash
sudo apt-get update
sudo apt-get install -y myapt
myapt context --json
myapt doctor --json
```

### Estrategias Día 0 en Proxmox LXC / Contenedores Mínimos

1. **Plantilla Base LXC Preconfigurada (Recomendado):** Incluye `ppa:sinfallas/stuff`, `myapt` y `mygit` en tu plantilla base mínima para que cada LXC clonado ejecute de inmediato `myapt install --update --clean <pkgs...> --quiet-ok --json`.
2. **Bootstrap en LXC Virgen:** Añade una sola vez el archivo DEB822 `.sources` + keyring de `ppa:sinfallas/stuff`, ejecuta `DEBIAN_FRONTEND=noninteractive apt-get -qq update && apt-get -qq install -y myapt` y gestiona todos los demás paquetes, PPAs Launchpad y repositorios HTTPS terceros (Docker, PostgreSQL, NodeSource, PHP) exclusivamente con `myapt`.

---

## 3. Estándar de Calidad y Verificación (`QA-11X` Enterprise)

- **Compuertas Estáticas, Topología y Empaquetado:** Trazabilidad completa de requisitos EARS, `ruff` (`C901 <= 5`, `PLR0913 <= 4`, `PLR0911 <= 4`), `mypy --strict`, `radon cc/mi` 100% Grado A, `bandit` (`0` hallazgos), `shellcheck` / `shfmt` (`0` hallazgos), validación de arquitectura FINOS CALM, `0` hallazgos STIG/OWASP y construcción oficial `.deb` exclusiva en Launchpad (`Architecture: all`, Guardia `G5` + `python3-wheel`; GitHub Actions ejecuta solo compuertas QA/seguridad con `0` jobs de build `.deb`).
- **Pirámide de Pruebas:** Suite unitaria y de contratos de infraestructura en Docker Regla Cero no-root (`>= 95%` cobertura de ramas), pruebas de integración real offline sin mocks contra repositorio APT firmado con GPG + `dpkg` aislado (`--network none`, cubriendo `--security-only`, `apt-mark hold`/`unhold` real + `kept_back`, matriz Debian `13` `trixie` y Ubuntu `26.04` `resolute` PPA/`zstd`, HTTP `Range 206`, proxy HTTPS `CONNECT` + TLS SNI, contención real `fcntl` en `/proc/locks`, recuperación `dpkg` interrumpido y `.deb` `dpkg --root`/`--purge`), pruebas conductuales BATS en los scripts QA, pruebas de mutación (`mutmut`, `MSI >= 85%` sobre módulos núcleo de seguridad, `0` timeouts) y laboratorio Ground-Truth independiente [`myapt-lab`](../development/laboratories.md) (`QA-LAB-11X-STD`, Zero-Footprint SHA-256, `--json <= 2 KB`).

Siguiente: [Comandos, Dual-UX, Seguridad y Frontera HostGrid](commands.md) · [Empaquetado Launchpad `.deb`](../ops-11x/packaging-launchpad.md) · [Visión General de `mygit` CLI](../mygit/index.md) · [Parcheo Gobernado en HostGrid](../hostgrid/patching-and-governance.md).

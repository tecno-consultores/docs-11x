# Visión General de `myapt` CLI

**CLI APT paralela, eficiente en tokens y sin dependencias externas para agentes IA y aprovisionamiento Debian / Ubuntu / Proxmox LXC en Ops-11X.**

- **Repositorio:** [`tecno-consultores/myapt`](https://github.com/tecno-consultores/myapt) · **Lanzamientos:** [GitHub Releases](https://github.com/tecno-consultores/myapt/releases/latest)
- **Distribución:** Exclusivamente `.deb` (`Architecture: all`) en Launchpad PPA [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) (Ubuntu `24.04` `noble` y `26.04` `resolute`, Guardia `G5`; ejecutable en Debian `12+` / Proxmox `8+` con Python `>= 3.11`; sin PyPI ni `.pyz`)
- **Laboratorio Ground-Truth:** [`tecno-consultores/myapt-lab`](https://github.com/tecno-consultores/myapt-lab) (`QA-LAB-11X-STD`, `6` grupos de escenarios `A–F`, Zero-Footprint SHA-256)
- **Familia y Licencia:** **Ops-11X** (zona `MIT`) — hermano APT de [`mygit`](../mygit/index.md) y complemento de aprovisionamiento Día 0/Día 1 para [`HostGrid`](../hostgrid/index.md) (parcheo gobernado Día 2, `GPL-3.0-only`, cero código compartido)

---

## 1. ¿Por Qué `myapt`?

Los flujos crudos con `apt` / `apt-get` / `add-apt-repository` consumen miles de tokens de ventana de contexto con ruido de `dpkg`, se bloquean en prompts interactivos de `debconf`/`needrestart` dentro de contenedores sin TTY y arrastran dependencias pesadas (`aria2`, `software-properties-common`, `gnupg`) en nodos Linux mínimos y contenedores Proxmox LXC. `myapt` resuelve los cuatro problemas en Python `>= 3.11` stdlib puro:

| Capacidad | Garantía Arquitectónica |
| :--- | :--- |
| **Python `3.11+` Stdlib Puro (`dependencies = []`)** | Cero dependencias Python externas y cero necesidad de instalar `aria2`, `software-properties-common` o `gnupg`. Empaquetado como un único `.deb` `Architecture: all` con `/etc/myapt/config.toml` (`0644`), `/var/log/myapt` (`0750`) y `0` prompts `debconf`. |
| **Dual-UX Agent-First (`Pass-Quiet / Fail-Verbose`)** | Resumen humano ultracompacto de `3–6` líneas por defecto (cero ruido crudo de `dpkg` en éxito; bitácoras completas rotadas en `/var/log/myapt/` `0640`), JSON minificado `--json` / `MYAPT_JSON=1` (`schema_version: "1.0"`), `--quiet-ok` (`<= 512 B`), truncamiento determinista `--max-bytes` (`truncated: true`) y aprovisionamiento en una sola llamada con `myapt install --update --clean <pkgs...>`. |
| **Descarga Paralela Stdlib + Staging Atómico en Mismo FS** | Resuelve URIs con `apt-get -o Acquire::ForceHash=sha256 --print-uris`, descarga en paralelo con HTTP `Range` (`>= 2 MiB`, fallback automático `200 OK`), hace staging `0700` en `/var/cache/apt/archives/.myapt-staging-<pid>/` (mismo filesystem para evitar `EXDEV`, sin tocar `partial/`), verifica tamaño y `SHA-256`/`SHA-512`, aplica `chmod 0644` + `os.replace()` atómico, soporta mirrors/proxies LAN RFC1918 (`split=1`) y cae automáticamente a `apt-native` ante `auth.conf.d` o ausencia de hash fuerte. |
| **Gestor Nativo DEB822 de PPAs y Repos (OpenPGP v4 Stdlib)** | Sondea `HEAD dists/<suite>/Release` (`200 OK`), intenta orden configurable para Debian/Proxmox (`["focal", "jammy", "noble"]`), comprueba soporte `zstd` en `dpkg` y valida RFC 4880 ASCII Armor + CRC-24 + huella SHA-1 del primer paquete Tag 6 v4 en Python stdlib antes de escribir `/etc/apt/keyrings/myapt-*.asc` y `/etc/apt/sources.list.d/myapt-*.sources` (`0644`, `Signed-By:`, nunca `Trusted: yes`). |
| **Guardrails DevSecOps y Frontera HostGrid Día 2** | `shell=False`, regex Debian estricta, `O_NOFOLLOW` + rechazo world-writable en `/etc/myapt/config.toml`, anti-SSRF diferenciado, redacción de credenciales proxy, `MYAPT_READ_ONLY=1`, fail-fast no-root (`euid != 0`), bloqueo de remociones inesperadas y paquetes protegidos, y detección automática de `/etc/hostgrid/agent.json` (`OPS-DEPLOY-GATE-01`). |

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

- **Compuertas Estáticas y Tipado:** `ruff` (`C901 <= 5`, `PLR0913 <= 4`, `PLR0911 <= 4`), `mypy --strict`, `radon cc/mi` 100% Grado A, `bandit` (`0` hallazgos), `shellcheck` / `shfmt` (`0` hallazgos) y `lintian` (`0` errores en empaquetado `.deb` offline sobre Ubuntu `noble`).
- **Pirámide de Pruebas:** Suite unitaria en Docker Regla Cero no-root (`>= 95%` cobertura de ramas), pruebas de integración offline sin mocks contra repositorio `.deb` local real + `dpkg` aislado (`--network none`), pruebas de mutación (`mutmut`, `MSI >= 85%` sobre seguridad, OpenPGP, anti-SSRF, descargas, planificador y configuración) y laboratorio Ground-Truth independiente [`myapt-lab`](../development/laboratories.md) (`QA-LAB-11X-STD`, Zero-Footprint SHA-256, `--json <= 2 KB`).

Siguiente: [Comandos, Dual-UX, Seguridad y Frontera HostGrid](commands.md) · [Empaquetado Launchpad `.deb`](../ops-11x/packaging-launchpad.md) · [Visión General de `mygit` CLI](../mygit/index.md) · [Parcheo Gobernado en HostGrid](../hostgrid/patching-and-governance.md).

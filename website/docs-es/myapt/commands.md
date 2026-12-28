# Comandos de `myapt`, Dual-UX, Seguridad y Frontera HostGrid

Referencia completa de CLI, códigos de salida semánticos, modelo de amenazas DevSecOps y frontera sin acoplamiento de código Día 0/Día 1 frente a Día 2 con **[HostGrid](../hostgrid/patching-and-governance.md)**.

---

## 1. Flags Globales y Contrato Dual-UX (`schema_version: "1.0"`)

- **Opciones Comunes:** `--config PATH`, `--version`, `--help`, `--no-color`.
- **Opciones IA / Automatización:** `--json` (o variable global `MYAPT_JSON=1`), `--pretty`, `--quiet-ok` (sobre PASS `<= 512 B`), `--max-bytes N` (por defecto `4096`, truncamiento determinista `truncated: true`), `--dry-run`.
- **Salida Humana por Defecto:** Resumen compacto de `3–6` líneas con cero ruido crudo de `dpkg` en éxito; los registros completos rotan bajo `/var/log/myapt/` (`0640`) y solo se exponen ante fallos (*Pass-Quiet / Fail-Verbose*).

---

## 2. Referencia de Subcomandos

### Comandos de Solo Lectura (`0` Mutaciones — Permitidos bajo `MYAPT_READ_ONLY=1`)

| Subcomando | Flags Principales | Propósito |
| :--- | :--- | :--- |
| `myapt capabilities` | `[--command PREFIX]` | Descubrimiento máquina de subcomandos, flags, códigos de salida y políticas `[safety]`/`[ppa]`/`[hostgrid]`. |
| `myapt context` | `[--max-bytes 4096]` | Fotografía única del nodo (`<= 4 KB`): `distro`, `codename`, `arch`, `dpkg_healthy`, `dpkg_zstd_supported`, `active_locks`, `repos_count`, `upgradable`, `security_upgradable`, `held_count`, `reboot_required`, `hostgrid_enrolled`, `disk_free_mb`. |
| `myapt doctor` | — | Diagnóstico de salud (`apt-get`, `dpkg --audit`, soporte `zstd`, locks, keyrings, detección `Trusted: yes`, disco `>= 256 MiB`, estado HostGrid, proxy) devolviendo `PASS`/`WARN`/`FAIL`/`SKIPPED`. |
| `myapt plan <op> [pkgs...]` | `<install\|upgrade\|remove\|purge>`, `[--full]`, `[--security-only]`, `[--no-recommends]` | Simulación estructurada `apt-get -s` (`to_install`, `to_upgrade`, `to_remove`, `download_bytes`, `disk_delta_bytes`, `guarded_removals`). |
| `myapt search <query>` | `[--limit 20]`, `[--installed-only]` | Búsqueda compacta de paquetes (`name`, `version`, `installed`, `summary`). |
| `myapt policy <pkg...>` | `[--limit 50]` | Versiones instaladas vs. candidatas y repositorio origen por paquete. |
| `myapt list` | `[--upgradable\|--installed\|--manual\|--security\|--held]`, `[--limit 50]` | Listado filtrado acotado a `--max-bytes`; `--held` consulta `dpkg-query` en solo lectura con ordenación Multi-Arch (`name`, `version`, `arch`) y permanece permitido bajo `MYAPT_READ_ONLY=1` y enrolamiento HostGrid. |
| `myapt ppa list` | — | Lista PPAs DEB822 de Launchpad (`owner/ppa`, `suite`, `key_file`, `managed_by_myapt`, `enabled`). |
| `myapt repo list` | — | Lista fuentes APT (`.sources` + `.list`) con URI, suite, estado de firma y `signed_by`. |
| `myapt agent-init` | `[--format agents-md\|claude\|cursor]`, `[--check]`, `[--check --write PATH]` | Emite o verifica bloques compactos de instrucciones para agentes IA (`<= 2048 B`) estrictamente en solo lectura (`0` mutaciones; `--check` sigue siendo solo lectura incluso junto a `--write PATH`). |

### Ciclo de Vida, Repositorios DEB822 Nativos y Onboarding (Bloqueados bajo `MYAPT_READ_ONLY=1` con `exit 6`)

| Subcomando | Flags Principales | Propósito |
| :--- | :--- | :--- |
| `myapt update` | `[--quiet-ok]` | Refresco silencioso no interactivo de índices APT reportando `upgradable` y `security_upgradable`. |
| `myapt install <pkgs...>` | `[--update]`, `[--clean]`, `[--no-recommends]`, `[--download-only]`, `[--allow-removals]`, `[--allow-protected]`, `[--quiet-ok]` | Planifica, verifica guardrails, descarga en paralelo en stdlib con verificación `SHA-256` e instala sin ruido (aprovisionamiento en una llamada con `--update --clean`; sin subcomando `bootstrap`). |
| `myapt upgrade` | `[--full]`, `[--security-only]`, `[--allow-removals]`, `[--allow-protected]`, `[--allow-managed-host]`, `[--quiet-ok]` | Actualiza paquetes (bloqueado con `exit 6` cuando `hostgrid_enrolled: true` salvo autorización explícita con `--allow-managed-host`). |
| `myapt remove <pkgs...>` | `[--purge]`, `[--autoremove]`, `[--yes]`, `[--allow-protected]`, `[--allow-managed-host]`, `[--quiet-ok]` | Desinstala paquetes protegiendo servicios críticos y exigiendo `--yes` en sesiones sin TTY. |
| `myapt autoremove` | `[--purge]`, `[--yes]`, `[--allow-protected]`, `[--allow-managed-host]`, `[--quiet-ok]` | Limpia dependencias huérfanas bajo los mismos guardrails de seguridad y HostGrid. |
| `myapt clean` | `[--autoclean]`, `[--quiet-ok]` | Libera `/var/cache/apt/archives/` reportando `freed_bytes`. |
| `myapt fix` | `[--allow-removals]`, `[--allow-protected]`, `[--allow-managed-host]`, `[--quiet-ok]` | Recupera estados interrumpidos (`dpkg --configure -a` + `apt-get -f install`) con diagnóstico acotado (bloqueado con `exit 6` cuando `hostgrid_enrolled: true` salvo `--allow-managed-host`). |
| `myapt hold <pkgs...>` | `[--allow-managed-host]`, `[--dry-run]`, `[--quiet-ok]` | Marca paquetes instalados en retención vía `apt-mark hold` no interactivo (idempotente `already_in_state`; falla cerrado con `exit 2` y `data["missing"]` sin mutaciones si algún paquete no está instalado o es inválido; bloqueado bajo `MYAPT_READ_ONLY=1`, `[safety].read_only = true`, no-root `euid != 0` y gobernanza HostGrid Día 2 salvo `--allow-managed-host`). |
| `myapt unhold <pkgs...>` | `[--allow-managed-host]`, `[--dry-run]`, `[--quiet-ok]` | Retira la marca de retención de paquetes instalados vía `apt-mark unhold` no interactivo bajo la misma validación fail-closed y guardrails HostGrid Día 2. |
| `myapt ppa add <owner/ppa>` | `[--suite CODENAME]`, `[--no-update]`, `[--quiet-ok]` | Añade PPAs Launchpad en DEB822 nativo + `/etc/apt/keyrings/myapt-*.asc` (`0644`) directo sobre HTTPS global (`GLOBAL_HTTPS_POLICY`, sin heredar `[download].proxy`) con sonda `Release` (`ubuntu_autodetect` / `non_ubuntu_probe` incl. Debian `13` `trixie` y Ubuntu `26.04` `resolute`), chequeo `dpkg zstd` y verificación OpenPGP v4 Tag 6 + CRC-24 en stdlib puro. |
| `myapt ppa remove <owner/ppa>` | `[--keep-key]`, `[--quiet-ok]` | Elimina archivos `.sources` gestionados por `myapt` (y su `.asc` salvo `--keep-key`). |
| `myapt repo add <name>` | `--uri`, `--suite`, `--components`, `--key-url` + `--key-fingerprint` (o `--key-file` con `[--key-fingerprint FPR]` opcional), `[--arch]`, `[--no-update]`, `[--quiet-ok]` | Añade repositorios HTTPS firmados terceros (Docker, PostgreSQL, NodeSource) en formato DEB822 directo sobre HTTPS global (`GLOBAL_HTTPS_POLICY`, sin heredar `[download].proxy`). |
| `myapt repo remove <name>` | `[--keep-key]`, `[--quiet-ok]` | Elimina repositorios personalizados gestionados por `myapt`. |
| `myapt init` | `[--force]` | Genera `/etc/myapt/config.toml` (`0644`) sin sobrescribir salvo `--force`. |
| `myapt agent-init --write PATH` | `[--format agents-md\|claude\|cursor]` *(sin `--check`)* | Escribe o actualiza en disco el bloque compacto de instrucciones para agentes IA (`<= 2048 B`; mutante, bloqueado por `MYAPT_READ_ONLY=1` con `exit 6`). |

---

## 3. Códigos de Salida Semánticos

| Código | Significado | Acción Esperada del Agente IA |
| :---: | :--- | :--- |
| **`0`** | Éxito | Continuar al siguiente paso. |
| **`1`** | Error de ejecución de APT / `dpkg` o timeout de lock | Leer `errors[]`, `hints[]` y (solo si hace falta) `log_path`; no reintentar a ciegas. |
| **`2`** | Uso CLI inválido, sintaxis inválida de paquete/PPA, paquete no instalado en `hold`/`unhold` (`data["missing"]`), `config.toml` inseguro, suite `404` o incompatibilidad `dpkg zstd` | Corregir argumentos, permisos o `--suite`; consultar `myapt capabilities --json`. |
| **`4`** | Error de red, TLS, anti-SSRF, API Launchpad, keyserver, timeout HTTP, discrepancia `SHA-256`/`SHA-512` o rechazo OpenPGP RFC 4880 (armor, Tag 0, primer paquete distinto de Tag 6 o huella v4) | **Abortar sin instalar**; reportar errores sanitizados y `hints[]`. |
| **`5`** | Entrada gestionada ausente/parcial, comprobaciones fallidas de `doctor`, `config.toml` existente sin `--force`, `update` fallido tras añadir repo o drift en `agent-init --check` | Inspeccionar `data` para resolver el elemento puntual. |
| **`6`** | Bloqueado por guardrail de seguridad o HostGrid (`MYAPT_READ_ONLY=1`, `[safety].read_only = true`, no-root `euid != 0`, remoción inesperada, paquete protegido incl. `pkg:<arch>`, `/etc/hostgrid/agent.json` o falta `--yes` sin TTY) | **Detenerse y preguntar al usuario.** Nunca pasar `--allow-removals`, `--allow-protected`, `--allow-managed-host` ni `--yes` sin autorización explícita. |

---

## 4. Controles de Seguridad y Frontera HostGrid Día 2 (`OPS-DEPLOY-GATE-01`)

### Endurecimiento DevSecOps
- **Cero Inyección de Shell y Aislamiento de Procesos:** Ejecuta subprocesos vía `subprocess.Popen(..., shell=False)` con `stdin=subprocess.DEVNULL`, `start_new_session=True` y limpieza por grupo de procesos `SIGTERM -> SIGKILL` con drenaje acotado a `5s`, junto a regex Debian estricta contra flags `-` iniciales y coincidencia Multi-Arch de paquetes protegidos (`pkg:<arch>`, ej. `libc6:amd64`).
- **Anti-SSRF Diferenciado y Frontera de Política Proxy (Curia `D-01` / `OPT-B`):** Bloquea incondicionalmente `169.254.0.0/16` (IMDS nube), `fe80::/10` (link-local IPv6), IPv6 reservado, NAT64 (`64:ff9b::/96`), 6to4 (`2002::/16`), direcciones desempaquetadas Teredo, RFC 2765 SIIT (`::ffff:0:0:0/96`), IPv4-compat deprecado (`::/96`) y literales IPv4 no canónicos. `myapt ppa add` y `myapt repo add` **nunca heredan `[download].proxy`** y conectan directa y estrictamente a orígenes HTTPS globales (`GLOBAL_HTTPS_POLICY`); los mirrors y proxies LAN RFC1918/ULA/CGNAT/loopback (`[download].proxy` / `apt.conf`) quedan acotados exclusivamente a `downloader.py` y `apt-get` (`split=1`). El transporte HTTP endurecido aplica `_StrictProxyHandler` (ignorando bypass `no_proxy` del entorno, evitando doble proxy y manteniendo `Proxy-Authorization` sin redirección), elimina `Authorization` en redirecciones cross-origin, construye un `Request` nuevo en cada reintento y fija sockets TCP a IPs validadas preservando TLS SNI.
- **Seguridad de Configuración, Logs y Empaquetado:** `/etc/myapt/config.toml` se abre con `O_NOFOLLOW | O_NONBLOCK`, impone límite de `1 MiB`, comprobación de archivo regular, rechazo world-writable (`mode & 0o002 != 0`) y exigencia de dueño root / no escribible por grupo cuando corre como `root`; los nombres de archivo de mirrors rechazan `/` y `..`; los logs rotan vía `O_NOFOLLOW | O_EXCL` (`0640`) bajo `/var/log/myapt` (`0750` vía `execute_after_dh_fixperms` + `dpkg-statoverride`, con guardias `${DPKG_ROOT:-}` y `! -L` en `postinst`/`postrm`).
- **Redacción de Credenciales (`SEC-06`):** Las credenciales de proxy (`http://user:pass@proxy:3142`) y cabeceras de autenticación se redactan en `stdout`, `stderr`, sobres JSON y logs rotados `0640`.
- **Seguridad No Interactiva en LXC:** Fija `DEBIAN_FRONTEND=noninteractive`, `NEEDRESTART_MODE=l`, `DPkg::Lock::Timeout=60` y falla rápido (`exit 6`) si `euid != 0`.

### Día 0/Día 1 (`myapt`, `MIT`) frente a Día 2 (`HostGrid`, `GPL-3.0-only`)

Cumpliendo cero acoplamiento de código entre zonas de licencia (`MIT` ↔ `GPL-3.0-only`):

| Punto de Contacto | `myapt` (`MIT` — Día 0 / Día 1) | `HostGrid` (`GPL-3.0-only` — Día 2) |
| :--- | :--- | :--- |
| **Repositorios DEB822** | Escribe `/etc/apt/sources.list.d/myapt-*.sources` con `Signed-By: /etc/apt/keyrings/myapt-*.asc` (`0644`), nunca `Trusted: yes`. | `hostgrid-agent` audita `.sources` y valida cumplimiento de keyrings firmados (`HasTrustedKeyring == true`, `HasUnsignedRepoDirective == false`). |
| **Guardrail Post-Enrolamiento** | Detecta `/etc/hostgrid/agent.json` mediante `os.stat()` *fail-closed* (endurecido ante *fail-open* por `EACCES`): reporta `"hostgrid_enrolled": true`, **bloquea `upgrade`, `remove`, `autoremove`, `fix`, `hold` y `unhold` (`exit 6`)** con sugerencia hacia `propose_patch_plan` (o `--allow-managed-host` explícito), manteniendo permitidos `install` y los comandos de solo lectura (incl. `list --held`). | Ejecuta `REPO_PRECHECK` → `DRY_RUN` + prefetch offline de rollback → `Maker-Checker` + Step-Up MFA → oleadas canario → rollback `Safe Mode`. |

---

## 5. Ejemplos para Agentes IA (`myapt agent-init --format agents-md`)

```bash
# Orientación del nodo en una sola llamada (<= 4 KB)
myapt context --json

# Simulación previa antes de mutar
myapt plan install nginx ca-certificates --json

# Actualización + descarga paralela stdlib + instalación + limpieza en 1 llamada (<= 512 B PASS)
myapt install --update --clean nginx ca-certificates --quiet-ok --json

# PPA Launchpad DEB822 nativo (cero software-properties-common ni gnupg)
myapt ppa add ondrej/php --quiet-ok --json

# Confinamiento solo lectura en subagentes (toda mutación falla cerrado con exit 6)
MYAPT_READ_ONLY=1 myapt doctor --json
MYAPT_READ_ONLY=1 myapt list --held --json
```

Relacionado: [Visión General de `myapt`](index.md) · [Contratos Congelados (`myapt` ↔ `HostGrid`)](../integration/contracts.md) · [Parcheo Gobernado en HostGrid](../hostgrid/patching-and-governance.md) · [Laboratorios Ground-Truth (`myapt-lab`)](../development/laboratories.md).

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
| `myapt context` | `[--max-bytes 4096]` | Fotografía única del nodo (`<= 4 KB`): `distro`, `codename`, `arch`, `dpkg_healthy`, `dpkg_zstd_supported`, `active_locks`, `repos_count`, `upgradable`, `security_upgradable`, `reboot_required`, `hostgrid_enrolled`, `disk_free_mb`. |
| `myapt doctor` | — | Diagnóstico de salud (`apt-get`, `dpkg --audit`, soporte `zstd`, locks, keyrings, detección `Trusted: yes`, disco `>= 256 MiB`, estado HostGrid, proxy) devolviendo `PASS`/`WARN`/`FAIL`/`SKIPPED`. |
| `myapt plan <op> [pkgs...]` | `<install\|upgrade\|remove\|purge>`, `[--security-only]` | Simulación estructurada `apt-get -s` (`to_install`, `to_upgrade`, `to_remove`, `download_bytes`, `disk_delta_bytes`, `guarded_removals`). |
| `myapt search <query>` | `[--limit 20]`, `[--installed-only]` | Búsqueda compacta de paquetes (`name`, `version`, `installed`, `summary`). |
| `myapt policy <pkg...>` | — | Versiones instaladas vs. candidatas y repositorio origen por paquete. |
| `myapt list` | `[--upgradable\|--installed\|--manual\|--security]`, `[--limit 50]` | Listado filtrado acotado a `--max-bytes`. |
| `myapt ppa list` | — | Lista PPAs DEB822 de Launchpad (`owner/ppa`, `suite`, `key_file`, `managed_by_myapt`, `enabled`). |
| `myapt repo list` | — | Lista fuentes APT (`.sources` + `.list`) con URI, suite, estado de firma y `signed_by`. |

### Ciclo de Vida, Repositorios DEB822 Nativos y Onboarding (Bloqueados bajo `MYAPT_READ_ONLY=1` con `exit 6`)

| Subcomando | Flags Principales | Propósito |
| :--- | :--- | :--- |
| `myapt update` | `[--quiet-ok]` | Refresco silencioso no interactivo de índices APT reportando `upgradable` y `security_upgradable`. |
| `myapt install <pkgs...>` | `[--update]`, `[--clean]`, `[--no-recommends]`, `[--download-only]`, `[--allow-removals]`, `[--allow-protected]`, `[--quiet-ok]` | Planifica, verifica guardrails, descarga en paralelo en stdlib con verificación `SHA-256` e instala sin ruido (aprovisionamiento en una llamada con `--update --clean`; sin subcomando `bootstrap`). |
| `myapt upgrade` | `[--full]`, `[--security-only]`, `[--allow-removals]`, `[--allow-protected]`, `[--allow-managed-host]`, `[--quiet-ok]` | Actualiza paquetes (bloqueado con `exit 6` cuando `hostgrid_enrolled: true` salvo autorización explícita con `--allow-managed-host`). |
| `myapt remove <pkgs...>` | `[--purge]`, `[--autoremove]`, `[--yes]`, `[--allow-protected]`, `[--allow-managed-host]`, `[--quiet-ok]` | Desinstala paquetes protegiendo servicios críticos y exigiendo `--yes` en sesiones sin TTY. |
| `myapt autoremove` | `[--purge]`, `[--yes]`, `[--allow-protected]`, `[--allow-managed-host]`, `[--quiet-ok]` | Limpia dependencias huérfanas bajo los mismos guardrails de seguridad y HostGrid. |
| `myapt clean` | `[--autoclean]`, `[--quiet-ok]` | Libera `/var/cache/apt/archives/` reportando `freed_bytes`. |
| `myapt fix` | `[--quiet-ok]` | Recupera estados interrumpidos (`dpkg --configure -a` + `apt-get -f install`) con diagnóstico acotado. |
| `myapt ppa add <owner/ppa>` | `[--suite CODENAME]`, `[--no-update]`, `[--quiet-ok]` | Añade PPAs Launchpad en DEB822 nativo + `/etc/apt/keyrings/myapt-*.asc` (`0644`) con sonda `Release`, chequeo `dpkg zstd` y verificación OpenPGP v4 Tag 6 + CRC-24 en stdlib puro. |
| `myapt ppa remove <owner/ppa>` | `[--keep-key]`, `[--quiet-ok]` | Elimina archivos `.sources` gestionados por `myapt` (y su `.asc` salvo `--keep-key`). |
| `myapt repo add <name>` | `--uri`, `--suite`, `--components`, `--key-url` + `--key-fingerprint` (o `--key-file`), `[--arch]`, `[--no-update]`, `[--quiet-ok]` | Añade repositorios HTTPS firmados terceros (Docker, PostgreSQL, NodeSource) en formato DEB822. |
| `myapt repo remove <name>` | `[--keep-key]`, `[--quiet-ok]` | Elimina repositorios personalizados gestionados por `myapt`. |
| `myapt init` | `[--force]` | Genera `/etc/myapt/config.toml` (`0644`) sin sobrescribir salvo `--force`. |
| `myapt agent-init` | `[--format agents-md\|claude\|cursor]`, `[--check]`, `[--write PATH]` | Emite o verifica bloques compactos de instrucciones para agentes IA (`<= 2048 B`). |

---

## 3. Códigos de Salida Semánticos

| Código | Significado | Acción Esperada del Agente IA |
| :---: | :--- | :--- |
| **`0`** | Éxito | Continuar al siguiente paso. |
| **`1`** | Error de ejecución de APT / `dpkg` | Leer `errors[]`, `hints[]` y (solo si hace falta) `log_path`; no reintentar a ciegas. |
| **`2`** | Uso CLI inválido, sintaxis inválida de paquete/PPA, `config.toml` inseguro, suite `404` o incompatibilidad `dpkg zstd` | Corregir argumentos, permisos o `--suite`; consultar `myapt capabilities --json`. |
| **`4`** | Error de red, TLS, anti-SSRF, API Launchpad, keyserver, timeout HTTP, `SHA-256` o huella OpenPGP v4 incompatible | **Abortar sin instalar**; reportar errores sanitizados y `hints[]`. |
| **`5`** | Timeout de lock, entrada gestionada ausente o drift en `agent-init --check` | Inspeccionar `data` para resolver el elemento puntual. |
| **`6`** | Bloqueado por guardrail de seguridad o HostGrid (`MYAPT_READ_ONLY=1`, no-root `euid != 0`, remoción inesperada, paquete protegido, `/etc/hostgrid/agent.json` o falta `--yes` sin TTY) | **Detenerse y preguntar al usuario.** Nunca pasar `--allow-removals`, `--allow-protected`, `--allow-managed-host` ni `--yes` sin autorización explícita. |

---

## 4. Controles de Seguridad y Frontera HostGrid Día 2 (`OPS-DEPLOY-GATE-01`)

### Endurecimiento DevSecOps
- **Cero Inyección de Shell:** `subprocess.run(..., shell=False)` más regex Debian estricta que bloquea flags `-` iniciales y metacaracteres.
- **Anti-SSRF Diferenciado:** `169.254.0.0/16` (IMDS nube) y `fe80::/10` (link-local IPv6) bloqueados siempre; `ppa add` / `repo add` exigen IPs globales públicas; direcciones RFC1918 permitidas únicamente en el descargador para mirrors LAN y proxies `apt-cacher-ng` (`split=1`).
- **Seguridad de Configuración y Rutas:** `/etc/myapt/config.toml` se abre con `O_NOFOLLOW` y se rechaza si es world-writable (`mode & 0o002 != 0`); los nombres de archivo de mirrors rechazan `/` y `..`.
- **Redacción de Credenciales (`SEC-06`):** Las credenciales de proxy (`http://user:pass@proxy:3142`) y cabeceras de autenticación se redactan en `stdout`, `stderr`, sobres JSON y logs rotados `0640`.
- **Seguridad No Interactiva en LXC:** Fija `DEBIAN_FRONTEND=noninteractive`, `NEEDRESTART_MODE=l`, `DPkg::Lock::Timeout=60` y falla rápido (`exit 6`) si `euid != 0`.

### Día 0/Día 1 (`myapt`, `MIT`) frente a Día 2 (`HostGrid`, `GPL-3.0-only`)

Cumpliendo cero acoplamiento de código entre zonas de licencia (`MIT` ↔ `GPL-3.0-only`):

| Punto de Contacto | `myapt` (`MIT` — Día 0 / Día 1) | `HostGrid` (`GPL-3.0-only` — Día 2) |
| :--- | :--- | :--- |
| **Repositorios DEB822** | Escribe `/etc/apt/sources.list.d/myapt-*.sources` con `Signed-By: /etc/apt/keyrings/myapt-*.asc` (`0644`), nunca `Trusted: yes`. | `hostgrid-agent` audita `.sources` y valida cumplimiento de keyrings firmados (`HasTrustedKeyring == true`, `HasUnsignedRepoDirective == false`). |
| **Guardrail Post-Enrolamiento** | Detecta `/etc/hostgrid/agent.json`: reporta `"hostgrid_enrolled": true`, **bloquea `upgrade`, `remove` y `autoremove` (`exit 6`)** con sugerencia hacia `propose_patch_plan` (o `--allow-managed-host` explícito), manteniendo permitidos `install` y los comandos de solo lectura. | Ejecuta `REPO_PRECHECK` → `DRY_RUN` + prefetch offline de rollback → `Maker-Checker` + Step-Up MFA → oleadas canario → rollback `Safe Mode`. |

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
```

Relacionado: [Visión General de `myapt`](index.md) · [Contratos Congelados (`myapt` ↔ `HostGrid`)](../integration/contracts.md) · [Parcheo Gobernado en HostGrid](../hostgrid/patching-and-governance.md) · [Laboratorios Ground-Truth (`myapt-lab`)](../development/laboratories.md).

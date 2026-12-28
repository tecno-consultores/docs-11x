# Seguridad, Recuperación ante Desastres (DR), Rollback `< 15s` y Drift Anti-SSRF

---

## 1. Custodia de Secretos (`SOPS + age`, Secretos CI Protegidos y Env `0600`)

- Los secretos declarativos en `<cliente>-ops` se cifran con `SOPS + age` (`ENC[AES256_GCM,...]`).
- Las llaves SSH de despliegue residen estrictamente en **secretos CI/Environment protegidos** (Variables Protegidas de GitLab o GitHub Actions Environments) confinados en el servidor destino por SSH **`ForceCommand` (`ops-11x-deploy-gate`)**, mientras las credenciales de runtime viven en archivos locales `0600` fuera de Git.
- Cero archivos `.env`, llaves privadas o tokens API en repositorios de aplicaciones o logs CI (`OPS-ZERO-CLEARTEXT-SECRETS-01`).

---

## 2. Compuerta SSH Forced-Command (`ops-11x-deploy-gate`)

Instalada mediante `ops-11x-target-host` (`/etc/ssh/sshd_config.d/90-ops-11x-deploy-gate.conf`):
- Confina `Match User ops-deploy` a `ForceCommand /usr/local/lib/ops-11x/deploy-gate` con `PermitUserRC no`, deshabilitando TTY, entorno de usuario, reenvío TCP/socket/agente/X11 y autenticación por contraseña (`AuthenticationMethods publickey`).
- **Modelo `sudoers` de Mínimo Privilegio (Sin Grupo `docker`):** `ops-deploy` nunca pertenece al grupo `docker`; las operaciones de contenedor se ejecutan exclusivamente vía `/etc/sudoers.d/90-ops-11x-deploy-gate` (`0440`) invocando `/usr/local/lib/ops-11x/deploy-gate-exec`.
- **3 Comandos Autorizados y Confinamiento Estricto:** Acepta **únicamente** `deploy <app> <sha256>`, `rollback <app> <sha256>` y Perfil C **`deploy-zstd <app> <sha256>`** (por `stdin` acotado a `OPS11X_MAX_ARCHIVE_BYTES`), verifica firmas fail-closed mediante `cosign verify-blob`, serializa conmutaciones con `flock` en `LOCK_DIR=/run/ops-11x`, impone allowlist de `compose-root` (`/srv:/opt:/etc/ops-11x`) y mantiene `--remove-orphans` estrictamente opt-in (`OPS11X_REMOVE_ORPHANS=1`).
- Rechaza metacaracteres shell, `..`, ancestros symlink, aplicaciones no registradas (`/etc/ops-11x/apps.d/<slug>.env`, con fallback `.conf`, aprovisionadas de forma idempotente con `ops-11x-host-init init-app`) o entradas `fleet.lock.json` sin certificar con **`exit 126`**, registrando cada decisión en `logger`/syslog y `/var/log/ops-11x/deploy-gate.jsonl` (`0660 root:ops-deploy`).

---

## 3. Cobertura PBS, Timer Restic Opcional, Simulacro DR PG17 y Rollback `< 15s`

- **Cobertura de Respaldos (`OPS-BACKUP-BEFORE-MUTATE-01`):**
  - **Proxmox On-Premise:** [`@sinfallas/mcp-proxmox-rest`](../proxmox-mcp/index.md) verifica la cobertura viva en **Proxmox Backup Server (PBS)** tras cada creación de guest (`proxmox_provision_guest` + `proxmox_audit_backup_coverage`).
  - **Restic Cifrado a Nivel Host:** `ops-11x-target-host` incluye un timer `systemd` opcional deshabilitado por defecto (`/usr/lib/systemd/system/ops-11x-restic-backup.timer` + `/usr/local/lib/ops-11x/ops-11x-restic-backup`) para volcados lógicos consistentes (`pg_dump -Fc` / `mysqldump --single-transaction`) enviados a almacenamiento Restic cifrado externo (`7d/4w/6m`).
- **Verificación DR Desechable PG17 (`scripts/run-dr-restore-drill.sh` + `engine/dr_restore.py`):**
  - Levanta PostgreSQL 17 no-root (`999:999`) serializado en red Docker `--internal` (0 `docker.sock`), vuelca, destruye origen, restaura en instancia limpia y verifica paridad SHA-256 de tablas y filas.
  - `engine/dr_restore.py` valida `ops-dr-report.schema.json` (`1.0.0`): `checksum_match == true`, `row_count_source == row_count_restored >= 1`, `container_destroyed == true`, `max_age_hours <= 168`, `max_rto_seconds <= 300` e higiene `SEC-06`.
- **Rollback `< 15s` y Compuerta Fail-Closed:** `engine/deploy_gate.py` impone **verificación Cosign *fail-closed*** siempre que exista `.cosign.bundle` sin `OPS11X_COSIGN_PUBLIC_KEY` o `OPS11X_COSIGN_CERT_IDENTITY` + `OPS11X_COSIGN_CERT_OIDC_ISSUER` (con validación de lista blanca de ejecutables `OPS11X_COSIGN_BIN` y `OPS11X_PYTHON_BIN`), establece **`OPS11X_REQUIRE_HMAC=true` por defecto** (incondicional en `production`), exige un recibo criptográfico verificable y fresco **`--dr-receipt`** en topologías stateful tanto en CLI como en MCP (`dr_receipt_path`, rechazando la auto-atestación con `--backup-verified` aislado), utiliza `--hmac-key-file` / `--fleet-hmac-key-file` (`0600`) y `--output` confinado (`O_NOFOLLOW`, `0o600`), y exige un digest `N-1` `sha256:<64-hex>` distinto retenido para que `runbook_gen.py` emita comandos `rollback <app> <n-1-digest>` escapados con `shlex.quote`.

---

## 4. Detección de Deriva Anti-SSRF y Verificación Post-Deploy (`audit_drift.py` y `verify_deploy.py`)

- **Detección de Drift (`ops-11x drift`):** Evalúa instantáneas `observed-state` offline por defecto (`allow_live_ro: false`). Las sondas HTTPS `HEAD` vivas opt-in (`timeout <= 5s`, `ssl.cert_time_to_seconds()` invariante al locale, validación de código HTTP y timeout DNS) fijan el socket TCP a una IP prevalidada (`_PinnedHTTPSConnection`), imponiendo solo HTTPS + allowlist de puertos (`80,443`, ampliable vía `OPS11X_DRIFT_ALLOW_PORTS`) y bloqueando credenciales en URL, loopback, link-local/metadatos cloud, ULA, multicast, IPv4 embebido en IPv6, NAT64 y rangos RFC1918/CGNAT no autorizados (`OPS11X_DRIFT_ALLOW_CIDRS`). Emite SARIF 2.1.0 redactado (`SEC-06`) en **10 reglas de drift** (`OPS-DRIFT-TLS`, `HSTS`, `XCTO`, `XFO`, `REFERRER`, `PERMS`, `CSP`, `SERVER`, `TOFU`, `ANSIBLE`).
- **Verificación Post-Deploy (`ops-11x verify-deploy` / `verify_live_deployment`):** Verificador estrictamente de solo lectura que reutiliza el mismo transporte HTTPS Anti-SSRF fijado por IP (`allow_live_ro: false` por defecto) para comprobar salud de contenedores, digest activo `@sha256:` + digest `N-1` retenido, HTTP/HTTPS `200` + TLS + cabeceras OWASP OSHP, cero puertos de bases de datos expuestos (`0.0.0.0`/`::`) y recibos PBS/Restic — devolviendo `--json` compacto y un resumen Markdown de cierre listo para ticket (`--markdown-out`).

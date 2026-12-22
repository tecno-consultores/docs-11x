# Seguridad, Recuperación ante Desastres (DR), Rollback `< 15s` y Drift Anti-SSRF

---

## 1. Custodia de Secretos (`SOPS + age` y Semaphore Vault)

- Los secretos declarativos en `<cliente>-ops` se cifran con `SOPS + age` (`ENC[AES256_GCM,...]`).
- Las llaves SSH de despliegue y llaves privadas SOPS residen **exclusivamente dentro de Semaphore Vault** (inyectadas temporalmente en `/run/semaphore-sops/*` con `mode: "0400"` y `no_log: true`) o tras custodia SSH forced-command.
- Cero archivos `.env`, llaves privadas o tokens API en repositorios de aplicaciones o logs CI (`OPS-ZERO-CLEARTEXT-SECRETS-01`).

---

## 2. Compuerta SSH Forced-Command (`ops-11x-deploy-gate`)

Instalada mediante `packaging/deb-payloads/ops-11x-target-host/` (`/etc/ssh/sshd_config.d/90-ops-11x-deploy-gate.conf`):
- Confina `Match User ops-deploy` a `ForceCommand /usr/local/lib/ops-11x/deploy-gate`, deshabilitando TTY, entorno de usuario, reenvío TCP/socket/agente/X11 y autenticación por contraseña (`AuthenticationMethods publickey`).
- **Gramática Estricta y Confinamiento (`v1.1.0`):** Acepta **únicamente** `^(deploy|rollback) ([a-z0-9][a-z0-9-]{0,62}) (sha256:[a-f0-9]{64})$`, serializa conmutaciones con `flock` (`util-linux`), impone una allowlist de `compose-root` (`/srv:/opt:/etc/ops-11x`) y mantiene `--remove-orphans` estrictamente opt-in (`OPS11X_REMOVE_ORPHANS=1`).
- Rechaza metacaracteres shell, `..`, ancestros symlink, aplicaciones no registradas (`/etc/ops-11x/apps.d/<app>.conf`) o entradas `fleet.lock.json` sin certificar con **`exit 126`**, registrando cada decisión en `/var/log/ops-11x/deploy-gate.jsonl` (`0660 root:ops-deploy` dentro de `/var/log/ops-11x` propiedad `root:ops-deploy`).

---

## 3. Respaldos Restic, Simulacro DR PG17 y Rollback Determinista `< 15s`

- **Respaldo Pre-Despliegue (`OPS-BACKUP-BEFORE-MUTATE-01`):** `restic-pre-deploy.sh` genera un volcado lógico consistente (`pg_dump -Fc` o `mysqldump --single-transaction`) hacia almacenamiento Restic cifrado externo (`7d/4w/6m`) antes de cualquier mutación stateful.
- **Verificación DR Desechable PG17 (`scripts/run-dr-restore-drill.sh` + `engine/dr_restore.py`):**
  - Levanta PostgreSQL 17 no-root (`999:999`) serializado en red Docker `--internal` (0 `docker.sock`), vuelca, destruye origen, restaura en instancia limpia y verifica paridad SHA-256 de tablas y filas.
  - `engine/dr_restore.py` valida `ops-dr-report.schema.json` (`1.0.0`): `checksum_match == true`, `row_count_source == row_count_restored >= 1`, `container_destroyed == true`, `max_age_hours <= 168`, `max_rto_seconds <= 300` e higiene `SEC-06`.
- **Rollback `< 15s` y Compuerta Fail-Closed (`v1.1.2`):** `engine/deploy_gate.py` impone **verificación Cosign *fail-closed*** siempre que exista `.cosign.bundle` sin `OPS11X_COSIGN_PUBLIC_KEY` o `OPS11X_COSIGN_CERT_IDENTITY` + `OPS11X_COSIGN_CERT_OIDC_ISSUER` (con validación de lista blanca de ejecutables `OPS11X_COSIGN_BIN` y `OPS11X_PYTHON_BIN`), establece **`OPS11X_REQUIRE_HMAC=true` por defecto** (incondicional en `production`), exige un recibo criptográfico verificable y fresco **`--dr-receipt`** en topologías stateful tanto en CLI como en MCP (`dr_receipt_path`, rechazando la auto-atestación con `--backup-verified` aislado), utiliza `--hmac-key-file` / `--fleet-hmac-key-file` (`0600`) y `--output` confinado (`O_NOFOLLOW`, `0o600`), y exige un digest `N-1` `sha256:<64-hex>` distinto retenido para que `runbook_gen.py` emita comandos `rollback <app> <n-1-digest>` escapados con `shlex.quote`.

---

## 4. Detección de Deriva Anti-SSRF (`engine/audit_drift.py` + `engine/_drift_ssrf.py`)

- Evalúa instantáneas `observed-state` offline por defecto (`allow_live_ro: false`).
- Las sondas HTTPS `HEAD` vivas opt-in (`timeout <= 5s`) fijan el socket TCP a una IP prevalidada (`_PinnedHTTPSConnection`), evitando TOCTOU por DNS rebinding:
  - Solo HTTPS con allowlist estricta de puertos (por defecto `80,443`, ampliable vía `OPS11X_DRIFT_ALLOW_PORTS`); rechaza credenciales en URL, loopback (`127.0.0.0/8`, `::1`), link-local/metadatos cloud (`169.254.0.0/16`, `100.100.100.200/32`, `metadata.google.internal`), ULA (`fc00::/7`), multicast, IPv4 embebido en IPv6 y prefijos NAT64 / `::/96`.
  - Deniega por defecto RFC1918 y CGNAT `100.64.0.0/10` salvo lista explícita en `OPS11X_DRIFT_ALLOW_CIDRS` (bloquea `/0`) o IPs `/32`/`/128` declaradas en `client-topology.yaml`.
- Emite SARIF 2.1.0 redactado (`SEC-06`) en **10 reglas de drift:** `OPS-DRIFT-TLS` (TLS < 1.2 o cert `< 14d`), `HSTS`, `XCTO`, `XFO`, `REFERRER`, `PERMS`, `CSP`, `SERVER`, `TOFU` y `ANSIBLE`. *(Nota: el script huérfano `scripts/audit-edge.sh` fue eliminado en `v1.1.0`; la verificación de cabeceras TLS/OSHP queda consolidada en `ops-11x drift`.)*

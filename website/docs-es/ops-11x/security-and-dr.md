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
- **Gramática Estricta:** Acepta **únicamente** `^(deploy|rollback) ([a-z0-9][a-z0-9-]{0,62}) (sha256:[a-f0-9]{64})$`.
- Rechaza metacaracteres shell, `..`, symlinks, aplicaciones no registradas (`/etc/ops-11x/apps.d/<app>.conf`) o entradas `fleet.lock.json` sin certificar con **`exit 126`**, registrando cada decisión en `/var/log/ops-11x/deploy-gate.jsonl`.

---

## 3. Respaldos Restic, Simulacro DR PG17 y Rollback Determinista `< 15s`

- **Respaldo Pre-Despliegue (`OPS-BACKUP-BEFORE-MUTATE-01`):** `restic-pre-deploy.sh` genera un volcado lógico consistente (`pg_dump -Fc` o `mysqldump --single-transaction`) hacia almacenamiento Restic cifrado externo (`7d/4w/6m`) antes de cualquier mutación stateful.
- **Verificación DR Desechable PG17 (`scripts/run-dr-restore-drill.sh` + `engine/dr_restore.py`):**
  - Levanta PostgreSQL 17 no-root (`999:999`) serializado en red Docker `--internal` (0 `docker.sock`), vuelca, destruye origen, restaura en instancia limpia y verifica paridad SHA-256 de tablas y filas.
  - `engine/dr_restore.py` valida `ops-dr-report.schema.json` (`1.0.0`): `checksum_match == true`, `row_count_source == row_count_restored >= 1`, `container_destroyed == true`, `max_age_hours <= 168`, `max_rto_seconds <= 300` e higiene `SEC-06`.
- **Rollback `< 15s`:** `evaluate_deploy_gate` exige un digest `N-1` `sha256:<64-hex>` distinto retenido en topologías stateful; `runbook_gen.py` emite comandos `rollback <app> <n-1-digest>` escapados con `shlex.quote`.

---

## 4. Detección de Deriva Anti-SSRF y Auditoría de Caché Edge

### Deriva Offline y Viva (`engine/audit_drift.py` + `engine/_drift_ssrf.py`)
- Evalúa instantáneas `observed-state` offline por defecto (`allow_live_ro: false`).
- Las sondas HTTPS `HEAD` vivas opt-in (`timeout <= 5s`) fijan el socket TCP a una IP prevalidada (`_PinnedHTTPSConnection`), evitando TOCTOU por DNS rebinding:
  - Solo HTTPS; rechaza credenciales en URL, loopback (`127.0.0.0/8`, `::1`), link-local/metadatos cloud (`169.254.0.0/16`, `100.100.100.200/32`, `metadata.google.internal`), ULA (`fc00::/7`), multicast e IPv4 embebido en IPv6.
  - Deniega por defecto RFC1918 y CGNAT `100.64.0.0/10` salvo lista explícita en `OPS11X_DRIFT_ALLOW_CIDRS` (bloquea `/0`) o IPs `/32`/`/128` declaradas en `client-topology.yaml`.
- Emite SARIF 2.1.0 redactado (`SEC-06`) en **10 reglas de drift:** `OPS-DRIFT-TLS` (TLS < 1.2 o cert `< 14d`), `HSTS`, `XCTO`, `XFO`, `REFERRER`, `PERMS`, `CSP`, `SERVER`, `TOFU` y `ANSIBLE`.

### Auditoría Edge/CDN Post-Despliegue (`scripts/audit-edge.sh`, `UI-11X-03`)
Verifica `GET /` HTTP `200` sin `max-age` público obsoleto, cabeceras OSHP, scripts módulo retornando HTTP `200` + MIME JS (nunca `text/html`), sonda de recurso inexistente devolviendo estrictamente HTTP `404` (anti-envenenamiento SPA) y purga opt-in `--purge-cloudflare-cache` leyendo `CLOUDFLARE_API_TOKEN` solo desde entorno (`curl -K -`, nunca en argv).

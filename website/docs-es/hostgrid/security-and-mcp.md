# Seguridad, DISA STIG V6R5, SIEM y `hostgrid-mcp` (`10` Tools)

HostGrid está endurecido para entornos regulados y *air-gapped*, combinando controles de autenticación DISA STIG V6R5, inmutabilidad WORM aplicada por PostgreSQL, telemetría dual Syslog RFC 5424/5425 y un servidor MCP regido por RBAC.

---

## 1. Controles DISA STIG V6R5 y Arranque Fail-Fast en Producción

- **Autenticación y Bloqueo:** Contraseñas mínimas de `>= 15` caracteres, verificación Argon2id en tiempo constante con historial de reutilización (`HOSTGRID_PASSWORD_HISTORY_DEPTH=5`), bloqueo automático tras `3` intentos fallidos (`15` minutos, HTTP `423 Locked`) y auditoría `AU-2` de eventos de fallo.
- **Ciclo de Vida de Sesiones:** Tokens JWT de `15` minutos con TTL absoluto de sesión (`sat`), renovación deslizante (`POST /api/v1/auth/refresh`), revocación JTI en servidor segura ante colisiones mediante savepoint (`begin_nested`, `_try_insert_revoked_jti` en `auth_service.py` devolviendo `{200, 401}` en carreras concurrentes de `/auth/refresh` y `200`/`401` idempotente sin `500` en `/auth/logout` concurrente), incremento de `token_version` al cambiar/restablecer contraseña, purga total de almacenamiento en `logout()` y cierre automático por inactividad de **`10` minutos para roles privilegiados (`admin`/`approver`)** / `15` minutos estándar.
- **MFA TOTP Offline y Step-Up MFA:** TOTP RFC 6238 en 2 pasos con protección anti-replay (`mfa_last_totp_step`), código QR SVG offline (`QrCodeSvg.tsx` posicionando patrones de alineación antes de los de temporización conforme a ISO/IEC 18004 V7–V10 modo byte UTF-8, cero llamadas externas), `8` códigos de recuperación de un solo uso (regenerables en `/api/v1/auth/mfa/recovery-codes/regenerate`) y **Step-Up MFA** obligatorio (`X-HostGrid-StepUp-Code`) para aprobaciones/ejecución de parches y rotación Vault.
- **Arranque Fail-Fast, Anti-Spoofing Proxy y SSRF:** Con `HOSTGRID_ENV=production`, el servidor aborta si detecta SQLite, ausencia de `HOSTGRID_VAULT_KEYRING_JSON` o `HOSTGRID_AUDIT_HMAC_KEY` (`>= 32` car.), o `HOSTGRID_UVICORN_WORKERS > 1` con `HOSTGRID_RATE_LIMIT_BACKEND=memory`. El *rate limiting* resuelve `XFF` *rightmost trusted-hop* (`HOSTGRID_TRUSTED_PROXY_CIDRS`), ignora `X-Forwarded-Proto` si `trust_proxy_headers=False` y el egreso de webhooks (`alerts_service.py`) aplica `not addr.is_global` (bloqueando NAT64 RFC 6052 `64:ff9b::/96`, desenvolviendo IPv4-mapped IPv6 y bloqueando destinos multicast/reservados/sin especificar/link-local/loopback/privados/CGNAT/metadatos cloud), limpia FQDNs con punto final (`rstrip(".")`) y aplica IDNA Punycode `ascii_host` de forma consistente en `getaddrinfo`, cabecera `Host` y TLS SNI. FastAPI y Nginx emiten cabeceras OWASP OSHP, aplican límites configurables de tasa auth (`HOSTGRID_NGINX_AUTH_RATE_PER_MIN`, `HOSTGRID_NGINX_AUTH_BURST`) + validación estricta de puerto upstream `1..65535` y restringen el proxy upstream a `proxy_ssl_protocols TLSv1.3;`.

---

## 2. Criptografía, Inmutabilidad WORM y Cadena de Suministro

| Control | Evidencia de Implementación |
| :--- | :--- |
| **Bitácora WORM en PostgreSQL (HMAC)** | La migración `0006` instala el trigger `trg_audit_logs_worm_immutable` (`BEFORE UPDATE OR DELETE` en `audit_logs`); el runtime usa el rol `hostgrid_app` (`NOSUPERUSER NOBYPASSRLS`), vacía el trabajo ORM pendiente en `worm.py` antes de adquirir `pg_advisory_xact_lock(hashtext('hostgrid_worm_audit'))` con `FOR NO KEY UPDATE` en filas padre, encadena cada asiento con **HMAC-SHA256** (`HOSTGRID_AUDIT_HMAC_KEY`) y verifica integridad con `verify_worm_audit` y `scripts/restore-postgres.sh` real en PG17 (`ROLE_GRANTS_SQL` separado de `WORM_VERIFY_SQL`). |
| **Keyring Vault AES-256-GCM** | `VaultCryptoEnvelope` cifra secretos de webhooks y credenciales sensibles con claves versionadas (`kid`), enlace AAD, ceroización de buffers en memoria (`ephemeral_secret_buffer`) y rotación en vivo vía `/api/v1/vault/rotate-secrets` (pre-bloqueando de forma determinista `User` y `AlertWebhook` con `ORDER BY id FOR NO KEY UPDATE` en `vault_service.py` antes de `require_step_up_mfa` para eliminar deadlocks AB-BA en PG17). |
| **Integridad `.bundle` Air-Gapped** | Soporta firmas asimétricas Ed25519 y derivación **HKDF-SHA256** para HMAC por host (`salt=hostgrid-bundle-hmac-v1`). |
| **Herramientas Portables y Parsers** | `POST /api/v1/bundles/register` permite `operator+` para bundles nuevos pero exige `admin` (`403 Forbidden` + evento WORM `AU-2` antes de escribir en disco/BD) para sobrescribir o reactivar un `(tool_name, version, arch)` existente. Los tarballs de Lynis imponen verificación **Ed25519 *fail-closed*** (`HOSTGRID_TOOL_BUNDLE_PUBKEY_B64`), sumas SHA-256 y tope anti-tar-bomb en streaming (`MAX_TAR_MEMBERS=2000` + techo de bytes descomprimidos) con timeout sincronizado de `180s` en subida/proxy antes de ejecutarse en `/opt/hostgrid/tools/`. El parser offline OVAL XML usa `defusedxml` (anti-XXE). |
| **SBOM CycloneDX 1.5 e Imágenes Base** | `make sbom` genera SBOM CycloneDX 1.5 exactos desde lockfiles congelados (`uv.lock`, `package-lock.json`, `go.mod`, con firma Ed25519 opcional; `hostgrid-sbom.cdx.json` + `SHA256SUMS` publicados en [GitHub Releases](https://github.com/tecno-consultores/HostGrid/releases/latest)). Las imágenes Alpine multi-arch (`Go`, `Python`, `Nginx` + `apk upgrade --no-cache`) reportan `0 HIGH/CRITICAL` en Trivy OCI y cero montajes `/var/run/docker.sock`. |

---

## 3. Logging Dual y SIEM Post-Commit (RFC 5424 / RFC 5425)

1. **Logging de Contenedores:** `deploy/docker-compose.yml` usa rotación `json-file` (`10m × 5`) por defecto para arrancar sin colector Syslog local. El overlay `deploy/docker-compose.syslog.yml` habilita reenvío real RFC 5424 (`driver: syslog`, `syslog-format: rfc5424`, `tag: hostgrid/{{.Name}}`).
2. **Sink SIEM Post-Commit (`HOSTGRID_SYSLOG_SIEM_URL`):** `append_audit_log` se engancha al evento `after_commit` de SQLAlchemy con vaciado asíncrono no bloqueante (`threading.Condition` en `syslog_sink.py`) para enviar asientos WORM **únicamente tras `COMMIT` confirmado en PostgreSQL** (descartando rollbacks). Soporta `udp://`, `tcp://` y **TLS 1.3 RFC 5425 *octet-counted*** (`tls://host:port` + `HOSTGRID_SYSLOG_CA_CERT`).
3. **Métricas de Observabilidad:** Expone telemetría Prometheus `0.0.4` en `/metrics` (protegido por token) y `/api/v1/ops/metrics` (`viewer+`), incluyendo `hostgrid_syslog_dropped_total` y gauges de colas outbox/jobs agregados entre workers mediante `HOSTGRID_METRICS_MULTIPROC_DIR`.

---

## 4. `hostgrid-mcp` (`10` Tools — JSON-RPC 2.0 sobre RBAC)

HostGrid integra un **servidor MCP autenticado** (`serverInfo: hostgrid-mcp`, `GPL-3.0-only`) conectado directamente a los servicios de dominio (`server/app/mcp/tools.py`).

### Transportes y Autenticación

- **Transporte HTTP:** `POST /api/v1/mcp` con cabecera `Authorization: Bearer <HOSTGRID_JWT>`.
- **Transporte Stdio:** `python3 -m app.mcp --stdio` (dentro de `server/` o vía `docker compose exec -i -T server python3 -m app.mcp --stdio`) con `HOSTGRID_MCP_TOKEN=<HOSTGRID_JWT>` (hereda `HOSTGRID_DATABASE_URL` dentro del contenedor o lo recibe por variable de entorno). Implementa la guardia anti-bloqueo `QA-CLI-TTY-01` (si se invoca sin `--stdio` en TTY interactiva, imprime la ayuda y sale con código `0`).

### Inventario Completo de Herramientas (`9` Solo Lectura + `1` Propuesta Gobernada)

| # | Herramienta | Modo | RBAC Requerido | Propósito |
| :-: | :--- | :---: | :--- | :--- |
| 1 | `list_hosts` | RO | `viewer+` | Lista hosts Linux monitoreados filtrando por SO, estado EOL, modo de conectividad y estado de repositorios. |
| 2 | `get_host_detail` | RO | `viewer+` | Obtiene metadatos de hardware/SO, salida del Capability Probe y resumen del último snapshot. |
| 3 | `get_snapshot_drift` | RO | `viewer+` | Calcula hallazgos nuevos, resueltos y persistentes (deriva) para un snapshot. |
| 4 | `list_snapshot_findings` | RO | `viewer+` | Lista hallazgos de seguridad normalizados con filtros de severidad y categoría. |
| 5 | `search_cves` | RO | `viewer+` | Búsqueda inversa de hosts afectados en la flota por identificador CVE o paquete. |
| 6 | `export_host_report` | RO | `viewer+` | Exporta el último reporte de postura del host en `json`, `sarif`, `markdown` o `html`. |
| 7 | `list_eol_catalog` | RO | `viewer+` | Consulta entradas del catálogo offline de fin de vida (EOL) de distribuciones Linux. |
| 8 | `verify_worm_audit` | RO | `viewer+` | Verifica la integridad completa de la cadena de hashes SHA-256 en la tabla WORM `audit_logs`. |
| 9 | `list_patch_plans` | RO | `viewer+` | Lista planes de parcheo gobernado y su estado actual en la máquina de estados. |
| 10 | `propose_patch_plan` | **Mut (Borrador)** | **`operator` / `admin`** | Crea un borrador gobernado de `PatchPlan` (`canary_percent`, `max_wave_percent`, `safe_mode_enabled`, `max_failed_hosts`, `idempotency_key`). |

!!! warning "Alineación con `OPS-DEPLOY-GATE-01` — Los Agentes IA Nunca Ejecutan Parches en Vivo"
    `propose_patch_plan` **únicamente** puede crear un borrador de plan. Aplicar paquetes en servidores Linux reales siempre exige: (1) `REPO_PRECHECK` + `Dry-Run` completados con prefetch offline de rollback, (2) aprobación humana `Maker-Checker` (`approver != creator`) con **Step-Up MFA** en vivo y (3) un agente en el host ejecutándose explícitamente con `--allow-mutation`.

Siguiente: [Inicio Rápido y Despliegue HA](quickstart-and-deployment.md) · [Catálogo MCP (`177` Herramientas)](../mcp/index.md) · [Mapa del Ecosistema y `mcp_config.json`](../integration/ecosystem-map-and-setup.md).

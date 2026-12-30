# Arquitectura y Topologías de Despliegue de HostGrid

HostGrid separa la recolección en nodos, el transporte DMZ, el estado relacional, la ejecución asíncrona y la interfaz operativa en **5 capas del monorepo**, complementadas con empaquetado firmado y overlays de despliegue endurecidos.

---

## 1. Arquitectura del Monorepo (`5` Capas Principales)

| Directorio | Stack / Runtime | Responsabilidad |
| :--- | :--- | :--- |
| **`agent/`** | Go `1.27` estático (`CGO_ENABLED=0`) para `amd64`, `arm64`, `386` (compatible buildd Go `1.22` en Launchpad PPA) | Agente sin dependencias: Capability Probe, colectores de SBOM (incl. `apt-mark hold` / `Status: hold ok installed`), red (limpieza de `%zone` IPv6 antes de corchetes), sysctl/servicios/repos (incluido DEB822 `.sources`), ejecutor aislado Ed25519 de Lynis, exportador *air-gapped* `.bundle`, daemon pull de `patch-jobs` (corte por `ctx.Err()`, caché DNF5 `var/cache/libdnf5`, lista negra de scripts destructivos SysVinit, rechazo estricto de argumentos posicionales CLI) y ejecutor de rollback Safe Mode. |
| **`relay/`** | Go `1.27` estático (`CGO_ENABLED=0`) para `amd64`, `arm64` (compatible buildd Go `1.22` en Launchpad PPA) | Proxy inverso DMZ endurecido (`hostgrid-relay`) con TLS 1.3/mTLS *fail-closed*, lista blanca estricta de rutas del protocolo de agente, caché en disco por streaming (`http.ServeContent`, `singleflight`, flags duales fail-closed de cuota LRU `--max-cache-bytes`/`HOSTGRID_RELAY_MAX_CACHE_BYTES` `536870912` y `--max-cache-mb`/`HOSTGRID_RELAY_MAX_CACHE_MB` `512` rechazando valores `<= 0` o conflictivos, `?arch=`, `AuthCacheTTL=30s`), rechazo estricto de argumentos posicionales CLI y **cero claves privadas Ed25519**. |
| **`agentless/`** | POSIX `/bin/sh` estricto (`collect_posix.sh`) | Colector sin binarios verificado en BusyBox `ash` para kernels *legacy* (`2.6.x`), BusyBox, BSD y Solaris — `json_escape` portable en `awk` (`mawk`/`nawk`/`gawk`/`busybox awk`), parseo BSD IPv6 `netstat -an` con puerto por punto (`::1.22`), parseo INI por estrofa de `.repo` y detección de `apt-mark hold`; ingesta vía `POST /api/v1/snapshots/import-agentless` (`AgentlessIngestRequest.environment = None` por defecto para preservar entornos editados por operadores). |
| **`server/`** | Python `3.12+`, FastAPI, SQLAlchemy 2.0, PostgreSQL 17 | Control Plane central: **9 migraciones Alembic (`0001..0009`)** con **paridad ORM `22/22` tablas** y **`73/73` endpoints**, contenedor init `db-migrate` + rol runtime `hostgrid_app` (`NOSUPERUSER NOBYPASSRLS`), motor CVE offline acíclico (`cve/ecosystems.py`, OSV JSON, Trivy JSON, OVAL XML vía `defusedxml`), catálogo EOL offline (deduplicación *last-wins* en lotes en `eol/service.py`; cambios de entorno en `PATCH /hosts/{id}` disparan `include_eol=True` + recálculo de *drift*), máquina de estados de parcheo, `hostgrid-mcp` (`10` tools), trigger WORM con HMAC libre de deadlocks y 4 exportadores (`json`, `sarif`, `markdown`, `html`). |
| **`web/`** | React 18 + TypeScript + Vite + Tailwind tras Nginx `1.30.9` Alpine | Consola de operaciones (`tmpfs /tmp:size=96M`, `client_max_body_size 55m` + timeout sincronizado de `180s` en subida/proxy soportando cargas `.bundle` de 50 MB, límites configurables de tasa auth `HOSTGRID_NGINX_AUTH_RATE_PER_MIN` / `HOSTGRID_NGINX_AUTH_BURST`, validación estricta de puerto upstream `1..65535`), **7 vistas paginadas** (`/`, `/hosts/:hostId`, `/cves`, `/import`, `/governance`, `/telemetry`, `/operations`), `AbortSignal` en `getPatchPlan`, conteos por oleada en `PatchPlanQueue`, recorte Página 1 `HOST_SELECTOR_LIMIT` en `CreatePatchPlanForm`, QR offline ISO/IEC 18004 V7–V10 (`QrCodeSvg.tsx`), **`0` violaciones `@axe-core/playwright` WCAG 2.2 AA** (Login, las 7 rutas, pestañas `/hosts/:hostId`, `.hg-skip-link` `#0369a1` 5.71:1, `<details>` abiertos, `<pre>` desplazables con `tabIndex={0}`, contraste `text-slate-400`/`placeholder-slate-400`, modales nativos `<dialog>` y objetivos táctiles `44px`) y cierre automático por inactividad de `10m` en roles privilegiados (`admin`/`approver`) / `15m` estándar. |

Directorios de soporte:
- **`tools-packaging/`:** `build_lynis_bundle.sh` empaqueta tarballs portables minimalistas de Lynis con manifiesto JSON canónico y firma Ed25519 en Base64.
- **`deploy/`:** `docker-compose.yml` endurecido (`--profile worker`, `--profile relay`), `docker-compose.syslog.yml` (RFC 5424), `generate-pki.sh`, `install-host.sh` (`systemd` + `SysVinit`) y reglas `logrotate`.

---

## 2. Las 4 Topologías de Despliegue Soportadas

```text
  [1] LAN Directo (TLS 1.3 / mTLS)           [2] DMZ / Subred Cerrada (Relay mTLS)
  Host Linux (hostgrid-agent) ──TLS 1.3──▶   Host Linux ──mTLS──▶ hostgrid-relay ──mTLS──▶ Control Plane
  (pull saliente, 0 puertos abiertos)                             (allow-list + caché LRU,  (FastAPI + PG17
                                                                   0 claves priv. Ed25519)   + Web + Worker)

  [3] Transferencia Air-Gapped (.bundle)     [4] Legacy Extremo (Agentless POSIX)
  Host ──scan --offline-export──▶ .bundle    Legacy/BSD/2.6 ──collect_posix.sh──▶ host.json
  (Ed25519 o HKDF-SHA256 HMAC, <=50 MB)      ──POST /api/v1/snapshots/import-agentless──▶ Control Plane
  ──Web /import o API──▶ Control Plane
```

1. **LAN Directo TLS 1.3:** Los agentes se enrolan con tokens de un solo uso (`hg_enroll_*`), persisten credenciales `0600` en `/etc/hostgrid/agent.json` y consultan al servidor sobre TLS 1.3 saliente (con soporte opcional de proxy HTTP CONNECT `--proxy` / `HTTPS_PROXY`).
2. **Relay DMZ mTLS (`hostgrid-relay`):** Exige TLS 1.3 entrante *fail-closed* (`--allow-insecure-http` restringido exclusivamente a loopback), reenvía solo endpoints permitidos del protocolo de agentes y cachea bundles firmados en disco con deduplicación `singleflight` y desambiguación `?arch=noarch|amd64|arm64|386`.
3. **Air-Gapped `.bundle`:** `hostgrid-agent scan --offline-export` genera un archivo `.bundle` firmado (`tar.gz` con `manifest.json` y `manifest.sig` usando Ed25519 o HKDF-SHA256 HMAC, hasta 50 MB mediante Nginx `tmpfs /tmp:size=96M`) que se importa offline desde `/import` o por API REST.
4. **Agentless POSIX Legacy:** `ssh -T root@legacy-host < agentless/collect_posix.sh > host.json` recopila postura sin instalar ningún binario Go e ingesta mediante `POST /api/v1/snapshots/import-agentless`.

---

## 3. Alta Disponibilidad Día 2 en PostgreSQL 17 y Escala Multi-Worker (`0001..0009`)

HostGrid soporta múltiples workers en alta disponibilidad **íntegramente sobre PostgreSQL 17 sin añadir Redis ni KeyDB**:

| Capacidad | Migración / Mecanismo | Comportamiento Operativo |
| :--- | :--- | :--- |
| **Esquema, Índices y Paridad ORM** | Alembic `0001`–`0009` (`22/22` tablas, `73/73` endpoints) | Paridad total entre `server/app/db/models.py` y PostgreSQL 17 (`0009_v032_indexes_and_cleanup` elimina el índice CVE redundante manteniendo `uq_cve_eco_pkg_id` y añade 3 índices operativos en `rate_limit_hits`, `webhook_outbox` y `background_jobs`). |
| **Rate Limiter Compartido y Guardia Proxy** | `0008_v030_pg_rate_limit` (`UNLOGGED`) | `PostgresRateLimiter` serializa ventanas deslizantes por bucket vía `pg_advisory_xact_lock` sin sobrecarga WAL (`HOSTGRID_RATE_LIMIT_BACKEND=memory\|postgres`), falla *fail-fast* si `HOSTGRID_UVICORN_WORKERS > 1` usa `memory` y resuelve IP cliente mediante `XFF` *rightmost trusted-hop* (`HOSTGRID_TRUSTED_PROXY_CIDRS`). |
| **Separación de Privilegios PG17 y Restore** | `db-migrate` + `role_bootstrap.py` + `scripts/restore-postgres.sh` | El contenedor *one-shot* `db-migrate` ejecuta Alembic `0001..0009` y aprovisiona el rol mínimo `hostgrid_app` (`NOSUPERUSER NOBYPASSRLS`) usado en runtime por `server` y `worker`; `scripts/restore-postgres.sh` separa `ROLE_GRANTS_SQL` (`psql -q -c`) de `WORM_VERIFY_SQL` (`psql -qtAc`), verificado por ida y vuelta real PG17 `backup-postgres.sh` → `restore-postgres.sh` en `scripts/test-postgres.sh`. |
| **WORM sin Deadlocks y Outbox Transaccional** | `0007` + `worm.py` + `vault_service.py` + `webhook_outbox` | `worm.py` vacía el trabajo ORM pendiente antes de `pg_advisory_xact_lock(hashtext('hostgrid_worm_audit'))` con `FOR NO KEY UPDATE` en filas padre y `vault_service.py` pre-bloquea `User`/`AlertWebhook` (`ORDER BY id FOR NO KEY UPDATE`) antes de `require_step_up_mfa` eliminando deadlocks AB-BA en PG17; `webhook_outbox` usa un *lease* atómico de `120s` (`FOR UPDATE SKIP LOCKED`, `in_progress`/`skipped_ssrf`) evitando entregas duplicadas y sin retener transacciones BD durante E/S HTTP saliente (`5s → 30s → 2m → 10m → 30m → dead_letter`). |
| **Cola de Trabajos Asíncronos** | `0007` + `0009` + `python3 -m app.worker` | `POST /api/v1/cves/rescan-fleet?async_mode=true` devuelve `202 Accepted` y procesa lotes de 20 hosts sin N+1 (`GET /api/v1/ops/jobs*`), refresca el latido `job.locked_at` durante actualizaciones de progreso (limpiándolo al completar), coopera con una ventana de gracia de cierre `5.0s` que devuelve trabajos cancelados a `"pending"` y ejecuta `ops.retention_prune`. |
| **Coordinación Multi-Worker** | `pg_advisory_lock` + `--profile worker` | `server/alembic/env.py` serializa migraciones bajo `pg_advisory_lock(hashtext('hostgrid_alembic_migrate'))`; con `HOSTGRID_UVICORN_WORKERS > 1` se desactiva el worker embebido para delegar en `--profile worker` y Prometheus agrega contadores atómicamente mediante `HOSTGRID_METRICS_MULTIPROC_DIR`. |
| **Retención por Lotes** | `POST /api/v1/ops/maintenance/prune` | Soporta `?dry_run=true\|false`, depura snapshots antiguos, `alert_deliveries` e `idempotency_records` preservando siempre `HOSTGRID_MIN_SNAPSHOTS_PER_HOST >= 5` por host gracias al índice compuesto `ix_snapshots_host_ingested_at`. |
| **Prueba de Carga de Flota** | `make qa-perf-fleet` (`k6-fleet`) | Enrola `20` agentes concurrentes enviando *heartbeats* y snapshots de `250` paquetes contra `2` workers Uvicorn con `HOSTGRID_RATE_LIMIT_BACKEND=postgres`, verificando integridad WORM al concluir. |

---

## 4. Federación con el Ecosistema (Cero Acoplamiento)

- **Proxmox MCP → HostGrid:** [`@sinfallas/mcp-proxmox-rest`](../proxmox-mcp/deployment-and-semaphore.md) exporta el **Bundle de Federación Ops/HostGrid v1** local `0600` (`<target>.federation.json` + `.sha256`) correlacionando FQDNs de hipervisores Proxmox VE con el inventario de parcheo Linux de HostGrid.
- **HostGrid → QA-11X Hub / Ops-11X:** HostGrid exporta reportes **SARIF 2.1.0** por servidor (`GET /api/v1/reports/hosts/{host_id}?format=sarif` o la herramienta MCP `export_host_report`) ingeribles en [`qa-11x-hub`](../qa-11x/repos/qa-11x-hub.md) y [`ops-11x`](../ops-11x/index.md) sin compartir credenciales.

Siguiente: [Parcheo Gobernado y RBAC](patching-and-governance.md) · [Seguridad, DISA STIG y MCP (10)](security-and-mcp.md).

# HostGrid (`v0.3.0`) — Plano de Control Día 2 para Flotas Linux

- **Repositorio:** [`tecno-consultores/HostGrid`](https://github.com/tecno-consultores/HostGrid) (`tag v0.3.0 @ 4acdbcb`, imágenes base endurecidas en `main @ bbc1296`) · **Portal de Producto:** [ops-11x.tecnoconsultores.net/es/hostgrid](https://ops-11x.tecnoconsultores.net/es/hostgrid)
- **Canales Publicados:** Docker Hub multi-arquitectura (`linux/amd64`, `linux/arm64`) [`sinfallas/hostgrid-server:0.3.0`](https://hub.docker.com/r/sinfallas/hostgrid-server) · [`sinfallas/hostgrid-web:0.3.0`](https://hub.docker.com/r/sinfallas/hostgrid-web) · [`sinfallas/hostgrid-relay:0.3.0`](https://hub.docker.com/r/sinfallas/hostgrid-relay) · Paquetes nativos `.deb`/`.rpm` + binarios estáticos Go (`amd64`, `arm64`, `386`) + SBOM CycloneDX 1.5 firmado Ed25519 y `SHA256SUMS` en [GitHub Releases](https://github.com/tecno-consultores/HostGrid/releases)
- **Nivel:** `enterprise` · **Licencia:** **`GPL-3.0-only`** *(explícitamente distinta de la licencia MIT de `ops-11x`, `qa-11x` y los MCPs de flota)*

---

## Plano de Control Día 2 para Flotas Linux (100% Independiente)

**HostGrid** es un plano de control centralizado y *offline-first* para **auditoría continua de postura de seguridad, análisis de CVEs consciente de distribución y fin de vida (EOL), detección de deriva (*drift*) y parcheo canario gobernado** en servidores Linux de producción — incluidas redes sin Internet, entornos *air-gapped* y sistemas *legacy* o en EOL.

- **Complemento a `Ops-11X` (Día 0/1):** Mientras [`ops-11x`](../ops-11x/index.md) gobierna el aprovisionamiento IaC de Día 0/1, las compuertas de despliegue y el endurecimiento de roles de host, **HostGrid** opera de forma continua en el Día 2 de las flotas Linux. Funciona **100% independiente** sin requerir `ops-11x`, e interopera opcionalmente mediante exportaciones **SARIF 2.1.0** (`qa-11x-hub`) y el **Bundle de Federación Ops/HostGrid v1** de [`Proxmox MCP`](../proxmox-mcp/deployment-and-semaphore.md).
- **`hostgrid-mcp` Integrado (`10` Tools):** Expone `9` herramientas de solo lectura para diagnóstico y auditoría más `1` compuerta gobernada por RBAC (`propose_patch_plan`) sobre HTTP (`POST /api/v1/mcp`) y stdio autenticado (`python3 -m app.mcp --stdio`), alineado con `OPS-DEPLOY-GATE-01`.

---

## 1. Las 7 Invariantes Arquitectónicas

| # | Invariante | Garantía Operativa |
| :-: | :--- | :--- |
| 1 | **Offline-First** | Ningún servidor monitoreado necesita acceso a Internet. El Control Plane centraliza feeds CVE offline (OSV JSON, Trivy JSON, OVAL XML vía `defusedxml`), tablas EOL y herramientas portables firmadas Ed25519. |
| 2 | **Agente Go Estático Sin Dependencias + Plan B POSIX** | `hostgrid-agent` se compila con Go `1.27` (`CGO_ENABLED=0`) para `linux/amd64`, `linux/arm64` y `linux/386` (kernels `>= 3.2`), sin Python, Node ni `glibc` moderna. Kernels `2.6.x`, BusyBox, BSD y Solaris utilizan el colector POSIX estricto `agentless/collect_posix.sh`. |
| 3 | **Modelo Pull TLS 1.3 / mTLS** | Los agentes solo abren conexiones salientes TLS 1.3 (HTTPS/mTLS) hacia el Control Plane o Relay DMZ; los nodos monitoreados nunca exponen puertos de escucha entrantes. |
| 4 | **Herramientas Firmadas Aisladas (`/opt/hostgrid/tools/`)** | Nunca se muta el gestor de paquetes del host (`apt`/`yum`) para instalar auditores. Herramientas portables como Lynis se verifican por Ed25519 + SHA-256 y corren aisladas en `/opt/hostgrid/tools/`. |
| 5 | **CVEs Conscientes de Distro y EOL Offline** | Los agentes extraen el inventario SBOM nativo (`/var/lib/dpkg/status`, base RPM, `apk`) y el servidor evalúa boletines conscientes de *backports* junto al catálogo EOL offline actualizable (`/api/v1/eol`). |
| 6 | **Capability Probe y Degradación Controlada** | Detecta kernel, distribución, sistema `init` (`systemd`, `SysVinit`, `OpenRC`) y binarios presentes; si una sonda no aplica, registra `not_supported_on_os` y selecciona recolectores clásicos automáticamente. |
| 7 | **Gobernanza por Diseño (Maker-Checker + Safe Mode + WORM)** | Exige pre-verificación de repos/GPG, `Dry-Run` obligatorio con prefetch offline de rollback, aprobación dual `Maker-Checker` + Step-Up MFA, oleadas canario progresivas, rollback `Safe Mode` desacoplado y bitácora WORM encadenada por SHA-256 protegida por triggers PostgreSQL. |

---

## 2. Novedades de `v0.3.0` (Estabilidad Día 2 y Escala HA Cero-Redis)

- **Alta Disponibilidad sobre PostgreSQL 17 Sin Redis (`0007`–`0008`, `22/22` tablas ORM):** Tabla compartida `UNLOGGED` `rate_limit_hits` serializada mediante `pg_advisory_xact_lock` (`HOSTGRID_RATE_LIMIT_BACKEND=memory|postgres`), migraciones Alembic serializadas por advisory lock (`0001..0008`), métricas Prometheus multi-worker (`HOSTGRID_METRICS_MULTIPROC_DIR`), servicio dedicado `--profile worker` y prueba de carga k6 de flota (`make qa-perf-fleet`: `20` agentes simultáneos × `250` paquetes sobre `2` workers Uvicorn).
- **Outbox Transaccional, Rescan Asíncrono y Retención `dry_run` (`0007`):** Outbox transaccional `webhook_outbox` (`FOR UPDATE SKIP LOCKED`, backoff exponencial `5s → 30s → 2m → 10m → 30m → dead_letter`), cola `background_jobs` (`POST /api/v1/cves/rescan-fleet?async_mode=true` con respuesta `202 Accepted` en lotes de 20 hosts, consultable en `/api/v1/ops/jobs*`) y purga por lotes (`POST /api/v1/ops/maintenance/prune?dry_run=true|false`, preservando `HOSTGRID_MIN_SNAPSHOTS_PER_HOST >= 5`).
- **Syslog SIEM Post-Commit y TLS 1.3 (RFC 5425):** Emite eventos WORM únicamente tras confirmar `COMMIT` en PostgreSQL (descartando transacciones revertidas), con soporte `udp://`, `tcp://` y TLS 1.3 RFC 5425 *octet-counted* `tls://` + `HOSTGRID_SYSLOG_CA_CERT` y contador Prometheus `hostgrid_syslog_dropped_total`.
- **Prefetch Activo de Rollback Offline y Prueba Real en Debian:** `SaveRollbackCacheWithPrefetch` pre-descarga paquetes de rollback en `apt`, `dnf`, `zypper` y `apk`, reporta `rollback_coverage` (`full_offline`, `partial_offline`, `online_only`) y supera actualización + rollback real `dpkg -i` (`2.0.0 → 1.0.0`) sin mocks en `make test-patching-real`.
- **Imágenes Base Multi-Arch Cero-CVE (`main @ bbc1296`):** Bases fijadas (`golang:1.27.5-alpine3.25`, `alpine:3.25.1`, `python:3.12.16-alpine3.25`, `nginx:1.30.9-alpine` + `apk upgrade --no-cache`) con `0 HIGH/CRITICAL` en escaneos Trivy OCI.

---

## 3. Mapa de Documentación

- [Arquitectura y Topologías](architecture-and-topologies.md) — 5 capas del monorepo, topologías LAN / Relay DMZ / Air-Gapped / POSIX Agentless, HA PostgreSQL 17 (`22` tablas ORM) y federación SARIF / Proxmox.
- [Parcheo Gobernado y RBAC](patching-and-governance.md) — Máquina de estados `PatchPlan`, matriz de gestores con prefetch offline, prueba real Debian y 4 roles RBAC en capa de servicios.
- [Seguridad, DISA STIG y MCP (10)](security-and-mcp.md) — Controles DISA STIG V6R5, trigger WORM, Vault AES-256-GCM, TOTP/Step-Up MFA, Syslog RFC 5424/5425 y las `10` herramientas de `hostgrid-mcp`.
- [Inicio Rápido y Despliegue HA](quickstart-and-deployment.md) — Docker Compose HA + Relay + Syslog, generación PKI, `.deb`/`.rpm` + `install-host.sh`, referencia CLI y targets de certificación QA-11X Enterprise.

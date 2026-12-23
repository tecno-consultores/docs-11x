# HostGrid (`v0.3.2`) — Plano de Control Día 2 para Flotas Linux

- **Repositorio:** [`tecno-consultores/HostGrid`](https://github.com/tecno-consultores/HostGrid) (`tag v0.3.2 @ 5ef1d44`) · **Portal de Producto:** [ops-11x.tecnoconsultores.net/es/hostgrid](https://ops-11x.tecnoconsultores.net/es/hostgrid)
- **Canales Publicados:** Docker Hub multi-arquitectura (`linux/amd64`, `linux/arm64`, Trivy `0 HIGH/CRITICAL`) [`sinfallas/hostgrid-server:0.3.2`](https://hub.docker.com/r/sinfallas/hostgrid-server) (`sha256:b79217d83fe82dda8b364f7caec509702f7b0366c1166c7df8156e31d32fb0cb`) · [`sinfallas/hostgrid-web:0.3.2`](https://hub.docker.com/r/sinfallas/hostgrid-web) (`sha256:5542b23887982ff7a3e6654e572100adfeb863b83efd0f37564ac15b1a4a4957`) · [`sinfallas/hostgrid-relay:0.3.2`](https://hub.docker.com/r/sinfallas/hostgrid-relay) (`sha256:22c684d2ecb61ff26fc126c28a7015f45a5dfb04589472be0768b1b35589d89f`) · `17` artefactos verificados (binarios estáticos Go `amd64`/`arm64`/`386`, paquetes nativos `.deb`/`.rpm`, SBOM CycloneDX 1.5 `hostgrid-sbom.cdx.json` y `SHA256SUMS`) en [GitHub Release `v0.3.2`](https://github.com/tecno-consultores/HostGrid/releases/tag/v0.3.2)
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

## 2. Novedades de `v0.3.2` y `v0.3.1` (Publicación GitHub Release, Cero Socket Docker, Separación PG17 y HA Cero-Redis)

- **CI E2E Full-Stack y Publicación de GitHub Release (`v0.3.2` @ `5ef1d44`):** Montado explícitamente `-v "$TMP_DIR:$TMP_DIR"` en los contenedores efímeros de PKI y empaquetado Lynis en `scripts/integration-e2e.sh` y cableada `HOSTGRID_E2E_AUDIT_HMAC_KEY` → `HOSTGRID_AUDIT_HMAC_KEY` en `deploy/docker-compose.integration.yml` y `Makefile`, certificando `6/6` jobs de `HostGrid CI` y publicando el [GitHub Release `v0.3.2`](https://github.com/tecno-consultores/HostGrid/releases/tag/v0.3.2) (`17` artefactos entre binarios estáticos, `.deb`, `.rpm`, SBOM CycloneDX 1.5 y `SHA256SUMS`) junto con las imágenes multi-arquitectura `0.3.2` en Docker Hub (`0 HIGH/CRITICAL` en Trivy).
- **Cero `/var/run/docker.sock` e Imágenes Multi-Arch Endurecidas (`v0.3.1` @ `99a7810`):** Erradicación total de montajes `/var/run/docker.sock` (sustituyendo `pumba` por un Chaos Proxy no-root `UID 10001` sin socket y `scripts/make-in-docker.sh` sin socket), bases multi-arch fijadas (`golang:1.27.5-alpine3.25`, `alpine:3.25.1`, `python:3.12.16-alpine3.25`, `nginx:1.30.9-alpine` + `apk upgrade --no-cache`) con `0 HIGH/CRITICAL` en Trivy OCI y laboratorio Ground-Truth independiente [`tecno-consultores/hostgrid-lab`](https://github.com/tecno-consultores/hostgrid-lab) (`v1.0.0`, `7/7` escenarios).
- **Separación de Privilegios PG17, WORM HMAC y HA Cero-Redis (`0007`–`0008`, `22/22` tablas ORM):** Contenedor init `db-migrate` + rol runtime mínimo `hostgrid_app` (`NOSUPERUSER NOBYPASSRLS`), bitácora WORM con HMAC-SHA256 (`HOSTGRID_AUDIT_HMAC_KEY`), tabla compartida `UNLOGGED` `rate_limit_hits` con *fail-fast* multi-worker (`HOSTGRID_UVICORN_WORKERS > 1` rechaza `memory`), resolución `XFF` *rightmost trusted-hop* (`HOSTGRID_TRUSTED_PROXY_CIDRS`), métricas Prometheus multi-worker (`HOSTGRID_METRICS_MULTIPROC_DIR`) y prueba de carga k6 (`make qa-perf-fleet`: `20` agentes × `250` paquetes sobre `2` workers Uvicorn).
- **Cadena de Suministro, SSRF, Sesiones y UI (`v0.3.1`):** Ed25519 *fail-closed* (`HOSTGRID_TOOL_BUNDLE_PUBKEY_B64`), límite de descompresión anti-tar-bomb (`MAX_TAR_MEMBERS=2000`) con timeout sincronizado de `180s` en subida/proxy, guardia SSRF `not addr.is_global` (desenvuelve IPv4-mapped IPv6), *idle timeout* de `10m` para `admin`/`approver` + TTL absoluto de sesión (`sat`), rotura de ciclo Python CVE (`cve/ecosystems.py`), vaciado asíncrono `syslog_sink` y objetivos táctiles WCAG 2.2 AA (`pointer-coarse:min-h-[44px]`).
- **Outbox Transaccional, Rescan Asíncrono, SIEM Post-Commit y Rollback Real Debian:** Outbox `webhook_outbox` (`FOR UPDATE SKIP LOCKED`), cola `background_jobs`, purga por lotes (`HOSTGRID_MIN_SNAPSHOTS_PER_HOST >= 5`), Syslog SIEM post-commit TLS 1.3 RFC 5425 y `SaveRollbackCacheWithPrefetch` verificado en `make test-patching-real` (`2.0.0 → 1.0.0`).

---

## 3. Mapa de Documentación

- [Arquitectura y Topologías](architecture-and-topologies.md) — 5 capas del monorepo, topologías LAN / Relay DMZ / Air-Gapped / POSIX Agentless, HA PostgreSQL 17 (`22` tablas ORM) y federación SARIF / Proxmox.
- [Parcheo Gobernado y RBAC](patching-and-governance.md) — Máquina de estados `PatchPlan`, matriz de gestores con prefetch offline, prueba real Debian y 4 roles RBAC en capa de servicios.
- [Seguridad, DISA STIG y MCP (10)](security-and-mcp.md) — Controles DISA STIG V6R5, trigger WORM, Vault AES-256-GCM, TOTP/Step-Up MFA, Syslog RFC 5424/5425 y las `10` herramientas de `hostgrid-mcp`.
- [Inicio Rápido y Despliegue HA](quickstart-and-deployment.md) — Docker Compose HA + Relay + Syslog, generación PKI, `.deb`/`.rpm` + `install-host.sh`, referencia CLI y targets de certificación QA-11X Enterprise.

# Inicio Rápido, Referencia CLI y Despliegue HA de HostGrid

HostGrid requiere **únicamente Docker Engine + Docker Compose v2** en el host del operador o Control Plane — no hace falta instalar Go, Python, Node.js, OpenSSL ni GNU `make` en el host usando `./scripts/make-in-docker.sh <target>` sin socket Docker (cero montaje `/var/run/docker.sock`).

---

## 1. Inicio Rápido del Control Plane (Worker HA + Relay DMZ y Syslog Opcionales)

### Paso 1 — Configurar Variables y Secretos (`deploy/.env`)

```bash
git clone https://github.com/tecno-consultores/HostGrid.git
cd HostGrid
cp deploy/.env.example deploy/.env

# Generar secretos criptográficos únicos de 32 bytes (nunca hacer commit de deploy/.env)
openssl rand -hex 32   # POSTGRES_PASSWORD
openssl rand -hex 32   # HOSTGRID_JWT_SECRET
```

Para despliegue productivo multi-worker HA sobre PostgreSQL 17 (cero Redis), configura en `deploy/.env`:
- `HOSTGRID_ENV=production`
- `HOSTGRID_RATE_LIMIT_BACKEND=postgres`
- `HOSTGRID_UVICORN_WORKERS=2` *(desactiva automáticamente el worker embebido para delegar en `--profile worker`)*
- `HOSTGRID_VAULT_KEYRING_JSON=...` *(obligatorio fail-fast en producción)*
- `HOSTGRID_AUDIT_HMAC_KEY=...` *(obligatorio `>= 32` caracteres en producción para encadenado WORM HMAC-SHA256)*

### Paso 2 — Generar PKI Interna (TLS 1.3 / mTLS + Ed25519)

```bash
./scripts/make-in-docker.sh generate-pki \
  PKI_ARGS="--server-san DNS:controlplane.internal --relay-san DNS:relay.dmz"
```

### Paso 3 — Levantar el Control Plane (Imágenes Docker Hub `:0.3.2`)

Imágenes multi-arquitectura publicadas (`linux/amd64`, `linux/arm64`, Trivy `0 HIGH/CRITICAL`) con digests verificados:
- [`sinfallas/hostgrid-server:0.3.2`](https://hub.docker.com/r/sinfallas/hostgrid-server) (`sha256:b79217d83fe82dda8b364f7caec509702f7b0366c1166c7df8156e31d32fb0cb`)
- [`sinfallas/hostgrid-web:0.3.2`](https://hub.docker.com/r/sinfallas/hostgrid-web) (`sha256:5542b23887982ff7a3e6654e572100adfeb863b83efd0f37564ac15b1a4a4957`)
- [`sinfallas/hostgrid-relay:0.3.2`](https://hub.docker.com/r/sinfallas/hostgrid-relay) (`sha256:22c684d2ecb61ff26fc126c28a7015f45a5dfb04589472be0768b1b35589d89f`)

```bash
# Control Plane base + PostgreSQL 17 + Consola Web + Worker HA dedicado + Relay DMZ
docker compose --env-file deploy/.env \
  -f deploy/docker-compose.yml \
  --profile worker --profile relay up -d

# Opcional: añadir reenvío centralizado Syslog RFC 5424 + sink SIEM post-commit
# (definir HOSTGRID_SYSLOG_ADDRESS y HOSTGRID_SYSLOG_SIEM_URL=tls://siem.internal:6514 en deploy/.env)
docker compose --env-file deploy/.env \
  -f deploy/docker-compose.yml \
  -f deploy/docker-compose.syslog.yml \
  --profile worker --profile relay up -d
```

---

## 2. Instalación de Binarios Nativos / `.deb` / `.rpm` en Hosts Linux

Compila binarios estáticos y paquetes nativos offline en Docker (o descarga los `17` artefactos publicados — binarios estáticos Go, `.deb`/`.rpm`, SBOM CycloneDX 1.5 `hostgrid-sbom.cdx.json` y `SHA256SUMS` — desde el [GitHub Release `v0.3.2`](https://github.com/tecno-consultores/HostGrid/releases/tag/v0.3.2)):

```bash
./scripts/make-in-docker.sh build-agent     # dist/agent/ (amd64, arm64, 386)
./scripts/make-in-docker.sh build-relay     # dist/relay/ (amd64, arm64)
./scripts/make-in-docker.sh package-linux   # dist/packages/ (.deb y .rpm + SHA256SUMS)
```

Instala automáticamente con detección de `systemd` o `SysVinit` mediante `deploy/install-host.sh`:

```bash
# Servidor Linux monitoreado (soporta systemd y SysVinit)
sudo ./deploy/install-host.sh --role agent --binary ./dist/agent/hostgrid-agent-linux-amd64

# Nodo Relay DMZ (crea usuario hostgrid, /var/cache/hostgrid-relay y unidad systemd)
sudo ./deploy/install-host.sh --role relay --binary ./dist/relay/hostgrid-relay-linux-amd64
```

---

## 3. Referencia CLI de Agente, Relay y Agentless

### Subcomandos de `hostgrid-agent`

| Subcomando | Comportamiento por Defecto y Flags Clave |
| :--- | :--- |
| **`enroll`** | Enrola el host con un token de un solo uso y escribe `/etc/hostgrid/agent.json` (`0600`): `--server`, `--token`, `--mode lan\|relay`, `--env`, `--ca-cert`, mTLS opcional (`--client-cert`, `--client-key`) y `--proxy` HTTP CONNECT. |
| **`scan`** | Escaneo único de postura + SBOM (`--config /etc/hostgrid/agent.json`, `--skip-lynis`) o exportación *air-gapped* (`--offline-export /tmp/host.bundle --env prod --lynis-dir /opt/hostgrid/tools/lynis/3.1.4`). |
| **`run`** | Daemon pull (solo lectura por defecto): escaneo inicial, *heartbeats*, escaneos programados y sondeo de `patch-jobs` cada 60s. Pasa `--allow-mutation=true --patch-interval 2m` para aplicar oleadas aprobadas o `--patch-interval 0` para deshabilitar el sondeo. |
| **`patch`** | Ejecutor gobernado bajo demanda (`apt`, `dnf`, `yum`, `zypper`, `apk`): precheck + `Dry-Run` + prefetch de rollback en solo lectura por defecto; requiere `--allow-mutation` explícito para aplicar oleadas aprobadas con rollback Safe Mode. |
| **`rotate-credential`** | Rotación autónoma de credencial del host contra el Control Plane sin re-enrolamiento. |
| **`version`** | Muestra la versión del binario estático (`hostgrid-agent 0.3.2`). |

### `hostgrid-relay` y `agentless/collect_posix.sh`

```bash
# Relay DMZ fail-closed TLS 1.3 + mTLS (caché disco LRU 512 MiB, cero claves privadas Ed25519)
./hostgrid-relay \
  --listen :8443 \
  --upstream https://controlplane.internal:8443 \
  --cache-dir /var/cache/hostgrid-relay \
  --max-cache-bytes 536870912 \
  --tls-cert /etc/hostgrid/certs/relay.crt \
  --tls-key /etc/hostgrid/certs/relay.key \
  --client-ca /etc/hostgrid/certs/agents-ca.pem \
  --upstream-ca /etc/hostgrid/certs/server-ca.pem \
  --upstream-client-cert /etc/hostgrid/certs/relay-client.crt \
  --upstream-client-key /etc/hostgrid/certs/relay-client.key

# Colector POSIX agentless para hosts legacy / BusyBox / BSD / Solaris -> POST /api/v1/snapshots/import-agentless
ssh -T root@legacy-host < agentless/collect_posix.sh > host.json
```

---

## 4. Targets Offline de Certificación QA-11X Enterprise

Cada capa de verificación corre offline dentro de contenedores Docker no-root serializados mediante `./scripts/make-in-docker.sh <target>` (o `make <target>`):

| Target | Capa de Pirámide y Alcance de Verificación |
| :--- | :--- |
| `make qa-lint` | L01–L02: `gofmt`, `go vet`, `golangci-lint` (`CC <= 5`), `ruff`, `mypy --strict`, `tsc`, `eslint`, `shellcheck`, validación Compose y auditoría de secretos. |
| `make qa-unit` | L03: `104` `pytest` (`95.22%`), Go `9/9` paquetes (`agent/` + `relay/`), `72/72` `vitest` (`98.92%`, ramas `>= 95%`) y `30/30` BATS/kcov. |
| `make qa-parity` | L04: Integración real PostgreSQL 17, upgrade/downgrade Alembic `0001..0008` (`22/22` tablas) y prueba del trigger WORM. |
| `make qa-contracts` | L05: Fronteras topológicas AST, `0` vistas UI huérfanas, paridad API ↔ UI y paridad ORM ↔ Alembic. |
| `make qa-bdd` | L06: Contratos API y flujo de negocio UI en caja negra con Karate Labs contra Control Plane efímero. |
| `make qa-e2e-browser` | L07: Chromium Playwright real + `@axe-core/playwright` (`0` violaciones WCAG 2.2 AA en 6 rutas, bloqueo STIG `423`, carga 45 MB en Nginx). |
| `make qa-mutation` | L08: Pruebas de mutación reales (`Mutmut` en `server/` + `Stryker` en `web/`, `MSI >= 80%`). |
| `make test-e2e-stack` | L09: E2E full-stack Docker TLS 1.3/mTLS (PG17 + Server + Web + Relay + Agent + parcheo en vivo + colector Syslog RFC 5424). |
| `make test-patching-real` | Prueba real sin mocks en Debian: upgrade `apt-get`, detección Safe Mode y rollback `dpkg -i` (`2.0.0 → 1.0.0`). |
| `make qa-perf-fleet` | L10: Ingesta concurrente de flota en k6 (`20` agentes × `250` paquetes, `2` workers Uvicorn, rate limiter PG `UNLOGGED`, verificación WORM). |
| `make scan-trivy` | L11: Escaneo Trivy IaC, FS y OCI (`0 HIGH/CRITICAL`). |
| `make qa-chaos` | L12: Observabilidad Prometheus + **Chaos Proxy sin socket** no-root (`UID 10001`, cero `/var/run/docker.sock`) + carga + verificación de integridad WORM HMAC. |
| `make certify` | Compuerta local estricta QA-11X Enterprise (CALM `10/10/7`) + `make sbom` (CycloneDX 1.5 firmado Ed25519), complementado con el laboratorio Ground-Truth [`tecno-consultores/hostgrid-lab`](https://github.com/tecno-consultores/hostgrid-lab) (`v1.0.0`, `7/7` escenarios). |

Volver a: [Visión General HostGrid](index.md) · [Visión General Ops-11X](../ops-11x/index.md) · [Mapa del Ecosistema e Instalación Fácil](../integration/ecosystem-map-and-setup.md).

# Inicio Rápido, Referencia CLI y Despliegue HA de HostGrid

HostGrid requiere **únicamente Docker Engine + Docker Compose v2 + GNU `make` en el host** del operador o Control Plane — no hace falta instalar Go, Python, Node.js ni OpenSSL en el host. Los targets que orquestan Docker se ejecutan directamente vía `make` del host (nunca montando `/var/run/docker.sock`), mientras `scripts/make-in-docker.sh` ejecuta targets puros sin Docker (`help`) sin socket y falla cerrado ante targets Docker.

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
make generate-pki \
  PKI_ARGS="--server-san DNS:controlplane.internal --relay-san DNS:relay.dmz"
```

### Paso 3 — Levantar el Control Plane (Imágenes Multi-Arch de Docker Hub)

Imágenes multi-arquitectura publicadas (`linux/amd64`, `linux/arm64`, Trivy `0 HIGH/CRITICAL`; resuelve los digests vigentes con `docker buildx imagetools inspect <imagen>`):
- [`sinfallas/hostgrid-server`](https://hub.docker.com/r/sinfallas/hostgrid-server) (`sinfallas/hostgrid-server@sha256:<DIGEST>`)
- [`sinfallas/hostgrid-web`](https://hub.docker.com/r/sinfallas/hostgrid-web) (`sinfallas/hostgrid-web@sha256:<DIGEST>`)
- [`sinfallas/hostgrid-relay`](https://hub.docker.com/r/sinfallas/hostgrid-relay) (`sinfallas/hostgrid-relay@sha256:<DIGEST>`)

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

## 2. Instalación de Paquetes `.deb` desde Launchpad PPA y Binarios Estáticos en Hosts Linux

Los paquetes Linux `.deb` para `hostgrid-agent` y `hostgrid-relay` se construyen **exclusivamente en Launchpad.net** (`ppa:sinfallas/stuff`, `debhelper-compat (= 12)`, `Multi-Arch: foreign`, verificados en buildd Go `1.22` sobre Ubuntu 20.04–26.04 con `go test ./...` offline vía `-buildvcs=false` — cero constructores locales de paquetes Linux):
- `hostgrid-relay` distribuye `relay.env.example` canónico (con las 6 variables de ajuste del relay) bajo `/usr/share/hostgrid-relay/relay.env.example` (cumpliendo la Política Debian §12.3 en imágenes mínimas/cloud con `path-exclude=/usr/share/doc/*`, además de copia en `/usr/share/doc/hostgrid-relay/examples/relay.env.example`) y siembra `/etc/hostgrid/relay.env` (`0640 root:hostgrid`) con guardas anti-symlink.
- Ambas unidades systemd endurecen `ConditionPathExists` y `StartLimit*` (preservando `UMask=0022` en el agente), el script SysVinit de `hostgrid-agent` emplea `$remote_fs` + `/run/hostgrid-agent.pid` + `force-reload` y las actualizaciones preservan la habilitación de servicios.

```bash
# Hosts Ubuntu / Debian vía Launchpad PPA (canal exclusivo .deb para Linux;
# ver Empaquetado Launchpad de Ops-11X para bootstrap DEB822 Día 0 de ppa:sinfallas/stuff)
sudo myapt ppa add sinfallas/stuff
sudo myapt install hostgrid-agent   # o hostgrid-relay
```

Para distribuciones no Debian o entornos *air-gapped*, compila los binarios estáticos Go offline en Docker (o descarga binarios estáticos Go, SBOM CycloneDX 1.5 `hostgrid-sbom.cdx.json` y `SHA256SUMS` desde [GitHub Releases](https://github.com/tecno-consultores/HostGrid/releases/latest)):

```bash
make build-agent     # dist/agent/ (amd64, arm64, 386)
make build-relay     # dist/relay/ (amd64, arm64)
make sbom            # SBOM CycloneDX 1.5 (hostgrid-sbom.cdx.json)
```

Instala los binarios estáticos automáticamente con detección de `systemd` o `SysVinit` (`UMask=0022`, preservando `/etc/hostgrid` `0750 root:hostgrid` en nodos con relay co-ubicado mientras conserva `/opt/hostgrid/tools` en `0700`) mediante `deploy/install-host.sh`:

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
| **`version`** | Muestra la versión del binario estático (`hostgrid-agent <version>`). |

### `hostgrid-relay` y `agentless/collect_posix.sh`

Tanto `hostgrid-agent` como `hostgrid-relay` rechazan argumentos posicionales CLI inesperados en modo *fail-closed*. `hostgrid-relay` admite flags duales fail-closed de cuota de caché `--max-cache-bytes`/`HOSTGRID_RELAY_MAX_CACHE_BYTES` (por defecto `536870912` bytes) y `--max-cache-mb`/`HOSTGRID_RELAY_MAX_CACHE_MB` (por defecto `512` MiB), rechazando valores `<= 0` o conflictivos:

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

Cada capa de verificación corre offline dentro de contenedores Docker no-root serializados directamente mediante GNU `make <target>` del host:

| Target | Capa de Pirámide y Alcance de Verificación |
| :--- | :--- |
| `make qa-lint` | L01–L02: `gofmt`, `go vet`, `golangci-lint` (`CC <= 5`), `ruff`, `mypy --strict`, `tsc`, `eslint --max-warnings 0`, `shellcheck`, validación Compose y auditoría de secretos. |
| `make qa-unit` | L03 + L14: `pytest` (`>= 95%` cobertura) + Hypothesis PBT (`test_property_based_l14.py`), suites Go `agent/` + `relay/` y `Fuzz*`, `vitest` (`>= 95%` ramas) y BATS/kcov (`>= 95%`, incl. regresión de empaquetado exclusivo Launchpad). |
| `make qa-parity` | L04: Integración real PostgreSQL 17, upgrade/downgrade Alembic `0001..0009` (`22/22` tablas, `73/73` endpoints), prueba del trigger WORM y verificación ida y vuelta real `backup-postgres.sh` → `restore-postgres.sh` (`scripts/test-postgres.sh`). |
| `make qa-contracts` | L05: Fronteras topológicas AST, `0` vistas UI huérfanas, paridad API ↔ UI y paridad ORM ↔ Alembic. |
| `make qa-bdd` | L06: Contratos API y flujo de negocio UI en caja negra con Karate Labs contra Control Plane efímero. |
| `make qa-e2e-browser` | L07: Chromium Playwright real + `@axe-core/playwright` (`0` violaciones WCAG 2.2 AA en Login, las `7` rutas y pestañas de `/hosts/:hostId`, bloqueo STIG `423`, carga 45 MB en Nginx). |
| `make qa-mutation` | L08: Pruebas de mutación reales (`Mutmut` en `7` módulos críticos de `server/` + `Stryker` en `web/`, `MSI >= 80%`). |
| `make test-e2e-stack` | L09: E2E full-stack Docker TLS 1.3/mTLS (PG17 + Server + Web + Relay + Agent + parcheo en vivo + colector Syslog RFC 5424). |
| `make test-patching-real` | Prueba real sin mocks en Debian: upgrade `apt-get`, verificación SUID `04755` / `postinst` `0644` bajo `UMask=0022`, detección Safe Mode y rollback `dpkg -i` (`2.0.0 → 1.0.0`). |
| `make qa-perf-fleet` | L10: Ingesta concurrente de flota en k6 (`20` agentes × `250` paquetes, `2` workers Uvicorn, rate limiter PG `UNLOGGED`, verificación WORM). |
| `make scan-trivy` | L11: Escaneo Trivy IaC, FS y OCI (`0 HIGH/CRITICAL`). |
| `make qa-chaos` | L12: Observabilidad Prometheus + **Chaos Proxy sin socket** no-root (`UID 10001`, cero `/var/run/docker.sock`) + carga + verificación de integridad WORM HMAC. |
| `make certify` | Compuerta local estricta QA-11X Enterprise (FINOS CALM 1.2 `10/12/7`, OWASP ASVS 5.0) + `make sbom` (CycloneDX 1.5 firmado Ed25519), complementado con el laboratorio Ground-Truth [`tecno-consultores/hostgrid-lab`](https://github.com/tecno-consultores/hostgrid-lab) (`7/7` escenarios; ver [Guía de Laboratorios](../development/laboratories.md)). |

Volver a: [Visión General HostGrid](index.md) · [Visión General Ops-11X](../ops-11x/index.md) · [Mapa del Ecosistema e Instalación Fácil](../integration/ecosystem-map-and-setup.md).

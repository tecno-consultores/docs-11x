# `qa-11x-hub` — Hub Multi-Tenant Autoalojado PG17 RLS y WORM

- **Repositorio:** [`tecno-consultores/qa-11x-hub`](https://github.com/tecno-consultores/qa-11x-hub)
- **Distribución:** [GitHub Releases](https://github.com/tecno-consultores/qa-11x-hub/releases/latest) · **Servidor (solo Docker Hub `amd64`/`arm64`):** [`sinfallas/qa-11x-hub-api`](https://hub.docker.com/r/sinfallas/qa-11x-hub-api), [`sinfallas/qa-11x-hub-web`](https://hub.docker.com/r/sinfallas/qa-11x-hub-web) · **Cliente de Ingesta `.deb` Opcional:** payload manual Launchpad PPA `qa-11x-hub-ingest` en [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) · Licencia MIT

---

## Arquitectura y Endurecimiento Multi-Tenant

`qa-11x-hub` es un portal autoalojado de gobernanza DevSecOps y analítica de tendencias (FastAPI + SQLAlchemy 2 async + Alembic + PostgreSQL 17 + KeyDB + Vue 3.5 + Nginx sin privilegios) que consolida la postura QA-11X organizacional con **cero carga de código fuente** (`SEC-06`):

- **`FORCE RLS` Multi-Tenant en PostgreSQL 17:** Las **11 tablas** (`tenants`, `api_tokens`, `repositories`, `attestations`, `sarif_reports`, `idempotency_records`, `audit_log_worm`, `sarif_findings`, `compliance_manifests`, `ci_gate_runs`, `fleet_snapshots`) aplican `ENABLE ROW LEVEL SECURITY` + `FORCE ROW LEVEL SECURITY`. La vista `v_tenant_repository_posture` usa `security_invoker = true`. El rol `app_runtime_user` tiene `NOBYPASSRLS` y el listener `after_begin` de SQLAlchemy inyecta `set_config('app.current_tenant_id', :tid, true)` en cada transacción.
- **RBAC, Bóveda AES-256-GCM y Cosign Offline Directo:** 3 roles (`OWNER`, `AUDITOR`, `INGESTOR`); bóveda AES-256-GCM con AAD por tenant, rotación de llavero (`HUB_VAULT_PREVIOUS_KEYS`), respuesta HTTP `500` opaca ante `VaultError` y ceroización explícita de `bytearray`; verificación Cosign v2/v3 offline en Python puro (`domain/cosign.py`, ECDSA/Ed25519 `messageSignature` y `dsseEnvelope`, cero subprocesos/Rekor); ACL KeyDB (`user default off` + ACL dedicada de healthcheck), límites de tasa atómicos en Lua (`20/60s` fallos auth, `120/60s` ingesta), rechazo streaming `413` pre-auth, idempotencia 24h post-commit acotada por `actor_id` preservando `201`, redacción `SEC-06` de tokens de proveedor en logs y eliminación de cabeceras sensibles en redirecciones cross-origin.
- **Contenedores Endurecidos con TLSv1.3 Intra-Red (`docker-compose.prod.yml`):** Impone **TLSv1.3 intra-red (`APSC-DV-001850`)** generado con `scripts/generate-internal-tls.sh`: `postgres:17-alpine` (`ssl=on` + `hostssl` + `01-init-rls-role.sh` fail-closed), `eqalpha/keydb` (`--port 0 --tls-port 6379`), contenedor efímero `db-migrate`, API solo HTTPS `https://api:8443` (`USER 10001`, puerto directo `127.0.0.1:8000` eliminado en prod, `HUB_LATEST_QA11X_VERSION` configurable) y proxy web Nginx (`USER 101`, `127.0.0.1:8080`, `proxy_ssl_verify on`, cero `v-html`, `/metrics -> 404`, CSP estricto). En producción fija siempre tags multi-arch `@sha256:<DIGEST>` desde Docker Hub.
- **Línea Base de Verificación:** Suites unitarias backend y frontend (`>= 95%` cobertura), `mutmut` L08 (`MSI >= 80%`), Playwright E2E (`375/768/1440px`), `qa-dast` OWASP ZAP, `hub_load.k6.js` y laboratorio offline `QA-LAB-11X-STD` de `5` escenarios.

## API REST v1 (`OpenAPI 3.1.0` — 21 Rutas / 22 Operaciones + `/metrics` solo `OWNER`)

- **Salud y Repos:** `GET /health`, `GET|POST /api/v1/repositories`, `GET /api/v1/repositories/{repo_id}`, `POST .../hmac-key`, `POST .../cosign-key` (rechaza `PRIVATE KEY` con HTTP `422`).
- **Ingesta Idempotente:** `POST /api/v1/ingest/{attestation,sarif,fleet-lock,metadata,compliance-manifest,ci-gate}` (SARIF máx. `2 MiB`, `Idempotency-Key: hub-<48-hex>`).
- **Dashboard, Tendencias y Auditoría WORM:** `GET /api/v1/dashboard/summary`, `GET /api/v1/exports/compliance`, `GET /api/v1/trends/{summary,sarif-mttr,coverage-msi,fleet-drift}` (`?window=30d|90d|180d`), `GET /api/v1/audit-log`, `/audit-log/checkpoint`, `/audit-log/verify-chain`, `POST /api/v1/tokens/{token_id}/revoke` y `/metrics` solo para `OWNER`.

## Cliente de Ingesta (`scripts/hub-ingest.sh`)

```bash
# Validación dry-run offline (--network none; soporta --limit N [por defecto 20] y --full bajo QA-AI-TOKEN-ECON-01)
./scripts/hub-ingest.sh \
  --hub-url https://hub.internal --repo-slug org/app \
  --attestation .agents/artifacts/pr_verdict_attestation.json \
  --cosign-bundle .agents/artifacts/pr_verdict_attestation.json.cosign.bundle \
  --sarif .agents/.cache/sarif/audit.sarif --strip-snippets \
  --token-file ~/.config/qa11x-hub.token --dry-run --json --limit 20
```

Pasar tokens por argv (`--token`/`--token=*`/`--api-token`/`--api-token=*`) aborta con código `2`; `--token-file` exige permisos `0600`/`0400`. `hub-ingest.sh` valida `need_val` antes de `shift 2`, usa `--docker-network bridge` por defecto con validación regex, añade `--allow-insecure-http`, `-V`/`--version` y `guard_non_root_host`; `hub_ingest_client.py` bloquea credenciales en URL e IPs IMDS/link-local, limita redirecciones (`<= 5`), cargas de artefactos (`16 MiB`) y lecturas de respuesta (`2 MiB`), redacta tokens, reintenta fallos HTTP transitorios y exige artefacto único para `--cosign-bundle`.

### Paquete Opcional de Launchpad PPA (`qa-11x-hub-ingest`)

`qa-11x-hub` incluye un manifiesto manual verificado para Launchpad.net (`packaging/deb-payloads/qa-11x-hub-ingest/MANIFEST.json`, `policy: "manual-launchpad-ppa-only"`, `Architecture: all`, Ubuntu `24.04`/`26.04` + Debian `12`) que instala `/usr/bin/qa-11x-hub-ingest -> /usr/share/qa-11x-hub-ingest/scripts/hub-ingest.sh` (verificado con Pytest y BATS `readlink -f`). El servidor Hub (`api` + `web`) sigue distribuyéndose exclusivamente mediante imágenes Docker Hub multi-arch.

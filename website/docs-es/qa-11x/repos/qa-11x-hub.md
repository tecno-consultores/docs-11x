# `qa-11x-hub` — Hub Multi-Tenant Autoalojado PG17 RLS y WORM

- **Repositorio:** [`tecno-consultores/qa-11x-hub`](https://github.com/tecno-consultores/qa-11x-hub)
- **Versión:** `v1.2.1` · **Docker Hub (`amd64`/`arm64`):** `sinfallas/qa-11x-hub-api:1.2.1`, `sinfallas/qa-11x-hub-web:1.2.1` · Licencia MIT

---

## Arquitectura y Endurecimiento Multi-Tenant

`qa-11x-hub` es un portal autoalojado de gobernanza DevSecOps y analítica de tendencias (FastAPI + SQLAlchemy 2 async + Alembic + PostgreSQL 17 + KeyDB + Vue 3.5 + Nginx sin privilegios) que consolida la postura QA-11X organizacional con **cero carga de código fuente** (`SEC-06`):

- **`FORCE RLS` Multi-Tenant en PostgreSQL 17:** Las **11 tablas** (`tenants`, `api_tokens`, `repositories`, `attestations`, `sarif_reports`, `idempotency_records`, `audit_log_worm`, `sarif_findings`, `compliance_manifests`, `ci_gate_runs`, `fleet_snapshots`) aplican `ENABLE ROW LEVEL SECURITY` + `FORCE ROW LEVEL SECURITY`. La vista `v_tenant_repository_posture` usa `security_invoker = true`. El rol `app_runtime_user` tiene `NOBYPASSRLS` y el listener `after_begin` de SQLAlchemy inyecta `set_config('app.current_tenant_id', :tid, true)` en cada transacción.
- **RBAC, Bóveda AES-256-GCM y Cosign Offline Directo:** 3 roles (`OWNER`, `AUDITOR`, `INGESTOR`); bóveda AES-256-GCM con AAD por tenant, rotación de llavero (`HUB_VAULT_PREVIOUS_KEYS`) y ceroización explícita; verificación Cosign v2/v3 offline en Python puro (`domain/cosign.py`, ECDSA/Ed25519 `messageSignature` y `dsseEnvelope`, cero subprocesos/Rekor); ACL KeyDB (`user default off`), límites de tasa (`20/60s` fallos auth, `120/60s` ingesta) e idempotencia 24h.
- **Contenedores Endurecidos (`docker-compose.prod.yml`):** Imágenes multi-arch pineadas por `@sha256:` `sinfallas/qa-11x-hub-api:1.2.1` (`USER 10001`, `127.0.0.1:8000`) y `sinfallas/qa-11x-hub-web:1.2.1` (`USER 101`, `127.0.0.1:8080`, cero `v-html`, `/metrics -> 404`, CSP estricto), más `postgres:17-alpine` + `eqalpha/keydb` aislados en red interna `datastore`. Wave 5.5 añade verificación `.hmac` en `fleet.lock.json`, retira `LegacyFleetLockSchema` y certifica `mutmut` L08 **`MSI=92.32%`**.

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

Pasar tokens por argv (`--token`/`--api-token`) aborta con código `2`; `--token-file` exige permisos `0600`/`0400`.

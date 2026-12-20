# `qa-11x-hub` — Self-Hosted Multi-Tenant PG17 RLS Governance Hub

- **Repository:** [`tecno-consultores/qa-11x-hub`](https://github.com/tecno-consultores/qa-11x-hub)
- **Version:** `v1.2.1` · **Docker Hub (`amd64`/`arm64`):** `sinfallas/qa-11x-hub-api:1.2.1`, `sinfallas/qa-11x-hub-web:1.2.1` · MIT License

---

## Architecture & Multi-Tenant Hardening

`qa-11x-hub` is a self-hosted DevSecOps governance and trend analytics portal (FastAPI + SQLAlchemy 2 async + Alembic + PostgreSQL 17 + KeyDB + Vue 3.5 + unprivileged Nginx) consolidating organizational QA-11X posture with **zero source-code upload** (`SEC-06`):

- **PostgreSQL 17 Multi-Tenant `FORCE RLS`:** All **11 tables** (`tenants`, `api_tokens`, `repositories`, `attestations`, `sarif_reports`, `idempotency_records`, `audit_log_worm`, `sarif_findings`, `compliance_manifests`, `ci_gate_runs`, `fleet_snapshots`) enforce `ENABLE ROW LEVEL SECURITY` + `FORCE ROW LEVEL SECURITY`. View `v_tenant_repository_posture` uses `security_invoker = true`. Runtime role `app_runtime_user` has `NOBYPASSRLS`, and SQLAlchemy's `after_begin` listener injects `set_config('app.current_tenant_id', :tid, true)` on every transaction.
- **RBAC, AES-256-GCM Vault & Direct Offline Cosign:** 3 roles (`OWNER`, `AUDITOR`, `INGESTOR`); AES-256-GCM Vault with tenant-bound AAD, keyring rotation (`HUB_VAULT_PREVIOUS_KEYS`), and bytearray zeroization; pure-Python offline Cosign v2/v3 verification (`domain/cosign.py`, ECDSA/Ed25519 `messageSignature` & `dsseEnvelope`, zero subprocess/Rekor); KeyDB ACL (`user default off`) rate limits (`20/60s` auth fail, `120/60s` ingest) and 24h idempotency.
- **Hardened Runtime Containers (`docker-compose.prod.yml`):** Multi-arch `@sha256:`-pinned `sinfallas/qa-11x-hub-api:1.2.1` (`USER 10001`, `127.0.0.1:8000`) and `sinfallas/qa-11x-hub-web:1.2.1` (`USER 101`, `127.0.0.1:8080`, zero `v-html`, `/metrics -> 404`, strict CSP), plus `postgres:17-alpine` + `eqalpha/keydb` isolated on internal `datastore` network. Wave 5.5 adds `.hmac` verification on `fleet.lock.json`, retires `LegacyFleetLockSchema`, and certifies `mutmut` L08 **`MSI=92.32%`**.

## REST API v1 (`OpenAPI 3.1.0` — 21 Paths / 22 Operations + OWNER-only `/metrics`)

- **Health & Repos:** `GET /health`, `GET|POST /api/v1/repositories`, `GET /api/v1/repositories/{repo_id}`, `POST .../hmac-key`, `POST .../cosign-key` (rejects `PRIVATE KEY` with HTTP `422`).
- **Idempotent Ingestion:** `POST /api/v1/ingest/{attestation,sarif,fleet-lock,metadata,compliance-manifest,ci-gate}` (max SARIF `2 MiB`, `Idempotency-Key: hub-<48-hex>`).
- **Dashboard, Trends & WORM Audit:** `GET /api/v1/dashboard/summary`, `GET /api/v1/exports/compliance`, `GET /api/v1/trends/{summary,sarif-mttr,coverage-msi,fleet-drift}` (`?window=30d|90d|180d`), `GET /api/v1/audit-log`, `/audit-log/checkpoint`, `/audit-log/verify-chain`, `POST /api/v1/tokens/{token_id}/revoke`, and OWNER-only `/metrics`.

## Ingestion Client (`scripts/hub-ingest.sh`)

```bash
# Dry-run offline validation (--network none; supports --limit N [default 20] and --full under QA-AI-TOKEN-ECON-01)
./scripts/hub-ingest.sh \
  --hub-url https://hub.internal --repo-slug org/app \
  --attestation .agents/artifacts/pr_verdict_attestation.json \
  --cosign-bundle .agents/artifacts/pr_verdict_attestation.json.cosign.bundle \
  --sarif .agents/.cache/sarif/audit.sarif --strip-snippets \
  --token-file ~/.config/qa11x-hub.token --dry-run --json --limit 20
```

Tokens passed on CLI argv (`--token`/`--api-token`) fail closed with exit code `2`; `--token-file` enforces mode `0600`/`0400`.

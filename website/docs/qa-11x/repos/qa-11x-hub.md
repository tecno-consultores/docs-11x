# `qa-11x-hub` — Self-Hosted Multi-Tenant PG17 RLS Governance Hub

- **Repository:** [`tecno-consultores/qa-11x-hub`](https://github.com/tecno-consultores/qa-11x-hub)
- **Distribution:** [GitHub Releases](https://github.com/tecno-consultores/qa-11x-hub/releases/latest) · **Server (Docker Hub `amd64`/`arm64` only):** [`sinfallas/qa-11x-hub-api`](https://hub.docker.com/r/sinfallas/qa-11x-hub-api), [`sinfallas/qa-11x-hub-web`](https://hub.docker.com/r/sinfallas/qa-11x-hub-web) · **Optional Ingestion Client `.deb`:** manual Launchpad PPA payload `qa-11x-hub-ingest` on [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) · MIT License

---

## Architecture & Multi-Tenant Hardening

`qa-11x-hub` is a self-hosted DevSecOps governance and trend analytics portal (FastAPI + SQLAlchemy 2 async + Alembic + PostgreSQL 17 + KeyDB + Vue 3.5 + unprivileged Nginx) consolidating organizational QA-11X posture with **zero source-code upload** (`SEC-06`):

- **PostgreSQL 17 Multi-Tenant `FORCE RLS`:** All **11 tables** (`tenants`, `api_tokens`, `repositories`, `attestations`, `sarif_reports`, `idempotency_records`, `audit_log_worm`, `sarif_findings`, `compliance_manifests`, `ci_gate_runs`, `fleet_snapshots`) enforce `ENABLE ROW LEVEL SECURITY` + `FORCE ROW LEVEL SECURITY`. View `v_tenant_repository_posture` uses `security_invoker = true`. Runtime role `app_runtime_user` has `NOBYPASSRLS`, and SQLAlchemy's `after_begin` listener injects `set_config('app.current_tenant_id', :tid, true)` on every transaction.
- **RBAC, AES-256-GCM Vault & Direct Offline Cosign:** 3 roles (`OWNER`, `AUDITOR`, `INGESTOR`); AES-256-GCM Vault with tenant-bound AAD, keyring rotation (`HUB_VAULT_PREVIOUS_KEYS`), opaque HTTP `500` on `VaultError`, and `bytearray` zeroization; pure-Python offline Cosign v2/v3 verification (`domain/cosign.py`, ECDSA/Ed25519 `messageSignature` & `dsseEnvelope`, zero subprocess/Rekor); KeyDB ACL (`user default off` + dedicated healthcheck ACL), atomic Lua rate limits (`20/60s` auth fail, `120/60s` ingest), streaming pre-auth `413` body cap, `actor_id`-scoped post-commit 24h idempotency preserving HTTP `201`, `SEC-06` log provider token redaction, and cross-origin redirect header stripping.
- **Hardened Intra-Network TLSv1.3 Containers (`docker-compose.prod.yml`):** Enforces end-to-end intra-network **TLSv1.3 (`APSC-DV-001850`)** bootstrapped via `scripts/generate-internal-tls.sh`: `postgres:17-alpine` (`ssl=on` + `hostssl` + fail-closed `01-init-rls-role.sh`), `eqalpha/keydb` (`--port 0 --tls-port 6379`), ephemeral `db-migrate` job, HTTPS-only `https://api:8443` (`USER 10001`, direct `127.0.0.1:8000` port removed in prod, configurable `HUB_LATEST_QA11X_VERSION`), and Nginx web proxy (`USER 101`, `127.0.0.1:8080`, `proxy_ssl_verify on`, zero `v-html`, `/metrics -> 404`, strict CSP). Always pin multi-arch `@sha256:<DIGEST>` tags from Docker Hub in production.
- **Verification Baseline:** Backend & frontend unit suites (`>= 95%` coverage), `mutmut` L08 (`MSI >= 80%`), Playwright E2E (`375/768/1440px`), `qa-dast` OWASP ZAP, `hub_load.k6.js`, and a `5`-scenario `QA-LAB-11X-STD` offline lab.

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

Tokens passed on CLI argv (`--token`/`--token=*`/`--api-token`/`--api-token=*`) fail closed with exit code `2`; `--token-file` enforces mode `0600`/`0400`. `hub-ingest.sh` validates `need_val` before `shift 2`, defaults `--docker-network bridge` with regex validation, adds `--allow-insecure-http`, `-V`/`--version`, and `guard_non_root_host`; `hub_ingest_client.py` rejects URL credentials and IMDS/link-local targets, caps redirects (`<= 5`), artifact uploads (`16 MiB`), and response reads (`2 MiB`), redacts tokens, retries transient HTTP errors, and enforces single-artifact `--cosign-bundle`.

### Optional Launchpad PPA Package (`qa-11x-hub-ingest`)

`qa-11x-hub` ships a verified manual Launchpad.net payload manifest (`packaging/deb-payloads/qa-11x-hub-ingest/MANIFEST.json`, `policy: "manual-launchpad-ppa-only"`, `Architecture: all`, Ubuntu `24.04`/`26.04` + Debian `12`) installing `/usr/bin/qa-11x-hub-ingest -> /usr/share/qa-11x-hub-ingest/scripts/hub-ingest.sh` (verified via Pytest and BATS `readlink -f`). The Hub server itself (`api` + `web`) remains distributed strictly via multi-arch Docker Hub images.

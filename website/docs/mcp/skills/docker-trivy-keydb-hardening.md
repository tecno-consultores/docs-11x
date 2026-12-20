# Skill: `docker-trivy-keydb-hardening`

- **Slug:** `docker-trivy-keydb-hardening` · **Role:** Container security, Trivy IaC/CVE `0`-finding hardening, and KeyDB multi-threaded cache architecture.

## Activation Trigger
Load whenever authoring or auditing Dockerfiles, `docker-compose*.yml` manifests, Trivy IaC/CVE scans, non-root UID bind mounts, OpenVEX suppressions, or KeyDB/Redis runtime configurations.

## Key Invariants Enforced
- **Non-Root & Multi-Stage Lockfile Determinism (`QA-DOCKER-LOCK-01`):** Enforces unprivileged UID `10001` (`appuser`), frozen lockfile installs (`uv sync --frozen --no-dev`, `pnpm install --frozen-lockfile`, `npm ci`), `read_only: true`, `cap_drop: [ALL]`, `no-new-privileges:true`, `tmpfs` (`noexec,nosuid,nodev`), and offline post-build smoke tests (`id -u != 0`).
- **Trivy, CycloneDX SBOM & OpenVEX:** Targets `0` HIGH/CRITICAL findings in `scripts/auditar-infra.sh` (`aquasec/trivy:0.76.2`), preferring `.openvex.json` (`not_affected` with justification) over broad `.trivyignore` rules.
- **Hardened KeyDB (`eqalpha/keydb@sha256:6537505c...`, `v6.3.4`):** Caps `--maxmemory` at `75–80%` of container `mem_limit`, disables `FLUSHALL`/`FLUSHDB`/`CONFIG`/`DEBUG` in production (ephemeral QA `docker-compose.qa.yml` retains `EVAL`/`EVALSHA`/`FLUSHDB` for test isolation), and enforces `user default off` ACLs (pre-hashed `#<sha256>` or runtime `envsubst` to `0400` tmpfs — never literal `${ENV}` in mounted ACL files).

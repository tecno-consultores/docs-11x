# Local Sovereignty, Air-Gapped Readiness & Zero `docker.sock`

Every repository in the 11X Family — QA-11X, Ops-11X, and `docs-11x` — upholds **Local Sovereignty (`QA-GIT-GATE-01`)** as an architectural invariant.

---

## 1. `QA-GIT-GATE-01` (Zero Autonomous Push or Publish)

- **AI Agents & Scripts:** Always stop at a certified, clean **local `git commit`**. Never execute `git push`, `npm publish`, `wrangler deploy`, or APT uploads autonomously without an explicit human command.
- **GitHub Actions (`.github/workflows/ci.yml`):** Strictly **verification-only** (`permissions: contents: read`, `persist-credentials: false`, SHA-40 pinned actions). Remote CI never stores Cloudflare tokens, npm tokens, Docker Hub passwords, or GPG signing keys.
- **Cloudflare Pages Local Deploy (`docs-11x`, `qa-11x-website`, `ops-11x-website`):** Credentials live strictly in a local `.env.cloudflare` file (`chmod 600`, ignored in `.gitignore`), executed locally by the operator inside a pinned `read_only: true` Wrangler container mounting `site/:ro`.

---

## 2. Zero `/var/run/docker.sock` Exposure

- **QA Containers (`docker-compose.qa.yml`), Build Runners (`ops-11x-runner-host`), DR Drills, CrowdSec, Beszel, and AI Agents:** Strictly forbid mounting `/var/run/docker.sock`.
- **Host Orchestration:** Serialized labs (`qa-11x-lab`, `run-ops-lab.sh`, `run-dr-restore-drill.sh`, `fleet-sync.sh verify-contracts`) orchestrate disposable containers from the operator host (`QA_MAX_CONCURRENT_CONTAINERS=1`), never via Docker-in-Docker socket mounts.
- **Production Ingress Exception:** Traefik uses either per-app `file_provider` (zero socket) or an isolated read-only `docker-socket-proxy` (`CONTAINERS=1`, `POST=0`, `EXEC=0`, `AUTH=0`, `SECRETS=0`, `BUILD=0`) on an `internal: true` network.

---

## 3. Manual Launchpad.net Packaging & Air-Gapped Operation

- **Launchpad.net `.deb` Payloads & Live PPA (`ppa:sinfallas/stuff`):** `ops-11x`, `qa-11x-fleet-sync`, and `qa-11x-compliance-bundle` maintain verified `MANIFEST.json` payloads tested via BATS + rootless `kcov >= 95%`. Operators perform GPG signing and uploads manually to [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff), where signed packages (`ops-11x-target-host`, `ops-11x-runner-host`, `qa-11x-fleet-sync`, `qa-11x-compliance-bundle`) are live for Ubuntu 24.04 LTS (`noble`) and 26.04 LTS (`resolute`).
- **100% Air-Gapped Ready:**
  - `QA_OFFLINE=1` and `--network none` defaults across all verification containers.
  - Pre-fetched CLI caches (consumer-repo pattern `scripts/run-qa11x-cli.sh --prefetch-dir`, or `qa-11x-ci-adapters/core/qa-11x-ci-runner.sh` across multi-forge CI) and offline-bundled FINOS CALM `1.2` meta-schemas.
  - Air-gapped OpenGrep SAST (`sinfallas/base-sast-opengrep`), offline Cosign v3 (`--tlog-upload=false`), Zot OCI registry (Profile B) or `zstd` bundles (Profile C), and local Ollama + Bifrost AI Gateway.

# Maintaining `docs-11x` & Evergreen Documentation Policy

`tecno-consultores/docs-11x` is the unified, self-contained bilingual (EN `/` + ES `/es/`) Zensical technical documentation portal for the entire **11X Family**. This guide documents how maintainers and AI agents update, validate, export, and deploy `docs-11x` safely.

---

## 1. Portal Invariants & Strict Parity

Every change to `docs-11x` is validated fail-closed by `scripts/validate-docs.py` and `scripts/generate-llms-txt.py --check`:

1. **1:1 Bilingual Parity:** Every page under `website/docs/` (EN) must have an exact relative-path mirror under `website/docs-es/` (ES), declared identically in `zensical.toml` and `zensical.es.toml`, with byte-identical `stylesheets/extra.css`.
2. **Zero Internal Spec / Secret / Inbox Leakage:** Internal EARS specifications and the gitignored single-writer proposals inbox stay strictly outside `docs_dir` and never appear in published Markdown, `llms.txt`, `llms-full.txt`, PDF/ePUB exports, or compiled `site/`. All public files enforce `SEC-06` zero-secret scanning.
3. **Phase 2 Redirect Slug Stability:** Never rename or delete frozen Phase 2 target slugs (`/qa-11x/quickstart/`, `/qa-11x/blueprints/`, `/qa-11x/security/`, `/qa-11x/repos/<slug>/`, `/mcp/`, `/mcp/skills/<slug>/`) targeted by permanent `301` redirects from `qa-11x.tecnoconsultores.net`.
4. **Pure Thin-Repo, Offline SSG & First-Party Edge Telemetry:** Zero vendored `.agents/scripts/` copies; Zensical runs offline (`--clean --strict`, `font = false`, `anchor_linenums = false`) with OWASP OSHP `_headers` and WCAG 2.1/2.2 AA contrast. First-party cookieless observability uses a fail-open Cloudflare Pages middleware (`functions/_middleware.ts`) bound via `wrangler.toml` (`WEBS_ANALYTICS` -> `webs_telemetry`, zero raw IP, zero raw `User-Agent`, zero cookies, zero non-UTM query params, `SEC-06`) and filtered by `website/docs/_routes.json` (`site/_routes.json`) so static assets bypass Workers invocations.

---

## 2. Single-Writer Proposals Workflow (Cross-Project Updates)

To prevent multi-repo race conditions, stale `llms.txt` files, and broken EN/ES parity, **`docs-11x` operates under a strict Single-Writer Model**:

- **Sibling-Project Agents (`qa-11x`, `ops-11x`, `HostGrid`, `mygit`, Fleet MCPs, Labs):**
  - May read `website/docs/llms.txt` and `website/docs/` **strictly read-only** for cross-project references.
  - Must **never** edit tracked files, run Docker QA, commit, or deploy inside `docs-11x`.
  - Deposit a self-contained, secret-free (`SEC-06`) Markdown proposal into the gitignored local proposals inbox declared in root `AGENTS.md` / `CONTRIBUTING.md` (naming format `YYYY-MM-DD-<project>-<slug>.md`).
- **Strict Proposal Admission Criteria:**
  - **Open a proposal ONLY for:** new repositories, new or renamed CLI commands / MCP tools / skills, architectural or behavioral changes, new frozen contracts, security-control additions, or new laboratory workflows.
  - **NEVER open a proposal for:** patch or minor SemVer bumps, OCI `sha256:` digest rotations, Git commit SHAs, CI workflow run fixes, or volatile test-count / MSI snapshot refreshes.
- **Dedicated `docs-11x` Session Responsibilities:**
  1. Verify every technical claim read-only against the source sibling repository.
  2. Apply 1:1 EN + ES updates in strict evergreen style.
  3. Regenerate `llms.txt` (`<= 4,096 B`) and `llms-full.txt`, co-evolve unit tests and `CHANGELOG.{md,es.md}`, and pass full Rule Zero Docker QA + `certify_11x_gate`.
  4. Archive processed proposals into the local gitignored archive folder documented in root `AGENTS.md`.

---

## 3. Evergreen Documentation Policy (`DOCS-VAL-EVERGREEN` — Fail-Closed)

Public documentation under `website/docs/`, `website/docs-es/`, and PDF/ePUB cover subtitles in `scripts/export_renderer.py` stays **100% evergreen** so live registries (GitHub Releases, npmjs, PyPI, Official MCP Registry, Docker Hub, Launchpad PPA) remain the single authoritative source for current versions and digests.

`scripts/evergreen_rules.py` (wired into `scripts/validate-docs.py`) fails closed with exit code `1` and finding code **`DOCS-VAL-EVERGREEN`** whenever any forbidden pattern appears:

| Category | Forbidden in Public Docs (Blocked Fail-Closed) | Allowed Evergreen Replacement |
| :--- | :--- | :--- |
| **11X Release Versions** | Volatile SemVer badges/tags on 11X products, packages, images, MCP registry refs, or GitHub tag URLs (`@X.Y.Z`, `==X.Y.Z`, `:X.Y.Z`, `/releases/tag/vX.Y.Z`) | Evergreen product/package names + `/releases/latest`, npmjs, PyPI, Docker Hub, Official MCP Registry, Launchpad PPA links (`npx -y @sinfallas/mcp-qa-11x@latest`, `uv tool install mygit-cli`). |
| **OCI & Artifact Digests** | Hardcoded `sha256:<hex>` digests or bare 64-hex hashes | Explicit `@sha256:<DIGEST>` placeholder + instruction to resolve live digests via `docker buildx imagetools inspect` or `qa-11x-fleet-sync`. |
| **Git SHAs & CI Runs** | Short/full Git commit SHAs and ephemeral GitHub Actions run URLs | Stable branch/workflow names and architectural contracts. |
| **CI Counters** | Volatile test counts, exact MSI percentages, or asset counts | Mandatory engineering bars (`>= 95%` line+branch coverage, `MSI >= 80%`, `0 HIGH/CRITICAL`, `CC <= 5`). |
| **Standards & Runtimes** | — *(preserved without false positives)* | External standards (`SARIF 2.1.0`, `DISA STIG V6R5`, `OWASP ASVS 5.0`, `CycloneDX 1.5`, `NIST OSCAL 1.1.3`, `PostgreSQL 17`, `TLS 1.3`, `WCAG 2.2 AA`), frozen contract filenames (`contracts/v1.0.0-freeze.json`), minimum runtimes (`Python >= 3.12`, `Node.js >= 24`), and 1–2 segment runtime tracks (`sinfallas/base-python-uv:3.15`, `sinfallas/base-node-ionic:26`). |

!!! info "Infrastructure Exception (`Rule Zero` / `SEC-08`)"
    Executable infrastructure files (`docker-compose.qa.yml`, `docker-compose.docs.yml`, `website/deployer/Dockerfile`, `scripts/run-qa11x-cli.sh`) and historical `CHANGELOG.{md,es.md}` entries **must remain pinned** by real `@sha256:` digests / versions and are intentionally outside `DOCS-VAL-EVERGREEN`.

---

## 4. Local Validation, Exports & Cloudflare Deployment

All checks run offline inside serialized non-root Docker (`QA_MAX_CONCURRENT_CONTAINERS=1`, `--network none`). On hosts without GNU `make`, run the equivalent `docker compose` command or wrapper script directly:

| Task | Command | Verification Scope |
| :--- | :--- | :--- |
| **Python, Bash & Edge Lint** | `make qa-lint` | `ruff` (`C901 <= 5`), `mypy --strict`, `radon cc/mi` Grade A, `bandit` `0`, `shellcheck -x`, `shfmt -i 2 -ci`, `qa-edge` (`tsc --noEmit --strict`, `prettier --check`) |
| **Unit & Coverage Suites** | `make qa-unit` | `pytest >= 95%` line+branch across all Python scripts (`generate-llms-txt.py`, `validate-docs.py`, `evergreen_rules.py`, `brand_rules.py`, `export_renderer.py`, `export-docs.py`), BATS + rootless `kcov >= 95%`, and `qa-edge` Node test coverage `>= 95%` on `functions/_middleware.ts` |
| **Regenerate AI Endpoints** | `make docs-llms` | Deterministic `website/docs/llms.txt` (`<= 4,096 B`) + `website/docs/llms-full.txt` (`--check` fail-closed) |
| **Offline Zensical Build & Check** | `make docs-build && make docs-check` | EN (`/`) + ES (`/es/`) `--clean --strict`, `validate-docs.py --site-dir site` (incl. `_headers` & `_routes.json`), `0` spec leaks, `deploy-cloudflare.sh --dry-run` |
| **Trimodal Offline Lab** | `./scripts/run-docs-lab.sh --json` | Virgin, Nominal, and Degraded portal fixtures + `--json` token budgets (`PASS <= 2 KB`) |
| **Offline PDF & ePUB 3 Books** | `./scripts/build-exports.sh --lang all --volumes all` | `7` volumes × `2` languages (`complete`, `qa-11x`, `ops-11x`, `integration`, `mcp`, `mygit`, `development`) + `SHA256SUMS.txt` + `manifest.json` |
| **Clean L1 Caches & `site/`** | `make clean` (`rm -rf site .cache`) | Purge compiled `site/` before `certify_11x_gate` and local commits |
| **Sovereign Cloudflare Deploy** | `./scripts/deploy-cloudflare.sh --production --build --with-exports` | Local hardened `--read-only` Wrangler container mounting `site/:ro`, `wrangler.toml:ro`, and `functions/:ro` with `chmod 0600` `.env.cloudflare` (never run in CI) |

!!! tip "Always Purge `site/` Before `certify_11x_gate`"
    Compiled Zensical JavaScript bundles inside `site/` must stay untracked and purged before running `audit_security_stig_owasp` or `certify_11x_gate`. Rebuild `site/` + exports during the final explicit human deploy step (`./scripts/deploy-cloudflare.sh --production --build --with-exports`), then purge the Cloudflare edge cache and clean `site/` afterward.

Back to: [Control Planes & Multi-Repo Governance](index.md) · [Downloads (PDF & ePUB 3)](../downloads.md).

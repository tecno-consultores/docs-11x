<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (C) 2026 Tecno Consultores -->

# 🧪 Testing & Verification Guide — `docs-11x`

> 🌐 **Language:** **English (Canonical)** · [🇪🇸 Leer en Español](TESTING.es.md)

`docs-11x` enforces **Standard QA-11X (Tier: `enterprise`, Pure Thin-Repo)** with strict **Rule Zero** execution: every linter, typechecker, static build, unit suite, Bash coverage run, Trivy scan, and trimodal lab executes inside serialized non-root ephemeral Docker containers (`QA_MAX_CONCURRENT_CONTAINERS=1`, `--network none` offline).

## 1. Verification Commands (`Makefile` & Direct Docker)

| Gate | Command | Mandatory Threshold |
| :--- | :--- | :--- |
| Python, Bash & Edge Static Lint | `make qa-lint` | `ruff` (`C901 <= 5`), `mypy --strict`, `radon` Grade A (`CC`/`MI`), `bandit` 0 findings, `shellcheck -x`, `shfmt -i 2 -ci`, `qa-edge` (`tsc --noEmit --strict`, `prettier --check`) |
| Python Unit & Contract Tests | `make qa-unit` | `pytest` `>= 95.0%` line + branch coverage on `scripts/` |
| Bash Unit Tests + Coverage | `make qa-unit` | `bats` + rootless `kcov >= 95.0%` line coverage (`.agents/.cache/coverage/bash.xml`, Anti-XXE sanitized) |
| Edge Middleware Unit Tests | `make qa-unit` | `qa-edge` (`node --test --experimental-test-coverage >= 95.0%` lines/branches/functions on `functions/_middleware.ts`) |
| Offline Zensical Dual Build | `make docs-build` | Deterministic `llms.txt` (`<= 4,096 B`) + `llms-full.txt`, `validate-docs.py` PASS, Zensical EN (`/`) + ES (`/es/`) `--clean --strict` |
| Built Artifact & Spec Leak Gate | `make docs-check` | Verifies `site/{index.html,es/index.html,_headers,_routes.json,llms.txt,llms-full.txt,sitemap.xml,es/sitemap.xml}`, `0` `*spec*` leaks, `deploy-cloudflare.sh --dry-run` |
| Offline Trimodal Lab | `make qa-lab` | `./scripts/run-docs-lab.sh [--json]` exercising Virgin, Nominal, and Degraded fixtures + JSON byte budgets (`PASS <= 2 KB`, `FAIL <= 8 KB`) |
| Architecture & IaC Security | `make validate-calm` & `./scripts/auditar-infra.sh` | FINOS CALM `architecture/docs-11x.calm.json` PASS + Trivy IaC/FS `0` HIGH/CRITICAL findings |
| Full Certification | `make certify` | `./scripts/run-qa11x-cli.sh certify --project-path /app --offline` |

## 2. Running Without Host `make`

Every `Makefile` target delegates to `docker compose` or executable scripts in `scripts/`. When `make` is not installed on the host, invoke `docker compose -f docker-compose.qa.yml run --rm -T -u "$(id -u):$(id -g)" ...` or the scripts directly (`./scripts/run-docs-lab.sh`, `./scripts/deploy-cloudflare.sh --dry-run`, `./scripts/run-qa11x-cli.sh`).

## 3. Workspace Hygiene

Always run `make clean` (or `./scripts/limpieza.sh` + `rm -rf site .cache`) before local commits to purge compiled `site/` and Level-1 technical caches while preserving human reports and Docker images.

# `qa-11x-ci-adapters` — Verification-Only Multi-Forge CI Adapters

- **Repository:** [`tecno-consultores/qa-11x-ci-adapters`](https://github.com/tecno-consultores/qa-11x-ci-adapters)
- **Distribution:** [GitHub Releases](https://github.com/tecno-consultores/qa-11x-ci-adapters/releases/latest) (pinned by SHA-40; integrates `@sinfallas/mcp-qa-11x`, `48` static rules incl. `QA-IGNORE-FORBIDDEN`, `SEC-FAIL-CLOSED-HTTP` & `QA-UI-I18N-01`) · **Stack:** Pure Python stdlib (`dependencies = []`) + Bash (`core/qa-11x-ci-runner.sh`) + YAML Templates · MIT License

---

## Purpose & Supported Platforms

`qa-11x-ci-adapters` mirrors QA-11X proportional AST gates (`docs-only` / `pr-targeted` / `nightly-full` / `full-regression`) across **7 non-GitHub CI platforms** with **zero new Docker images**, automatic provider/event/diff detection in `core/qa-11x-ci-runner.sh`, and **strictly zero deployment or push permissions** (`QA-GIT-GATE-01`):

- **GitLab CI/CD Components:** `templates/qa-11x-gate/template.yml` (emits GitLab SAST **`15.2.5`** by default via `core/_sarif_renderers.py` matching `schemas/gitlab-sast.v15.schema.json`, plus Code Quality JSON)
- **Azure DevOps Pipelines:** `azure-pipelines/qa-11x-gate.yml` (`##vso[task.logissue]` annotations)
- **Bitbucket Pipelines:** `bitbucket/qa-11x-gate.yml` (Code Insights JSON capped at `1,000` annotations)
- **Forgejo / Gitea Actions:** `forgejo/qa-11x-gate/action.yml` (`::error` / `::warning` annotations)
- **Jenkins:** `jenkins/Jenkinsfile.qa-11x` (Verification-Only Declarative Pipeline)
- **CircleCI:** `circleci/qa-11x-gate.yml` (Verification-Only workflow config)
- **Buildkite:** `buildkite/qa-11x-gate.yml` (Verification-Only pipeline steps)

## Per-Provider Consumption & Mirroring Matrix

Every platform reuses digest-pinned `sinfallas/base-bash-qa`, `sinfallas/base-python-uv:3.15`, `sinfallas/base-node-ionic:26`, and `sinfallas/remote-graphify` containers with **zero new OCI images**:

| Platform | Direct GitHub Consumption | Mirror Requirement | Runner Distribution & Native Outputs |
| :--- | :---: | :--- | :--- |
| **Forgejo / Gitea Actions** | **Yes** (HTTPS GitHub or mirror, SHA-40 pinned) | Optional | Automatic via `${{ github.action_path }}/../../core/qa-11x-ci-runner.sh`; emits `::error`/`::warning`, `GITHUB_STEP_SUMMARY`, and `ci_gate_result.json`. |
| **Azure DevOps Pipelines** | **Yes** (`type: github` repository resource) | Optional | Explicit `checkout: qa11xAdapters` (`fetchDepth: 1`, `persistCredentials: false`, `path: _qa11x_adapters`); stages `*.sarif` in native **`CodeAnalysisLogs`** artifact (SARIF SAST Scans Tab), `##vso[task.logissue]`, `PublishTestResults@2`, and `PublishCodeCoverageResults@2`. |
| **GitLab CI/CD Components** | **No** *(GitLab native limitation)* | **Mandatory GitLab mirror** | **Option A:** fail-closed SHA-40 `git checkout --detach` inside pinned `sinfallas/base-bash-qa@sha256:...` — or **Option B (air-gapped):** vendored `runner_path` (+ optional 64-hex `runner_sha256`). |
| **Bitbucket Pipelines** | Snippet + SHA-40 / vendored | Optional | **Option A:** fail-closed SHA-40 `git checkout --detach` inside pinned `sinfallas/base-bash-qa@sha256:...` — or **Option B:** vendored `QA_RUNNER_PATH` (+ optional 64-hex `QA_RUNNER_SHA256`). |
| **Jenkins / CircleCI / Buildkite** | Template + SHA-40 / vendored | Optional | `jenkins/Jenkinsfile.qa-11x`, `circleci/qa-11x-gate.yml`, `buildkite/qa-11x-gate.yml` — provider/event/diff auto-detection in `core/qa-11x-ci-runner.sh`, `ci-gate-result.v1.schema.json` enum parity, statically verified (`0` deploy/push steps). |

## CLI Surface & Frozen Contracts

```bash
# Run proportional offline verification gate emitting ci_gate_result.json (1.0.0)
# Optional: --cosign-bundle <path> and --hub-ingest-script <path>
./core/qa-11x-ci-runner.sh --tier auto --base-ref main --export-format gitlab --json

# 1) Convert sanitized SARIF 2.1.0 with OpenVEX filtering (mutually exclusive mode)
python3 core/sarif_to_ci.py \
  --input .agents/.cache/sarif/audit.sarif \
  --format gitlab-sast \
  --openvex .openvex.json \
  --output gl-sast-report.json

# 2) Verify detached Wave 5 Cosign sidecar offline
python3 core/sarif_to_ci.py \
  --verify-cosign-bundle .agents/artifacts/pr_verdict_attestation.json.cosign.bundle \
  --cosign-artifact .agents/artifacts/pr_verdict_attestation.json \
  --json

# 3) Emit frozen ci_gate_result.json (schema 1.0.0) with mutation telemetry
python3 core/sarif_to_ci.py \
  --mutation-summary .agents/.cache/mutation_summary.json \
  --emit-ci-result .agents/artifacts/ci_gate_result.json

# Validate adapter YAML templates against zizmor, verification-only, and fleet.lock parity rules
# Supports --limit <N> (default 20) and --full (QA-AI-TOKEN-ECON-01)
python3 core/validate_adapters.py --fleet-lock ../qa-11x-fleet-sync/dist/fleet.lock.json --json --limit 20
```

- **Exit Codes:** `0` PASS, `1` gate failure / invalid input / security rule violation.
- **Security Rules & Hardening (`validate_adapters.py` / `sarif_to_ci.py`):** Blocks `git push`, `publish`, `wrangler deploy`, `kubectl apply`, `terraform/tofu apply`, `docker push`, `permissions: write-all` (`ADAPTER-VERIFY-ONLY`), `npm`/`npx` (`ADAPTER-NPM-FORBIDDEN`), unpinned images (`ADAPTER-IMAGE-UNPINNED`), missing timeouts (`ADAPTER-TIMEOUT-MISSING`), duplicate YAML keys (`ADAPTER-YAML-DUP-KEY`), `SEC-CI-ACTION-REF`, `SEC-CI-PR-TARGET-01`, `SEC-CI-ARTIPACKED-01`, `SEC-CI-INJECT-01`, `QA-CI-ESCAPE-01`, `QA-DOCKER-LOOP-01`, and `ADAPTER-FLEET-DRIFT`. Isolates untrusted PR `generate_pr_verdict.py` execution inside a `--network none` `/app:ro` container with zero signing keys mounted (removing `|| true`), delegates trusted signing to `core/sarif_to_ci.py --sign-attestation`, enforces Anti-XXE + `16 MiB` coverage XML cap and sensitive-root `SEC-PATH-01`, and ships unit (`>= 95%` cov), provider BATS, `mutmut` (`>= 80%` MSI), and a `5`-scenario `QA-LAB-11X-STD` offline lab.
- **Schemas Produced (`schemas/`):** `ci-gate-result.v1.schema.json` (`1.0.0`, incl. `mutation_msi_pct`/`mutation_mode`), `gitlab-sast.v15.schema.json`, `gitlab-codequality.v1.schema.json`, and `bitbucket-code-insights.v1.schema.json`.

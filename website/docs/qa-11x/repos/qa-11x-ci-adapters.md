# `qa-11x-ci-adapters` — Verification-Only Multi-Forge CI Adapters

- **Repository:** [`tecno-consultores/qa-11x-ci-adapters`](https://github.com/tecno-consultores/qa-11x-ci-adapters)
- **Version:** `v1.1.1` (runner pinned to `@sinfallas/mcp-qa-11x@3.24.0`, `46` static rules incl. `QA-IGNORE-FORBIDDEN`) · **Stack:** Pure Python stdlib (`dependencies = []`) + Bash (`core/qa-11x-ci-runner.sh`) + YAML Templates · MIT License

---

## Purpose & Supported Platforms

`qa-11x-ci-adapters` mirrors QA-11X proportional AST gates (`docs-only` / `pr-targeted` / `nightly-full` / `full-regression`) across 4 non-GitHub CI platforms with **zero new Docker images** and **strictly zero deployment or push permissions** (`QA-GIT-GATE-01`):

- **GitLab CI/CD Components:** `templates/qa-11x-gate/template.yml` (outputs GitLab SAST `v15.0.7` & Code Quality JSON)
- **Azure DevOps Pipelines:** `azure-pipelines/qa-11x-gate.yml` (`##vso[task.logissue]` annotations)
- **Bitbucket Pipelines:** `bitbucket/qa-11x-gate.yml` (Code Insights JSON capped at `1,000` annotations)
- **Forgejo / Gitea Actions:** `forgejo/qa-11x-gate/action.yml` (`::error` / `::warning` annotations)

## CLI Surface & Frozen Contracts

```bash
# Run proportional offline verification gate emitting ci_gate_result.json (1.0.0)
./core/qa-11x-ci-runner.sh --tier auto --base-ref main --export-format gitlab --json

# Convert sanitized SARIF 2.1.0 + OpenVEX + coverage + mutation summary to CI report
python3 core/sarif_to_ci.py \
  --input .agents/.cache/sarif/audit.sarif \
  --format gitlab-sast \
  --openvex .openvex.json \
  --mutation-summary .agents/.cache/mutation_summary.json \
  --verify-cosign-bundle .agents/artifacts/pr_verdict_attestation.json.cosign.bundle \
  --emit-ci-result .agents/artifacts/ci_gate_result.json

# Validate adapter YAML templates against zizmor, verification-only, and fleet.lock parity rules
python3 core/validate_adapters.py --fleet-lock ../qa-11x-fleet-sync/dist/fleet.lock.json --json
```

- **Exit Codes:** `0` PASS, `1` gate failure / invalid input / security rule violation.
- **Security Rules Enforced (`validate_adapters.py`):** Blocks `git push`, `publish`, `wrangler deploy`, `kubectl apply`, `terraform/tofu apply`, `docker push`, `permissions: write-all` (`ADAPTER-VERIFY-ONLY`), `npm`/`npx` (`ADAPTER-NPM-FORBIDDEN`), unpinned images (`ADAPTER-IMAGE-UNPINNED`), missing timeouts (`ADAPTER-TIMEOUT-MISSING`), duplicate YAML keys (`ADAPTER-YAML-DUP-KEY`), `SEC-CI-ACTION-REF`, `SEC-CI-PR-TARGET-01`, `SEC-CI-ARTIPACKED-01`, `SEC-CI-INJECT-01`, `QA-CI-ESCAPE-01`, `QA-DOCKER-LOOP-01`, and `ADAPTER-FLEET-DRIFT`.
- **Schemas Produced (`schemas/`):** `ci-gate-result.v1.schema.json` (`1.0.0`, incl. `mutation_msi_pct`/`mutation_mode`), `gitlab-sast.v15.schema.json`, `gitlab-codequality.v1.schema.json`, and `bitbucket-code-insights.v1.schema.json`.

# `qa-11x-ci-adapters` — Adaptadores CI Multi-Forja Solo Verificación

- **Repositorio:** [`tecno-consultores/qa-11x-ci-adapters`](https://github.com/tecno-consultores/qa-11x-ci-adapters)
- **Distribución:** [GitHub Releases](https://github.com/tecno-consultores/qa-11x-ci-adapters/releases/latest) (fijado por SHA-40; integra `@sinfallas/mcp-qa-11x`, `48` reglas estáticas incl. `QA-IGNORE-FORBIDDEN`, `SEC-FAIL-CLOSED-HTTP` y `QA-UI-I18N-01`) · **Stack:** Python stdlib puro (`dependencies = []`) + Bash (`core/qa-11x-ci-runner.sh`) + Plantillas YAML · Licencia MIT

---

## Propósito y Plataformas Soportadas

`qa-11x-ci-adapters` replica las compuertas proporcionales AST de QA-11X (`docs-only` / `pr-targeted` / `nightly-full` / `full-regression`) en **7 plataformas CI fuera de GitHub** con **cero imágenes Docker nuevas**, autodetección de proveedor/evento/diff en `core/qa-11x-ci-runner.sh` y **cero permisos de despliegue o `git push`** (`QA-GIT-GATE-01`):

- **GitLab CI/CD Components:** `templates/qa-11x-gate/template.yml` (emite GitLab SAST **`15.2.5`** por defecto vía `core/_sarif_renderers.py` alineado con `schemas/gitlab-sast.v15.schema.json`, más Code Quality JSON)
- **Azure DevOps Pipelines:** `azure-pipelines/qa-11x-gate.yml` (anotaciones `##vso[task.logissue]`)
- **Bitbucket Pipelines:** `bitbucket/qa-11x-gate.yml` (Code Insights JSON limitado a `1,000` anotaciones)
- **Forgejo / Gitea Actions:** `forgejo/qa-11x-gate/action.yml` (anotaciones `::error` / `::warning`)
- **Jenkins:** `jenkins/Jenkinsfile.qa-11x` (Pipeline Declarativo Solo Verificación)
- **CircleCI:** `circleci/qa-11x-gate.yml` (Configuración de workflow Solo Verificación)
- **Buildkite:** `buildkite/qa-11x-gate.yml` (Pasos de pipeline Solo Verificación)

## Matriz de Consumo y Espejado por Proveedor

Cada plataforma reutiliza contenedores pineados por digest (`sinfallas/base-bash-qa`, `sinfallas/base-python-uv:3.15`, `sinfallas/base-node-ionic:26` y `sinfallas/remote-graphify`) con **cero imágenes OCI nuevas**:

| Plataforma | Consumo Directo desde GitHub | Requisito de Espejo | Distribución del Runner y Salidas Nativas |
| :--- | :---: | :--- | :--- |
| **Forgejo / Gitea Actions** | **Sí** (HTTPS GitHub o espejo, pineado SHA-40) | Opcional | Automático vía `${{ github.action_path }}/../../core/qa-11x-ci-runner.sh`; emite `::error`/`::warning`, `GITHUB_STEP_SUMMARY` y `ci_gate_result.json`. |
| **Azure DevOps Pipelines** | **Sí** (recurso de repositorio `type: github`) | Opcional | `checkout: qa11xAdapters` explícito (`fetchDepth: 1`, `persistCredentials: false`, `path: _qa11x_adapters`); publica `*.sarif` en el artefacto nativo **`CodeAnalysisLogs`** (pestaña SARIF SAST Scans), `##vso[task.logissue]`, `PublishTestResults@2` y `PublishCodeCoverageResults@2`. |
| **GitLab CI/CD Components** | **No** *(limitación nativa de GitLab)* | **Espejo GitLab obligatorio** | **Opción A:** `git checkout --detach` fail-closed por SHA-40 dentro de `sinfallas/base-bash-qa@sha256:...` — u **Opción B (air-gapped):** `runner_path` vendoreado (+ `runner_sha256` 64-hex opcional). |
| **Bitbucket Pipelines** | Snippet + SHA-40 / vendoreado | Opcional | **Opción A:** `git checkout --detach` fail-closed por SHA-40 dentro de `sinfallas/base-bash-qa@sha256:...` — u **Opción B:** `QA_RUNNER_PATH` vendoreado (+ `QA_RUNNER_SHA256` 64-hex opcional). |
| **Jenkins / CircleCI / Buildkite** | Plantilla + SHA-40 / vendoreado | Opcional | `jenkins/Jenkinsfile.qa-11x`, `circleci/qa-11x-gate.yml`, `buildkite/qa-11x-gate.yml` — autodetección de proveedor/evento/diff en `core/qa-11x-ci-runner.sh`, paridad de enums en `ci-gate-result.v1.schema.json`, verificación estática (`0` pasos de despliegue/push). |

## Interfaz CLI y Contratos Congelados

```bash
# Ejecutar compuerta proporcional offline emitiendo ci_gate_result.json (1.0.0)
# Opcionales: --cosign-bundle <ruta> y --hub-ingest-script <ruta>
./core/qa-11x-ci-runner.sh --tier auto --base-ref main --export-format gitlab --json

# 1) Convertir SARIF 2.1.0 saneado con filtrado OpenVEX (modo mutuamente excluyente)
python3 core/sarif_to_ci.py \
  --input .agents/.cache/sarif/audit.sarif \
  --format gitlab-sast \
  --openvex .openvex.json \
  --output gl-sast-report.json

# 2) Verificar sidecar Cosign Wave 5 desacoplado en modo offline
python3 core/sarif_to_ci.py \
  --verify-cosign-bundle .agents/artifacts/pr_verdict_attestation.json.cosign.bundle \
  --cosign-artifact .agents/artifacts/pr_verdict_attestation.json \
  --json

# 3) Emitir ci_gate_result.json congelado (esquema 1.0.0) con telemetría de mutación
python3 core/sarif_to_ci.py \
  --mutation-summary .agents/.cache/mutation_summary.json \
  --emit-ci-result .agents/artifacts/ci_gate_result.json

# Validar plantillas YAML contra zizmor, reglas verification-only y paridad fleet.lock
# Soporta --limit <N> (por defecto 20) y --full (QA-AI-TOKEN-ECON-01)
python3 core/validate_adapters.py --fleet-lock ../qa-11x-fleet-sync/dist/fleet.lock.json --json --limit 20
```

- **Códigos de salida:** `0` PASS, `1` fallo de compuerta / entrada inválida / violación de seguridad.
- **Reglas de Seguridad y Endurecimiento (`validate_adapters.py` / `sarif_to_ci.py`):** Bloquea `git push`, `publish`, `wrangler deploy`, `kubectl apply`, `terraform/tofu apply`, `docker push`, `permissions: write-all` (`ADAPTER-VERIFY-ONLY`), `npm`/`npx` (`ADAPTER-NPM-FORBIDDEN`), imágenes sin pinear (`ADAPTER-IMAGE-UNPINNED`), falta de timeouts (`ADAPTER-TIMEOUT-MISSING`), claves YAML duplicadas (`ADAPTER-YAML-DUP-KEY`), `SEC-CI-ACTION-REF`, `SEC-CI-PR-TARGET-01`, `SEC-CI-ARTIPACKED-01`, `SEC-CI-INJECT-01`, `QA-CI-ESCAPE-01`, `QA-DOCKER-LOOP-01` y `ADAPTER-FLEET-DRIFT`. Aísla la ejecución de `generate_pr_verdict.py` en PRs no confiables dentro de un contenedor `--network none` `/app:ro` sin claves de firma montadas (eliminando `|| true`), delega la firma confiable a `core/sarif_to_ci.py --sign-attestation`, impone Anti-XXE + tope XML de `16 MiB` y `SEC-PATH-01` de raíces sensibles, e incluye pruebas unitarias (`>= 95%` cob.), BATS de proveedor, `mutmut` (`>= 80%` MSI) y laboratorio offline `QA-LAB-11X-STD` de `5` escenarios.
- **Esquemas Producidos (`schemas/`):** `ci-gate-result.v1.schema.json` (`1.0.0`, incl. `mutation_msi_pct`/`mutation_mode`), `gitlab-sast.v15.schema.json`, `gitlab-codequality.v1.schema.json` y `bitbucket-code-insights.v1.schema.json`.

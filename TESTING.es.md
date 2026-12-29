<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (C) 2026 Tecno Consultores -->

# 🧪 Guía de Pruebas y Verificación — `docs-11x`

> 🌐 **Idioma:** [🇬🇧 Read in English](TESTING.md) · **Español (Espejo)**

`docs-11x` aplica **Standard QA-11X (Tier: `enterprise`, Pure Thin-Repo)** con ejecución estricta bajo **Regla Cero**: cada linter, verificador de tipos, compilación estática, suite unitaria, cobertura Bash, escaneo Trivy y laboratorio trimodal corre dentro de contenedores Docker efímeros no-root serializados (`QA_MAX_CONCURRENT_CONTAINERS=1`, `--network none` offline).

## 1. Comandos de Verificación (`Makefile` y Docker Directo)

| Compuerta | Comando | Umbral Obligatorio |
| :--- | :--- | :--- |
| Lint Estático Python, Bash y Edge | `make qa-lint` | `ruff` (`C901 <= 5`), `mypy --strict`, `radon` Grado A (`CC`/`MI`), `bandit` 0 hallazgos, `shellcheck -x`, `shfmt -i 2 -ci`, `qa-edge` (`tsc --noEmit --strict`, `prettier --check`) |
| Pruebas Unitarias Python | `make qa-unit` | `pytest` `>= 95.0%` cobertura de líneas + ramas en `scripts/` |
| Pruebas Unitarias Bash + Cobertura | `make qa-unit` | `bats` + `kcov` sin privilegios `>= 95.0%` cobertura (`.agents/.cache/coverage/bash.xml`, saneado Anti-XXE) |
| Pruebas Unitarias Edge Middleware | `make qa-unit` | `qa-edge` (`node --test --experimental-test-coverage >= 95.0%` líneas/ramas/funciones en `functions/_middleware.ts`) |
| Compilación Dual Offline Zensical | `make docs-build` | `llms.txt` (`<= 4,096 B`) + `llms-full.txt` deterministas, `validate-docs.py` PASS, Zensical EN (`/`) + ES (`/es/`) `--clean --strict` |
| Compuerta de Artefactos y Specs | `make docs-check` | Verifica `site/{index.html,es/index.html,_headers,_routes.json,llms.txt,llms-full.txt,sitemap.xml,es/sitemap.xml}`, `0` fugas `*spec*`, `deploy-cloudflare.sh --dry-run` |
| Laboratorio Trimodal Offline | `make qa-lab` | `./scripts/run-docs-lab.sh [--json]` validando escenarios Virgin, Nominal y Degraded + presupuestos JSON (`PASS <= 2 KB`, `FAIL <= 8 KB`) |
| Arquitectura y Seguridad IaC | `make validate-calm` y `./scripts/auditar-infra.sh` | FINOS CALM `architecture/docs-11x.calm.json` PASS + Trivy IaC/FS `0` hallazgos HIGH/CRITICAL |
| Certificación Completa | `make certify` | `./scripts/run-qa11x-cli.sh certify --project-path /app --offline` |

## 2. Ejecución Sin `make` en el Host

Cada objetivo del `Makefile` delega en `docker compose` o scripts ejecutables en `scripts/`. Si `make` no está instalado en el host, invoca `docker compose -f docker-compose.qa.yml run --rm -T -u "$(id -u):$(id -g)" ...` o los scripts directamente (`./scripts/run-docs-lab.sh`, `./scripts/deploy-cloudflare.sh --dry-run`, `./scripts/run-qa11x-cli.sh`).

## 3. Higiene del Espacio de Trabajo

Ejecuta `make clean` (o `./scripts/limpieza.sh` + `rm -rf site .cache`) antes de cada commit local para purgar `site/` y cachés técnicas Nivel 1 preservando reportes e imágenes Docker.

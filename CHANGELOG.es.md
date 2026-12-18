<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (C) 2026 Tecno Consultores -->

# 📜 Historial de Cambios — `docs-11x`

> 🌐 **Idioma:** [🇬🇧 Read in English](CHANGELOG.md) · **Español (Espejo)**

Todos los cambios relevantes de `tecno-consultores/docs-11x` se documentan aquí siguiendo [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y [Versionado Semántico](https://semver.org/).

## [Unreleased]

### Corregido
- Se reemplazaron las invocaciones bloqueadas `npm install` / `npx` en `scripts/run-qa11x-cli.sh` (`--prefetch-dir` y respaldo `QA_OFFLINE=0`) por `pnpm add --dir /qa11x-cli --ignore-scripts` y `pnpm dlx --yes` para plena compatibilidad con la imagen endurecida `sinfallas/base-node-ionic:26` en GitHub Actions CI, bloqueado con pruebas de regresión en Python y BATS.

### Añadido
- Implementación inicial **Fase 1** del portal unificado de documentación técnica bilingüe (EN `/` + ES `/es/`) en Zensical para toda la Familia 11X (`https://docs-11x.tecnoconsultores.net/`), certificado bajo **Standard QA-11X Enterprise Pure Thin-Repo** (`SPEC-DOCS-11X`).
- Configuraciones duales `zensical.toml` y `zensical.es.toml` con 5 pestañas superiores (`navigation.tabs`), `font = false`, `anchor_linenums = false`, paleta DevSecOps 11X WCAG 2.1/2.2 AA oscuro/claro/sistema en `stylesheets/extra.css` idéntico byte a byte, selector EN↔ES por página (`website/overrides/partials/alternate.html`) y `hreflang="x-default"` (`website/overrides/main.html`).
- Documentación técnica completa 1:1 EN y ES verificada contra los 11 repositorios hermanos (`10` repos QA-11X, `13` skills modulares, `ops-11x`, contratos congelados `QA↔Ops` y playbooks `MCP y Agentes IA`), preservando todos los slugs destino de Fase 2 (`301`).
- Motores Python 3.15 stdlib sin dependencias (`scripts/generate-llms-txt.py` con `--check`/`--json` y `scripts/validate-docs.py` validando paridad EN↔ES, enlaces/anclas internos, `SEC-06`, aislamiento de specs, igualdad de `extra.css` y slugs Fase 2).
- Manifiestos Docker Rule Zero endurecidos (`docker-compose.docs.yml`, `docker-compose.qa.yml`), desplegador local Cloudflare Pages (`wrangler.toml`, `_headers` OWASP OSHP, `robots.txt`, `website/deployer/Dockerfile` pineado y `scripts/deploy-cloudflare.sh` con guardias `0600` y artefactos).
- CI estrictamente solo lectura `.github/workflows/ci.yml` (`permissions: contents: read`, Actions SHA-40 pineadas), Pytest (`>= 95%` líneas+ramas), BATS + `kcov` sin privilegios (`>= 95%`), laboratorio trimodal offline (`tests/lab/`, `scripts/run-docs-lab.sh`), arquitectura FINOS CALM (`architecture/docs-11x.calm.json`) y grafo AST Graphify.

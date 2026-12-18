<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (C) 2026 Tecno Consultores -->

# 0001. Arquitectura Centralizada y Bilingüe del Portal Zensical (`docs-11x`)

> 🌐 **Idioma:** [🇬🇧 Read in English](0001-record-architecture-decisions.md) · **Español (Espejo)**

- **Fecha:** 2026-12-18
- **Estado:** Aceptada
- **Decisores:** Tecno Consultores (Ratificación `SPEC-DOCS-11X` 7/7)

## Contexto

La **Familia 11X** abarca 10 repositorios `QA-11X` más `ops-11x`, 28 herramientas MCP (`20` QA-11X + `8` Ops-11X), 13 skills modulares de QA, 15 stacks políglotas y contratos JSON/SARIF congelados entre repositorios. Anteriormente, la documentación técnica estaba fragmentada entre los README de cada repo y el sitio de producto (`qa-11x-website`).

## Decisión

1. **Fuente de verdad centralizada:** Mantener toda la documentación técnica directamente en `tecno-consultores/docs-11x` (`website/docs/` EN `/` + `website/docs-es/` ES `/es/`) con compilaciones offline 100% autocontenidas (cero acoplamiento a rutas locales de repositorios hermanos al compilar).
2. **Compilación dual offline con Zensical (`Rule Zero`):** Compilar EN y ES secuencialmente dentro de contenedores Zensical pineados no-root y `read_only: true` (`network_mode: none`), con `font = false`, `anchor_linenums = false`, paleta DevSecOps 11X WCAG 2.1/2.2 AA oscuro/claro/sistema, selector EN↔ES preservando ruta y `hreflang="x-default"`.
3. **Endpoints IA deterministas y validación:** Generar `website/docs/llms.txt` (`<= 4,096 B`) y `website/docs/llms-full.txt` en inglés con `scripts/generate-llms-txt.py` (Python 3.15 stdlib) y validar paridad, enlaces, `SEC-06`, aislamiento de specs y slugs destino de Fase 2 con `scripts/validate-docs.py`.
4. **CI solo lectura y despliegue local en Cloudflare Pages:** Mantener `.github/workflows/ci.yml` estrictamente de verificación (`permissions: contents: read`) y desplegar únicamente desde local con `./scripts/deploy-cloudflare.sh` usando un contenedor Wrangler endurecido pineado y `.env.cloudflare` `0600`.

## Consecuencias

- **Positivas:** Cero dependencias externas de compilación, verificación offline inmediata, referencia técnica unificada EN↔ES para humanos y agentes IA, y slugs estables listos para las redirecciones `301` de Fase 2 desde `qa-11x.tecnoconsultores.net`.
- **Compromisos:** Cambios mayores en repositorios hermanos requieren sincronizar su sección en `docs-11x` (mitigado por compuertas estrictas de validación y enlaces canónicos en Fase 2).

# `qa-11x-ecosystem` — Plano de Control Global

- **Repositorio:** [`tecno-consultores/qa-11x-ecosystem`](https://github.com/tecno-consultores/qa-11x-ecosystem)
- **Nivel y Política:** `enterprise` · Plano de control `DOCS_ONLY` · Living Roadmap (suite `v1.2.1`) · Licencia MIT

---

## Propósito y Arquitectura

`qa-11x-ecosystem` es el plano global de coordinación sin código para el **ecosistema QA-11X de 10 repositorios** más su puente desacoplado hacia [`ops-11x`](../../ops-11x/index.md). Aloja la gobernanza global (`ROADMAP.{md,es.md}`, `CONTRACTS.{md,es.md}`, `CHANGELOG.{md,es.md}`), planes EARS transversales, `AGENTS.md` (`<= 8 KB`) y `llms.txt` (`<= 4 KB`), sin duplicar código ni listas de tareas locales.

## Inventario de 10 Repositorios

| # | Repositorio | Rol | Distribución |
| :-: | :--- | :--- | :--- |
| 1 | `qa-11x-ecosystem` | Plano de control global y registro de contratos | Git (`DOCS_ONLY`) |
| 2 | [`qa-11x`](qa-11x.md) *(local: `qa-testing-blueprints`)* | Motor central (`@sinfallas/mcp-qa-11x@3.24.0`, `46` reglas estáticas) | npmjs + MCP Registry |
| 3 | [`qa-11x-website`](qa-11x-website.md) | Portal de producto y observatorio (`v2.0.0`, `ADR-002`) | Cloudflare Pages |
| 4 | [`qa-11x-lab`](qa-11x-lab.md) | Banco de pruebas Ground-Truth (23 escenarios) y E2E 9 etapas (`v1.3.1`) | Git (laboratorio offline) |
| 5 | [`qa-11x-fleet-sync`](qa-11x-fleet-sync.md) | Verificador OCI, certificador y rotador (`v1.1.1`) | Git + Launchpad `.deb` |
| 6 | [`qa-11x-ci-adapters`](qa-11x-ci-adapters.md) | Plantillas CI multi-forja solo verificación (`v1.1.1`) | Git SHA-40 |
| 7 | [`qa-11x-compliance-bundle`](qa-11x-compliance-bundle.md) | Empaquetador determinista OSCAL `1.1.3` y SLSA (`v1.2.1`) | Git + Launchpad `.deb` |
| 8 | [`qa-11x-hub`](qa-11x-hub.md) | Portal de gobernanza multi-tenant PG17 RLS + WORM (`v1.2.1`) | Docker Hub (`amd64`/`arm64`) |
| 9 | [`qa-11x-ui`](qa-11x-ui.md) | Estudio visual MCP App solo lectura `SEP-1865` (`v1.1.1`) | npmjs + MCP Registry |
| 10 | [`qa-11x-bench`](qa-11x-bench.md) | Validador estadístico `$0` offline y leaderboard (`v1.0.1`) | Git / npm (`@sinfallas/qa-11x-bench`) |

## Olas de Evolución (`23 / 24` Pasos Completados)

- **Olas 1–2 (`v0.2.0`):** Congelación de esquemas JSON centrales, cierre de contratos productores `R1`–`R6` y elevación de satélites a `tier: "enterprise"` con laboratorios offline embebidos.
- **Ola 3 (`v1.0.0`):** Portal unificado (`ADR-001`), E2E encadenado offline de 9 etapas (`scenarios/23-ecosystem-e2e-golden`) y congelación de contratos `v1.0.0`.
- **Ola 4 (`v1.1.0`, 3/4 completado):** Completados M45 Línea Base SARIF Día 1, M46 mutación incremental Graphify AST y OSCAL Multi-Marco (`iso27001`, `soc2`, `eu-cra`, `dora`); el Paso 13 de estudio A/B público vivo (`N=12`, `runs=5`) permanece opt-in.
- **Ola 5 (`v1.2.0`):** Integración de `squawk v2.75.0`, `cosign v3.1.6`, `zizmor v1.33.1`, nueva imagen `sinfallas/base-sast-opengrep:2.2.0` (`39` reglas OWASP), sidecars `.cosign.bundle` offline (`I1`), tendencias SVG en Hub y `ci-adapters`/`ui` `v1.1.0`.
- **Ola 5.5 (`v1.2.1` + `ops-11x v1.0.1`):** Cierre de los `23` bloques de endurecimiento (`C-01..C-03`, `H-01..H-09`, `M-01..M-09`, `L-01..L-02`), Pure Thin-Repo en 10/10 repos, verificación directa de Cosign en Hub, puente Etapa 9 con `ops-11x` y `QA-AI-TOKEN-ECON-01`.

## Verificación

`.github/workflows/ci.yml` ejecuta validación estrictamente solo lectura en `sinfallas/base-python-uv:3.15` comprobando `.qa-11x.json` v3, `AGENTS.md <= 8 KB`, `llms.txt <= 4 KB`, 8 pares bilingües EN/ES y conformidad de hoja de ruta viva (`verify_roadmap_consistency.py --require-living-roadmap`).

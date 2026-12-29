# Mantenimiento de `docs-11x` y Política de Documentación Evergreen

`tecno-consultores/docs-11x` es el portal de documentación técnica Zensical unificado, autocontenido y bilingüe (EN `/` + ES `/es/`) de toda la **Familia 11X**. Esta guía documenta cómo los mantenedores y agentes IA actualizan, validan, exportan y despliegan `docs-11x` con garantías fail-closed.

---

## 1. Invariantes del Portal y Paridad Estricta

Todo cambio sobre `docs-11x` es validado de forma fail-closed por `scripts/validate-docs.py` y `scripts/generate-llms-txt.py --check`:

1. **Paridad Bilingüe 1:1:** Cada página bajo `website/docs/` (EN) debe tener su espejo exacto bajo `website/docs-es/` (ES), declarada de forma idéntica en `zensical.toml` y `zensical.es.toml`, con `stylesheets/extra.css` idéntico byte a byte.
2. **Cero Fuga de Specs Internos, Secretos ni Bandeja de Propuestas:** Las especificaciones EARS internas y la bandeja gitignored de propuestas de escritor único permanecen fuera de `docs_dir` y nunca aparecen en Markdown público, `llms.txt`, `llms-full.txt`, exportaciones PDF/ePUB ni en `site/`. Todos los archivos públicos aplican escaneo `SEC-06` de cero secretos.
3. **Estabilidad de Slugs de Redirección Fase 2:** Nunca renombres ni elimines los slugs congelados de Fase 2 (`/qa-11x/quickstart/`, `/qa-11x/blueprints/`, `/qa-11x/security/`, `/qa-11x/repos/<slug>/`, `/mcp/`, `/mcp/skills/<slug>/`) destino de redirecciones permanentes `301` desde `qa-11x.tecnoconsultores.net`.
4. **Thin-Repo Puro, SSG Offline y Telemetría First-Party en Edge:** Cero copias vendoreadas de `.agents/scripts/`; Zensical compila offline (`--clean --strict`, `font = false`, `anchor_linenums = false`) con cabeceras OWASP OSHP `_headers` y contraste WCAG 2.1/2.2 AA. La observabilidad first-party sin cookies usa un middleware fail-open de Cloudflare Pages (`functions/_middleware.ts`) vinculado en `wrangler.toml` (`WEBS_ANALYTICS` -> `webs_telemetry`, cero IP cruda, cero `User-Agent` crudo, cero cookies, cero query strings fuera de UTM, `SEC-06`) y filtrado por `website/docs/_routes.json` (`site/_routes.json`) para que los activos estáticos no invoquen Workers.

---

## 2. Flujo de Propuestas de Escritor Único (Actualizaciones Inter-Proyecto)

Para evitar colisiones entre repositorios, `llms.txt` desactualizados y pérdida de paridad EN/ES, **`docs-11x` opera bajo un Modelo Estricto de Escritor Único**:

- **Agentes de Repositorios Hermanos (`qa-11x`, `ops-11x`, `HostGrid`, `mygit`, MCPs de Flota, Labs):**
  - Pueden consultar `website/docs/llms.txt` y `website/docs/` **estrictamente en solo lectura** como referencia cruzada.
  - **Nunca** deben editar archivos trackeados, ejecutar Docker QA, hacer commits ni desplegar dentro de `docs-11x`.
  - Depositan una propuesta Markdown autocontenida y libre de secretos (`SEC-06`) en la bandeja local gitignored declarada en el `AGENTS.md` / `CONTRIBUTING.md` raíz (patrón `YYYY-MM-DD-<proyecto>-<slug>.md`).
- **Criterios Estrictos de Admisión de Propuestas:**
  - **Abrir propuesta SOLO para:** repositorios nuevos, comandos CLI / herramientas MCP / skills nuevos o renombrados, cambios arquitectónicos o de comportamiento, nuevos contratos congelados, controles de seguridad o nuevos flujos de laboratorio.
  - **NUNCA abrir propuesta para:** bumps de versión patch o minor, rotaciones de digests OCI `sha256:`, SHAs de commits Git, fixes de runs de CI o refrescos de contadores volátiles de tests/MSI.
- **Responsabilidades de la Sesión Dedicada de `docs-11x`:**
  1. Verificar cada afirmación técnica en solo lectura contra el repositorio hermano fuente.
  2. Aplicar actualizaciones 1:1 EN + ES en estilo estrictamente evergreen.
  3. Regenerar `llms.txt` (`<= 4,096 B`) y `llms-full.txt`, coevolucionar pruebas unitarias y `CHANGELOG.{md,es.md}`, y aprobar Docker QA Regla Cero completo + `certify_11x_gate`.
  4. Archivar las propuestas procesadas en la subcarpeta local gitignored documentada en el `AGENTS.md` raíz.

---

## 3. Política de Documentación Evergreen (`DOCS-VAL-EVERGREEN` — Fail-Closed)

La documentación pública bajo `website/docs/`, `website/docs-es/` y los subtítulos de portada PDF/ePUB en `scripts/export_renderer.py` se mantiene **100% evergreen** para que los registros vivos (GitHub Releases, npmjs, PyPI, Official MCP Registry, Docker Hub, Launchpad PPA) sean la única fuente de verdad de versiones y digests actuales.

`scripts/evergreen_rules.py` (integrado en `scripts/validate-docs.py`) falla cerrado con código `1` y hallazgo **`DOCS-VAL-EVERGREEN`** ante cualquier patrón prohibido:

| Categoría | Prohibido en Docs Públicos (Bloqueado Fail-Closed) | Reemplazo Evergreen Permitido |
| :--- | :--- | :--- |
| **Versiones 11X** | Badges/tags SemVer volátiles en productos, paquetes, imágenes, registros MCP o tags de GitHub 11X (`@X.Y.Z`, `==X.Y.Z`, `:X.Y.Z`, `/releases/tag/vX.Y.Z`) | Nombres evergreen de producto/paquete + enlaces a `/releases/latest`, npmjs, PyPI, Docker Hub, Official MCP Registry y Launchpad PPA (`npx -y @sinfallas/mcp-qa-11x@latest`, `uv tool install mygit-cli`). |
| **Digests OCI y Artefactos** | Digests `sha256:<hex>` hardcodeados o hashes crudos de 64 hex | Placeholder explícito `@sha256:<DIGEST>` + instrucción para resolver el digest vigente vía `docker buildx imagetools inspect` o `qa-11x-fleet-sync`. |
| **SHAs Git y Runs de CI** | SHAs cortos/completos de commits Git y URLs efímeras de runs de GitHub Actions | Nombres estables de ramas/workflows y contratos arquitectónicos. |
| **Contadores de CI** | Conteos volátiles de tests, porcentajes exactos de MSI o conteos de assets | Barras obligatorias del estándar (`>= 95%` cobertura líneas+ramas, `MSI >= 80%`, `0 HIGH/CRITICAL`, `CC <= 5`). |
| **Estándares y Runtimes** | — *(conservados sin falsos positivos)* | Estándares externos (`SARIF 2.1.0`, `DISA STIG V6R5`, `OWASP ASVS 5.0`, `CycloneDX 1.5`, `NIST OSCAL 1.1.3`, `PostgreSQL 17`, `TLS 1.3`, `WCAG 2.2 AA`), contratos congelados (`contracts/v1.0.0-freeze.json`), requisitos mínimos (`Python >= 3.12`, `Node.js >= 24`) y tracks de runtime de 1–2 segmentos (`sinfallas/base-python-uv:3.15`, `sinfallas/base-node-ionic:26`). |

!!! info "Excepción de Infraestructura (`Regla Cero` / `SEC-08`)"
    Los archivos ejecutables de infraestructura (`docker-compose.qa.yml`, `docker-compose.docs.yml`, `website/deployer/Dockerfile`, `scripts/run-qa11x-cli.sh`) y las entradas históricas de `CHANGELOG.{md,es.md}` **deben permanecer pineados** con digests `@sha256:` / versiones reales y quedan fuera de `DOCS-VAL-EVERGREEN`.

---

## 4. Validación Local, Exportaciones y Despliegue en Cloudflare

Todas las comprobaciones corren offline dentro de Docker no-root serializado (`QA_MAX_CONCURRENT_CONTAINERS=1`, `--network none`). En hosts sin GNU `make`, ejecuta el comando `docker compose` equivalente o los scripts wrapper directamente:

| Tarea | Comando | Alcance de Verificación |
| :--- | :--- | :--- |
| **Lint Python, Bash y Edge** | `make qa-lint` | `ruff` (`C901 <= 5`), `mypy --strict`, `radon cc/mi` Grado A, `bandit` `0`, `shellcheck -x`, `shfmt -i 2 -ci`, `qa-edge` (`tsc --noEmit --strict`, `prettier --check`) |
| **Suites Unitarias y Cobertura** | `make qa-unit` | `pytest >= 95%` líneas+ramas en todos los scripts Python (`generate-llms-txt.py`, `validate-docs.py`, `evergreen_rules.py`, `brand_rules.py`, `export_renderer.py`, `export-docs.py`), BATS + `kcov >= 95%` rootless y cobertura `qa-edge` Node `>= 95%` en `functions/_middleware.ts` |
| **Regenerar Endpoints IA** | `make docs-llms` | `website/docs/llms.txt` (`<= 4,096 B`) + `website/docs/llms-full.txt` deterministas (`--check` fail-closed) |
| **Build y Validación Zensical** | `make docs-build && make docs-check` | EN (`/`) + ES (`/es/`) `--clean --strict`, `validate-docs.py --site-dir site` (incl. `_headers` y `_routes.json`), `0` fugas de specs, `deploy-cloudflare.sh --dry-run` |
| **Laboratorio Trimodal Offline** | `./scripts/run-docs-lab.sh --json` | Fixtures Virgin, Nominal y Degraded del portal + presupuestos `--json` (`PASS <= 2 KB`) |
| **Libros Offline PDF y ePUB 3** | `./scripts/build-exports.sh --lang all --volumes all` | `7` volúmenes × `2` idiomas (`complete`, `qa-11x`, `ops-11x`, `integration`, `mcp`, `mygit`, `development`) + `SHA256SUMS.txt` + `manifest.json` |
| **Limpieza de Cachés L1 y `site/`** | `make clean` (`rm -rf site .cache`) | Purgar `site/` compilado antes de `certify_11x_gate` y de los commits locales |
| **Despliegue Soberano Cloudflare** | `./scripts/deploy-cloudflare.sh --production --build --with-exports` | Contenedor Wrangler local `--read-only` montando `site/:ro`, `wrangler.toml:ro` y `functions/:ro` con `.env.cloudflare` (`chmod 0600`, nunca en CI) |

!!! tip "Purga Siempre `site/` Antes de `certify_11x_gate`"
    Los bundles JavaScript compilados por Zensical en `site/` deben mantenerse fuera de Git y purgados antes de ejecutar `audit_security_stig_owasp` o `certify_11x_gate`. Recompila `site/` + exportaciones durante el paso explícito de despliegue humano (`./scripts/deploy-cloudflare.sh --production --build --with-exports`), purga después la caché en Cloudflare y vuelve a limpiar `site/`.

Volver a: [Planos de Control y Gobernanza Multi-Repo](index.md) · [Descargas (PDF y ePUB 3)](../downloads.md).

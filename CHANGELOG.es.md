<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (C) 2026 Tecno Consultores -->

# 📜 Historial de Cambios — `docs-11x`

> 🌐 **Idioma:** [🇬🇧 Read in English](CHANGELOG.md) · **Español (Espejo)**

Todos los cambios relevantes de `tecno-consultores/docs-11x` se documentan aquí siguiendo [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y [Versionado Semántico](https://semver.org/).

## [Unreleased]

### Añadido
- **Consolidación de Documentación MikroTik MCP (`@sinfallas/mcp-mikrotik-rest` `v2.0.0`) (EN + ES):**
  - Añadidas 4 páginas EN + 4 páginas ES bajo `mikrotik-mcp/` (`index`, `tools-and-profiles`, `cis-cve-and-drift`, `setup-http-and-cli`) dentro de `MCP & Agentes IA` cubriendo las `29` herramientas (`25` RO + `4` Safe Mode 60s), `5` perfiles, `9` blueprints tipados, `9/10` prompts SOP, `5/6` recursos `mikrotik://`, benchmark CIS RouterOS v7 de `36` directivas, CVEs NIST NVD v2.0, exportación local `0600` SARIF 2.1.0 / RoSGrid Federation Bundle v1, drift Ed25519, Stateless Streamable HTTP (RBAC/JWT/RFC 9728/OTLP) y `9` subcomandos CLI (`65` páginas EN / `65` ES, `5` servidores MCP / `84` herramientas catalogadas).
  - Compactado el renderizado de grupos de navegación en `scripts/generate-llms-txt.py` para mantener `website/docs/llms.txt` de forma determinista bajo el límite de `4,096 B` conservando enlaces clicables a todas las secciones.
- **Protocolo de Bandeja de Escritor Único (`propuestas/`):**
  - Añadidos `/propuestas/` a `.gitignore` y `**/propuestas` a `.trivy.yaml`, documentando el flujo de propuestas de repositorios hermanos (`propuestas/YYYY-MM-DD-<proyecto>-<resumen>.md` -> archivo en `propuestas/implementados-no-tocar/`) en `AGENTS.md`, `CONTRIBUTING.md` y `CONTRIBUTING.es.md`.
  - Extendidos `scripts/validate-docs.py` y `tests/unit/test_docs_site.unit.py` con guardias fail-closed `DOCS-VAL-PROPOSALS` que verifican `/propuestas/` en `.gitignore` y cero fugas hacia `website/docs*/`, `site/`, `llms.txt` o `llms-full.txt`.
- **Identidad Visual Unificada Monograma `11X` (Dirección C), Favicons `UI-11X-03` y OpenGraph (`SPEC-DOCS-11X-V120`, `REQ-015..REQ-018`):**
  - Reemplazado el icono genérico `lucide/shield-check` en cabecera por el monograma geométrico `11X` Dirección C en SVG puro (`assets/logo.svg` y `favicons/favicon.svg`, `900 B`, idénticos byte a byte entre EN y ES, puente Electric Cyan `#22d3ee` + Verde Tecno Consultores `#46b074` con `X` y barra de páginas `#f1f5f9`) en `zensical.toml`, `zensical.es.toml` y `stylesheets/extra.css`.
  - Reemplazados los iconos heredados del pie de página (`lucide/shield-check` y `lucide/server`) por los monogramas `11X` Dirección C en SVG propios de QA-11X (`website/overrides/.icons/brand/qa-11x.svg`) y Ops-11X (`website/overrides/.icons/brand/ops-11x.svg`), alineado el enlace ES de Ops-11X a `/es/`, añadidas las reglas `.md-social__link svg.tc-brand-icon` y bloqueada la regresión fail-closed `DOCS-VAL-BRAND` en `scripts/validate-docs.py` y `tests/unit/test_docs_site.unit.py`.
  - Incorporado kit completo `UI-11X-03` de favicons y manifiesto PWA (`favicon.ico` multiframe `16/32/48`, `favicon-32x32.png`, `favicon-48x48.png`, `apple-touch-icon.png` `180x180`, `icon-192.png`, `icon-512.png`, `icon-512-maskable.png` y `site.webmanifest` con propósitos separados `any`/`maskable`) más tarjeta editorial DevTools `brand/og-default.jpg` (`1200x630`), integrados en `website/overrides/main.html` y `website/docs/_headers`.
  - Extendidos `scripts/validate-docs.py`, `tests/unit/test_docs_site.unit.py` y `tests/lab/run_trimodal_lab.py` con verificación fail-closed `DOCS-VAL-BRAND` y artefactos compilados de marca en `site/`.
- **Consolidación de Documentación Proxmox MCP (`@sinfallas/mcp-proxmox-rest` `v1.0.0` GA) y `mygit` (`v2.4.0`) (`SPEC-DOCS-11X-V110`, `REQ-011..REQ-014`):**
  - Añadidas 4 páginas EN + 4 páginas ES bajo `proxmox-mcp/` (`index`, `tools-and-profiles`, `cis-cve-and-migration`, `deployment-and-semaphore`) dentro de `MCP & Agentes IA` (`55` herramientas MCP catalogadas en `4` servidores).
  - Consolidada la documentación completa de `mygit` (`11` páginas EN + `11` páginas ES) bajo la 6.ª pestaña superior `mygit CLI` (`website/docs/mygit/` y `website/docs-es/mygit/`), preservando la estructura exacta de slugs (`getting-started/`, `guides/`, `reference/`, `ai-agents/`) para redirecciones HTTP `301` `1:1` desde `mygit.sinfallas.org` y actualizando las URLs `llms*.txt` a los endpoints canónicos de `docs-11x` (`61` páginas EN / `61` ES, `llms.txt = 3,890 B <= 4,096 B`).

### Cambiado
- **Sincronización de Lanzamiento y Endurecimiento Ops-11X `v1.1.0` (`ops-11x@1.1.0`, `@sinfallas/mcp-ops-11x@1.1.0`, `base-ops-11x:1.1.0`, Launchpad `1.1.0-1`):**
  - Actualizadas las páginas EN/ES `index`, `mcp/{index,ops-11x-tools}`, `integration/contracts`, `ops-11x/{index,quickstart,engine-and-rules,security-and-dr,blueprints,packaging-launchpad}`, `tests/unit/test_docs_site.unit.py`, y regenerados `website/docs/llms.txt` y `website/docs/llms-full.txt`.
  - Sincronizada `sinfallas/base-ops-11x:1.1.0` (`linux/amd64`, digest `sha256:c3e14331...`, `15/15` binarios verificados, `0` CVEs Python, `0` secretos, documentando de forma transparente `148` CVEs de Debian `13.8` + `171` CVEs en binarios Go y `linux/arm64` para `v1.1.1`), añadido `contracts/v1.1.0-freeze.json` junto a `v1.0.0` intacto, documentados `deploy_gate.py` fail-closed (`backup_verified=False`, `--hmac-key-file`, `cosign verify-blob`), `engineBridge.ts` asíncrono endurecido, mejoras en `SEC-06`/`_drift_ssrf.py`/`_k8s_rules.py`/mutación escalonada, retirada del script huérfano `scripts/audit-edge.sh` y paquetes Launchpad `1.1.0-1` (`ops-11x-target-host` `91a1550` con `flock` + `util-linux` + log `0660` + allowlist de compose-root; `ops-11x-runner-host` `2b7dbd9`).
- **Sincronización de `mygit v2.5.0` y Portal Oficial de Proxmox MCP (EN + ES):**
  - Actualizadas las referencias de `mygit` a `mygit-cli@2.5.0` / `@v2.5.0` / `2.5.x` en `index`, `mygit/getting-started/installation` y `mygit/reference/testing-security`, reflejando Docker QA `--read-only`, cobertura combinada `--cov-append` `>= 95%`, suite BATS (`make qa-bats`), mutación opt-in (`make qa-mutation`), documentación centralizada en `docs-11x` (retirando `make docs-*` en `mygit`) y guardrails de seguridad `v2.5.0`.
  - Añadidos enlaces al sitio oficial de presentación `https://mcp-proxmox-rest.tecnoconsultores.net/` (EN) y `https://mcp-proxmox-rest.tecnoconsultores.net/es/` (ES) en `proxmox-mcp/index` y el aviso de portales en inicio.
- **Arquitectura de 4 Piezas de Ops-11X y Últimos Lanzamientos (`ops-11x@1.0.3`, `@sinfallas/mcp-ops-11x@1.0.4`, `base-ops-11x:1.0.2`, `ppa:sinfallas/stuff`):**
  - Actualizadas las páginas EN/ES `index`, `ops-11x/{index,quickstart,engine-and-rules,packaging-launchpad}`, `mcp/{index,ops-11x-tools}` e `integration/contracts` (y regenerados `website/docs/llms.txt` y `website/docs/llms-full.txt`).
  - Documentado el diagrama de flujo y la matriz de responsabilidades de las 4 capas aclarando que no hace falta instalar todas en la misma máquina (`ops-11x@1.0.3` en PyPI como fuente única de verdad, adaptador TypeScript fino `@sinfallas/mcp-ops-11x@1.0.4` en npmjs + prerrequisito PyPI + resolución determinista en 4 pasos de `engineBridge.ts` + `OPS11X_PYTHON_BIN` + JSON de cliente MCP, imagen Docker autocontenida `sinfallas/base-ops-11x:1.0.2` de 15 herramientas fijada a `sha256:0a3ca53f...` con verificación offline `-c`, y paquetes `.deb` de Ubuntu 24.04/26.04 LTS en `ppa:sinfallas/stuff` solo para hosts remotos).
- **Sincronización con Ops-11X `v1.0.2` y `@sinfallas/mcp-ops-11x@1.0.2` en npmjs:** Actualizadas las páginas EN/ES `ops-11x/{index,quickstart}` y `mcp/{index,ops-11x-tools}` (y regenerado `website/docs/llms-full.txt`) para reflejar `ops-11x v1.0.2`, la publicación en vivo en npmjs (`npx -y @sinfallas/mcp-ops-11x --stdio`), la instalación CLI desde Git (`uv tool install`) y el PPA live `ppa:sinfallas/stuff`.

## [1.0.1] - 2026-12-19

### Cambiado
- **PPA Launchpad Oficial en Vivo (`ppa:sinfallas/stuff`) y Paridad de `ROADMAP.md`:**
  - Documentados los paquetes firmados en vivo para Ubuntu 24.04 (`noble`) y 26.04 (`resolute`) (`qa-11x-compliance-bundle`, `qa-11x-fleet-sync`, `ops-11x-target-host`, `ops-11x-runner-host`) en las guías EN/ES de repositorios, `ops-11x/packaging-launchpad` e `integration/local-sovereignty`, regenerando `website/docs/llms.txt` y `website/docs/llms-full.txt`.
  - Graduada la Fase 2 en `ROADMAP.md` para igualar a `ROADMAP.es.md` (`100%` completada).
- **Fase 2 Graduada (`100%`) — Transición del Ecosistema y Sincronización `ADR-002` de `qa-11x-website`:**
  - Se graduó la Fase 2 fuera de `ROADMAP.{md,es.md}` tras la publicación en producción en Cloudflare Pages (`https://docs-11x.tecnoconsultores.net/`), la simplificación `ADR-002` de `qa-11x-website` (`10` rutas canónicas de producto EN/ES, `5` enlaces en cabecera de escritorio con `Docs ↗` y `56` redirecciones HTTP `301` por lista blanca en `_worker.js`, `public/_redirects` y `nginx/default.conf`) y la incorporación de enlaces canónicos bilingües a `docs-11x` en `README.{md,es.md}` de los `12` repositorios hermanos (`10` repos QA-11X + `ops-11x` + `ops-11x-website`).
  - Se sincronizaron `website/docs/qa-11x/repos/qa-11x-website.md` y `website/docs-es/qa-11x/repos/qa-11x-website.md` (regenerando `website/docs/llms.txt` y `website/docs/llms-full.txt`) para reflejar la arquitectura activa de `ADR-002` (`10` rutas, `5` enlaces en cabecera, `56` redirecciones `301` con `404` estricto en slugs desconocidos, `321` artefactos sincronizados del manifiesto upstream y página de inicio rediseñada orientada a propuesta de valor).

### Corregido
- Se reemplazaron las invocaciones bloqueadas `npm install` / `npx` en `scripts/run-qa11x-cli.sh` (`--prefetch-dir` y respaldo `QA_OFFLINE=0`) por `pnpm add --dir /qa11x-cli --ignore-scripts` y `pnpm dlx --yes` para plena compatibilidad con la imagen endurecida `sinfallas/base-node-ionic:26` en GitHub Actions CI, bloqueado con pruebas de regresión en Python y BATS.

## [1.0.0] - 2026-12-18

### Añadido
- Implementación inicial **Fase 1** del portal unificado de documentación técnica bilingüe (EN `/` + ES `/es/`) en Zensical para toda la Familia 11X (`https://docs-11x.tecnoconsultores.net/`), certificado bajo **Standard QA-11X Enterprise Pure Thin-Repo** (`SPEC-DOCS-11X`).
- Configuraciones duales `zensical.toml` y `zensical.es.toml` con 5 pestañas superiores (`navigation.tabs`), `font = false`, `anchor_linenums = false`, paleta DevSecOps 11X WCAG 2.1/2.2 AA oscuro/claro/sistema en `stylesheets/extra.css` idéntico byte a byte, selector EN↔ES por página (`website/overrides/partials/alternate.html`) y `hreflang="x-default"` (`website/overrides/main.html`).
- Documentación técnica completa 1:1 EN y ES verificada contra los 11 repositorios hermanos (`10` repos QA-11X, `13` skills modulares, `ops-11x`, contratos congelados `QA↔Ops` y playbooks `MCP y Agentes IA`), preservando todos los slugs destino de Fase 2 (`301`).
- Motores Python 3.15 stdlib sin dependencias (`scripts/generate-llms-txt.py` con `--check`/`--json` y `scripts/validate-docs.py` validando paridad EN↔ES, enlaces/anclas internos, `SEC-06`, aislamiento de specs, igualdad de `extra.css` y slugs Fase 2).
- Manifiestos Docker Rule Zero endurecidos (`docker-compose.docs.yml`, `docker-compose.qa.yml`), desplegador local Cloudflare Pages (`wrangler.toml`, `_headers` OWASP OSHP, `robots.txt`, `website/deployer/Dockerfile` pineado y `scripts/deploy-cloudflare.sh` con guardias `0600` y artefactos).
- CI estrictamente solo lectura `.github/workflows/ci.yml` (`permissions: contents: read`, Actions SHA-40 pineadas), Pytest (`>= 95%` líneas+ramas), BATS + `kcov` sin privilegios (`>= 95%`), laboratorio trimodal offline (`tests/lab/`, `scripts/run-docs-lab.sh`), arquitectura FINOS CALM (`architecture/docs-11x.calm.json`) y grafo AST Graphify.

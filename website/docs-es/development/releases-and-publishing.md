# Compuertas Pre-Release y Publicación Soberana Multi-Canal

Bajo la **Soberanía Local (`QA-GIT-GATE-01`)**, los flujos de GitHub Actions en toda la Familia 11X son estrictamente verificación en solo lectura (`permissions: contents: read`). El corte de releases, firma de artefactos y publicación en registros externos se ejecutan **en local bajo control humano explícito** tras superar todas las guardias anti-regresión.

---

## 1. Guardias Permanentes Anti-Regresión de CI y Releases (`G1–G5`)

Rastreadas en `ops-11x-ecosystem/CONTRACTS.md` y obligatorias en todos los repositorios de producto antes de etiquetar un release:

| Guardia | Regresión Prevenida | Invariante Pre-Release Obligatorio |
| :---: | :--- | :--- |
| **`G1`** | Fallo de `certify_11x_gate` en checkouts limpios justo tras publicar un release | Conservar siempre un encabezado activo `## [Unreleased]` **encima** de la nueva entrada `## [X.Y.Z]` en `CHANGELOG.md` y `CHANGELOG.es.md`. |
| **`G2`** | Rotura de E2E Node/Playwright o `qa-pack` en CI tras rotar `sinfallas/base-node-ionic:26` | Pinear `playwright-core` y `@axe-core/playwright` en `devDependencies` (`pnpm-lock.yaml`) alineados con el digest de la imagen Playwright, y empaquetar tarballs mediante `pnpm pack` bajo `npm-shield.sh`. |
| **`G3`** | Fallos de E2E full-stack Docker o Compose en rutas temporales efímeras o secretos fail-closed faltantes | Montar explícitamente `-v "$TMP_DIR:$TMP_DIR"` cuando los helpers E2E escriben fuera de `$ROOT_DIR`, y cablear todas las variables fail-closed de producción (p. ej. `HOSTGRID_AUDIT_HMAC_KEY`) en `docker-compose.integration.yml` y `validate-compose`. |
| **`G4`** | Falsos positivos de escaneo de secretos en checkout limpio o fallo de cobertura en pruebas de integración puntuales | Construir cadenas sintéticas de secretos de prueba dinámicamente (o anotar `# qa-secret-fixture-ok`) para que `./scripts/verificar-secretos.sh` pase sobre `git ls-files`, y pasar `--no-cov` en targets de integración de un solo archivo cuando `qa-unit` exige `--cov-fail-under=95`. |
| **`G5`** | Desfase de versión en Launchpad PPA o rotura de compilación `setuptools` en Ubuntu 24.04 (`noble`) | Sincronizar los espejos Git dedicados de Launchpad (`bzr/*`) en cada release de runtime preservando compatibilidad con Ubuntu `24.04` `setuptools>=61.0` y las reglas `PYBUILD_DISABLE=test`. |

---

## 2. Checklist Pre-Release Obligatorio

Ejecuta esta secuencia exacta antes de etiquetar o publicar cualquier repositorio:

1. **Paridad de Manifiestos y Versión:** Verifica SemVer idéntico entre `package.json` / `pyproject.toml`, `server.json` (`description <= 100` caracteres para Official MCP Registry), manifiestos de plugins IDE (`.claude-plugin/`, `.antigravity-plugin/`, `.cursor-plugin/`, `.codex-plugin/`, `.devin-plugin/`, `.hermes-plugin/`, `gemini-extension.json`) y `architecture/*.calm.json`.
2. **Conservar `## [Unreleased]` (`G1`):** Mueve las notas publicadas bajo `## [X.Y.Z] - YYYY-MM-DD` dejando un encabezado `## [Unreleased]` vacío al inicio de `CHANGELOG.md` y `CHANGELOG.es.md`.
3. **Escaneo Completo de Secretos en Tracked Files (`G4`):** Ejecuta `./scripts/verificar-secretos.sh` sobre `git ls-files` (`0` hallazgos).
4. **QA Offline Completo y Laboratorio Ground-Truth:** Aprueba `make qa-lint`, `make qa-unit` (`>= 95%` líneas+ramas), mutación (`MSI >= 80%`), Trivy (`0 HIGH/CRITICAL`), FINOS CALM, `certify_11x_gate` y el laboratorio Ground-Truth independiente del repositorio (`./harness/run-lab.sh --json all`).
5. **Planificar y Etiquetar Localmente con `mygit`:**
   ```bash
   mygit release plan --quiet-ok --json
   mygit release notes --quiet-ok --json
   mygit release tag --quiet-ok --json
   ```
6. **Compuerta Humana de Push y Publicación:** Solo tras aprobación explícita del operador, sube commits/tags (`git push` / `mygit up`) y ejecuta los runbooks por canal descritos abajo.

---

## 3. Matriz Autoritativa de los 6 Canales de Distribución

| Repositorio | PyPI | npmjs + MCP Registry | Docker Hub | GitHub Releases | Launchpad PPA | Cloudflare Pages |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`qa-11x` (`qa-testing-blueprints`)** | — | `@sinfallas/mcp-qa-11x` | `sinfallas/base-*` | Tag + notas | — | — |
| **`qa-11x-ui`** | — | `@sinfallas/qa-11x-ui` | — | Tag + notas | — | — |
| **`qa-11x-hub`** | — | — | `sinfallas/qa-11x-hub-{api,web}` | Tag + notas | — | — |
| **`qa-11x-fleet-sync` y `compliance-bundle`** | — | — | — | Tag + notas | `ppa:sinfallas/stuff` | — |
| **`ops-11x`** | `ops-11x` | `@sinfallas/mcp-ops-11x` | `sinfallas/base-ops-11x` | Tag + notas | `ops-11x-{target,runner}-host` | — |
| **`HostGrid`** (`GPL-3.0-only`) | — | — *(MCP embebido)* | `sinfallas/hostgrid-{server,web,relay}` (`amd64`/`arm64`) | Binarios Go estáticos, SBOM, `SHA256SUMS` | `hostgrid-{agent,relay}` (`ppa:sinfallas/stuff`) | — |
| **`mcp-proxmox-rest`** | — | `@sinfallas/mcp-proxmox-rest` | — *(solo `npmjs`)* | Tag + notas | — | — |
| **`mcp-mikrotik-rest`** | — | `@sinfallas/mcp-mikrotik-rest` | — *(solo `npmjs`)* | Tag + notas | — | — |
| **`mcp-nginx-proxy-manager`** | — | `@sinfallas/mcp-nginx-proxy-manager` | — *(solo `npmjs`)* | Tag + notas | — | — |
| **`mygit`** (`GPL-2.0-only`) | `mygit-cli` | — | — | Tag + notas | `mygit` (`noble`/`resolute`) | — |
| **`docs-11x`, `qa-11x-website`, `ops-11x-website`** | — | — | — | Tag + notas | — | Deploy local Wrangler |

---

## 4. Runbooks de Publicación Soberana por Canal

### Canal 1: npmjs y Official MCP Registry

1. Compila y empaqueta dentro de Docker no-root pineado (`pnpm run build && pnpm pack`) e inspecciona el contenido del tarball (`0` `.env`, `0` fixtures de prueba, `0` specs internos).
2. Publica en npmjs con token granular / 2FA del operador y ejecuta una prueba smoke limpia (p. ej. `scripts/smoke-npmjs-install.sh`) sin montar archivos locales del workspace.
3. Publica `server.json` en el Official MCP Registry (`registry.modelcontextprotocol.io`) tras verificar paridad exacta de SemVer con npmjs (política `npmjs`-only en los MCPs standalone de flota).

### Canal 2: PyPI (`ops-11x`, `mygit-cli`)

1. Construye sdist + wheel de forma determinista dentro de `sinfallas/base-python-uv:3.15@sha256:<DIGEST>` (`uv build`) y valida metadatos y licencia SPDX.
2. Sube localmente con `uv publish` (nunca guardes tokens PyPI en secretos CI) y verifica la instalación en un entorno limpio (`uv tool install <paquete>`).

### Canal 3: Docker Hub Multi-Arch (`linux/amd64`, `linux/arm64`)

1. Compila imágenes inmutables multi-arquitectura con `docker buildx build --platform linux/amd64,linux/arm64` a partir de bases pineadas por `@sha256:<DIGEST>` (`apk upgrade --no-cache` / lockfiles congelados, no-root `UID 10001`).
2. Escanea las imágenes localmente con Trivy (`0 HIGH/CRITICAL`; verifica `base-ops-11x` con `./scripts/run-image-lab.sh`).
3. Sube los manifiestos etiquetados + `:latest`, resuelve el digest en vivo con `docker buildx imagetools inspect <imagen>` y sincroniza pines de flota con [`qa-11x-fleet-sync`](../qa-11x/repos/qa-11x-fleet-sync.md).

### Canal 4: GitHub Releases

1. Adjunta los artefactos verificados (por ejemplo binarios estáticos Go de HostGrid, paquetes `.deb`/`.rpm`, SBOM CycloneDX 1.5 firmado Ed25519 y `SHA256SUMS`).
2. Genera notas de release desde commits/CHANGELOG (`mygit release notes`) y publica bajo la etiqueta SemVer verificada.

### Canal 5: Launchpad PPA (`ppa:sinfallas/stuff` — Política Manual `.deb`)

- **Cero GitHub Actions `.deb` y Cero Repositorios APT Propios:** Los repositorios entregan payloads limpios verificados (`MANIFEST.json`, permisos octales `0755`/`0644`, `Depends`/`Recommends`/`Conflicts`, BATS + `kcov >= 95%`).
- **Sincronización de Espejos (`G5`):** Sincroniza los payloads en los repositorios Git espejo dedicados de Launchpad (`bzr/*`), valida recetas para Ubuntu `24.04` (`noble`, `setuptools>=61.0`) y `26.04` (`resolute`), y sube manualmente los paquetes fuente firmados con GPG a Launchpad.net. Ver [Empaquetado Launchpad `.deb`](../ops-11x/packaging-launchpad.md).

### Canal 6: Despliegue Local en Cloudflare Pages y Purga de Caché

- Compila la salida estática offline en Docker pineado (incluyendo exportaciones PDF/ePUB en `docs-11x`), verifica con `--dry-run`, despliega localmente mediante el contenedor Wrangler `--read-only` usando `.env.cloudflare` (`0600`), y purga la caché de la zona en Cloudflare al actualizar recursos compartidos, `llms.txt` o `/downloads/`.

---

## 5. Cierre Post-Release

1. Actualiza el Plano de Control propietario (`qa-11x-ecosystem` u `ops-11x-ecosystem`) si cambió un hito de ola o un contrato congelado.
2. **NO abras una propuesta en `docs-11x` por bumps de versión, rotaciones de digest OCI o fixes de CI** — la documentación pública es 100% evergreen y enlaza directamente a `/releases/latest` y registros vivos ([Mantenimiento de `docs-11x`](docs-11x-maintenance.md)).

Siguiente: [Mantenimiento de `docs-11x` y Política Evergreen](docs-11x-maintenance.md) · [Soberanía Local](../integration/local-sovereignty.md).

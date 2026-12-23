# Pruebas, seguridad y licencia

## Estrategia de pruebas (`v2.5.2` — Nivel QA-11X Enterprise y Docker Regla Cero)

Promovido en `v2.5.2` (`21b0a9b`) al nivel **QA-11X `enterprise`** (`architecture/mygit.calm.json` `6/5/3`, `.agents/boundaries.json`, CI de PR solo verificación `.github/workflows/qa-11x-pr.yml`, limpieza Thin-Repo y Debian `2.5.2-1`), todos los linters, analizadores estáticos, controles de seguridad y suites de pruebas se ejecutan dentro de contenedores Docker efímeros sin root, sin red y `--read-only` (`--rm --restart=no --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges:true`):

- **Lint y SAST (`make qa-lint`):** escaneo de secretos (verificación `0600` de `.env*`), `ruff check`, `ruff format --check`, `mypy --strict`, complejidad ciclomática Radon Grado A (`CC <= 5`) e índice de mantenibilidad, y `bandit`.
- **Cobertura unitaria e integración (`make qa-unit` + `make qa-integration`):** **`188/188` pruebas unitarias** (con fixtures trimodales Virgin/Nominal/Degraded y fixtures sintéticos de secretos construidos dinámicamente en `0798c96`) + `1/1` prueba de integración (repositorios Git *bare* locales reales y servidor HTTP stub local; `--no-cov` en `qa-integration` independiente) mediante `--cov-append` (`COVERAGE_FILE=/tmp/.coverage`), alcanzando **`97.99 %` de cobertura de ramas** (umbral `>= 95 %`).
- **Suite BATS de scripts y hooks (`make qa-bats`):** **`10/10` pruebas BATS** con `kcov` sin privilegios validando `scripts/*.sh` e `instalar-hooks.sh` dentro de la imagen endurecida sin root `sinfallas/base-bash-qa`.
- **Compuerta bloqueante de mutación (`mutmut_gates.py` / `make qa-mutation`):** exige `MSI >= 80 %` offline — certificado en **`90.49 %` mutmut MSI**.
- **Laboratorio Ground-Truth independiente ([`sinfallas/mygit-lab`](https://github.com/sinfallas/mygit-lab) `v1.0.0`):** repositorio externo bajo Regla Cero que ejecuta **`6/6` escenarios** (contexto virgen, multi-remoto/worktree, trampa Pre-DNS SSRF, trampa de secretos/symlinks en worktree, trampa de hooks/SSH maliciosos en `.git/config` y forja local + Chaos Proxy sin socket).
- **Humo en vivo opcional (`make qa-live-smoke`):** protegido tras `MYGIT_LIVE_TEST=1` contra repositorios sandbox desechables (nunca se ejecuta offline).
- **Paridad de empaquetado (`./scripts/publish-pypi.sh --build-only`):** compilación offline endurecida en Docker de `sdist` + `wheel` (`mygit-cli==2.5.2` en PyPI + GitHub Release) con prueba de instalación limpia del wheel.
- **Documentación centralizada (`docs-11x`):** la documentación bilingüe EN/ES vive, se compila y se valida de forma centralizada en `docs-11x` (`https://docs-11x.tecnoconsultores.net/es/mygit/`); los objetivos independientes `make docs-*` fueron retirados de `sinfallas/mygit`.

## Política y controles de seguridad

### Versiones soportadas

| Versión | Estado |
| :--- | :--- |
| `2.5.x` | Soportada |
| `2.4.x` / `2.3.x` / `2.2.x` / `2.0.x` | Mantenimiento (actualizar a `2.5.x`) |
| `1.4.x` | Archivo legado (etiqueta `v1.4`) |

### Controles activos de seguridad

- **Higiene de credenciales:** los tokens API se resuelven por orden `token_env -> token_file (0600) -> token_cmd` (lista de argumentos, sin shell, timeout de `10s`), nunca se almacenan en `.git/config` y siempre se redactan (incluidas credenciales Basic en Base64) de `stdout`, `stderr` y salidas JSON.
- **Transporte y permisos:** `config.toml` y `token_file` exigen `0600`; las APIs REST, las comprobaciones de actualización en PyPI y `[notifications]` requieren `https://` salvo que se configure explícitamente `allow_insecure_http = true`; Git emplea SSH con `BatchMode=yes` en ejecuciones no interactivas.
- **Barreras de seguridad (endurecimiento `v2.5.2`):** **fijación Pre-DNS anti-SSRF** en `http_client.py` (`_PinnedHTTP(S)Connection` preservando SNI TLS + desenvolvimiento IPv4-mapped IPv6 rechazando `not ip.is_global`, eliminando TOCTOU por DNS rebinding), `O_NOFOLLOW` + verificación de archivo regular y **detección de tokens `npm_`** en `safety.py` y `worktree_ops.py` (escaneo de contenido en `copy_files`), endurecimiento de `git_runner.py` neutralizando hooks y `core.sshCommand` maliciosos en `.git/config` vía `GIT_CONFIG_*`, escaneo pre-commit *fail-closed* de secretos y tamaño, validación estricta de tipos TOML, paginación *same-origin*, bloqueo *fail-closed* de espejado privado→público, escrituras atómicas `0600`, modo de solo lectura `MYGIT_READ_ONLY=1`, espejado *fast-forward* seguro (`DIVERGED` + `protected_branches`), cero invocaciones de shell (solo listas de argumentos con `subprocess.Popen`/`run`) y cierre de grupo de procesos por timeout.

### Reporte de vulnerabilidades

Por favor, reporta cualquier incidencia de seguridad en privado al mantenedor (`@sinfallas`) antes de su divulgación pública. Consulta [SECURITY.md](https://github.com/sinfallas/mygit/blob/master/SECURITY.md) y [CHANGELOG.md](https://github.com/sinfallas/mygit/blob/master/CHANGELOG.md) en GitHub.

## Licencia

`mygit` se distribuye bajo la licencia **GNU General Public License v2.0 only (`GPL-2.0-only`)**, declarada mediante metadatos SPDX PEP 639 en `pyproject.toml` (`v2.5.2`). Consulta [LICENSE](https://github.com/sinfallas/mygit/blob/master/LICENSE) y [Gobernanza, Seguridad y Licencias](../../integration/governance-security-and-licenses.md).

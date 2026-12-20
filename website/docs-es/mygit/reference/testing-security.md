# Pruebas, seguridad y licencia

## Estrategia de pruebas (`v2.5.0` — QA local en Docker efímero)

Todos los linters, analizadores estáticos, controles de seguridad y suites de pruebas se ejecutan localmente dentro de contenedores Docker efímeros sin root, sin red y `--read-only` (`--rm --restart=no --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges:true`), con cero workflows de CI en la nube:

- **Lint y SAST (`make qa-lint`):** escaneo de secretos, `ruff check`, `ruff format --check`, `mypy --strict`, complejidad ciclomática Radon Grado A (`CC <= 5`) e índice de mantenibilidad, y `bandit`.
- **Cobertura unitaria e integración (`make qa-unit` + `make qa-integration`):** suite unitaria `pytest` (con fixtures trimodales Virgin/Nominal/Degraded) combinada con pruebas extremo a extremo (repositorios Git *bare* locales reales y servidor HTTP stub local) mediante `--cov-append`, exigiendo `>= 95 %` de cobertura combinada de ramas (`coverage.xml`).
- **Suite BATS de scripts y hooks (`make qa-bats`):** valida `scripts/*.sh` e `instalar-hooks.sh` dentro de la imagen endurecida sin root `sinfallas/base-bash-qa`.
- **Pruebas de mutación opt-in (`make qa-mutation`):** verifica offline la sensibilidad de los tests frente a mutantes sintéticos.
- **Humo en vivo opcional (`make qa-live-smoke`):** protegido tras `MYGIT_LIVE_TEST=1` contra repositorios sandbox desechables (nunca se ejecuta offline).
- **Paridad de empaquetado (`./scripts/publish-pypi.sh --build-only`):** compilación offline endurecida en Docker de `sdist` + `wheel` con prueba de instalación limpia del wheel.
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
- **Barreras de seguridad (endurecimiento `v2.5.0`):** escaneo pre-commit *fail-closed* de secretos y tamaño de archivos, bloqueo de *path traversal*, *symlinks* y patrones de secretos en worktrees, validación estricta de tipos TOML, paginación *same-origin* con bloqueo SSRF de metadata *link-local* (`169.254.0.0/16`, `fd00:ec2::254`), bloqueo *fail-closed* de espejado privado→público, lecturas `O_NOFOLLOW` con escrituras atómicas `0600`, modo de solo lectura `MYGIT_READ_ONLY=1`, espejado *fast-forward* seguro (`DIVERGED` + `protected_branches`), cero invocaciones de shell (solo listas de argumentos con `subprocess.Popen`/`run`) y cierre de grupo de procesos por timeout.

### Reporte de vulnerabilidades

Por favor, reporta cualquier incidencia de seguridad en privado al mantenedor (`@sinfallas`) antes de su divulgación pública. Consulta [SECURITY.md](https://github.com/sinfallas/mygit/blob/master/SECURITY.md) y [CHANGELOG.md](https://github.com/sinfallas/mygit/blob/master/CHANGELOG.md) en GitHub.

## Licencia

`mygit` se distribuye bajo la licencia **GNU General Public License v2.0 only (`GPL-2.0-only`)**. Consulta [LICENSE](https://github.com/sinfallas/mygit/blob/master/LICENSE).

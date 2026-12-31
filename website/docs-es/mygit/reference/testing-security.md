# Pruebas, seguridad y licencia

## Estrategia de pruebas (Nivel QA-11X Enterprise y Docker Regla Cero)

Certificado en nivel **QA-11X `enterprise`** (`architecture/mygit.calm.json`, `.agents/boundaries.json`, CI de PR solo verificación `.github/workflows/qa-11x-pr.yml`, gobierno Thin-Repo y empaquetado `.deb` en Launchpad), todos los linters, analizadores estáticos, controles de seguridad y suites de pruebas se ejecutan dentro de contenedores Docker efímeros sin root, sin red y `--read-only` (`--rm --restart=no --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges:true`):

- **Lint y SAST (`make qa-lint`):** escaneo de secretos (verificación `0600` de `.env*`), `ruff check`, `ruff format --check`, `mypy --strict`, complejidad ciclomática Radon Grado A (`CC <= 5`) e índice de mantenibilidad, y `bandit`.
- **Cobertura unitaria e integración (`make qa-unit` + `make qa-integration`):** Suite unitaria trimodal (fixtures Virgin/Nominal/Degraded, fixtures sintéticos de secretos construidos dinámicamente y pruebas de propiedades L14 con semilla) + suite de integración (repositorios Git *bare* locales reales y servidor HTTP stub local; `--no-cov` en `qa-integration` independiente) mediante `--cov-append` (`COVERAGE_FILE=/tmp/.coverage`), exigiendo **`>= 95 %` de cobertura de ramas**.
- **Suite BATS de scripts y hooks (`make qa-bats`):** impone `shellcheck -x`, `shfmt -i 2 -ci -d` y BATS + `kcov >= 75 %` sin privilegios validando `scripts/*.sh` e `instalar-hooks.sh` dentro de la imagen endurecida sin root `sinfallas/base-bash-qa`.
- **Compuerta bloqueante de mutación (`mutmut_gates.py` / `make qa-mutation`):** exige `MSI >= 80 %` offline sobre **9 módulos centrales** (en paridad con el CI de PR activo `.github/workflows/qa-11x-pr.yml`).
- **Laboratorio Ground-Truth independiente ([`sinfallas/mygit-lab`](https://github.com/sinfallas/mygit-lab)):** repositorio externo bajo Regla Cero que ejecuta **`6/6` escenarios** (contexto virgen, multi-remoto/worktree, trampa Pre-DNS SSRF, trampa de secretos/symlinks en worktree, trampa de hooks/SSH maliciosos en `.git/config` y forja local + Chaos Proxy sin socket).
- **Humo en vivo opcional (`make qa-live-smoke`):** protegido tras `MYGIT_LIVE_TEST=1` contra repositorios sandbox desechables (nunca se ejecuta offline).
- **Paridad de empaquetado (`./scripts/publish-pypi.sh --build-only`):** compilación offline endurecida en Docker de `sdist` + `wheel` (`mygit-cli` en PyPI + GitHub Releases) con prueba de instalación limpia del wheel.
- **Documentación centralizada (`docs-11x`):** la documentación bilingüe EN/ES vive, se compila y se valida de forma centralizada en `docs-11x` (`https://docs-11x.tecnoconsultores.net/es/mygit/`); los objetivos independientes `make docs-*` fueron retirados de `sinfallas/mygit`.

## Política y controles de seguridad

### Versiones soportadas

| Versión | Estado |
| :--- | :--- |
| `2.x` *(última línea activa)* | Soportada (PPA Ubuntu 24.04 y 26.04 LTS + PyPI `mygit-cli`, POSIX Linux/macOS + WSL2) |
| `1.4.x` | Archivo legado (etiqueta `v1.4`) |

### Controles activos de seguridad

- **Higiene de credenciales:** los tokens API se resuelven por orden `token_env -> token_file (0600) -> token_cmd` (lista de argumentos, sin shell, timeout de `10s`), nunca se almacenan en `.git/config`, se eliminan del entorno de subprocesos hijos mediante `configured_token_envs(config)` (`scoped_extra_strip_env`) y siempre se redactan antes de truncar en `http_client.py`, `tokens.py` y `upgrade.py` (incluidas credenciales Basic en Base64 y tokens Bearer de `[notifications].token_env`) de `stdout`, `stderr` y salidas JSON.
- **Transporte y permisos:** `config.toml` y `token_file` verifican el modo `0600` antes de leerse (`mygit doctor` diagnostica configuraciones `0644`/corruptas/symlinks rotos como `FAIL` estructurado, recuperables con `mygit init --force`); las APIs REST, las comprobaciones de actualización en PyPI y `[notifications]` requieren `https://` salvo `allow_insecure_http = true` explícito y rechazan puertos URL inválidos *fail-closed* (`AuthNetworkError`); `allow_private_network` es `false` por defecto, bloqueando RFC 6052 NAT64 (`64:ff9b::/96`), RFC 2765 IPv4-traducido (`::ffff:0:0:0/96`), rangos multicast, reservados, sin especificar y metadatos cloud (`169.254.0.0/16`, `100.100.100.200/32`, `fd00:ec2::254/128`) mientras preserva el opt-in de loopback IPv6 (`::1`) y `localhost` dual-stack bajo `allow_local_loopback` / `allow_private_network`; Git inyecta `core.sshCommand` seguro incondicionalmente en TTY y sin TTY con `LC_ALL=C` y decodificación `errors="replace"` en `git_runner.py`.
- **Barreras de seguridad:** **fijación IP Pre-DNS + TLS SNI real + redirecciones *same-origin* (`<= 3`)** en `http_client.py` (`_PinnedHTTP(S)Connection` desenvolviendo IPv4-mapped IPv6 y eliminando TOCTOU por DNS rebinding), parseo fail-closed de tipos y booleanos de API (`parse_api_bool`, `require_api_dict`, `require_api_list`, `require_repo_name`) en los 4 proveedores (GitHub, Forgejo, Bitbucket y GitLab, incluyendo `X-Next-Page` ASCII estrictamente monotónico, respaldo de grupos solo ante 404 y validación entera no booleana de ID de namespace), protección contra raíces symlink en las 4 operaciones de `LocalBareProvider`, guardas `O_NONBLOCK` contra bloqueos FIFO en todos los lectores `O_NOFOLLOW`, escaneos pre-commit recursivos en directorios sin seguimiento (`-uall`), escaneo de blobs reales del índice (`git cat-file`) en `--staged` con `--literal-pathspecs` y omisión de submódulos (`160000`) en `safety_staged.py` más detección de conflictos `DU`/`UD`, permitiendo symlinks relativos internos seguros en `mygit up` mientras bloquea escapes (`symlink_escape`), rechazando todo enlace simbólico vía `O_NOFOLLOW` al sembrar worktrees y en `release tag --notes-file`, **detección de tokens `npm_`** en `safety.py` y `worktree_ops.py`, **`core.hooksPath=/dev/null`** por nivel de confianza en `git_runner.py` para operaciones no confiables/solo lectura/espejado/clonado preservando los hooks locales del usuario en `up`/`sup`/`push`/`release tag`, validación fail-closed del esquema TOML (claves desconocidas rechazadas con `exit 2`, `defaults.workers` `1..32`, `mirrors.targets` duplicados rechazados), bloqueo *fail-closed* de espejado privado→público, escrituras atómicas `0600`, bloqueo pre-red `MYGIT_READ_ONLY=1` en `upgrade` (`exit 6`), espejado *fast-forward* seguro (`DIVERGED` + `protected_branches`), soporte `--root="${DPKG_ROOT}"` en `debian/preinst`, cero invocaciones de shell (solo listas de argumentos con `subprocess.Popen`/`run`) y cierre de grupo de procesos por timeout.

### Reporte de vulnerabilidades

Por favor, reporta cualquier incidencia de seguridad en privado al mantenedor (`@sinfallas`) antes de su divulgación pública. Consulta [SECURITY.md](https://github.com/sinfallas/mygit/blob/master/SECURITY.md) y [CHANGELOG.md](https://github.com/sinfallas/mygit/blob/master/CHANGELOG.md) en GitHub.

## Licencia

`mygit` se distribuye bajo la licencia **GNU General Public License v2.0 only (`GPL-2.0-only`)**, declarada mediante metadatos SPDX PEP 639 en `pyproject.toml`. Consulta [LICENSE](https://github.com/sinfallas/mygit/blob/master/LICENSE) y [Gobernanza, Seguridad y Licencias](../../integration/governance-security-and-licenses.md).

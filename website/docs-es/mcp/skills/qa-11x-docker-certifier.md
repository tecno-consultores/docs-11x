# Skill: `qa-11x-docker-certifier`

- **Slug:** `qa-11x-docker-certifier` · **Rol:** Certificador de ejecución Docker efímera, umbrales de cobertura e higiene de espacio de trabajo en 3 niveles.

## Disparador de Activación
Cargar al ejecutar linters, verificadores de tipos, suites unitarias/integración/mutación/E2E, accesibilidad, escáneres SARIF externos o limpiezas de espacio de trabajo bajo **Regla Cero**.

## Invariantes Clave Impuestas
- **Aislamiento Regla Cero:** Cero ejecuciones en el host (`pytest`, `mypy`, `vitest`, `cargo`, `go test`); todo corre en contenedores `sinfallas/*` no-root serializados (`QA_MAX_CONCURRENT_CONTAINERS=1`, `--rm --restart=no --cap-drop=ALL --network none`, `-u "$(id -u):$(id -g)"`, `HOME=/tmp`, `COVERAGE_FILE=/tmp/.coverage`).
- **`kcov` Bash Sin Privilegios (`ptrace_scope = 2`):** Ejecuta `kcov` con `no-new-privileges:true` + `cap_drop: [ALL]` (cero `SYS_PTRACE`), limpia `<!DOCTYPE` benigno rechazando `<!ENTITY` (Anti-XXE), escribe `.agents/.cache/coverage/bash.xml` (`0600`) y exige cobertura `>= 95.0%`.
- **Anti-Fan-Out de Subagentes (`QA-DOCKER-LOOP-01`):** Prohíbe `docker run` paralelo desde subagentes; impone `docker compose run --rm -T` (`QA-DOCKER-TTY-01`), escape `$` simple en CI (`QA-CI-ESCAPE-01`) y `$(CURDIR)` en sub-Makefiles (`QA-MAKE-CURDIR-01`).
- **Evidencia Fresca y Limpieza en 3 Niveles:** Verifica códigos de salida Docker frescos tras la última edición; purga cachés L1 con `clean_workspace_11x(dry_run=false)` preservando reportes humanos e imágenes Docker.

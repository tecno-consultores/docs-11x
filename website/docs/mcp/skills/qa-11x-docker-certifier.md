# Skill: `qa-11x-docker-certifier`

- **Slug:** `qa-11x-docker-certifier` · **Role:** Ephemeral Docker QA execution, coverage thresholds, and 3-level workspace hygiene certifier.

## Activation Trigger
Load whenever executing linters, typecheckers, unit/integration/mutation/E2E suites, accessibility checks, external SARIF scanners, or workspace cleanups under mandatory **Rule Zero**.

## Key Invariants Enforced
- **Rule Zero Isolation & No-GNU-`make` Fallback:** Zero host runs (`pytest`, `mypy`, `vitest`, `cargo`, `go test`); all execution runs inside serialized non-root `sinfallas/*` containers (`QA_MAX_CONCURRENT_CONTAINERS=1`, `--rm --restart=no --cap-drop=ALL --network none`, `-u "$(id -u):$(id -g)"`, `HOME=/tmp`, `COVERAGE_FILE=/tmp/.coverage`). On minimal hosts where GNU `make` is absent (`ENOENT`), `run_ephemeral_qa` resolves `Makefile` recipes for `docker compose`, `docker run`, `$(MAKE) -C`, and verified `./scripts/qa.sh <stage>` wrappers — enforcing fail-closed pre-spawn anti-TOCTOU validation (regular non-empty file `<= 512 KiB` strictly inside the workspace, zero symlink segments, `+x`, `shell: false`, active non-comment `--rm` + `--cap-drop=ALL` + `docker compose`/`docker run`, zero `--privileged`), recording `.agents/.qa-evidence.json` for `certify_11x_gate`, and harvesting coverage reports.
- **Rootless Bash `kcov` (`ptrace_scope = 2`):** Runs `kcov` with `no-new-privileges:true` + `cap_drop: [ALL]` (zero `SYS_PTRACE`), strips benign `<!DOCTYPE` while rejecting `<!ENTITY` (Anti-XXE), writes `.agents/.cache/coverage/bash.xml` (`0600`), and enforces `>= 95.0%` coverage.
- **Anti-Subagent Fan-Out (`QA-DOCKER-LOOP-01`):** Forbids parallel ad-hoc `docker run` from subagents; enforces `docker compose run --rm -T` (`QA-DOCKER-TTY-01`), single-dollar CI escaping (`QA-CI-ESCAPE-01`), and `$(CURDIR)` in sub-Makefiles (`QA-MAKE-CURDIR-01`).
- **Fresh Evidence & 3-Level Cleanup:** Verifies fresh Docker exit codes after the final edit; purges L1 technical caches via `clean_workspace_11x(dry_run=false)` while preserving human reports and Docker images.

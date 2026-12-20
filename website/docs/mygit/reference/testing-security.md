# Testing, Security & License

## Testing Strategy (`v2.5.0` — Local Ephemeral Docker QA)

All linters, static analyzers, security checks, and test suites run locally inside non-root ephemeral offline `--read-only` Docker containers (`--rm --restart=no --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges:true`) with zero cloud CI workflows:

- **Lint & SAST (`make qa-lint`):** secret scan, `ruff check`, `ruff format --check`, `mypy --strict`, Radon Grade A cyclomatic complexity (`CC <= 5`) and maintainability index, and `bandit`.
- **Unit & Integration Coverage (`make qa-unit` + `make qa-integration`):** `pytest` unit suite (including trimodal Virgin/Nominal/Degraded fixtures) combined with end-to-end integration tests (real local bare Git repositories and local HTTP stub server) via `--cov-append`, enforcing `>= 95%` combined branch coverage (`coverage.xml`).
- **Shell & Hook BATS Suite (`make qa-bats`):** validates `scripts/*.sh` and `instalar-hooks.sh` inside hardened non-root `sinfallas/base-bash-qa`.
- **Opt-In Mutation Testing (`make qa-mutation`):** verifies test sensitivity against synthetic code mutants offline.
- **Opt-In Live Smoke (`make qa-live-smoke`):** gated behind `MYGIT_LIVE_TEST=1` against disposable sandbox repositories (never run offline).
- **Packaging Parity (`./scripts/publish-pypi.sh --build-only`):** offline hardened Docker build of `sdist` + `wheel` with a clean wheel install smoke test.
- **Centralized Documentation (`docs-11x`):** bilingual EN/ES documentation lives, builds, and is validated centrally in `docs-11x` (`https://docs-11x.tecnoconsultores.net/mygit/`); standalone `make docs-*` targets were retired from `sinfallas/mygit`.

## Security Policy & Controls

### Supported Versions

| Version | Status |
| :--- | :--- |
| `2.5.x` | Supported |
| `2.4.x` / `2.3.x` / `2.2.x` / `2.0.x` | Maintenance (upgrade to `2.5.x`) |
| `1.4.x` | Legacy archive (tag `v1.4`) |

### Active Security Controls

- **Credential Hygiene:** API tokens resolve via `token_env -> token_file (0600) -> token_cmd` (argument list, no shell, `10s` timeout), never stored in `.git/config` and always redacted (including Base64 Basic auth credentials) from `stdout`, `stderr`, and JSON outputs.
- **Transport & Permissions:** `config.toml` and `token_file` enforce `0600`; REST APIs, PyPI upgrade checks, and `[notifications]` require `https://` unless `allow_insecure_http = true` is explicitly configured; Git uses SSH with `BatchMode=yes` in non-interactive runs.
- **Guardrails (`v2.5.0` Hardening):** *Fail-closed* pre-commit secret and size scanning, worktree path-traversal, symlink, and secret-glob blocking, strict TOML type validation, same-origin API pagination with SSRF blocking of link-local cloud metadata (`169.254.0.0/16`, `fd00:ec2::254`), *fail-closed* private-to-public mirroring guard, `O_NOFOLLOW` file reads with atomic `0600` writes, `MYGIT_READ_ONLY=1` enforcement, fast-forward safe mirroring (`DIVERGED` + `protected_branches`), zero shell invocation (`subprocess.Popen`/`run` argument lists only), and process-group termination on subprocess timeout.

### Reporting Vulnerabilities

Please report security issues privately to the maintainer (`@sinfallas`) prior to public disclosure. See [SECURITY.md](https://github.com/sinfallas/mygit/blob/master/SECURITY.md) and [CHANGELOG.md](https://github.com/sinfallas/mygit/blob/master/CHANGELOG.md) on GitHub.

## License

`mygit` is licensed under the **GNU General Public License v2.0 only (`GPL-2.0-only`)**. See [LICENSE](https://github.com/sinfallas/mygit/blob/master/LICENSE).

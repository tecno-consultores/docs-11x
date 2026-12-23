# Testing, Security & License

## Testing Strategy (`v2.5.2` — QA-11X Enterprise Tier & Rule Zero Docker)

Promoted in `v2.5.2` (`21b0a9b`) to **QA-11X `enterprise` tier** (`architecture/mygit.calm.json` `6/5/3`, `.agents/boundaries.json`, verification-only PR CI `.github/workflows/qa-11x-pr.yml`, Thin-Repo cleanup, Debian `2.5.2-1`), all linters, static analyzers, security checks, and test suites run inside non-root ephemeral offline `--read-only` Docker containers (`--rm --restart=no --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges:true`):

- **Lint & SAST (`make qa-lint`):** secret scan (`.env*` `0600` check), `ruff check`, `ruff format --check`, `mypy --strict`, Radon Grade A cyclomatic complexity (`CC <= 5`) and maintainability index, and `bandit`.
- **Unit & Integration Coverage (`make qa-unit` + `make qa-integration`):** **`188/188` unit tests** (including trimodal Virgin/Nominal/Degraded fixtures and dynamically constructed synthetic secret fixtures in `0798c96`) + `1/1` integration suite (real local bare Git repositories and local HTTP stub server; `--no-cov` on standalone `qa-integration`) via `--cov-append` (`COVERAGE_FILE=/tmp/.coverage`), achieving **`97.99%` branch coverage** (`>= 95%` gate).
- **Shell & Hook BATS Suite (`make qa-bats`):** **`10/10` BATS tests** with rootless `kcov` validating `scripts/*.sh` and `instalar-hooks.sh` inside hardened non-root `sinfallas/base-bash-qa`.
- **Blocking Mutation Gate (`mutmut_gates.py` / `make qa-mutation`):** Enforces `MSI >= 80%` offline — certified at **`90.49%` mutmut MSI**.
- **Standalone Ground-Truth Lab ([`sinfallas/mygit-lab`](https://github.com/sinfallas/mygit-lab) `v1.0.0`):** External Rule Zero repository executing **`6/6` scenarios** (virgin context, multi-remote/worktree, Pre-DNS SSRF trap, worktree secret/symlink trap, malicious `.git/config` hooks/SSH trap, and local forge + socketless chaos proxy).
- **Opt-In Live Smoke (`make qa-live-smoke`):** gated behind `MYGIT_LIVE_TEST=1` against disposable sandbox repositories (never run offline).
- **Packaging Parity (`./scripts/publish-pypi.sh --build-only`):** offline hardened Docker build of `sdist` + `wheel` (`mygit-cli==2.5.2` on PyPI + GitHub Release) with a clean wheel install smoke test.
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
- **Guardrails (`v2.5.2` Hardening):** **Pre-DNS SSRF pinning** in `http_client.py` (`_PinnedHTTP(S)Connection` preserving TLS SNI + IPv4-mapped IPv6 unwrap rejecting `not ip.is_global`, eliminating DNS-rebinding TOCTOU), `O_NOFOLLOW` + regular-file verification and **`npm_` token scanning** in `safety.py` & `worktree_ops.py` (full content scanning on `copy_files`), hardened `git_runner.py` neutralizing malicious `.git/config` hooks and `core.sshCommand` via `GIT_CONFIG_*`, *fail-closed* pre-commit secret and size scanning, strict TOML type validation, same-origin API pagination, *fail-closed* private-to-public mirroring guard, atomic `0600` writes, `MYGIT_READ_ONLY=1` enforcement, fast-forward safe mirroring (`DIVERGED` + `protected_branches`), zero shell invocation (`subprocess.Popen`/`run` argument lists only), and process-group termination on subprocess timeout.

### Reporting Vulnerabilities

Please report security issues privately to the maintainer (`@sinfallas`) prior to public disclosure. See [SECURITY.md](https://github.com/sinfallas/mygit/blob/master/SECURITY.md) and [CHANGELOG.md](https://github.com/sinfallas/mygit/blob/master/CHANGELOG.md) on GitHub.

## License

`mygit` is licensed under the **GNU General Public License v2.0 only (`GPL-2.0-only`)**, declared via PEP 639 SPDX metadata in `pyproject.toml` (`v2.5.2`). See [LICENSE](https://github.com/sinfallas/mygit/blob/master/LICENSE) and [Governance, Security & Licenses](../../integration/governance-security-and-licenses.md).

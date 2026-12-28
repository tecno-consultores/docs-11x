# Testing, Security & License

## Testing Strategy (QA-11X Enterprise Tier & Rule Zero Docker)

Certified at **QA-11X `enterprise` tier** (`architecture/mygit.calm.json`, `.agents/boundaries.json`, verification-only PR CI `.github/workflows/qa-11x-pr.yml`, Thin-Repo governance, and Launchpad `.deb` packaging), all linters, static analyzers, security checks, and test suites run inside non-root ephemeral offline `--read-only` Docker containers (`--rm --restart=no --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges:true`):

- **Lint & SAST (`make qa-lint`):** secret scan (`.env*` `0600` check), `ruff check`, `ruff format --check`, `mypy --strict`, Radon Grade A cyclomatic complexity (`CC <= 5`) and maintainability index, and `bandit`.
- **Unit & Integration Coverage (`make qa-unit` + `make qa-integration`):** Trimodal unit suite (Virgin/Nominal/Degraded fixtures with dynamically constructed synthetic secret fixtures) + integration suite (real local bare Git repositories and local HTTP stub server; `--no-cov` on standalone `qa-integration`) via `--cov-append` (`COVERAGE_FILE=/tmp/.coverage`), enforcing **`>= 95%` branch coverage**.
- **Shell & Hook BATS Suite (`make qa-bats`):** Enforces `shellcheck -x`, `shfmt -i 2 -ci -d`, and BATS + rootless `kcov >= 75%` validating `scripts/*.sh` and `instalar-hooks.sh` inside hardened non-root `sinfallas/base-bash-qa`.
- **Blocking Mutation Gate (`mutmut_gates.py` / `make qa-mutation`):** Enforces `MSI >= 80%` offline across **9 core modules** (mirrored in active PR CI `.github/workflows/qa-11x-pr.yml`).
- **Standalone Ground-Truth Lab ([`sinfallas/mygit-lab`](https://github.com/sinfallas/mygit-lab)):** External Rule Zero repository executing **`6/6` scenarios** (virgin context, multi-remote/worktree, Pre-DNS SSRF trap, worktree secret/symlink trap, malicious `.git/config` hooks/SSH trap, and local forge + socketless chaos proxy).
- **Opt-In Live Smoke (`make qa-live-smoke`):** gated behind `MYGIT_LIVE_TEST=1` against disposable sandbox repositories (never run offline).
- **Packaging Parity (`./scripts/publish-pypi.sh --build-only`):** offline hardened Docker build of `sdist` + `wheel` (`mygit-cli` on PyPI + GitHub Releases) with a clean wheel install smoke test.
- **Centralized Documentation (`docs-11x`):** bilingual EN/ES documentation lives, builds, and is validated centrally in `docs-11x` (`https://docs-11x.tecnoconsultores.net/mygit/`); standalone `make docs-*` targets were retired from `sinfallas/mygit`.

## Security Policy & Controls

### Supported Versions

| Version | Status |
| :--- | :--- |
| `2.x` *(latest active release)* | Supported (Ubuntu 24.04 & 26.04 LTS PPA + PyPI `mygit-cli`, POSIX Linux/macOS + WSL2) |
| `1.4.x` | Legacy archive (tag `v1.4`) |

### Active Security Controls

- **Credential Hygiene:** API tokens resolve via `token_env -> token_file (0600) -> token_cmd` (argument list, no shell, `10s` timeout), never stored in `.git/config` and always redacted (including Base64 Basic auth credentials and `[notifications].token_env` Bearer tokens) from `stdout`, `stderr`, and JSON outputs.
- **Transport & Permissions:** `config.toml` and `token_file` enforce `0600` (`mygit doctor` diagnoses `0644`/corrupt/broken-symlink configs as structured `FAIL`, recoverable via `mygit init --force`); REST APIs, PyPI upgrade checks, and `[notifications]` require `https://` unless `allow_insecure_http = true` is explicitly configured; `allow_private_network` defaults to `false` (and cloud metadata ranges `169.254.0.0/16`, `100.100.100.200/32`, `fd00:ec2::254/128` remain unconditionally blocked); Git enforces safe `core.sshCommand` unconditionally in both TTY and non-TTY runs.
- **Security Guardrails:** **Pre-DNS IP pinning + real TLS SNI + `<= 3` same-origin redirects** in `http_client.py` (`_PinnedHTTP(S)Connection` unwrapping IPv4-mapped IPv6 and rejecting non-global IPs unless `allow_private_network = true`, eliminating DNS-rebinding TOCTOU), pre-commit scans recursing untracked directories (`-uall`) and scanning actual Git index blobs (`git cat-file`) under `--staged`, allowing safe in-repo relative symlinks in `mygit up` while blocking escapes (`symlink_escape`), rejecting all symlinks via `O_NOFOLLOW` in `wt create` seeding and `release tag --notes-file`, **`npm_` token scanning** in `safety.py` & `worktree_ops.py`, trust-tiered **`core.hooksPath=/dev/null`** in `git_runner.py` on untrusted/read-only/mirror/clone ops while preserving local user hooks on `up`/`sup`/`push`/`release tag`, fail-closed TOML schema validation (unknown keys rejected with exit `2`, `defaults.workers` `1..32`, duplicate `mirrors.targets` rejected), *fail-closed* private-to-public mirroring guard, atomic `0600` writes, `MYGIT_READ_ONLY=1` pre-network enforcement on `upgrade` (exit `6`), fast-forward safe mirroring (`DIVERGED` + `protected_branches`), zero shell invocation (`subprocess.Popen`/`run` argument lists only), and process-group termination on subprocess timeout.

### Reporting Vulnerabilities

Please report security issues privately to the maintainer (`@sinfallas`) prior to public disclosure. See [SECURITY.md](https://github.com/sinfallas/mygit/blob/master/SECURITY.md) and [CHANGELOG.md](https://github.com/sinfallas/mygit/blob/master/CHANGELOG.md) on GitHub.

## License

`mygit` is licensed under the **GNU General Public License v2.0 only (`GPL-2.0-only`)**, declared via PEP 639 SPDX metadata in `pyproject.toml`. See [LICENSE](https://github.com/sinfallas/mygit/blob/master/LICENSE) and [Governance, Security & Licenses](../../integration/governance-security-and-licenses.md).

# Ops-11X Quick Start, `base-ops-11x` Image & Offline Labs

Install only the distribution piece your machine needs — see [How the 4 Distribution Pieces Fit Together](index.md#how-the-4-distribution-pieces-fit-together-pypi-npmjs-docker-hub-launchpad-ppa) for the full architecture.

---

## 1. Unified CLI (`ops-11x` on PyPI) & MCP Server (`@sinfallas/mcp-ops-11x` on npmjs)

Install the pure Python `>= 3.12` stdlib engine (`0` external dependencies, CI verified on Python `3.12` + `3.15`) from [PyPI](https://pypi.org/project/ops-11x/) first. It is both the standalone CLI and the **mandatory runtime prerequisite** for the thin TypeScript MCP server [`@sinfallas/mcp-ops-11x`](https://www.npmjs.com/package/@sinfallas/mcp-ops-11x):

```bash
# 1. Install the core Python engine & CLI from PyPI (recommended)
uv tool install ops-11x
# Alternative:
pip install ops-11x

# 2. Launch the published thin MCP server (Node >= 22; requires ops-11x installed above)
OPS11X_WORKSPACE_ROOTS="/path/to/client-ops" \
  npx -y @sinfallas/mcp-ops-11x --stdio
```

!!! note "Automatic Python Interpreter Resolution (`engineBridge.ts`)"
    `@sinfallas/mcp-ops-11x` automatically detects isolated `uv tool` / `pipx` installations by safely reading up to `1024 B` of the `#!` shebang of `ops-11x` on `PATH` (with `isAbsolute`+`X_OK` guard and minimal env allowlist, or an explicit `OPS11X_PYTHON_BIN` override). See [Ops-11X MCP Tools (9)](../mcp/ops-11x-tools.md) for the 4-step resolution order and MCP client JSON config.

All 10 subcommands enforce `NO_COLOR=1`, zero ANSI codes, and compact minified JSON (`PASS <= 2 KB`, `FAIL <= 8 KB` capped at `--limit 15`, persisting full SARIF `0600` to `.agents/.cache/sarif/`):

```bash
# Inspect client-topology.yaml and validate against schema 2.0 (or preserved 1.0)
ops-11x inspect --workspace /path/to/client-ops --json

# Run offline hardening audit across Compose, GitLab CI, GitHub Actions, Greenmask, Obs, K8s & AI Gateway
ops-11x audit --workspace /path/to/client-ops --summary --limit 15 --json

# Evaluate GO / NO_GO deploy gate (OPS11X_REQUIRE_HMAC=true default; stateful topologies require verifiable --dr-receipt)
ops-11x gate --topology client-topology.yaml --target-app api \
  --image-digest sha256:<64-hex> --rollback-digest sha256:<64-hex> \
  --attestation pr_verdict_attestation.json --fleet-lock fleet.lock.json \
  --hmac-key-file /run/secrets/qa.hmac.key --dr-receipt dr_restore_report.json --json

# Generate deterministic operator release + <15s rollback runbook (blocks if NO_GO)
ops-11x runbook --topology client-topology.yaml --verdict verdict.json --json

# Scaffold non-destructive local templates (dry-run by default; --apply writes)
# Supports --forge gitlab_ci|github_actions and --ci-mode standalone|include
ops-11x bootstrap --target ./client-ops --client acme --provider proxmox \
  --profile ghcr --forge github_actions --ci-mode standalone --json

# Classify OpenTofu (AWS/Azure) / Compose / Squawk blast radius
ops-11x blast-radius --plan tfplan.json --json

# Verify disposable PG17 DR backup-restore drill report
ops-11x dr-verify --topology client-topology.yaml --report dr_restore_report.json --json

# Detect TLS/OSHP/IaC drift offline against observed-state snapshot
ops-11x drift --topology client-topology.yaml --observed-state observed.json --json

# Verify post-deploy health, @sha256: active + N-1 digest, TLS/OSHP, zero exposed ports & PBS/Restic receipt
ops-11x verify-deploy --topology client-topology.yaml --app api \
  --expected-digest sha256:<64-hex> --observed-file observed.json \
  --backup-evidence backup.json --markdown-out closure.md --json

# Emit engine & contract version metadata
ops-11x version --json
```

### Fixed Exit Codes

| Code | Status | Diagnostic Prefixes |
| :---: | :--- | :--- |
| `0` | **PASS** | `OPS-*-000` (`OPS-TOPO-000`, `OPS-AUDIT-000`, `OPS-GATE-000`, `OPS-VERIFY-000`, `OPS-LAB-000`, etc.) |
| `1` | **FAIL** | Policy/hardening/gate/drift/verify/lab blockers (`OPS-SEC-*`, `OPS-GL-*`, `OPS-PII-*`, `OPS-OBS-*`, `OPS-K8S-*`, `OPS-AI-*`, `OPS-DEPLOY-GATE-01`) |
| `2` | **CLI / Input Error** | `OPS-CLI-001`, `OPS-GATE-002`, `OPS-BLAST-002`, `OPS-DRIFT-002`, `OPS-BOOT-001` |
| `20` | **NOT_APPLICABLE** | `OPS-IMG-NA-001` (offline image absent), `OPS-DR-NA-001` (`--allow-stateless-na`), `OPS-QA11X-NA-001` |
| `126` | **SSH Rejected** | `ops-11x-deploy-gate` forced-command rejection (`OPS-GATE-126`) |

---

## 2. Self-Contained Multi-Arch Tool Image: `sinfallas/base-ops-11x` (Docker Hub)

Run all IaC, security, and `ops-11x` audits without installing anything on the host using multi-arch [`sinfallas/base-ops-11x`](https://hub.docker.com/r/sinfallas/base-ops-11x) (**`linux/amd64` + `linux/arm64`** OCI index):

- **Digest Pinning:** Resolve the current multi-arch OCI index digest via `docker buildx imagetools inspect sinfallas/base-ops-11x:latest` and pin `sinfallas/base-ops-11x@sha256:<DIGEST>` in CI/production (`N-1` rollback digest retained).
- **Reproducible Multi-Arch BuildKit Pipeline (`scripts/build-base-ops-11x.sh` / `make build-base-image`):** Builds `linux/amd64` and `linux/arm64` via an ephemeral BuildKit `--driver docker-container --bootstrap` builder (`moby/buildkit` with embedded `buildkit-qemu-aarch64`, zero privileged host `binfmt` containers, Dual-UX `--json`/`--dry-run`, opt-in `--push` disabled by default) with build-time cross-arch smoke verification across all `13` binaries, `ssh`, `sha256sum -c /opt/ops11x/bin.sha256sums`, and `target_arch == platform.machine()` parity (`ARG TARGETARCH` injected natively by BuildKit).
- **Slimmed Wave 3 Supply Chain (Zero Ansible):** `USER 10001:10001`, `HOME=/tmp`, `QA_OFFLINE=1`, `--network none`, `22/22` non-synthetic binary SHA-256 pins in `docker/base-ops-11x/Dockerfile` (incl. `GREENMASK_SHA256_ARM64`), **`13` verified binaries** (`ansible-core`, `ansible-lint`, and Ansible collections removed to eliminate venv bloat and CVE surface), Trivy `0` fixable HIGH/CRITICAL CVEs across both `amd64` and `arm64` OCI layouts, `.dockerignore`, zero `curl | sh`, `uv sync --frozen`.
- **13 SHA-256 Verified Embedded Tools:**
  - **Static Binaries (`12`):** `tofu` (OpenTofu), `tflint`, `sops`, `age`, `conftest`, `trivy`, `restic`, `zstd`, `cosign`, `squawk`, `gitleaks` (MIT), `greenmask` (Apache-2.0) — exact versions recorded in `/opt/ops11x/tool-versions.json`.
  - **Embedded Python Engine (`1`):** **`ops-11x` CLI** (`Python >= 3.12` stdlib).

Verify the offline container directly (because the image sets `ENTRYPOINT ["/bin/bash"]`, pass `-c '...'` directly):

```bash
docker run --rm --network none --cap-drop=ALL sinfallas/base-ops-11x:latest \
  -c 'tofu version && sops --version && gitleaks version && ops-11x version --json'
```

---

## 3. Remote Linux Servers Only: Native DEB822 Day-0 Bootstrap (`ppa:sinfallas/stuff`)

Signed `.deb` packages for **Ubuntu 24.04 LTS (`noble`)** and **Ubuntu 26.04 LTS (`resolute`)** are published at [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) (with Debian 12 payloads in Git). Wave 3 drops `software-properties-common` (`add-apt-repository`) and Ansible in favor of native DEB822 + [`myapt`](../myapt/index.md) with the pinned OpenPGP v4 fingerprint `6CBDF4AC1D98F36A67068B77AF4A89A7FBBEBFF2`. Install **only on remote Linux servers** — never on developer workstations and never both role packages on the same host:

```bash
# Day-0 DEB822 bootstrap (zero software-properties-common, zero gnupg)
sudo install -d -m 0755 /etc/apt/keyrings
curl -fsSL "https://keyserver.ubuntu.com/pks/lookup?op=get&search=0x6CBDF4AC1D98F36A67068B77AF4A89A7FBBEBFF2" \
  | sudo tee /etc/apt/keyrings/sinfallas-stuff.asc >/dev/null
printf 'Types: deb\nURIs: https://ppa.launchpadcontent.net/sinfallas/stuff/ubuntu\nSuites: %s\nComponents: main\nSigned-By: /etc/apt/keyrings/sinfallas-stuff.asc\n' \
  "$(. /etc/os-release && printf '%s' "${VERSION_CODENAME}")" \
  | sudo tee /etc/apt/sources.list.d/sinfallas-stuff.sources >/dev/null
sudo apt-get update && sudo apt-get install -y myapt

# Production target hosts only (CIS SSH/sysctl, hardened Docker, init-app, ops-11x-deploy-gate; Conflicts: gitlab-runner)
sudo myapt install midocker ops-11x-target-host
sudo ops-11x-host-init init-app --app api --compose-root /srv/api

# Dedicated 1-LXC Dual-Forge LAN Runner Hub only (GitLab Runner + GitHub Actions, outbound HTTPS 443, 0 docker.sock)
sudo myapt install midocker ops-11x-runner-host
```

See [Launchpad `.deb` Packaging](packaging-launchpad.md) for package contents, single-host containerized fallback, and `make qa-payloads`.

---

## 4. Offline Verification Labs (Rule Zero)

- **`./scripts/run-ops-lab.sh [--json]` (`make qa-lab`):** Runs **9 scenarios** on a Docker `--internal` network (`:ro`, 0 `docker.sock`): `virgin`, `nominal`, `degraded` (built-in hardening rules + `GITLEAKS-*` + `C-01` adversarial attestation/HMAC/Cosign tamper mutants), `dogfood-qa-11x-hub`, Proxmox+Zot/OpenTofu/Squawk/Drift/DR, Greenmask+`observability-lite`, `k8s-helm`+`ai-gateway`, `OPS-AI-TOKEN-ECON-01` byte budgets, and Wave 3 simplified hybrid stack + `verify-deploy`.
- **`./scripts/run-dr-restore-drill.sh [--dry-run] [--json]` (`make qa-dr`):** Serialized non-root (`999:999`) disposable PostgreSQL 17 backup-restore drill verifying SHA-256 dataset & row-count parity and emitting `dr_restore_report.json` (`1.0.0`).
- **`./scripts/run-image-lab.sh [--image <ref>] [--dry-run] [--skip-trivy] [--json]` (`make qa-lab-image`):** Audits `base-ops-11x` Dockerfile + offline Trivy `config` & `image --input` (truthful `trivy_status`, `0` HIGH/CRITICAL) + `--read-only --tmpfs /tmp` runtime probes (`UID != 0`, zero `docker.sock`, `sha256sum -c /opt/ops11x/bin.sha256sums`, `/opt/ops11x/tool-versions.json`, and all **13 slimmed embedded binaries** including `ops-11x`, verifying zero Ansible).
- **Real-World CI Verification (`make qa-integration`, `make qa-helm`, `make qa-tofu`, `kcov` 9/9 `scripts/*.sh`):** Executes non-stubbed end-to-end chains including locale-invariant loopback TLS probes, real `cosign verify-blob`, `docker compose config -q`, `helm lint --strict` + `helm unittest`, `tflint`, and `actionlint`.
- **Standalone Ground-Truth Lab ([`tecno-consultores/ops-11x-lab`](https://github.com/tecno-consultores/ops-11x-lab)):** External Rule Zero repository executing **`8/8` scenarios** (`01` virgin, `02` signed stateful deploy, `03` Cosign/HMAC forgery, `04` DR self-attestation trap, `05` `OPS-IMG-SYNTHETIC-DIGEST` trap, `06` Dockerfile/OpenTofu/SSRF trap, `07` simplified hybrid stack + `verify-deploy` + GitHub Actions CD, and **`08` security hardening & round-1 contracts** verifying `contracts/v2.1.0-freeze.json`, `SEC-PATH-01`/`SEC-04`/`SEC-12`, `deploy-gate` `USE_SUDO_EXEC=auto`, Ubuntu 26.04 `visudo-rs` sudoers, `ops-11x.tmpfiles.conf`, and dual-forge QA gate parity) against `../ops-11x` mounted `:ro` with `read_only: true` QA Compose and zero `/var/run/docker.sock`.

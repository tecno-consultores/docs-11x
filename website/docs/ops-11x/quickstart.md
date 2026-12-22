# Ops-11X Quick Start, `base-ops-11x` Image & Offline Labs

Install only the distribution piece your machine needs — see [How the 4 Distribution Pieces Fit Together](index.md#how-the-4-distribution-pieces-fit-together-pypi-npmjs-docker-hub-launchpad-ppa) for the full architecture.

---

## 1. Unified CLI (`ops-11x@1.1.2` on PyPI) & MCP Server (`@sinfallas/mcp-ops-11x@1.1.2` on npmjs)

Install the pure Python `>= 3.12` stdlib engine (`0` external dependencies, CI verified on Python `3.12` + `3.15`) from [PyPI](https://pypi.org/project/ops-11x/) first. It is both the standalone CLI and the **mandatory runtime prerequisite** for the thin TypeScript MCP server [`@sinfallas/mcp-ops-11x@1.1.2`](https://www.npmjs.com/package/@sinfallas/mcp-ops-11x):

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
    `@sinfallas/mcp-ops-11x@1.1.2` automatically detects isolated `uv tool` / `pipx` installations by safely reading up to `1024 B` of the `#!` shebang of `ops-11x` on `PATH` (with `isAbsolute`+`X_OK` guard and minimal env allowlist, or an explicit `OPS11X_PYTHON_BIN` override). See [Ops-11X MCP Tools (8)](../mcp/ops-11x-tools.md) for the 4-step resolution order and MCP client JSON config.

All 9 subcommands enforce `NO_COLOR=1`, zero ANSI codes, and compact minified JSON (`PASS <= 2 KB`, `FAIL <= 8 KB` capped at `--limit 15`, persisting full SARIF `0600` to `.agents/.cache/sarif/`):

```bash
# Inspect client-topology.yaml and validate against schema 1.0
ops-11x inspect --workspace /path/to/client-ops --json

# Run offline hardening audit across Compose, GitLab CI, Greenmask, Obs, K8s & AI Gateway
ops-11x audit --workspace /path/to/client-ops --summary --limit 15 --json

# Evaluate GO / NO_GO deploy gate (OPS11X_REQUIRE_HMAC=true default; stateful topologies require verifiable --dr-receipt)
ops-11x gate --topology client-topology.yaml --target-app api \
  --image-digest sha256:<64-hex> --rollback-digest sha256:<64-hex> \
  --attestation pr_verdict_attestation.json --fleet-lock fleet.lock.json \
  --hmac-key-file /run/secrets/qa.hmac.key --dr-receipt dr_restore_report.json --json

# Generate deterministic operator release + <15s rollback runbook (blocks if NO_GO)
ops-11x runbook --topology client-topology.yaml --verdict verdict.json --json

# Scaffold non-destructive local templates (dry-run by default; --apply writes)
ops-11x bootstrap --target ./client-ops --client acme --provider proxmox --profile zot --json

# Classify OpenTofu / Ansible / Compose / Squawk blast radius
ops-11x blast-radius --plan tfplan.json --json

# Verify disposable PG17 DR backup-restore drill report
ops-11x dr-verify --topology client-topology.yaml --report dr_restore_report.json --json

# Detect TLS/OSHP/IaC drift offline against observed-state snapshot
ops-11x drift --topology client-topology.yaml --observed-state observed.json --json

# Emit engine & contract version metadata
ops-11x version --json
```

### Fixed Exit Codes

| Code | Status | Diagnostic Prefixes |
| :---: | :--- | :--- |
| `0` | **PASS** | `OPS-*-000` (`OPS-TOPO-000`, `OPS-AUDIT-000`, `OPS-GATE-000`, `OPS-LAB-000`, etc.) |
| `1` | **FAIL** | Policy/hardening/gate/drift/lab blockers (`OPS-SEC-*`, `OPS-GL-*`, `OPS-PII-*`, `OPS-OBS-*`, `OPS-K8S-*`, `OPS-AI-*`, `OPS-DEPLOY-GATE-01`) |
| `2` | **CLI / Input Error** | `OPS-CLI-001`, `OPS-GATE-002`, `OPS-BLAST-002`, `OPS-DRIFT-002`, `OPS-BOOT-001` |
| `20` | **NOT_APPLICABLE** | `OPS-IMG-NA-001` (offline image absent), `OPS-DR-NA-001` (`--allow-stateless-na`), `OPS-QA11X-NA-001` |
| `126` | **SSH Rejected** | `ops-11x-deploy-gate` forced-command rejection (`OPS-GATE-126`) |

---

## 2. Self-Contained Tool Image: `sinfallas/base-ops-11x:1.1.2` (Docker Hub)

Run all IaC, security, and `ops-11x` audits without installing anything on the host using [`sinfallas/base-ops-11x:1.1.2`](https://hub.docker.com/r/sinfallas/base-ops-11x) (`linux/amd64`; `linux/arm64` pending QEMU/native builder):

- **Pinned Digest:** `sinfallas/base-ops-11x@sha256:ff909ad94c7c6cab4ecc79324eec116913370c0cc1977744df4749ce5a10c192`
- **Hardening & Supply Chain (`v1.1.2`):** `USER 10001:10001`, `HOME=/tmp`, `QA_OFFLINE=1`, `--network none`, **11 hardcoded binary SHA-256 pins** in `docker/base-ops-11x/Dockerfile` (replacing runtime TOFU checksum downloads), `15/15` verified binaries, `17/17` runtime probes PASS, `.dockerignore`, zero `curl | sh`, `uv sync --frozen`.
- **15 SHA-256 Verified Embedded Tools:**
  - **Static Binaries (`12`):** `tofu` (`opentofu 1.13.11`), `tflint 0.66.0`, `sops 3.13.3`, `age 1.4.0`, `conftest 0.71.1`, `trivy 0.77.0`, `restic 0.20.0`, `zstd`, `cosign 3.1.6`, `squawk 2.75.0`, `gitleaks 8.30.1` (MIT), `greenmask 0.3.2` (Apache-2.0).
  - **Python Venv (`3` CLIs + Collections):** `ansible-core 2.22.1`, `ansible-lint 26.11.1`, embedded **`ops-11x==1.1.2` CLI**, `community.general 14.1.0`, `community.docker 5.4.2`.

Verify the offline container directly (because the image sets `ENTRYPOINT ["/bin/bash"]`, pass `-c '...'` directly):

```bash
docker run --rm --network none --cap-drop=ALL sinfallas/base-ops-11x:1.1.2 \
  -c 'tofu version && sops --version && gitleaks version && ops-11x version --json'
```

---

## 3. Remote Linux Servers Only: Official Launchpad PPA (`ppa:sinfallas/stuff`)

Signed `.deb` host-role packages for **Ubuntu 24.04 LTS (`noble`)** and **Ubuntu 26.04 LTS (`resolute`)** are published at [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) (with Debian 12 payloads in Git). Install **only on remote Linux servers** — never on developer workstations and never both packages on the same host:

```bash
sudo add-apt-repository ppa:sinfallas/stuff
sudo apt update

# Production target hosts only (Conflicts: gitlab-runner, SSH ForceCommand ops-11x-deploy-gate)
sudo apt install ops-11x-target-host

# Dedicated GitLab CI runner hosts only (isolated Docker BuildKit+zstd executor, zero docker.sock)
sudo apt install ops-11x-runner-host
```

See [Launchpad `.deb` Packaging](packaging-launchpad.md) for package contents, single-host fallback, and `make qa-payloads`.

---

## 4. Offline Verification Labs (Rule Zero)

- **`./scripts/run-ops-lab.sh [--json]` (`make qa-lab`):** Runs **8 scenarios** on a Docker `--internal` network (`:ro`, 0 `docker.sock`): `virgin`, `nominal`, `degraded` (22 built-in hardening rules + `GITLEAKS-*` = 23 assertions + `C-01` adversarial attestation/HMAC/Cosign tamper mutants), `dogfood-qa-11x-hub`, Proxmox+Zot/OpenTofu/Squawk/Drift/DR, Greenmask+`observability-lite`, `k8s-helm`+`ai-gateway`, and `OPS-AI-TOKEN-ECON-01` byte budgets.
- **`./scripts/run-dr-restore-drill.sh [--dry-run] [--json]` (`make qa-dr`):** Serialized non-root (`999:999`) disposable PostgreSQL 17 backup-restore drill verifying SHA-256 dataset & row-count parity and emitting `dr_restore_report.json` (`1.0.0`).
- **`./scripts/run-image-lab.sh [--image <ref>] [--dry-run] [--skip-trivy] [--json]` (`make qa-lab-image`):** Audits `base-ops-11x:1.1.2` Dockerfile + offline Trivy `config` & `image --input` (truthful `trivy_status`, `0` HIGH/CRITICAL) + `--read-only --tmpfs /tmp` runtime probes (`UID != 0`, zero `docker.sock`, `sha256sum -c /opt/ops11x/bin.sha256sums`, `/opt/ops11x/tool-versions.json`, and all **15/15 embedded binaries** including `ops-11x==1.1.2`; `17/17` probes in `fleet-manifest-entry.json`).
- **Standalone Ground-Truth Lab ([`tecno-consultores/ops-11x-lab`](https://github.com/tecno-consultores/ops-11x-lab) `v1.0.0`):** External Rule Zero repository executing **`6/6` scenarios** (`virgin`, signed stateful deploy, Cosign/HMAC forgery, DR self-attestation trap, `OPS-IMG-SYNTHETIC-DIGEST` trap, Dockerfile/OpenTofu/SSRF trap) against `../ops-11x` mounted `:ro` with `read_only: true` QA Compose and zero `/var/run/docker.sock`.

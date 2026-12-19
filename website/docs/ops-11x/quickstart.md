# Ops-11X Quick Start, `base-ops-11x` Image & Offline Labs

---

## 1. Tool Image: `sinfallas/base-ops-11x:1.0.1`

`sinfallas/base-ops-11x@sha256:fbaad34a579ccaad932b2cbe191a2b5ab17050a9452ba09ee83cd226f8cd2770` (`USER 10001:10001`, `HOME=/tmp`, `QA_OFFLINE=1`, `0` Trivy HIGH/CRITICAL) embeds **14 upstream SHA-256 verified tools** (zero `curl | sh`, `uv sync --frozen`):
- **Static Binaries (`12`):** `opentofu 1.13.11`, `tflint 0.66.0`, `sops 3.13.3`, `age 1.4.0`, `conftest 0.71.1`, `trivy 0.77.0`, `restic 0.20.0`, `zstd`, `cosign 3.1.6`, `squawk 2.75.0`, `gitleaks 8.30.1` (MIT), `greenmask 0.3.2` (Apache-2.0).
- **Python Venv (`2` + Collections):** `ansible-core 2.22.1`, `ansible-lint 26.11.1`, `community.general 14.1.0`, `community.docker 5.4.2`.

---

## 2. Unified CLI (`ops-11x`), Live MCP Server & Token Economy (`OPS-AI-TOKEN-ECON-01`)

Install the pure Python 3.15 stdlib CLI or launch the live MCP server (`v1.0.2`) directly from npmjs:

```bash
# Install the ops-11x CLI from Git (zero third-party runtime deps)
uv tool install git+https://github.com/tecno-consultores/ops-11x.git

# Launch the published MCP server (8 frozen tools, stdio transport)
npx -y @sinfallas/mcp-ops-11x --stdio
```

All 9 subcommands enforce `NO_COLOR=1`, zero ANSI codes, and compact minified JSON (`PASS <= 2 KB`, `FAIL <= 8 KB` capped at `--limit 15`, persisting full SARIF `0600` to `.agents/.cache/sarif/`):

```bash
# Inspect client-topology.yaml and validate against schema 1.0
ops-11x inspect --workspace /path/to/client-ops --json

# Run offline hardening audit across Compose, GitLab CI, Greenmask, Obs, K8s & AI Gateway
ops-11x audit --workspace /path/to/client-ops --summary --limit 15 --json

# Evaluate GO / NO_GO deploy gate (checks attestation, fleet.lock, Restic & N-1 digest)
ops-11x gate --topology client-topology.yaml --target-app api \
  --image-digest sha256:<64-hex> --rollback-digest sha256:<64-hex> \
  --attestation pr_verdict_attestation.json --fleet-lock fleet.lock.json --json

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
| `20` | **NOT_APPLICABLE** | `OPS-IMG-NA-001` (offline image absent), `OPS-DR-NA-001` (stateless `--allow-stateless-na`), `OPS-QA11X-NA-001` |
| `126` | **SSH Rejected** | `ops-11x-deploy-gate` forced-command rejection (`OPS-GATE-126`) |

---

## 3. Offline Verification Labs (Rule Zero)

- **`./scripts/run-ops-lab.sh [--json]` (`make qa-lab`):** Runs **8 scenarios** on a Docker `--internal` network (`:ro`, 0 `docker.sock`): `virgin`, `nominal`, `degraded` (23 rules + `C-01` adversarial attestation/HMAC/Cosign tamper mutants), `dogfood-qa-11x-hub`, Proxmox+Zot/OpenTofu/Squawk/Drift/DR, Greenmask+`observability-lite`, `k8s-helm`+`ai-gateway`, and `OPS-AI-TOKEN-ECON-01` byte budgets.
- **`./scripts/run-dr-restore-drill.sh [--dry-run] [--json]` (`make qa-dr`):** Serialized non-root (`999:999`) disposable PostgreSQL 17 backup-restore drill verifying SHA-256 dataset & row-count parity and emitting `dr_restore_report.json` (`1.0.0`).
- **`./scripts/run-image-lab.sh [--image <ref>] [--json]` (`make qa-lab-image`):** Audits `base-ops-11x` Dockerfile + Trivy `config` (`0` HIGH/CRITICAL) + 16 runtime probes (`UID != 0`, no `docker.sock`, 14 binaries).

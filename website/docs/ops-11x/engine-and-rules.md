# Python Stdlib Engine, Rule Catalog & Frozen Schemas

Published on **PyPI** as [`ops-11x`](https://pypi.org/project/ops-11x/) (`Python >= 3.12` pure stdlib, `dependencies = []`, CI verified on Python `3.12` + `3.15` in Rule Zero Docker), `ops-11x/engine/` is the **single source of truth** for all infrastructure verification logic (`38` built-in rules, `CC <= 5`, `mypy --strict`, Radon Grade A, Bandit `0`, `>= 95%` branch coverage, `>= 80%` mutmut MSI) with a hardened fail-closed stdlib JSON/YAML-1.2 subset parser (`_yaml_lite.py` rejecting tabs, duplicate keys, anchors, aliases, and custom tags) and unified execution across all `9` standalone CLI modules and `engine/cli.py`.

### Single Engine, Three Consumption Paths (Zero Duplicated Rules)
1. **Direct Human / CI CLI:** Installed via `uv tool install ops-11x` (or `pip install ops-11x`) exposing `inspect`, `audit`, `blast-radius`, `gate`, `runbook`, `bootstrap`, `dr-verify`, `drift`, **`verify-deploy`**, and `version`.
2. **MCP AI Agent Server:** Consumed directly underneath by the thin TypeScript adapter [`@sinfallas/mcp-ops-11x`](../mcp/ops-11x-tools.md) via async `engineBridge.ts` (`execFile` against `9` allowlisted Python modules with minimal env allowlist — zero reimplemented rules in Node, zero embedded SSH, zero live `tofu apply`).
3. **Offline Docker Toolbox:** Preinstalled inside slimmed multi-arch [`sinfallas/base-ops-11x`](quickstart.md) (`linux/amd64` + `linux/arm64`, `UID 10001`, `--network none`, `22/22` non-synthetic binary SHA-256 pins incl. `GREENMASK_SHA256_ARM64`, `13` verified binaries, zero Ansible) so air-gapped CI jobs require zero host installations.

---

## 1. Public Engine Modules (`10` Entrypoints + Internal Helpers)

- `engine/cli.py` (+ `_fs_safe.py`) — Unified `ops-11x` Dual-UX CLI (`9` functional commands + `version`, token budgets via `_token_econ.py`), enforcing `SEC-PATH-01` pre-`.resolve()` symlink rejection on CLI entrypoints, `SEC-12` strict JSON parsing, and pure-stdlib `engine/_fs_safe.py` (`O_NOFOLLOW | O_NONBLOCK` + `os.fstat`/`os.fchmod`) closing STIG `SEC-04` TOCTOU races.
- `engine/inspect_topology.py` — Parses & validates `client-topology.yaml` (strict hybrid `schema_version: "2.0"` `ADR-0002` rejecting `semaphore_api` and role `semaphore`, while keeping read-only compatibility for `"1.0"`, `_topology_schema.py`, `_topology_m3.py`, `_topology_m4.py`).
- `engine/audit_hardening.py` — Static security/IaC SARIF 2.1.0 auditor scanning `.yml/.yaml/.toml/.conf/.json/.j2/.sql/.sh/.tf/.tfvars` & `Dockerfile*` with workspace-confined `ops-11x audit --output` (`_sarif_rules.py` with per-value SOPS exemptions, zero `unix://` bypass, `pypi-`/`AGE-SECRET-KEY-1`/`glft-` secret detection, `nginx:${TAG}` pinning, **`OPS-IMG-DOCKERFILE`** `FROM @sha256:` enforcement, **`OPS-IMG-SYNTHETIC-DIGEST`** placeholder detection, active `status: "underReview"`; `_gitlab_rules.py` + `_gitlab_gates.py` closing `extends:` list/include bypasses, `||` bypass blocking, `OPS11X_DEPLOY_SSH_KEY_FILE`, and semantic `rules[]` precedence; GitHub Actions **`OPS-GH-001..004`** checks; `_pii_guard.py`; `_obs_rules.py`; `_k8s_rules.py` fail-closed PSA & ArgoCD `spec.sources[]`; `_ai_rules.py` supporting the official `maximhq/bifrost` `v2.x` schema with `v1.x` compatibility; `_external_scanners.py` handling Go `null` slices + Trivy Vulns/Secrets with symlink-chain confinement).
- `engine/deploy_gate.py` — Evaluates `GO`/`NO_GO` fail-closed (fail-closed Cosign verification whenever `.cosign.bundle` exists without verifier key/OIDC identity, **`OPS11X_REQUIRE_HMAC=true`** default, mandatory verifiable **`--dr-receipt`** on stateful topologies rejecting bare `--backup-verified` self-attestation, `--hmac-key-file`/`--fleet-hmac-key-file` `0600`, `OPS11X_COSIGN_BIN`/`OPS11X_PYTHON_BIN` allowlist, and confined `--output` via `O_NOFOLLOW` `0o600`) combining topology, `pr_verdict_attestation.json`, `fleet.lock.json`, `.sha256`/`.hmac`/`.cosign.bundle`, Restic/DR receipt, and `N-1` digest (`_deploy_crypto.py`, `_deploy_sidecars.py`).
- `engine/runbook_gen.py` — Deterministic release & `< 15s` rollback runbook generator (blocks on `NO_GO`).
- `engine/bootstrap_ops.py` — Non-destructive local template scaffolder supporting `--forge github_actions|gitlab_ci` and `--ci-mode standalone|include`.
- `engine/analyze_plan.py` — Blast-radius classifier (`LOW`/`MEDIUM`/`HIGH`/`DESTRUCTIVE`) for cloud OpenTofu JSON plans, Compose configs, and **Squawk PG17 migrations**.
- `engine/dr_restore.py` — Verifies `dr_restore_report.json` (`1.0.0`).
- `engine/audit_drift.py` — Offline / opt-in Anti-SSRF live drift SARIF auditor (`_drift_ssrf.py`, locale-invariant `ssl.cert_time_to_seconds()`, HTTP status validation, and DNS timeout enforcement).
- `engine/verify_deploy.py` (+ `_verify_checks.py`) — Strictly read-only post-deploy verifier (`ops-11x verify-deploy`): validates container health, active `@sha256:` + `N-1` rollback digest, HTTP/HTTPS `200` + TLS + OSHP headers (reusing IP-pinned Anti-SSRF transport when `--allow-live-ro` is enabled), zero exposed datastore ports (`0.0.0.0`/`::`), and PBS/Restic backup receipts — emitting compact `--json` plus an optional Markdown ticket closure summary (`--markdown-out`).

---

## 2. Complete Rule Catalog (`38` Built-In Rules + External Adapters)

| Family | Rule IDs | What They Enforce |
| :--- | :--- | :--- |
| **Core Hardening (`9`)** | `OPS-SEC-001`, `OPS-IMG-001`, **`OPS-IMG-DOCKERFILE`**, **`OPS-IMG-SYNTHETIC-DIGEST`**, `OPS-EXP-001`, `OPS-CNT-001`, `OPS-CNT-002`, `OPS-SOC-001`, `OPS-CI-001` | No cleartext secrets/`.env`, `@sha256:` pins in Compose (`nginx:${TAG}`) and `Dockerfile*` (`FROM @sha256:`) + zero synthetic/placeholder digests, no `0.0.0.0`/`[::]`/shorthand binds on `5432/6379/3306/27017/9200/2375/2376`, no `privileged`, `read_only`+`cap_drop: ALL`, no `docker.sock`, no GitLab `shell` executor. |
| **GitHub Actions (`4`)** | **`OPS-GH-001`**, **`OPS-GH-002`**, **`OPS-GH-003`**, **`OPS-GH-004`** | SHA-40 action pins, least-privilege explicit `permissions:`, zero `github.event.*` expression injection, mandatory `environment: production`, and rejection of mutable `ubuntu-latest` runners. |
| **GitLab CI (`4`)** | `OPS-GL-001`, `OPS-GL-002`, `OPS-GL-003`, `OPS-GL-004` | No `shell`/prod tags, pinned protected `ops-11x-templates` includes (`extends:` resolution, `||` bypass blocking, `OPS11X_DEPLOY_SSH_KEY_FILE`), protected-branch secret gating, mandatory `when: manual` on prod deploys. |
| **Greenmask PII (`2`)** | `OPS-PII-001`, `OPS-PII-002` | No cleartext seed/DSN password in `greenmask*.yml`; zero real emails, SSNs, or Luhn-valid payment cards in `.sql` dumps (zero PII echoed). |
| **Observability (`3`)** | `OPS-OBS-001`, `OPS-OBS-002`, `OPS-OBS-003` | Zero `docker.sock`/`source: docker` in CrowdSec/obs; stack `mem_limit <= 1024 MiB`; no wildcard bindings on `8428/9428/8000/8080/8090`. |
| **Kubernetes (`3`)** | `OPS-K8S-001`, `OPS-K8S-002`, `OPS-K8S-003` | Pod Security `restricted` (`runAsNonRoot`, `readOnlyRootFilesystem`, `drop: [ALL]`, `RuntimeDefault`); `@sha256:` + CPU/mem limits; manual ArgoCD/Flux promotion. |
| **AI Gateway (`3`)** | `OPS-AI-001`, `OPS-AI-002`, `OPS-AI-003` | Permanent `LiteLLM` ban; no wildcard exposure on `11434/8085/4000`; SOPS-only keys + finite positive `budget_usd_monthly`. |
| **Drift (`10`)** | `OPS-DRIFT-TLS`, `HSTS`, `XCTO`, `XFO`, `REFERRER`, `PERMS`, `CSP`, `SERVER`, `TOFU`, `ANSIBLE` | TLS >= 1.2 & cert >= 14d, 6 OSHP headers, stripped `Server`, and IaC state parity. |
| **External Scanners** | `GITLEAKS-*`, `TRIVY-IAC`, `OPA-CONFTEST`, `OPS-EXT-001` | Normalized to `SEC-06` redacted SARIF 2.1.0 (raw `Secret`/`Match` stripped). |

### Squawk PG17 Migration Integration (`engine/analyze_plan.py`)
Auto-detects Squawk JSON reports (`source_format: "squawk_migrations"`), blocking (`DESTRUCTIVE`, `blocked: true` unless `--backup-override-verified`) on destructive DDL (`ban-drop-column`, `ban-drop-table`, `ban-drop-database`, `ban-truncate`, `ban-drop-not-null`) and table-locking ops (`adding-field-with-default`, `require-concurrent-index-creation`, `changing-column-type`, `adding-not-nullable-field`, `adding-foreign-key-constraint`).

---

## 3. Frozen Contracts & JSON Schemas (`contracts/` & `schemas/`, Draft 2020-12)

- **Frozen Contract Ledger:** `contracts/v2.1.0-freeze.json` (chained additively to `contracts/v2.0.0-freeze.json`, `mcp_tools_ceiling: 9`, explicit `openWorldHint`, `OPS11X_REQUIRE_HMAC="1"` default in `server.json`) sits additively alongside byte-for-byte preserved historical `contracts/v1.0.0-freeze.json`, `contracts/v1.1.0-freeze.json`, and `contracts/v2.0.0-freeze.json`.
- **JSON Schemas (`additionalProperties: false`):**
  1. `schemas/client-topology.schema.json` (strict hybrid `"2.0"` `ADR-0002` rejecting `semaphore_api` and role `semaphore`, with read-only compatibility for `"1.0"`) — supports `ghcr`, `ssh_forced_command`, `provisioner: "mcp-proxmox-rest"` vs `"opentofu"`, dual-forge CI (`github_actions` / `gitlab_ci`), and opt-in `observability`, `anonymization`, `kubernetes`, `ai_gateway`.
  2. `schemas/ops-verify-deploy.schema.json` (`"1.0.0"`) — post-deploy verification contract with `verified_at_utc` and stateless-service awareness.
  3. `schemas/ops-deploy-verdict.schema.json` (`"1.0.0"`) — `GO`/`NO_GO`, target & rollback digests, attestation, `fleet_lock`, `checks[]`, `blockers[]`.
  4. `schemas/ops-blast-radius.schema.json` (`"1.0.0"`) — `source_format`, `risk_level`, `blocked`, `backup_override_verified`, `destructive_targets[]`.
  5. `schemas/ops-dr-report.schema.json` (`"1.0.0"`) — `engine` (`postgres17|mysql`), unified `status` (`PASSED`/`FAILED`), `backup_sha256`, `snapshot_sha256`, dataset SHA-256 parity, row counts, `container_destroyed`, `restore_duration_seconds` shared between `scripts/run-dr-restore-drill.sh` and `ops-11x-restic-backup`.

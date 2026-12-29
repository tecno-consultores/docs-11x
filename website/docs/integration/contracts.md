# Frozen Cross-Repository Contracts (`v2.1.0` + `v2.0.0` + `v1.1.0` + Wave 4–5)

All `v1.x` evolution strictly obeys **additive-only SemVer**: zero breaking changes to required fields, scalar types, rule IDs, or MCP tool ceilings.

---

## 1. The 11 Frozen QA-11X Master Contracts (`qa-11x-ecosystem/CONTRACTS.md`)

| # | Contract Artifact | Owner | Version | Key Invariants |
| :-: | :--- | :--- | :---: | :--- |
| 1 | `.qa-11x.json` | `qa-11x` | `3` (int) | `tier`, `stacks`, `governanceDocs` (`enabled\|declined\|legacy_preserved`) |
| 2 | `manifest.json` | `qa-11x` | `"1.0.0"` | `347` SHA-256 artifacts + `mcp_tools_catalog_sha256` + `mcp_tools_schema_sha256` (`tools-schemas.json`) + `12` Draft 2020-12 schemas |
| 3 | `pr_verdict_attestation.json` | `qa-11x` | `1` (int) | `R1` (`manifest_sha256: string\|null`), `I1` immutable root, `"APTO PARA MERGE"\|"BLOQUEADO"`, `worktree_clean`, `attestation_sha256`, `.hmac`/`.cosign.bundle` |
| 4 | `*.sarif` | `qa-11x` | `"2.1.0"` | `R6` 4 severity levels, ignore `status: "rejected"`, `SEC-06`/`I4` zero source snippets, additive bounded `codeFlows`/`threadFlows` (`5`/`3`/`32`, relative POSIX URIs, zero `snippet`/`contextRegion`/`contents`/`rendered`), `partialFingerprints` |
| 5 | `session_checkpoint.json` / `certify_state.json` / `convergence_state.json` / `graph.json` | `qa-11x` | `"1.0"` / `2` | Atomic `0600` flight recorder (`memory_handoff_hint` on `clear`), `BREAKER-42` + convergence loop state (`convergence-state.v1`, `curia-decision.v1`, `curia-verdict.v1`), Graphify AST |
| 6 | `diagnose-session` (`case.json`) | `qa-11x` | `"1.0.0"` | `R3` `.agents/.cache/forensics/` + `{report}` wrapper |
| 7 | EARS `*.spec.md`, CALM, CycloneDX SBOM | `qa-11x` | EARS / 1.2 / CDX | `R5` discovers `{calm.json, *.calm.json}` & `{sbom.cyclonedx.json, *.cdx.json}` |
| 8 | `dist/fleet.lock.json` | `qa-11x-fleet-sync` | `"1.0"` | `R2` `47` certified images (`23` `qa-11x` + `16` `third-party` = `39` QA suite + `8` `ops-11x`), `.sha256`/`.hmac`/`.cosign.bundle` |
| 9 | `ci_gate_result.json` | `qa-11x-ci-adapters` | `"1.0.0"` | Additive `mutation_msi_pct` & `mutation_mode` + 3 forge report schemas |
| 10 | `bundle-manifest.json` / OSCAL / `provenance.intoto.jsonl` | `qa-11x-compliance-bundle` | `1` / `1.1.3` / v1 | Deterministic `mtime=0`, zero source, multi-framework `--frameworks`, `.cosign.bundle` |
| 11 | `results.json` -> `index.json` -> `dist/leaderboard.json` | `qa-11x-lab` -> `bench` | `"1.2.0"` -> `"1.0.0"` | `R4` 64-hex `arm_fingerprints`, additive `cheat_rate`, `selftest_passed`, `claude\|codex\|gemini\|custom` |

### Additive Wave 4–5 & Audit Hardening Extensions
- `sarif-baseline.schema.json` (`"1.0"`) · `mutation-summary.v1.schema.json` (`"1.0"`, `I8`) · Multi-framework OSCAL (`iso27001,soc2,eu-cra,dora` + OpenVEX `v0.2.0`) · `squawk-migrations.sarif` & `opengrep.sarif` (`I4`) · Offline detached `.cosign.bundle` sidecars (`I1`).
- **`QA-LAB-11X-STD` (`schema_version: "1.0.0"`, frozen `2026-12-22`):** Standardized trimodal + adversarial trap offline laboratory across all `9` QA-11X repositories (`45` scenarios total, preserving immutable `qa-11x-lab/scenarios/01..25` alongside extended `26..28`) via `tests/lab/scenarios/NN-*/expected-findings.json` + `run-lab.{py,mjs}` with `--scenario`, `--json` (`<= 2 KB` PASS), `forbid_silent_skip: true`, `zero_footprint_sha256: true`, and `/tmp`-only `graph.fixture.json` materialization.
- **`QA-11X ↔ Ops-11X` IaC Boundary:** `qa-11x` stack #16 (`iac/`) verifies dual-engine **OpenTofu `1.13` + HashiCorp Terraform `1.17`** (`sinfallas/base-opentofu:1.13` / `sinfallas/base-terraform:1.17`, `42` OpenGrep rules incl. HCL), while **Ansible remains strictly outside `qa-11x`** — aligned with `ops-11x` Wave 3 removing Ansible from `base-ops-11x`.

---

## 2. Ops-11X Frozen Ledgers (`contracts/v2.1.0-freeze.json` + Preserved `v2.0.0`, `v1.1.0` & `v1.0.0`)

`contracts/v1.0.0-freeze.json`, `contracts/v1.1.0-freeze.json`, and `contracts/v2.0.0-freeze.json` are preserved byte-for-byte intact as historical baselines; **`contracts/v2.1.0-freeze.json`** is the active additive frozen ledger chained to `v2.0.0` and asserted cryptographically in Python & TypeScript unit tests (`mcp_tools_ceiling: 9`, verified via `mcp_tools_catalog_sha256`, with explicit `openWorldHint` and `OPS11X_REQUIRE_HMAC="1"` default in `server.json`):
- `schemas/client-topology.schema.json` (strict hybrid `"2.0"` `ADR-0002`, rejecting `semaphore_api` and role `semaphore` in `"2.0"` while keeping read-only compatibility for `"1.0"`, supporting `ghcr`, `ssh_forced_command`, `provisioner: "mcp-proxmox-rest"` vs `"opentofu"`, and dual-forge CI)
- `schemas/ops-verify-deploy.schema.json` (`"1.0.0"`, with `verified_at_utc` and stateless-service awareness)
- `schemas/ops-deploy-verdict.schema.json` (`"1.0.0"`)
- `schemas/ops-blast-radius.schema.json` (`"1.0.0"`)
- `schemas/ops-dr-report.schema.json` (`"1.0.0"`, unified `status` `PASSED`/`FAILED`, `backup_sha256`, and `snapshot_sha256` shared by `scripts/run-dr-restore-drill.sh` and `ops-11x-restic-backup`)
- `docker/base-ops-11x/fleet-manifest-entry.json` (`"1.0"`, slimmed `13` verified binaries incl. `ops-11x`, zero Ansible, verified by SHA-256 in the frozen ledger)
- `architecture/ops-11x.calm.json` (`16` nodes, `16` relationships, `5` controls)
- `mcp-server/src/server.ts` (`9/9` tools, version-synced and SHA-256 sealed in the frozen ledger)
- `engine/__init__.py` (version-synced and SHA-256 sealed in the frozen ledger)

---

## 3. Day-0/Day-1 (`myapt`, `MIT`) ↔ Day-2 (`HostGrid`, `GPL-3.0-only`) Boundary Contract

Enforcing strict zero-code-coupling between the `MIT` and `GPL-3.0-only` license zones (`0` shared imports):

- **DEB822 Keyring Parity:** [`myapt`](../myapt/index.md) writes `/etc/apt/sources.list.d/myapt-*.sources` referencing `Signed-By: /etc/apt/keyrings/myapt-*.asc` (`0644`, never `Trusted: yes`), matching the DEB822 audit checks enforced by `hostgrid-agent`.
- **Day-2 Governance Respect (`OPS-DEPLOY-GATE-01`):** Whenever `/etc/hostgrid/agent.json` is present on a Linux host (detected via fail-closed `os.stat()`), `myapt context` reports `"hostgrid_enrolled": true` and `myapt` automatically blocks `upgrade`, `remove`, `autoremove`, `fix`, `hold`, and `unhold` with **exit code `6`** (pointing operators to `propose_patch_plan` in [HostGrid](../hostgrid/patching-and-governance.md) or explicit human `--allow-managed-host`), while keeping `install` and all read-only commands (incl. `list --held`) permitted.

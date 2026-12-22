# Frozen Cross-Repository Contracts (`v1.1.0` + Wave 4–5)

All `v1.x` evolution strictly obeys **additive-only SemVer**: zero breaking changes to required fields, scalar types, rule IDs, or MCP tool ceilings.

---

## 1. The 11 Frozen QA-11X Master Contracts (`qa-11x-ecosystem/CONTRACTS.md`)

| # | Contract Artifact | Owner | Version | Key Invariants |
| :-: | :--- | :--- | :---: | :--- |
| 1 | `.qa-11x.json` | `qa-11x` | `3` (int) | `tier`, `stacks`, `governanceDocs` (`enabled\|declined\|legacy_preserved`) |
| 2 | `manifest.json` | `qa-11x` | `"1.0.0"` | `321` SHA-256 artifacts + `mcp_tools_catalog_sha256` + `9` Draft 2020-12 schemas |
| 3 | `pr_verdict_attestation.json` | `qa-11x` | `1` (int) | `R1` (`manifest_sha256: string\|null`), `I1` immutable root, `"APTO PARA MERGE"\|"BLOQUEADO"`, `worktree_clean`, `attestation_sha256`, `.hmac`/`.cosign.bundle` |
| 4 | `*.sarif` | `qa-11x` | `"2.1.0"` | `R6` 4 severity levels, ignore `status: "rejected"`, `SEC-06`/`I4` zero source snippets, `partialFingerprints` |
| 5 | `session_checkpoint.json` / `certify_state.json` / `graph.json` | `qa-11x` | `"1.0"` / `2` | Atomic `0600` flight recorder, `BREAKER-42` state, Graphify AST |
| 6 | `diagnose-session` (`case.json`) | `qa-11x` | `"1.0.0"` | `R3` `.agents/.cache/forensics/` + `{report}` wrapper |
| 7 | EARS `*.spec.md`, CALM, CycloneDX SBOM | `qa-11x` | EARS / 1.2 / CDX | `R5` discovers `{calm.json, *.calm.json}` & `{sbom.cyclonedx.json, *.cdx.json}` |
| 8 | `dist/fleet.lock.json` | `qa-11x-fleet-sync` | `"1.0"` | `R2` `45` certified images (`21` `qa-11x` + `16` `third-party` = `37` QA suite + `8` `ops-11x`), `.sha256`/`.hmac`/`.cosign.bundle` |
| 9 | `ci_gate_result.json` | `qa-11x-ci-adapters` | `"1.0.0"` | Additive `mutation_msi_pct` & `mutation_mode` + 3 forge report schemas |
| 10 | `bundle-manifest.json` / OSCAL / `provenance.intoto.jsonl` | `qa-11x-compliance-bundle` | `1` / `1.1.3` / v1 | Deterministic `mtime=0`, zero source, multi-framework `--frameworks`, `.cosign.bundle` |
| 11 | `results.json` -> `index.json` -> `dist/leaderboard.json` | `qa-11x-lab` -> `bench` | `"1.2.0"` -> `"1.0.0"` | `R4` 64-hex `arm_fingerprints`, `selftest_passed`, `claude\|codex\|custom` |

### Additive Wave 4–5 & Audit Hardening Extensions
- `sarif-baseline.schema.json` (`"1.0"`) · `mutation-summary.v1.schema.json` (`"1.0"`, `I8`) · Multi-framework OSCAL (`iso27001,soc2,eu-cra,dora` + OpenVEX `v0.2.0`) · `squawk-migrations.sarif` & `opengrep.sarif` (`I4`) · Offline detached `.cosign.bundle` sidecars (`I1`).
- **`QA-LAB-11X-STD` (`schema_version: "1.0.0"`, frozen `2026-12-22`):** Standardized trimodal + adversarial trap offline laboratory across all `9` QA-11X repositories (`44` scenarios total, preserving `qa-11x-lab/scenarios/01..23`) via `tests/lab/scenarios/NN-*/expected-findings.json` + `run-lab.{py,mjs}` with `--scenario`, `--json` (`<= 2 KB` PASS), `forbid_silent_skip: true`, `zero_footprint_sha256: true`, and `/tmp`-only `graph.fixture.json` materialization.

---

## 2. Ops-11X Frozen Ledgers (`contracts/v1.1.0-freeze.json` + Historical `v1.0.0`)

`contracts/v1.0.0-freeze.json` is preserved intact as the historical baseline; **`contracts/v1.1.0-freeze.json`** is the active frozen ledger asserted cryptographically in Python & TypeScript unit tests (`mcp_tools_ceiling: 8`, `mcp_tools_catalog_sha256: 2e3544c2a7e87dcfb41138ca75fa44861c5f999d944971fa24f852f5609420a2`):
- `schemas/client-topology.schema.json` (`"1.0"`)
- `schemas/ops-deploy-verdict.schema.json` (`"1.0.0"`)
- `schemas/ops-blast-radius.schema.json` (`"1.0.0"`)
- `schemas/ops-dr-report.schema.json` (`"1.0.0"`)
- `docker/base-ops-11x/fleet-manifest-entry.json` (`"1.0"`, `17` probes, `15` tools incl. `ops-11x==1.1.0`, SHA-256 `6367872b76caadb1f91dc78702c5e404a6754630c9967d5d7ef31db7cfcaefc9`)
- `architecture/ops-11x.calm.json` (`16` nodes, `16` relationships, `5` controls)
- `mcp-server/src/server.ts` (`"1.1.0"`, SHA-256 `1d1d4a07ece8d97a7f52c333cfe1953da6600f80d01209a0c28677c84e9771c1`)
- `engine/__init__.py` (`"1.1.0"`, SHA-256 `99a07ce6d323149d146a16d2247a10925d1b4c0088532249b8f7a66e6f015920`)

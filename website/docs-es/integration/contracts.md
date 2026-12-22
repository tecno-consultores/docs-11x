# Contratos Congelados Inter-Repositorio (`v1.1.0` + Wave 4–5)

Toda evolución `v1.x` obedece estrictamente **SemVer solo aditivo**: cero cambios rupturistas en campos obligatorios, tipos escalares, IDs de reglas ni techos de herramientas MCP.

---

## 1. Los 11 Contratos Maestros Congelados de QA-11X (`qa-11x-ecosystem/CONTRACTS.md`)

| # | Artefacto de Contrato | Propietario | Versión | Invariantes Clave |
| :-: | :--- | :--- | :---: | :--- |
| 1 | `.qa-11x.json` | `qa-11x` | `3` (int) | `tier`, `stacks`, `governanceDocs` (`enabled\|declined\|legacy_preserved`) |
| 2 | `manifest.json` | `qa-11x` | `"1.0.0"` | `321` artefactos SHA-256 + `mcp_tools_catalog_sha256` + `9` esquemas Draft 2020-12 |
| 3 | `pr_verdict_attestation.json` | `qa-11x` | `1` (int) | `R1` (`manifest_sha256: string\|null`), raíz inmutable `I1`, `"APTO PARA MERGE"\|"BLOQUEADO"`, `worktree_clean`, `attestation_sha256`, `.hmac`/`.cosign.bundle` |
| 4 | `*.sarif` | `qa-11x` | `"2.1.0"` | `R6` 4 niveles de severidad, ignora `status: "rejected"`, `SEC-06`/`I4` cero código fuente, `partialFingerprints` |
| 5 | `session_checkpoint.json` / `certify_state.json` / `graph.json` | `qa-11x` | `"1.0"` / `2` | Flight recorder atómico `0600`, estado `BREAKER-42`, AST Graphify |
| 6 | `diagnose-session` (`case.json`) | `qa-11x` | `"1.0.0"` | `R3` `.agents/.cache/forensics/` + envoltorio `{report}` |
| 7 | EARS `*.spec.md`, CALM, SBOM CycloneDX | `qa-11x` | EARS / 1.2 / CDX | `R5` descubre `{calm.json, *.calm.json}` y `{sbom.cyclonedx.json, *.cdx.json}` |
| 8 | `dist/fleet.lock.json` | `qa-11x-fleet-sync` | `"1.0"` | `R2` `45` imágenes certificadas (`21` `qa-11x` + `16` `third-party` = `37` suite QA + `8` `ops-11x`), `.sha256`/`.hmac`/`.cosign.bundle` |
| 9 | `ci_gate_result.json` | `qa-11x-ci-adapters` | `"1.0.0"` | Campos aditivos `mutation_msi_pct` y `mutation_mode` + 3 esquemas de forja |
| 10 | `bundle-manifest.json` / OSCAL / `provenance.intoto.jsonl` | `qa-11x-compliance-bundle` | `1` / `1.1.3` / v1 | Determinista `mtime=0`, cero código fuente, `--frameworks` multi-marco, `.cosign.bundle` |
| 11 | `results.json` -> `index.json` -> `dist/leaderboard.json` | `qa-11x-lab` -> `bench` | `"1.2.0"` -> `"1.0.0"` | `R4` `arm_fingerprints` 64-hex, `selftest_passed`, `claude\|codex\|custom` |

### Extensiones Aditivas Wave 4–5 y Endurecimiento de Auditoría
- `sarif-baseline.schema.json` (`"1.0"`) · `mutation-summary.v1.schema.json` (`"1.0"`, `I8`) · OSCAL multi-marco (`iso27001,soc2,eu-cra,dora` + OpenVEX `v0.2.0`) · `squawk-migrations.sarif` y `opengrep.sarif` (`I4`) · Sidecars offline `.cosign.bundle` (`I1`).
- **`QA-LAB-11X-STD` (`schema_version: "1.0.0"`, congelado `2026-12-22`):** Laboratorio offline estandarizado trimodal + trampas adversariales en los `9` repositorios QA-11X (`44` escenarios en total, preservando `qa-11x-lab/scenarios/01..23`) mediante `tests/lab/scenarios/NN-*/expected-findings.json` + `run-lab.{py,mjs}` con `--scenario`, `--json` (`<= 2 KB` PASS), `forbid_silent_skip: true`, `zero_footprint_sha256: true` y materialización solo en `/tmp` de `graph.fixture.json`.

---

## 2. Ledgers Congelados de Ops-11X (`contracts/v1.1.0-freeze.json` + Histórico `v1.0.0`)

`contracts/v1.0.0-freeze.json` se conserva intacto como referencia histórica; **`contracts/v1.1.0-freeze.json`** es el freeze vigente verificado criptográficamente en pruebas unitarias Python y TypeScript (`mcp_tools_ceiling: 8`, `mcp_tools_catalog_sha256: 2e3544c2a7e87dcfb41138ca75fa44861c5f999d944971fa24f852f5609420a2`):
- `schemas/client-topology.schema.json` (`"1.0"`)
- `schemas/ops-deploy-verdict.schema.json` (`"1.0.0"`)
- `schemas/ops-blast-radius.schema.json` (`"1.0.0"`)
- `schemas/ops-dr-report.schema.json` (`"1.0.0"`)
- `docker/base-ops-11x/fleet-manifest-entry.json` (`"1.0"`, `17` probes, `15` herramientas incl. `ops-11x==1.1.0`, SHA-256 `6367872b76caadb1f91dc78702c5e404a6754630c9967d5d7ef31db7cfcaefc9`)
- `architecture/ops-11x.calm.json` (`16` nodos, `16` relaciones, `5` controles)
- `mcp-server/src/server.ts` (`"1.1.0"`, SHA-256 `1d1d4a07ece8d97a7f52c333cfe1953da6600f80d01209a0c28677c84e9771c1`)
- `engine/__init__.py` (`"1.1.0"`, SHA-256 `99a07ce6d323149d146a16d2247a10925d1b4c0088532249b8f7a66e6f015920`)

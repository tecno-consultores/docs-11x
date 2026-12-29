# Contratos Congelados Inter-Repositorio (`v2.1.0` + `v2.0.0` + `v1.1.0` + Wave 4–5)

Toda evolución `v1.x` obedece estrictamente **SemVer solo aditivo**: cero cambios rupturistas en campos obligatorios, tipos escalares, IDs de reglas ni techos de herramientas MCP.

---

## 1. Los 11 Contratos Maestros Congelados de QA-11X (`qa-11x-ecosystem/CONTRACTS.md`)

| # | Artefacto de Contrato | Propietario | Versión | Invariantes Clave |
| :-: | :--- | :--- | :---: | :--- |
| 1 | `.qa-11x.json` | `qa-11x` | `3` (int) | `tier`, `stacks`, `governanceDocs` (`enabled\|declined\|legacy_preserved`) |
| 2 | `manifest.json` | `qa-11x` | `"1.0.0"` | `347` artefactos SHA-256 + `mcp_tools_catalog_sha256` + `mcp_tools_schema_sha256` (`tools-schemas.json`) + `12` esquemas Draft 2020-12 |
| 3 | `pr_verdict_attestation.json` | `qa-11x` | `1` (int) | `R1` (`manifest_sha256: string\|null`), raíz inmutable `I1`, `"APTO PARA MERGE"\|"BLOQUEADO"`, `worktree_clean`, `attestation_sha256`, `.hmac`/`.cosign.bundle` |
| 4 | `*.sarif` | `qa-11x` | `"2.1.0"` | `R6` 4 niveles de severidad, ignora `status: "rejected"`, `SEC-06`/`I4` cero código fuente, `codeFlows`/`threadFlows` aditivos acotados (`5`/`3`/`32`, URIs POSIX relativas, cero `snippet`/`contextRegion`/`contents`/`rendered`), `partialFingerprints` |
| 5 | `session_checkpoint.json` / `certify_state.json` / `convergence_state.json` / `graph.json` | `qa-11x` | `"1.0"` / `2` | Flight recorder atómico `0600` (`memory_handoff_hint` en `clear`), estado `BREAKER-42` + bucle de convergencia (`convergence-state.v1`, `curia-decision.v1`, `curia-verdict.v1`), AST Graphify |
| 6 | `diagnose-session` (`case.json`) | `qa-11x` | `"1.0.0"` | `R3` `.agents/.cache/forensics/` + envoltorio `{report}` |
| 7 | EARS `*.spec.md`, CALM, SBOM CycloneDX | `qa-11x` | EARS / 1.2 / CDX | `R5` descubre `{calm.json, *.calm.json}` y `{sbom.cyclonedx.json, *.cdx.json}` |
| 8 | `dist/fleet.lock.json` | `qa-11x-fleet-sync` | `"1.0"` | `R2` `47` imágenes certificadas (`23` `qa-11x` + `16` `third-party` = `39` suite QA + `8` `ops-11x`), `.sha256`/`.hmac`/`.cosign.bundle` |
| 9 | `ci_gate_result.json` | `qa-11x-ci-adapters` | `"1.0.0"` | Campos aditivos `mutation_msi_pct` y `mutation_mode` + 3 esquemas de forja |
| 10 | `bundle-manifest.json` / OSCAL / `provenance.intoto.jsonl` | `qa-11x-compliance-bundle` | `1` / `1.1.3` / v1 | Determinista `mtime=0`, cero código fuente, `--frameworks` multi-marco, `.cosign.bundle` |
| 11 | `results.json` -> `index.json` -> `dist/leaderboard.json` | `qa-11x-lab` -> `bench` | `"1.2.0"` -> `"1.0.0"` | `R4` `arm_fingerprints` 64-hex, `cheat_rate` aditivo, `selftest_passed`, `claude\|codex\|gemini\|custom` |

### Extensiones Aditivas Wave 4–5 y Endurecimiento de Auditoría
- `sarif-baseline.schema.json` (`"1.0"`) · `mutation-summary.v1.schema.json` (`"1.0"`, `I8`) · OSCAL multi-marco (`iso27001,soc2,eu-cra,dora` + OpenVEX `v0.2.0`) · `squawk-migrations.sarif` y `opengrep.sarif` (`I4`) · Sidecars offline `.cosign.bundle` (`I1`).
- **`QA-LAB-11X-STD` (`schema_version: "1.0.0"`, congelado `2026-12-22`):** Laboratorio offline estandarizado trimodal + trampas adversariales en los `9` repositorios QA-11X (`45` escenarios en total, preservando los inmutables `qa-11x-lab/scenarios/01..25` junto a los extendidos `26..28`) mediante `tests/lab/scenarios/NN-*/expected-findings.json` + `run-lab.{py,mjs}` con `--scenario`, `--json` (`<= 2 KB` PASS), `forbid_silent_skip: true`, `zero_footprint_sha256: true` y materialización solo en `/tmp` de `graph.fixture.json`.
- **Frontera IaC `QA-11X ↔ Ops-11X`:** El stack #16 (`iac/`) de `qa-11x` verifica **OpenTofu `1.13` + HashiCorp Terraform `1.17`** en doble motor (`sinfallas/base-opentofu:1.13` / `sinfallas/base-terraform:1.17`, `42` reglas OpenGrep incl. HCL), mientras **Ansible permanece estrictamente fuera de `qa-11x`** — alineado con la retirada de Ansible de `base-ops-11x` en `ops-11x` Ola 3.

---

## 2. Ledgers Congelados de Ops-11X (`contracts/v2.1.0-freeze.json` + Preservados `v2.0.0`, `v1.1.0` y `v1.0.0`)

`contracts/v1.0.0-freeze.json`, `contracts/v1.1.0-freeze.json` y `contracts/v2.0.0-freeze.json` se conservan intactos byte-a-byte como referencias históricas; **`contracts/v2.1.0-freeze.json`** es el ledger congelado aditivo vigente encadenado a `v2.0.0` y verificado criptográficamente en pruebas unitarias Python y TypeScript (`mcp_tools_ceiling: 9`, verificado mediante `mcp_tools_catalog_sha256`, con `openWorldHint` explícito y `OPS11X_REQUIRE_HMAC="1"` por defecto en `server.json`):
- `schemas/client-topology.schema.json` (`"2.0"` híbrido estricto `ADR-0002`, rechazando `semaphore_api` y rol `semaphore` en `"2.0"` mientras mantiene compatibilidad de solo lectura para `"1.0"`, soportando `ghcr`, `ssh_forced_command`, `provisioner: "mcp-proxmox-rest"` vs `"opentofu"` y CI Dual-Forge)
- `schemas/ops-verify-deploy.schema.json` (`"1.0.0"`, con `verified_at_utc` y soporte consciente de servicios sin estado)
- `schemas/ops-deploy-verdict.schema.json` (`"1.0.0"`)
- `schemas/ops-blast-radius.schema.json` (`"1.0.0"`)
- `schemas/ops-dr-report.schema.json` (`"1.0.0"`, campos unificados `status` `PASSED`/`FAILED`, `backup_sha256` y `snapshot_sha256` compartidos entre `scripts/run-dr-restore-drill.sh` y `ops-11x-restic-backup`)
- `docker/base-ops-11x/fleet-manifest-entry.json` (`"1.0"`, `13` binarios verificados incl. `ops-11x`, cero Ansible, verificado por SHA-256 en el ledger congelado)
- `architecture/ops-11x.calm.json` (`16` nodos, `16` relaciones, `5` controles)
- `mcp-server/src/server.ts` (`9/9` herramientas, versión sincronizada y sellada por SHA-256 en el ledger congelado)
- `engine/__init__.py` (versión sincronizada y sellada por SHA-256 en el ledger congelado)

---

## 3. Contrato de Frontera Día 0/Día 1 (`myapt`, `MIT`) ↔ Día 2 (`HostGrid`, `GPL-3.0-only`)

Imponiendo cero acoplamiento de código estricto entre las zonas de licencia `MIT` y `GPL-3.0-only` (`0` importaciones compartidas):

- **Paridad de Keyrings DEB822:** [`myapt`](../myapt/index.md) escribe `/etc/apt/sources.list.d/myapt-*.sources` con `Signed-By: /etc/apt/keyrings/myapt-*.asc` (`0644`, nunca `Trusted: yes`), cumpliendo exactamente los controles DEB822 verificados por `hostgrid-agent`.
- **Respeto a la Gobernanza Día 2 (`OPS-DEPLOY-GATE-01`):** Cuando existe `/etc/hostgrid/agent.json` en un nodo Linux (detectado vía `os.stat()` *fail-closed*), `myapt context` reporta `"hostgrid_enrolled": true` y `myapt` bloquea automáticamente `upgrade`, `remove`, `autoremove`, `fix`, `hold` y `unhold` con **código de salida `6`** (sugiriendo `propose_patch_plan` en [HostGrid](../hostgrid/patching-and-governance.md) o `--allow-managed-host` autorizado explícitamente), manteniendo permitidos `install` y los comandos de solo lectura (incl. `list --held`).

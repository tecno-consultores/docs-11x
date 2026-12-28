# `qa-11x` (`qa-testing-blueprints`) — Core Engine & MCP Server

- **Repository:** [`tecno-consultores/qa-11x`](https://github.com/tecno-consultores/qa-11x) *(local checkout: `qa-testing-blueprints`)*
- **Package:** [`@sinfallas/mcp-qa-11x`](https://www.npmjs.com/package/@sinfallas/mcp-qa-11x) · MCP Registry: `io.github.tecno-consultores/mcp-qa-11x` · Node `>= 24.0.0` · MIT License

---

## Architecture & Manifest

`qa-11x` is the authoritative core engine bundling:
- **`manifest.json` (`schema_version: "1.0.0"`):** Cryptographic SHA-256 index of **`341` blueprint artifacts** across **16 hydratable stacks** (including dual-engine `iac/` and `java/detekt.yml.example`) + `architecture/` + `mcp-server/`, plus `mcp_tools_catalog_sha256`.
- **`mcp-server/`:** TypeScript MCP Server & headless CLI (`bin: mcp-qa-11x`) exposing **20 MCP tools**, **13 MCP resources** (`?lang=en|es`, incl. bilingual `blueprint://iac/readme`), **14 CLI subcommands**, **6 Companion MCP categories** (`detectCompanionMcps`, adding `persistent_memory` / `engram`), and `--toolset=core|auto|full` token filtering.
- **`.agents/skills/`:** **15 modular progressive-disclosure skills** (`19` references in `qa-11x-architect`, incl. `19-stack-iac.md`, plus [`qa-11x-convergence-loop`](../../mcp/skills/qa-11x-convergence-loop.md) and [`qa-11x-curia`](../../mcp/skills/qa-11x-curia.md)) installed globally into user IDE directories via `install-skill` (zero consumer repo duplication).
- **`.agents/scripts/` & `.agents/schemas/`:** **`41` automation scripts** (adding Python 3.15 stdlib `convergence_loop_ctl.py` and `curia_tally.py`, mode `100755`) and **`12` Draft 2020-12 JSON Schemas** governing `.qa-11x.json` v3, `pr_verdict_attestation.json`, `qa-evidence`, `sarif-profile`, `sarif-baseline`, `mutation-summary`, `session-diagnosis`, `session_checkpoint`, `boundaries`, `convergence-state.v1`, `curia-decision.v1`, and `curia-verdict.v1`.

## Core Capabilities

- **Headless Certification (`certify`) & Signed Attestation (`generate_pr_verdict.py`):** `mcp-qa-11x certify` executes the `13+1`-check gate (incl. opt-in cryptographic `RED -> GREEN` TDD check) and optional Release Gate; `.agents/scripts/generate_pr_verdict.py` (`make pr-verdict`) emits signed `.agents/artifacts/pr_verdict_attestation.json` (`"APTO PARA MERGE"` or `"BLOQUEADO"`), `attestation_sha256`, optional `.hmac`, and detached Wave 5 `.cosign.bundle` sidecar (`I1`).
- **Static Security Auditor (`audit`):** Runs **47** deterministic rules (`+QA-IGNORE-FORBIDDEN`, `+SEC-FAIL-CLOSED-HTTP`) mapped to 22 DISA ASD STIG V6R5 & OWASP ASVS 5.0 controls (`40` defense-in-depth requirements in `SECURITY.md` §4.40) with SARIF 2.1.0 output (`SEC-06` redacted), additive zero-source `codeFlows`/`threadFlows` sanitization in `_sarif_sanitizer.py` & `sarif-profile.v1.schema.json` (`MAX_CODE_FLOWS=5`, `MAX_THREAD_FLOWS=3`, `MAX_THREAD_FLOW_LOCATIONS=32`, relative POSIX URIs, zero forbidden keys `snippet`/`contextRegion`/`contents`/`rendered`, omitted when absent), Day-1 SARIF Baseline (`M45`), and FINOS CALM validation (`7` mandatory controls).
- **Core Hardening, `QA-LAB-11X-STD` & Native Antigravity Packager:** Includes `SEC-10` live `.env` permission checks (`mode > 0600`), expanded `SENSITIVE_HOME_SUBDIRS`, fail-closed `TRIVY_OFFLINE_DB_MISSING`, `ENTERPRISE_HOLLOW_GATE`, CALM auto-discovery + `"architecture/calm.json": "declined"` (strictly scoped to docs-only / control-plane repos; runtime `enterprise` repos remain required to ship valid FINOS CALM) + duplicate-key/dangling-control checks, refined L04 ORM detection (`isPlainDtoOnlyModelFile`, keeping pure `@dataclass`/`TypedDict`/`BaseModel` DTOs `NOT_APPLICABLE` `CON-26` without suppressing SQLAlchemy/Laravel/Doctrine/Alembic models), `QA11X_REFERENCE_DATE`, `<30%` L08 mutation scope guard, Playwright SPA L07 equivalence, `0` AST package cycles (`jsonDuplicateKey.ts`), a `7`-scenario `QA-LAB-11X-STD` offline lab (`tests/lab/run-lab.mjs`, adding `07-polyglot-frameworks-and-kotlin-jvm`), zero-new-image Level-1 polyglot framework parity (Astro, Remix/RRv7, TanStack Start, Drizzle/TypeORM, Litestar, Blazor/Razor, Quarkus/Micronaut/Ktor) & first-class Kotlin JVM (`java/detekt.yml.example`, JetBrains Exposed, `SEC-03` SQL template injection), `scripts/package-antigravity-plugin.sh`, `grep`-free fail-closed `scripts/install-skill.sh`, 2-step DNS rebinding guards in TMS HTTP clients, and Wave 4–5 modules (`squawk`, `sinfallas/base-sast-opengrep`, `M46`, `cosign v3`, and `diagnose-session`).

## Quick CLI Examples

```bash
# Headless static audit (text / json / sarif)
npx -y @sinfallas/mcp-qa-11x@latest audit --mode all --format json

# Inspect AST blast radius against main
npx -y @sinfallas/mcp-qa-11x@latest blast-radius --changed-since main --git-signals

# Run full certification gate + release gate check
npx -y @sinfallas/mcp-qa-11x@latest certify --strict --release-gate
```

See also: [QA-11X MCP Tools (20) & 14 CLI Subcommands](../../mcp/qa-11x-tools.md) · [16 Polyglot Blueprints & 18-Environment Testing Matrix](../blueprints.md#3-testing-tools-matrix-18-environments) · [14 Testing Categories Guide](../blueprints.md#4-detailed-guide-to-the-14-testing-categories) · [18 Skills Index](../../mcp/skills/index.md).

# `qa-11x` (`qa-testing-blueprints`) — Core Engine & MCP Server

- **Repository:** [`tecno-consultores/qa-11x`](https://github.com/tecno-consultores/qa-11x) *(local checkout: `qa-testing-blueprints`)*
- **Package:** [`@sinfallas/mcp-qa-11x`](https://www.npmjs.com/package/@sinfallas/mcp-qa-11x) · MCP Registry: `io.github.tecno-consultores/mcp-qa-11x` · Node `>= 24.0.0` · MIT License

---

## Architecture & Manifest

`qa-11x` is the authoritative core engine bundling:
- **`manifest.json` (`schema_version: "1.0.0"`):** Cryptographic SHA-256 index of **`347` blueprint artifacts** across **16 hydratable stacks** (including dual-engine `iac/` and `java/detekt.yml.example`) + `architecture/` + `mcp-server/`, plus `mcp_tools_catalog_sha256` and additive **`mcp_tools_schema_sha256`** pinning canonical Zod JSON Schemas (`mcp-server/tools-schemas.json`) for all 20 MCP tools.
- **`mcp-server/`:** TypeScript MCP Server & headless CLI (`bin: mcp-qa-11x`) exposing **20 MCP tools**, **13 MCP resources** (`?lang=en|es`, incl. bilingual `blueprint://iac/readme`), **14 CLI subcommands**, **6 Companion MCP categories** (`detectCompanionMcps`, adding `persistent_memory` / `engram`), `--toolset=core|auto|full` token filtering, **14-layer pyramid** (`L14_PROPERTY_STATEFUL_METAMORPHIC` enterprise-only), and transversal Meta-Gates **`MG-05` (`release_evolution_dr`)** & **`MG-06` (`supply_chain_privacy_mcp`)**.
- **`.agents/skills/`:** **15 modular progressive-disclosure skills** (**`20` references** in `qa-11x-architect`, incl. `19-stack-iac.md` and `20-property-stateful-fuzz-determinism.md`, plus [`qa-11x-convergence-loop`](../../mcp/skills/qa-11x-convergence-loop.md) and [`qa-11x-curia`](../../mcp/skills/qa-11x-curia.md)) installed globally into user IDE directories via `install-skill` (zero consumer repo duplication).
- **`.agents/scripts/` & `.agents/schemas/`:** **`42` automation scripts** (adding non-root pure-stdlib `socketless_chaos_proxy.py` with `0` `docker.sock`, plus `convergence_loop_ctl.py` with fail-closed `override_poc`, `--human-attestation`, `initial_commit_sha`, and opt-in `--write-handoff`, `curia_tally.py` with `session_integrity_sha256`, `cosign_sidecar.py verify-provenance`, and `find_test_polluter.py --victim` `O(log N)`, mode `100755`) and **`12` Draft 2020-12 JSON Schemas** governing `.qa-11x.json` v3 (including the additive optional `remoteRunner` object for provider-agnostic OpenSSH execution), `pr_verdict_attestation.json`, `qa-evidence`, `sarif-profile`, `sarif-baseline`, `mutation-summary`, `session-diagnosis`, `session_checkpoint`, `boundaries`, `convergence-state.v1`, `curia-decision.v1`, and `curia-verdict.v1`.

## Core Capabilities

- **Headless Certification (`certify`) & Signed Attestation (`generate_pr_verdict.py`):** `mcp-qa-11x certify` executes the `13+1`-check gate (incl. opt-in cryptographic `RED -> GREEN` TDD check and non-blocking `[CHANGELOG-DETAIL-01]` advisory warning under the hybrid `CHANGELOG.md` contract + opt-in `docs/QA_11X_HANDOFF.md`) and optional Release Gate (with additive `MG-05`/`MG-06` signals); `.agents/scripts/generate_pr_verdict.py` (`make pr-verdict`) emits signed `.agents/artifacts/pr_verdict_attestation.json` (`"APTO PARA MERGE"` or `"BLOQUEADO"`), `attestation_sha256`, optional `.hmac`, and detached Wave 5 `.cosign.bundle` sidecar (`I1`).
- **Static Security Auditor (`audit`):** Runs **48** deterministic rules (`+QA-IGNORE-FORBIDDEN`, `+SEC-FAIL-CLOSED-HTTP`, **`+QA-UI-I18N-01`**, mandatory `<= 90d` TTL cap on inline `qa-11x-ignore` via `QA-IGNORE-EXPIRED`, non-suppressible `FORBIDDEN_BASELINE_RULES`, and expanded `SEC-17` MCP supply-chain & `.codex/config.toml` checks) mapped to 22 DISA ASD STIG V6R5 & OWASP ASVS 5.0 controls (`42` defense-in-depth requirements in `SECURITY.md` §4.42, including the provider-agnostic OpenSSH Remote Workspace Runner `mode: "off" | "ssh" | "auto"`) with SARIF 2.1.0 output (`SEC-06` redacted), additive zero-source `codeFlows`/`threadFlows` sanitization in `_sarif_sanitizer.py` & `sarif-profile.v1.schema.json` (`MAX_CODE_FLOWS=5`, `MAX_THREAD_FLOWS=3`, `MAX_THREAD_FLOW_LOCATIONS=32`, relative POSIX URIs, zero forbidden keys `snippet`/`contextRegion`/`contents`/`rendered`, omitted when absent), Day-1 SARIF Baseline (`M45`), and FINOS CALM validation (`7` mandatory controls).
- **Core Hardening, Rule Zero Tool Substitutions & `QA-LAB-11X-STD`:** Ships P0 MCP runtime defenses (`outputSanitizer.ts` anti-IssueTrojan, `promptGuard.ts` unbounded Base64 / 5-line split / URL+hex / Cyrillic confusables, `secretRedactor.ts` IBAN mod-97 / NIF-NIE mod-23 / idempotent cookies / RFC 2606-5737 allowlist), replaces `gaiaadm/pumba` with non-root `socketless_chaos_proxy.py` (`0` `docker.sock`) and root/`SYS_PTRACE` `py-spy`/`Clinic.js` with in-process `cProfile`/`memray` & native V8 `node --cpu-prof --heap-prof`, and includes `SEC-10` live `.env` permission checks (`mode > 0600`), expanded `SENSITIVE_HOME_SUBDIRS`, fail-closed `TRIVY_OFFLINE_DB_MISSING`, `ENTERPRISE_HOLLOW_GATE`, CALM auto-discovery + `"architecture/calm.json": "declined"` (strictly scoped to docs-only / control-plane repos; runtime `enterprise` repos remain required to ship valid FINOS CALM) + duplicate-key/dangling-control checks, refined L04 ORM detection (`isPlainDtoOnlyModelFile`, keeping pure `@dataclass`/`TypedDict`/`BaseModel` DTOs `NOT_APPLICABLE` `CON-26` without suppressing SQLAlchemy/Laravel/Doctrine/Alembic models), `QA11X_REFERENCE_DATE`, `<30%` L08 mutation scope guard, Playwright SPA L07 equivalence, `0` AST package cycles (`jsonDuplicateKey.ts`), a `7`-scenario `QA-LAB-11X-STD` offline lab (`tests/lab/run-lab.mjs`, adding `07-polyglot-frameworks-and-kotlin-jvm`), zero-new-image Level-1 polyglot framework parity (Astro, Remix/RRv7, TanStack Start, Drizzle/TypeORM, Litestar, Blazor/Razor, Quarkus/Micronaut/Ktor) & first-class Kotlin JVM (`java/detekt.yml.example`, JetBrains Exposed, `SEC-03` SQL template injection), `scripts/package-antigravity-plugin.sh`, `grep`-free fail-closed `scripts/install-skill.sh`, 2-step DNS rebinding guards in TMS HTTP clients, and Wave 4–5 modules (`squawk`, `sinfallas/base-sast-opengrep`, `M46`, `cosign v3`, and `diagnose-session`).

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

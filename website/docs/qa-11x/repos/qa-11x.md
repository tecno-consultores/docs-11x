# `qa-11x` (`qa-testing-blueprints`) — Core Engine & MCP Server

- **Repository:** [`tecno-consultores/qa-11x`](https://github.com/tecno-consultores/qa-11x) *(local checkout: `qa-testing-blueprints`)*
- **Package:** `@sinfallas/mcp-qa-11x` **`v3.24.0`** · MCP Registry: `io.github.tecno-consultores/mcp-qa-11x` · Node `>= 24.0.0` · MIT License

---

## Architecture & Manifest

`qa-11x` is the authoritative core engine bundling:
- **`manifest.json` (`schema_version: "1.0.0"`, `blueprint_version: "3.24.0"`):** Cryptographic SHA-256 index of **`321` artifacts** across **15 hydratable stacks** + `architecture/` + `mcp-server/`, plus `mcp_tools_catalog_sha256`.
- **`mcp-server/`:** TypeScript MCP Server & headless CLI (`bin: mcp-qa-11x`) exposing **20 MCP tools**, **13 MCP resources** (`?lang=en|es`), **14 CLI subcommands**, and `--toolset=core|auto|full` token filtering.
- **`.agents/skills/`:** **13 modular progressive-disclosure skills** installed globally into user IDE directories via `install-skill` (zero consumer repo duplication).
- **`.agents/schemas/`:** **9 Draft 2020-12 JSON Schemas** governing `.qa-11x.json` v3, `pr_verdict_attestation.json`, `qa-evidence`, `sarif-profile`, `sarif-baseline`, `mutation-summary`, `session-diagnosis`, `session_checkpoint`, and `boundaries`.

## Core Capabilities

- **Headless Certification (`certify`) & Signed Attestation (`generate_pr_verdict.py`):** `mcp-qa-11x certify` executes the `13+1`-check gate (incl. opt-in cryptographic `RED -> GREEN` TDD check) and optional Release Gate; `.agents/scripts/generate_pr_verdict.py` (`make pr-verdict`) emits signed `.agents/artifacts/pr_verdict_attestation.json` (`"APTO PARA MERGE"` or `"BLOQUEADO"`), `attestation_sha256`, optional `.hmac`, and detached Wave 5 `.cosign.bundle` sidecar (`I1`).
- **Static Security Auditor (`audit`):** Runs **46** deterministic rules (`+QA-IGNORE-FORBIDDEN`) mapped to 22 DISA ASD STIG V6R5 & OWASP ASVS 5.0 controls with SARIF 2.1.0 output (`SEC-06` redacted), Day-1 SARIF Baseline (`M45`), and FINOS CALM validation (`7` mandatory controls).
- **v3.24 Hardening & Native Antigravity Packager:** Includes `scripts/package-antigravity-plugin.sh` (native `.antigravity-plugin/` bundle with `OUT_DIR` canonicalization + SemVer validation), `grep`-free fail-closed `scripts/install-skill.sh`, 2-step DNS rebinding guards in TMS HTTP clients, and Wave 4–5 modules (`verify_pg_migration_safety.py` `squawk v2.75.0`, `auditar-sast.sh` `base-sast-opengrep:2.2.0`, `select_tests_by_blast_radius.py` `M46`, `cosign_sidecar.py` `cosign v3.1.6`, and `diagnose-session`).

## Quick CLI Examples

```bash
# Headless static audit (text / json / sarif)
npx -y @sinfallas/mcp-qa-11x@latest audit --mode all --format json

# Inspect AST blast radius against main
npx -y @sinfallas/mcp-qa-11x@latest blast-radius --changed-since main --git-signals

# Run full certification gate + release gate check
npx -y @sinfallas/mcp-qa-11x@latest certify --strict --release-gate
```

See also: [QA-11X MCP Tools (20) & 14 CLI Subcommands](../../mcp/qa-11x-tools.md) · [15 Polyglot Blueprints](../blueprints.md) · [13 Skills Index](../../mcp/skills/index.md).

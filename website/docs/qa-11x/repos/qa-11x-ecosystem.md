# `qa-11x-ecosystem` — Global Control Plane

- **Repository:** [`tecno-consultores/qa-11x-ecosystem`](https://github.com/tecno-consultores/qa-11x-ecosystem)
- **Tier & Policy:** `enterprise` · `DOCS_ONLY` control plane · Living Roadmap (`v1.2.1` suite) · MIT License

---

## Purpose & Architecture

`qa-11x-ecosystem` is the zero-code global coordination plane for the **10-repository QA-11X ecosystem** plus its decoupled sibling bridge to [`ops-11x`](../../ops-11x/index.md). It holds global governance (`ROADMAP.{md,es.md}`, `CONTRACTS.{md,es.md}`, `CHANGELOG.{md,es.md}`), cross-repo EARS ecosystem plans, `AGENTS.md` (`<= 8 KB`), and root `llms.txt` (`<= 4 KB`), without duplicating per-repository code or checklists.

## 10-Repository Inventory

| # | Repository | Role | Distribution |
| :-: | :--- | :--- | :--- |
| 1 | `qa-11x-ecosystem` | Global control plane & contract ledger | Git (`DOCS_ONLY`) |
| 2 | [`qa-11x`](qa-11x.md) *(local: `qa-testing-blueprints`)* | Core engine (`@sinfallas/mcp-qa-11x@3.24.0`, `46` static rules) | npmjs + MCP Registry |
| 3 | [`qa-11x-website`](qa-11x-website.md) | Product & observatory portal (`v2.0.0`, `ADR-002`) | Cloudflare Pages |
| 4 | [`qa-11x-lab`](qa-11x-lab.md) | Ground-truth 23-scenario testbed & 9-stage E2E (`v1.3.1`) | Git (offline lab) |
| 5 | [`qa-11x-fleet-sync`](qa-11x-fleet-sync.md) | OCI digest verifier, certifier & rotator (`v1.1.1`) | Git + Launchpad `.deb` |
| 6 | [`qa-11x-ci-adapters`](qa-11x-ci-adapters.md) | Multi-forge verification-only CI templates (`v1.1.1`) | Git SHA-40 |
| 7 | [`qa-11x-compliance-bundle`](qa-11x-compliance-bundle.md) | Deterministic OSCAL `1.1.3` & SLSA bundler (`v1.2.1`) | Git + Launchpad `.deb` |
| 8 | [`qa-11x-hub`](qa-11x-hub.md) | Self-hosted PG17 RLS + WORM governance portal (`v1.2.1`) | Docker Hub (`amd64`/`arm64`) |
| 9 | [`qa-11x-ui`](qa-11x-ui.md) | Read-only `SEP-1865` MCP App studio (`v1.1.1`) | npmjs + MCP Registry |
| 10 | [`qa-11x-bench`](qa-11x-bench.md) | `$0` offline statistical validator & leaderboard (`v1.0.1`) | Git / npm (`@sinfallas/qa-11x-bench`) |

## Evolution Waves (`23 / 24` Steps Completed)

- **Wave 1–2 (`v0.2.0`):** Froze core JSON schemas, closed producer contracts `R1`–`R6`, and upgraded all satellites to `tier: "enterprise"` with embedded offline labs.
- **Wave 3 (`v1.0.0`):** Unified product portal (`ADR-001`), chained 9-stage offline ecosystem E2E (`scenarios/23-ecosystem-e2e-golden`), and `v1.0.0` contract freeze.
- **Wave 4 (`v1.1.0`, 3/4 done):** Completed M45 Day-1 SARIF Baseline, M46 Graphify AST incremental mutation, and Multi-Framework OSCAL (`iso27001`, `soc2`, `eu-cra`, `dora`); Step 13 opt-in public live A/B study (`N=12`, `runs=5`) remains operator opt-in.
- **Wave 5 (`v1.2.0`):** Embedded `squawk v2.75.0`, `cosign v3.1.6`, `zizmor v1.33.1`, new `sinfallas/base-sast-opengrep:2.2.0` (`39` OWASP rules), offline `.cosign.bundle` sidecars (`I1`), Hub SVG trends, and `ci-adapters`/`ui` `v1.1.0`.
- **Wave 5.5 (`v1.2.1` + `ops-11x v1.0.1`):** Closed all `23` consensus hardening items (`C-01..C-03`, `H-01..H-09`, `M-01..M-09`, `L-01..L-02`), Pure Thin-Repo across 10/10 repos, direct Hub Cosign verification, Stage 9 `ops-11x` bridge, and `QA-AI-TOKEN-ECON-01`.

## Verification

`.github/workflows/ci.yml` runs strictly read-only inside `sinfallas/base-python-uv:3.15` validating `.qa-11x.json` v3, `AGENTS.md <= 8 KB`, `llms.txt <= 4 KB`, 8 EN/ES document mirrors, and living roadmap conformance (`verify_roadmap_consistency.py --require-living-roadmap`).

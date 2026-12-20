# SPDX-License-Identifier: MIT
<!-- QA-11X Standard Governance -->

# 🤖 AI Agent Directives & Technical Governance — docs-11x

<!-- QA_11X_MCP_CONNECTOR_START -->
## 🤖 QA 11X Thin-Repo Connector (`@sinfallas/mcp-qa-11x`)

Project `docs-11x` enforces **Standard QA-11X** (tier: `enterprise`, stacks: `python`, `bash-scripts`). Do NOT duplicate global skills/rules/scripts locally in `.agents/`.

- **Language Policy:** Interact in user's prompt language; commits & human docs maintain EN canonical (`*.md`) + ES mirror (`*.es.md`) parity (keep `AGENTS.md`, `llms.txt`, `.agents/**`, and `docs/specs/features/*.spec.md` in concise English).
- **Tier & Routing (`qa-11x-architect` + MCP `qa-11x`):** Announce `[QA-11X | Tier: enterprise | Path: <DOCS_ONLY|MICRO_CHANGE|FULL_11X>]` (`.qa-11x.json` v3; sync `CHANGELOG`/`TESTING`/`ROADMAP` pre-commit). Paths: `DOCS_ONLY` (`0` Docker), `MICRO_CHANGE` (`<=3` files), `FULL_11X` (`/plan` + `docs/specs/features/*.spec.md` + `session_flight_recorder`).
- **Gates:** (1) **Rule Zero** — builds, tests, and linters run in serialized non-root ephemeral Docker (`QA_MAX_CONCURRENT_CONTAINERS=1`, `--rm --restart=no --cap-drop=ALL --network none` offline); (2) **AST-First & Objective Critique** — `inspect_ast_blast_radius` before edits, skip praise, verify premises; (3) **`QA-TEST-SYNC-01`** — co-evolve Python (`>=95%` line+branch), BATS/kcov (`>=95%`), and trimodal lab (`tests/lab/`); (4) **`QA-GIT-GATE-01`** — `certify_11x_gate`, `clean_workspace_11x` (purge `site/`, `.cache/`, L1 caches; keep reports/images), local `git commit` only (NEVER auto-`git push` or auto-deploy).
<!-- QA_11X_MCP_CONNECTOR_END -->

---

## 🌐 Portal Domain Invariants (`https://docs-11x.tecnoconsultores.net/`)

`tecno-consultores/docs-11x` (MIT Open Source) is the unified, self-contained bilingual (EN `/` + ES `/es/`) Zensical technical documentation portal for the entire **11X Family** (`QA-11X` + `Ops-11X` + `QA↔Ops Integration` + `MCP & AI Agents`).

1. **Centralized Source of Truth & Strict 1:1 Parity:** Every Markdown page under `website/docs/` (EN) MUST have an exact relative-path mirror under `website/docs-es/` (ES) declared identically in `zensical.toml` and `zensical.es.toml`, with byte-identical `stylesheets/extra.css`.
2. **Zero Internal Spec / Secret Leakage:** `docs/specs/` stays strictly outside `docs_dir`. Public docs, `llms.txt`, `llms-full.txt`, and compiled `site/` MUST contain zero `*spec*` paths and zero unredacted secret patterns (`SEC-06`).
3. **Deterministic AI Endpoints:** `website/docs/llms.txt` (`<= 4,096 B`) and `website/docs/llms-full.txt` are English-only and generated deterministically by `scripts/generate-llms-txt.py` (`--check` fail-closed).
4. **Pure Thin-Repo & Local Deploy Sovereignty:** Zero vendored `.agents/scripts/` copies (delegate via `scripts/run-qa11x-cli.sh` pinned to `@sinfallas/mcp-qa-11x@3.23.1`). GitHub Actions (`.github/workflows/ci.yml`) is strictly read-only verification (`permissions: contents: read`); Cloudflare Pages deployments execute exclusively locally via `./scripts/deploy-cloudflare.sh` inside a hardened read-only Wrangler container using `0600` `.env.cloudflare`.
5. **Phase 2 Redirect Slug Stability:** Never rename or remove Phase 2 target slugs (`/qa-11x/quickstart/`, `/qa-11x/blueprints/`, `/qa-11x/security/`, `/qa-11x/repos/<slug>/`, `/mcp/`, `/mcp/skills/<slug>/`).
6. **Single-Writer Proposals Inbox (`propuestas/`):** Sibling-project agents (`qa-11x`, `ops-11x`, `mygit`, `mcp-proxmox-rest`, `mcp-mikrotik-rest`, etc.) MUST **NEVER** edit tracked files or run Docker QA inside `docs-11x`; they drop self-contained, secret-free (`SEC-06`) Markdown proposals into gitignored `propuestas/YYYY-MM-DD-<project>-<slug>.md` with exact EN/ES updates and verified sources. Only the dedicated `docs-11x` agent verifies sources read-only, applies 1:1 EN/ES updates, regenerates `llms.txt` (`<= 4,096 B`) and `llms-full.txt`, certifies offline in Rule Zero Docker, and archives processed proposals to `propuestas/implementados-no-tocar/`.

---

## 🧱 Quality Contracts

| Subsystem | Stack | Mandatory Bar |
| :--- | :--- | :--- |
| `scripts/generate-llms-txt.py`, `scripts/validate-docs.py` | Python 3.15 stdlib | `dependencies = []`, `CC <= 5`, `radon Grade A`, `mypy --strict`, `bandit` 0 findings, `pytest >= 95%` line+branch, `--json` budgets (`PASS <= 2 KB`, `FAIL <= 8 KB`). |
| `scripts/deploy-cloudflare.sh`, `scripts/run-qa11x-cli.sh`, `scripts/run-docs-lab.sh` | Bash | `shellcheck -x`, `shfmt -i 2 -ci`, BATS + rootless `kcov >= 95%` (single-line arrays), mode `100755`. |
| `website/` & `zensical*.toml` | Zensical SSG | Offline `--clean --strict` build, `font = false`, `anchor_linenums = false`, WCAG 2.1/2.2 AA DevSecOps 11X theme, OWASP OSHP `_headers`. |

# `qa-11x-ecosystem` — Global Control Plane

- **Repository:** [`tecno-consultores/qa-11x-ecosystem`](https://github.com/tecno-consultores/qa-11x-ecosystem)
- **Tier & Policy:** `enterprise` · Ecosystem Control Plane · Living Roadmap · MIT License

---

## Purpose & Architecture

`qa-11x-ecosystem` is the zero-code global coordination plane for the **10-repository QA-11X ecosystem** plus its decoupled sibling bridge to [`ops-11x`](../../ops-11x/index.md). It holds global governance (`ROADMAP.{md,es.md}`, `CONTRACTS.{md,es.md}`, `CHANGELOG.{md,es.md}`), cross-repo EARS ecosystem plans, `AGENTS.md` (`<= 8 KB`), and root `llms.txt` (`<= 4 KB`), without duplicating per-repository code or checklists.

## 10-Repository Inventory

| # | Repository | Role | Distribution |
| :-: | :--- | :--- | :--- |
| 1 | `qa-11x-ecosystem` | Global control plane & contract ledger | Git (control plane + 4-scenario lab) |
| 2 | [`qa-11x`](qa-11x.md) *(local: `qa-testing-blueprints`)* | Core engine (`@sinfallas/mcp-qa-11x`, `14` layers, `16` stacks, `347` artifacts, `15` skills, `48` static rules) | npmjs + MCP Registry |
| 3 | [`qa-11x-website`](qa-11x-website.md) | Product & observatory portal (`ADR-002`) | Cloudflare Pages |
| 4 | [`qa-11x-lab`](qa-11x-lab.md) | Ground-truth 28-scenario testbed, anti-cheat A/B benchmark & 9-stage E2E | Git (offline lab) |
| 5 | [`qa-11x-fleet-sync`](qa-11x-fleet-sync.md) | OCI digest verifier, certifier & rotator (`47` images) | Git + Launchpad `.deb` |
| 6 | [`qa-11x-ci-adapters`](qa-11x-ci-adapters.md) | Multi-forge verification-only CI templates | Git SHA-40 |
| 7 | [`qa-11x-compliance-bundle`](qa-11x-compliance-bundle.md) | Deterministic OSCAL `1.1.3` & SLSA bundler | Git + Launchpad `.deb` |
| 8 | [`qa-11x-hub`](qa-11x-hub.md) | Self-hosted PG17 RLS + WORM governance portal | Docker Hub (`amd64`/`arm64`) |
| 9 | [`qa-11x-ui`](qa-11x-ui.md) | Read-only `SEP-1865` MCP App studio | npmjs + MCP Registry |
| 10 | [`qa-11x-bench`](qa-11x-bench.md) | `$0` offline statistical validator & leaderboard | Git (local clone, feeds `qa-11x-website`) |

---

## Plain-Language Guide: What the 9 Companion Satellites Do

Think of **QA-11X** as a software quality factory where [`qa-11x`](qa-11x.md) (`@sinfallas/mcp-qa-11x`) is the **chief inspector**. The other **9 companion elements** are the screens, automation helpers, and test labs around that inspector, organized into 3 easy groups:

### 1. Seeing & Presenting Results (Screens and Portals)
- **[`qa-11x-website`](qa-11x-website.md) — The Public Showcase:** Product landing website (`qa-11x.tecnoconsultores.net`) for newcomers to understand what QA-11X does and inspect public benchmarks, while deep technical docs live here in `docs-11x`.
- **[`qa-11x-ui`](qa-11x-ui.md) — The Visual Studio Inside Your Editor/AI:** Turns raw JSON/SARIF gate reports into interactive, **strictly read-only** charts and tables inside Antigravity or VS Code without risking edits to your code.
- **[`qa-11x-hub`](qa-11x-hub.md) — The Company-Wide Control Panel:** For organizations managing dozens of repositories, it aggregates health scores, security trends, and immutable audit logs in one self-hosted dashboard without ever uploading source code.

### 2. Automating & Certifying at Scale (Helpers & Auditors)
- **[`qa-11x-ci-adapters`](qa-11x-ci-adapters.md) — Ready-Made CI Templates:** Drop-in YAML/Groovy templates for GitLab CI, Azure DevOps, Bitbucket Pipelines, Forgejo/Gitea, Jenkins, CircleCI, and Buildkite so repositories run automatic verification-only checks on every push or PR.
- **[`qa-11x-fleet-sync`](qa-11x-fleet-sync.md) — The Multi-Repo Fleet Caretaker:** Audits container image digests (`@sha256:`), verifies container contracts offline, and safely rotates pinned digests across multiple repositories instead of updating them one by one.
- **[`qa-11x-compliance-bundle`](qa-11x-compliance-bundle.md) — The Audit "Notary":** Packages local reports, requirements traceability, and cryptographic signatures into a deterministic, source-code-free folder ready to hand to formal auditors (ISO 27001, SOC 2, EU CRA, DORA, NIST OSCAL).

### 3. Testing & Coordinating QA-11X Itself (Labs & Blueprints)
- **[`qa-11x-lab`](qa-11x-lab.md) — The Crash-Test Track:** Contains `28` sample projects (`01..25` immutable + `26..28` security/L14/frontend) with intentional security and quality flaws (plus Gold-Standard benchmarks) to verify empirically that QA-11X actually catches them (plus a hardened 9-stage offline end-to-end suite and 16-task anti-cheat benchmark).
- **[`qa-11x-bench`](qa-11x-bench.md) — The Stopwatch & Leaderboard:** Measures detection accuracy and consistency statistically (`$0` offline) and generates the verified leaderboard shown on `qa-11x-website`.
- **`qa-11x-ecosystem` — The Master Blueprint Binder:** Documentation-only repository (zero code) that records shared JSON contracts and roadmap coordination so all 10 repositories stay compatible.

---

## Who Installs, Where It Runs & Who Controls Each Piece

!!! info "Golden Rule of Ownership"
    There is **no central cloud service or autonomous AI controlling your environment**. Every satellite is independent, open source, installed **by a human only when needed**, and runs on **your own workstation, Git forge, or private server**. Neither AI agents nor CI pipelines are allowed to run `git push` or deploy to production without explicit human approval (`QA-GIT-GATE-01`).

| Element | Who Installs It? | Where Does It Live / Run? | Who Controls It? |
| :--- | :--- | :--- | :--- |
| **[`qa-11x-ui`](qa-11x-ui.md)** | **You** (developer), via isolated local `node` install (recommended) or `npx @sinfallas/qa-11x-ui@latest`. | On **your workstation**, inside your IDE / AI client. | **You** (AI can only open read-only views on request; zero writes). |
| **[`qa-11x-ci-adapters`](qa-11x-ci-adapters.md)** | **Repository owner**, copying/referencing a YAML template. | **Not installed on your PC** — lives inside your GitLab / Azure / Bitbucket / Forgejo repo. | **Your Git CI/CD platform** runs it on pushes/PRs (verification-only; zero push/deploy). |
| **[`qa-11x-hub`](qa-11x-hub.md)** | **Sysadmin / DevOps team** via Docker Compose. | On a **private self-hosted company server** (API + Web + PG17 + KeyDB). | The server **`OWNER`** manages accounts/tokens; **`AUDITOR`** reads only; CI **`INGESTOR`** only posts reports. |
| **[`qa-11x-fleet-sync`](qa-11x-fleet-sync.md)** | **Multi-repo maintainer** (`apt install` via `ppa:sinfallas/stuff` or Git clone). | On the **admin PC or management host** with Docker. | **The human operator** running explicit commands (`check`, `verify-contracts`, `rotate`). |
| **[`qa-11x-compliance-bundle`](qa-11x-compliance-bundle.md)** | **Security/QA lead or developer** (`apt install` via `ppa:sinfallas/stuff` or Git clone). | On the **local workstation or CI host** with project reports (offline Docker). | **The human operator** running `build` and `verify` when preparing audit evidence. |
| **[`qa-11x-website`](qa-11x-website.md)** | **Nobody** (public website; no local install needed). | On the web (**Cloudflare Pages**: `qa-11x.tecnoconsultores.net`). | **QA-11X maintainers** (Tecno Consultores). |
| **[`qa-11x-lab`](qa-11x-lab.md)** & **[`qa-11x-bench`](qa-11x-bench.md)** | **QA-11X maintainers** (or anyone auditing QA-11X itself). | On a **local test machine with Docker** (local Git clone). | **The maintainer** executing `make verify-*` or `./scripts/bench.sh`. |
| **`qa-11x-ecosystem`** | **Not installed** (documentation-only repository). | On **GitHub** (and mirrored in `docs-11x`). | **QA-11X maintainers** via reviewed commits. |

### Which Pieces Do You Actually Need?

- **Solo developer:** You only need core [`qa-11x`](qa-11x.md), optionally [`qa-11x-ui`](qa-11x-ui.md) for visual inspection in your IDE, and [`qa-11x-ci-adapters`](qa-11x-ci-adapters.md) if you host code outside GitHub. You can ignore the rest.
- **Company / multi-repo platform team:** Add [`qa-11x-hub`](qa-11x-hub.md) on a private server for central dashboards, [`qa-11x-fleet-sync`](qa-11x-fleet-sync.md) to keep container pins fresh, and [`qa-11x-compliance-bundle`](qa-11x-compliance-bundle.md) when formal auditors ask for evidence.
- **Ecosystem maintainers / contributors:** Use [`qa-11x-lab`](qa-11x-lab.md), [`qa-11x-bench`](qa-11x-bench.md), [`qa-11x-website`](qa-11x-website.md), and `qa-11x-ecosystem` to test, benchmark, document, and evolve QA-11X itself.

---

## Evolution Waves (`23 / 24` Steps Completed)

- **Wave 1–2:** Froze core JSON schemas, closed producer contracts `R1`–`R6`, and upgraded all satellites to `tier: "enterprise"` with embedded offline labs.
- **Wave 3:** Unified product portal (`ADR-001`), chained 8-stage offline ecosystem E2E (`scenarios/23-ecosystem-e2e-golden`), and initial contract freeze.
- **Wave 4 (3/4 done):** Completed M45 Day-1 SARIF Baseline, M46 Graphify AST incremental mutation, and Multi-Framework OSCAL (`iso27001`, `soc2`, `eu-cra`, `dora`); Step 13 opt-in public live A/B study (`N=12`, `runs=5`) remains operator opt-in.
- **Wave 5:** Embedded `squawk`, `cosign v3`, `zizmor`, `sinfallas/base-sast-opengrep` (`42` OWASP/ASVS rules incl. HCL), dual-engine `iac/` (`sinfallas/base-opentofu:1.13` + `sinfallas/base-terraform:1.17`, `47` fleet images: `23` `qa-11x` + `16` `third-party` + `8` `ops-11x`), offline `.cosign.bundle` sidecars (`I1`), Hub SVG trends, and expanded `ci-adapters`/`ui` gates.
- **Wave 5.5:** Closed all `23` consensus hardening items (`C-01..C-03`, `H-01..H-09`, `M-01..M-09`, `L-01..L-02`), Pure Thin-Repo across 10/10 repos, direct Hub Cosign verification, Stage 9 `ops-11x` bridge, and `QA-AI-TOKEN-ECON-01`.
- **Audit Hardening & `QA-LAB-11X-STD`:** Froze additive **`QA-LAB-11X-STD`** (`"1.0.0"`, `45` offline scenarios across `9/9` repos, `347` core `manifest.json` artifacts) in `CONTRACTS.{md,es.md}`, added Rule Zero `Makefile`, `docker-compose.qa.yml`, `lefthook.yml`, `tests/test_control_plane.unit.py`, and a 4-scenario control-plane offline lab, alongside suite-wide security hardening (`SEC-10`, intra-network TLSv1.3 in Hub, strict SHA-256 CSP in UI, isolated PR verdicts in CI Adapters, and host-bound auth in Fleet Sync).

## Verification & Read-Only Ecosystem Status Monitor (`make qa-status`)

`qa-11x-ecosystem` ships a Rule Zero `Makefile`, `docker-compose.qa.yml`, `lefthook.yml`, `tests/test_control_plane.unit.py`, and a 4-scenario `QA-LAB-11X-STD` offline lab alongside `.github/workflows/ci.yml`, validating `.qa-11x.json` v3 (`architecture/calm.json: "declined"`), `AGENTS.md <= 8 KB`, `llms.txt <= 4 KB`, 8 EN/ES document mirrors, and living-roadmap graduation rules.

- **Offline Status Monitor (`scripts/ecosystem-status.py` / `make qa-status`):** Pure Python 3.15 stdlib script (`100755`) executed via the read-only `qa-status` Compose service (`--network none`, `:ro`) verifying all `9` QA-11X sibling repositories (`.qa-11x.json` v3 / core `manifest.json`, living `ROADMAP.md`, `llms.txt <= 4 KB`, `AGENTS.md <= 8 KB`, `QA-LAB-11X-STD` runner) and emitting compact ANSI-free JSON (`<= 2 KB` on PASS) or tabular output.

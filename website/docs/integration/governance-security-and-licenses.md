# Governance, Security Policy, Licenses & Ecosystem ADRs

This reference consolidates cross-repository governance across the entire **11X Family**: licensing boundaries (**MIT** vs. **GPL**), responsible vulnerability disclosure (`SECURITY.md`), the 3-category `.example` contribution model (`CONTRIBUTING.md`), all **21 Architectural Decision Records (ADRs)** across 7 repositories, the living ecosystem roadmap snapshot, and external community catalogs.

---

## 1. Unified Ecosystem License Matrix

Not every repository in the 11X Family shares the same open-source license. Verify licensing before embedding or redistributing components:

| License (SPDX) | Repositories | Scope & Obligations |
| :--- | :--- | :--- |
| **`MIT`** *(Permissive)* | All **10 `QA-11X` repositories** (`qa-11x` / `qa-testing-blueprints`, `qa-11x-ecosystem`, `qa-11x-lab`, `qa-11x-website`, `qa-11x-fleet-sync`, `qa-11x-ci-adapters`, `qa-11x-compliance-bundle`, `qa-11x-hub`, `qa-11x-ui`, `qa-11x-bench`), **`ops-11x-ecosystem`**, **`ops-11x`**, **`ops-11x-lab`**, **`ops-11x-website`**, **`docs-11x`**, **`mcp-dockerhub-rest`**, **`mcp-dockerhub-lab`**, **`mcp-nginx-proxy-manager`**, **`mcp-proxmox-rest`**, **`mcp-proxmox-lab`**, **`mcp-mikrotik-rest`**, **`mcp-mikrotik-lab`**, **[`myapt`](../myapt/index.md)**, **`myapt-lab`** | Permissive commercial and internal use; preserve copyright & MIT notice. |
| **`GPL-3.0-only`** *(Strong Copyleft)* | **[`HostGrid`](../hostgrid/index.md)** (`tecno-consultores/HostGrid`) and **`hostgrid-lab`** (`tecno-consultores/hostgrid-lab`) | Standalone Day-2 Linux fleet control plane, Go agent & Ground-Truth lab; derivative works distributed externally must be licensed under `GPL-3.0-only`. Integrates with `ops-11x` and MCPs strictly over decoupled JSON/SARIF contracts (`0` code coupling). |
| **`GPL-2.0-only`** *(Copyleft)* | **[`mygit`](../mygit/index.md)** (`sinfallas/mygit`), **`mygit-lab`** (`sinfallas/mygit-lab`), and **`midocker`** (`ppa:sinfallas/stuff`) | Sovereign multi-remote Git CLI (`mygit-cli`), standalone Ground-Truth lab, and Docker Engine `.deb` metapackage (`midocker`, DEP-5 `GPL-2`); derivative distributions must preserve `GPL-2.0-only`. *(Legacy `precicd` and `cicd` packages are deprecated in Wave 3.)* |

*(For multi-repo development processes, laboratories, and sovereign release runbooks separated from end-user documentation, see the dedicated [Development](../development/index.md) section.)*

---

## 2. Unified Security Policy & Responsible Disclosure (`SECURITY.md`)

### Reporting Vulnerabilities

1. **Do NOT open public GitHub Issues** for unpatched security vulnerabilities.
2. Send a private report to **`soporte@tecnoconsultores.net`** with subject prefix **`[SECURITY-BLUEPRINT]`** (or `[SECURITY-OPS-11X]` / `[SECURITY-HOSTGRID]` / `[SECURITY-MCP]` for Ops-11X family packages; for `mygit`, contact `@sinfallas` privately per `sinfallas/mygit/SECURITY.md`).
3. **Response SLA:** Maintainers acknowledge reports within **48 business hours** and coordinate remediation prior to public advisory disclosure.

### Active Support Matrix

| Product Line | Active Supported Release | Maintenance / Notes |
| :--- | :--- | :--- |
| **QA-11X Core & `@sinfallas/mcp-qa-11x`** | Active **`3.x`** release line (`main`, Docker 26+, PG17, KeyDB) | Latest GA on [npmjs](https://www.npmjs.com/package/@sinfallas/mcp-qa-11x) & [GitHub Releases](https://github.com/tecno-consultores/qa-11x/releases/latest); earlier `3.x` minor lines receive security fixes only (upgrade recommended). |
| **QA-11X Satellite Suite** (`lab`, `hub`, `ui`, `ci-adapters`, `fleet-sync`, `compliance-bundle`, `bench`) | Active latest minor/patch releases | Certified continuously offline via `qa-11x-lab` 9-stage E2E. |
| **Ops-11X** (`ops-11x` + `@sinfallas/mcp-ops-11x` + `base-ops-11x`) | Active latest release (`PyPI`, `npmjs`, `Docker Hub`, Wave 3) | Frozen contracts (`contracts/v2.1.0-freeze.json` + preserved `v2.0.0`/`v1.1.0`/`v1.0.0`) intact; zero Ansible/Semaphore/`bpg/proxmox`. |
| **Ops-11X Ecosystem Control Plane** (`ops-11x-ecosystem`) | Active governance baseline (`MIT`, Wave 3 graduated) | Governs Ops-11X family; FINOS CALM (`8/8/5`) + `4`-scenario `QA-LAB-11X-STD` offline lab. |
| **HostGrid** | Active latest release (`GPL-3.0-only`) | Certified with `hostgrid-lab` (`7/7`). |
| **Standalone Fleet MCPs** | `mcp-dockerhub-rest` · `mcp-nginx-proxy-manager` · `mcp-proxmox-rest` · `mcp-mikrotik-rest` (latest GA) | Verified via standalone Ground-Truth labs (`6/6` Docker Hub, `7/7` Proxmox & MikroTik). |
| **`mygit` CLI** | Active `2.x` release line (`PyPI` / `Launchpad PPA`) | `1.4.x` archived; see [GitHub Releases](https://github.com/sinfallas/mygit/releases/latest). |
| **`myapt` CLI** | Active `.deb`-only release (`Launchpad PPA`) | `MIT`; Guard `G5` Ubuntu `24.04`/`26.04` (`ppa:sinfallas/stuff`); verified with `myapt-lab` (`QA-LAB-11X-STD`). |

---

## 3. Contributing & Blueprint `.example` Convention (`CONTRIBUTING.md`)

All 16 polyglot stack directories inside `qa-testing-blueprints` follow a strict **3-Category Convention** separating directly executable QA infrastructure from hydratable consumer project templates (`sync_governance.py` / `manifest.json`):

1. **Category 1 — Root QA Infrastructure (No `.example`):** `docker-compose.qa.yml` (`copy_if_missing_or_update_qa`) and `limpieza.sh` (`overwrite_executable`) across all 16 stacks. Executed directly under Rule Zero and synced cleanly into target repositories.
2. **Category 2 — Direct Executable Rule Zero Suites & Runtime Assets (No `.example`):** `tests/**`, `test/*.feature`, `test/*.bats`, `e2e/*.ts`, `mobile-appium/wdio.conf.ts`, `vibe-rescue/audit_vibe_prototype.py`, `vibe-rescue/templates/rls_hardening.sql`, `ai-evals/**/*.py`, and `ai-evals/promptfooconfig.yaml`. Runnable immediately without renaming.
3. **Category 3 — Hydratable Root Configs & Sample Templates (With `.example`):** `Makefile.example`, `package.json.example`, `pyproject.toml.example`, `tsconfig.json.example`, `vite.config.ts.example`, `vitest.config.ts.example`, `playwright.config.ts.example`, `gitignore.example` (hydrates to `.gitignore`), `php.ini.example`, `nginx/default.conf.example`, `fastapi/initdb/01-init-rls-role.sql.example`, `java/detekt.yml.example`, `iac/.tflint.hcl.example`, and `iac/policy/iac.rego.example`. Stripped of `.example` during hydration via `surgical_merge`, `append_missing_lines`, or `copy_if_missing`.

### Continuous Agent Evolution (`propose_skill_evolution_pr` & `reconcile-agents`)

- Consumer projects keep project-specific rules isolated in `.agents/rules/domain_<project>_rules.md` (never mutating global QA-11X skills locally).
- When a universal failure mode is discovered in production or a consumer repo, agents draft a Zero-Trust upstream proposal via MCP **`propose_skill_evolution_pr`**.
- Once promoted upstream, run `npx -y @sinfallas/mcp-qa-11x@latest reconcile-agents --apply` to remove local duplicates safely without touching domain rules.

---

## 4. Consolidated Index of Architectural Decision Records (21 ADRs / 7 Repos)

| Repository | ADR ID | Title & Accepted Decision |
| :--- | :---: | :--- |
| **`docs-11x`** | `ADR-0001` | **Unified Centralized Bilingual Zensical Portal Architecture (`docs-11x`)** — Self-contained EN/ES Zensical portal, deterministic `llms.txt` (`<= 4,096 B`), read-only CI, local Cloudflare Pages deploy. |
| **`qa-11x-website`** | `ADR-001` | **Unified Suite Portal Information Architecture & Anti-Saturation UX Restructuring** — Anti-saturation product presentation architecture for the QA-11X suite. |
| **`qa-11x-website`** | `ADR-002` | **Product Portal Simplification & Technical Documentation Handoff to `docs-11x`** — Amends `ADR-001`; delegates deep technical manuals centrally to `docs-11x`. |
| **`ops-11x`** | `ADR-0001` | **Sovereign Monorepo Architecture, Constitutional Laws, and Decoupled QA-11X Contract Bridge** — 5 Constitutional Laws, single Python stdlib engine + thin TS MCP adapter, zero code coupling with `qa-11x`. |
| **`ops-11x`** | `ADR-0002` | **Simplified Hybrid Stack — Removal of Ansible/Semaphore & Cloud-Only OpenTofu** — Replaces Ansible/Semaphore and `bpg/proxmox` with `mcp-proxmox-rest`, native `.deb` + `myapt` + `midocker`, cloud-only OpenTofu (AWS/Azure), GitHub Actions + GitLab CD, and `verify-deploy`. |
| **`HostGrid`** | `ADR-0001` | **Record Architecture Decisions & QA-11X Governance** — Enterprise QA-11X governance and architectural record discipline. |
| **`HostGrid`** | `ADR-0002` | **Offline-First Static Agent, WORM Chain & Maker-Checker Governance** — Static Go pull-only agent (`0` inbound ports), HMAC-SHA256 WORM audit chain, and Maker-Checker canary approvals. |
| **`mcp-nginx-proxy-manager`** | `ADR-0001` | **Record Architecture Decisions** — Baseline QA-11X Enterprise governance for the standalone NPM MCP server. |
| **`mcp-nginx-proxy-manager`** | `ADR-0002` | **Clean-Room TypeScript, Adaptive NPM REST API, Hybrid Safe Mode & Official Docs Grounding** — Zero-SSH `/api` REST client, `S1`–`S8` guardrails, Hybrid Safe Mode, and official NPM documentation grounding. |
| **`mcp-proxmox-rest`** | `ADR-0001` | **Record Architecture Decisions and QA-11X Enterprise Governance** — Enterprise QA-11X governance and EARS spec discipline. |
| **`mcp-proxmox-rest`** | `ADR-0002` | **Native HTTPS REST Core (Zero SSH), Compact SRE Toolset, and Opt-In Semaphore Connector** — PVE `:8006` / PBS `:8007` / PDM `:8443` REST-only core + opt-in Semaphore REST playbooks. |
| **`mcp-proxmox-rest`** | `ADR-0003` | **Multi-Tenant OIDC JWKS Authentication with DNS Pinning & Fail-Closed Offline Boundary** — Persistent `OidcJwksVerifier`, pre-fetch JWT validation, DNS-pinned `undici` fetch (`256 KiB` cap), `30s` cooldown / `15m` `stale-if-error`, and `ROLE_MAX_SCOPES` ceilings. |
| **`mcp-proxmox-rest`** | `ADR-0004` | **Real-World PVE/PBS Live Collectors, Sanitized Capture Parity & Strict Replay** — `46` endpoints centralized in `collectorEndpoints.ts` and contract-verified against official PVE/PBS `apidoc.js` schemas. |
| **`mcp-proxmox-rest`** | `ADR-0005` | **Official Proxmox Docs & NVD External Egress Allowlist** — Strict HTTPS `:443` origin/path allowlist (`safeExternalFetch`), zero-`eval` parser, and `PROXMOX_NVD_ENABLED=false` default (zero unsolicited Internet egress). |
| **`mcp-proxmox-rest`** | `ADR-0006` | **100% Local Non-Root Docker Publishing (Superseding CI Release Workflows)** — Local `scripts/publicar-mcp.sh` with mounted `0600` secret files (no `source .env`), superseding `.github/workflows/release.yml` while keeping CI read-only. |
| **`mcp-proxmox-rest`** | `ADR-0007` | **Safe Mode v2: Server-Side `PlanStore`, Out-of-Band Approval & Real MCP Elicitation** — Bounded server-side `PlanStore` (`plan_id`-only), `stderr` 128-bit Base32 code or MCP SDK `elicitInput`, signed `guest`, stdio triple-lock (`PROXMOX_STDIO_SCOPES`), and non-destructive `UPID_TIMEOUT`. |
| **`mcp-proxmox-rest`** | `ADR-0008` | **3-Shard Critical-Module Stryker Scope, 4-Layer Real-World Pyramid & TCP Chaos Proxy** — 3-shard (`security`, `proxmox`, `mcp-runtime`) **`30`-module** `MSI >= 80%` per-file scope (`vitest.stryker.config.ts` `singleThread` + `scripts/verificar-stryker-por-archivo.mjs` + CI incremental cache), unmodified production `docker-compose.yml` + multi-protocol TLS 1.3 E2E + BDD (`./scripts/qa.sh e2e`), real TCP fault-injection proxy, and 4-job parallel Docker CI (`qa`/`e2e`/sharded `mutation`). |
| **`mcp-proxmox-rest`** | `ADR-0009` | **Curated LXC/VM Guest Provisioning & LXC Template Cloning Over Official Proxmox REST API** — Adds `proxmox_provision_guest` (`PVEAPIToken`, Safe Mode v2 + `PlanStore`, official Ubuntu 26.04 templates/cloud images or curated LXC `template_vmid` cloning inheriting `nesting=1,keyctl=1` + baked SSH keys, optional grow-only `rootfs` resize, HMAC-signed `swap_mb`/`nameserver`/`onboot`/`description`, post-create PBS check) replacing `bpg/proxmox`. |
| **`mcp-mikrotik-rest`** | `ADR-0001` | **RouterOS v7 REST-Only Zero-SSH Architecture** — Native `/rest/*` HTTPS client with TLS TOFU pinning and zero SSH/Telnet. |
| **`mcp-mikrotik-rest`** | `ADR-0002` | **Deterministic Safe Mode 60s via Router-Clock Scheduler Rollback** — Automatic `/system/scheduler` LIFO rollback anchored to `/rest/system/clock`. |
| **`mcp-mikrotik-rest`** | `ADR-0003` | **Dual-Mode Configuration Diff (Read-Only REST Snapshot Default + Gated Export File)** — Zero-write REST snapshot drift default with explicit opt-in file export diff. |

---

## 5. Living Ecosystem Roadmap Snapshot

| Repository / Track | Current Status | Next Planned Milestones |
| :--- | :--- | :--- |
| **`qa-11x-ecosystem`** | **`23 / 24` steps complete** (`Waves 1–3`, `Wave 5`, `Wave 5.5` graduated; `Wave 4` `3/4` offline steps complete) | **Wave 4 Step 13 (`4.1`):** Opt-in live public A/B agentic benchmark study (`16` anti-cheat tasks = `8` core + `8` extended, `runs=5`) across `qa-11x-lab` → `qa-11x-bench` → `qa-11x-website`. |
| **`qa-11x-lab`** | **`28` ground-truth scenarios** (`01..25` immutable + `26..28`) + `18` OCI contracts + hardened `9`-stage E2E (`N-1 -> N` + DR) + `4` opt-in profiles + `4`-scenario self-lab + anti-cheat benchmark (`16` tasks, `cheat_rate`, native `gemini` runner, `B=10000`, `PCG32`, McNemar/Holm-Bonferroni, Inspect AI JSONL) | **Active:** Ready for opt-in multi-model A/B studies (`claude`, `codex`, `gemini`, `custom`). |
| **`ops-11x-ecosystem`** | **Waves 0–4 graduated** (`17` live repos, `scripts/pre_release_guard.py` `G1–G5` + `LIC-ISO`, chained offline federation E2E, `8/8` Ops/CLI labs `85/85` offline scenarios, FINOS CALM `8/8/5`, `4`-scenario lab) | **Active:** Maintain cross-family release gate & zero-coupling contracts across all `17` live repositories. |
| **`ops-11x`** | **GA** (multi-arch `linux/amd64` + `linux/arm64` `sinfallas/base-ops-11x`, `13` binaries, `9` MCP tools, `contracts/v2.1.0-freeze.json`, `ops-11x-lab` `8/8`, Launchpad PPA Waves 3–4 hardened) | **Backlog:** Future contract additions require a new approved EARS specification. |
| **`mcp-mikrotik-rest`** | **GA** (`30` tools, `9` `modern_v7` domains, IPv6 CIS parity, native RouterOS REST `mTLS`, OIDC/JWKS, `mikrotik_plan_maintenance_waves`, guided `group_by` + `summary_only`, `38` CHR scenarios, `mcp-mikrotik-lab` `8/8`) | **Backlog:** Maintenance waves, native mTLS, and guided query grouping shipped; future additions require a new approved EARS specification. |
| **`mcp-proxmox-rest`** | **GA** (`30` tools incl. `proxmox_provision_guest` & `proxmox_export_guest_blueprint`, PDM 1.0 GA RO federation, `PlanStore` v3, ADRs `0001..0009`, 4-layer real-world pyramid + 3-shard Stryker `30` modules, FINOS CALM `13/12/3`, `mcp-proxmox-lab` `9/9` + opt-in `live`) | **Backlog:** PDM 1.0 GA federation and deterministic guest blueprints/tombstones completed; future additions require a new approved EARS specification. |
| **`mcp-nginx-proxy-manager`** | **GA** (`40` tools incl. `npm_batch_fleet_audit`, SSRF-pinned OIDC/JWKS, Hybrid Safe Mode, `mcp-nginx-proxy-manager-lab` `6/6`) | **Backlog:** Standalone lab & batch fleet audit completed; future additions require a new approved EARS specification. |
| **`mcp-dockerhub-rest`** | **GA** (`37` tools incl. `hub_diff_sbom_attestations` & opt-in OCI v1.1 multi-registry allowlist, `mcp-dockerhub-lab` `7/7`) | **Backlog:** SBOM attestation diff & opt-in multi-registry shipped; future additions require a new approved EARS specification. |

---

## 6. External Distribution Catalogs & Community Resources (`RESOURCES.md`)

In addition to npmjs, PyPI, Docker Hub, Launchpad PPA, and the Official MCP Registry (`registry.modelcontextprotocol.io`), QA-11X publishes canonical descriptors for external AI agent ecosystems:

- **QASkills.sh:** `catalogs/qaskills-pack.json`
- **SkillsLLM.com:** `catalogs/skillsllm-manifest.json`
- **AgenticSkills.io:** `catalogs/agenticskills-submission.md`
- **Native IDE Plugin & Extension Manifests (`6`):** `.claude-plugin/`, `.antigravity-plugin/`, `.cursor-plugin/`, `.codex-plugin/`, `.devin-plugin/`, `.hermes-plugin/`, plus `gemini-extension.json` for Google Gemini CLI.

---

Related guides: [Ecosystem Map & Easy Install](ecosystem-map-and-setup.md) · [Local Sovereignty](local-sovereignty.md) · [QA-11X Security & STIG](../qa-11x/security.md) · [AI Agent Playbook](../mcp/agent-playbook.md).

# Modular Skills Index (`18` Total: `15` QA-11X + `3` Companion Skills)

QA-11X installs **15 modular progressive-disclosure skills** globally into your IDE (`npx -y @sinfallas/mcp-qa-11x@latest install-skill`), keeping zero duplicated copies inside consumer repositories (**Pure Thin-Repo**). Three companion skills ship inside their respective standalone repositories: **`ops-11x-architect`** (`ops-11x`), **Proxmox MCP** (`assets/SKILL.md`), and **MikroTik MCP** (`mikrotik://skill/noc-operator`).

---

## The 15 QA-11X Modular Skills

| # | Skill Slug | Primary Role | Trigger Domain |
| :-: | :--- | :--- | :--- |
| 1 | [`qa-11x-architect`](qa-11x-architect.md) | Master QA-11X Orchestrator (`19` refs) | Initializing/auditing repos, 3-path routing, pre-commit certification |
| 2 | [`qa-11x-docker-certifier`](qa-11x-docker-certifier.md) | Rule Zero Ephemeral Docker Certifier | Running linters, tests, mutation, E2E, rootless `kcov`, cleanups |
| 3 | [`docker-trivy-keydb-hardening`](docker-trivy-keydb-hardening.md) | Container & KeyDB Security Hardening | Dockerfiles, Compose, Trivy IaC/CVE, KeyDB ACLs, OpenVEX |
| 4 | [`graphify-ast-navigator`](graphify-ast-navigator.md) | AST Knowledge Graph Navigator | Code Q&A, caller/callee tracing, blast radius, layer boundaries |
| 5 | [`refactoring-ui`](refactoring-ui.md) | Frontend Design & WCAG 2.1/2.2 AA | Visual hierarchy, spacing/color tokens, anti-fixed-footer, dark mode |
| 6 | [`qa-11x-devsecops-hardener`](qa-11x-devsecops-hardener.md) | Security-by-Design Hardener | PG17 RLS, auth/MFA, AES-256-GCM vaults, WORM logs, SARIF |
| 7 | [`qa-11x-systematic-debugging`](qa-11x-systematic-debugging.md) | 4-Phase Root-Cause Debugger | Bug fixes, flaky tests, Docker CrashLoop, `BREAKER-42` recovery |
| 8 | [`qa-11x-screenplay-builder`](qa-11x-screenplay-builder.md) | Acceptance & E2E Screenplay Architect | Playwright, WebdriverIO/Appium, multi-role RBAC & multi-tenant E2E |
| 9 | [`qa-11x-llm-evaluator`](qa-11x-llm-evaluator.md) | AI, RAG & Agent Trajectory Evaluator | Prompts, RAG citations, MCP agents, DeepEval & Promptfoo red-team |
| 10 | [`qa-11x-vibe-rescue`](qa-11x-vibe-rescue.md) | 5-Stage Prototype Rescue Hardener | Productionizing Bolt.new, Lovable, v0, Replit prototypes safely |
| 11 | [`tactical-patterns-11x`](tactical-patterns-11x.md) | JIT Refactoring & Concurrency Patterns | `CC <= 5`, `max-params`, offline ports, outbox, atomic idempotency |
| 12 | [`qa-11x-reverse-specs`](qa-11x-reverse-specs.md) | Zero-Footprint Multi-Repo Reverse Specs | Documenting sibling API/web/mobile repos read-only without vuln audits |
| 13 | [`qa-11x-spec-driven`](qa-11x-spec-driven.md) | SDD / EARS Lifecycle (`author`/`verify`/`backfill`) | Approved `REQ-NNN` specs, conformance audits, JIT legacy drafts |
| 14 | [`qa-11x-convergence-loop`](qa-11x-convergence-loop.md) | Sequential Convergence Audit & Anti-Ping-Pong Engine | Full-repo 8-axis forensic audits, Phase 0 triad, 4-layer cycle guard (`rc=42`) |
| 15 | [`qa-11x-curia`](qa-11x-curia.md) | Multi-Perspective Advisory Panel & IRV Tie-Breaker | Isolated 3/5-seat subagent panel, blind dockets, `curia-arbiter`, `DRAFT`-only specs |

---

## Companion Skills (`3` Standalone Ecosystem Skills)

- **`ops-11x-architect` ([`tecno-consultores/ops-11x`](../../ops-11x/index.md), `skills/ops-11x-architect/SKILL.md`):** Routes the **5 Constitutional Laws**, all **9/9 frozen MCP tools** (`@sinfallas/mcp-ops-11x`), Launchpad `.deb` payloads, 3-layer GitLab/GitHub Actions CD boundaries, Greenmask, `observability-lite`, K8s Helm (`restricted`), Ollama+Bifrost AI Gateway, and the frozen `qa-11x` contract bridge.
- **Proxmox MCP SRE Skill ([`@sinfallas/mcp-proxmox-rest`](../../proxmox-mcp/index.md), `assets/SKILL.md`, `< 20 KB`):** Installed via `mcp-proxmox-rest install-skill`; guides zero-SSH PVE 8/9 + PBS 3/4 + read-only PDM 1.0 GA (`:8443`) diagnostics (`30` tools incl. `proxmox_export_guest_blueprint`), `30`-directive CIS audits, triple-lock Safe Mode mutations, VMware→Proxmox readiness, and Semaphore REST dry-run-first orchestration.
- **MikroTik MCP NOC Skill ([`@sinfallas/mcp-mikrotik-rest`](../../mikrotik-mcp/index.md), `mikrotik://skill/noc-operator`, `< 20 KB`):** Installed via `mcp-mikrotik-rest install-skill`; guides zero-SSH RouterOS v7.13+ fleet triage (`30` tools, `5` profiles, guided `group_by` + `summary_only`, mTLS + OIDC/JWKS), `36`-directive CIS audits, multi-step Safe Mode 60s (`9` typed blueprints), and local SARIF 2.1.0 / RoSGrid Bundle exports.

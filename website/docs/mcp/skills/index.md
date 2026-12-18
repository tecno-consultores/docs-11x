# Modular Skills Index (13 QA-11X + `ops-11x-architect`)

QA-11X installs **13 modular progressive-disclosure skills** globally into your IDE (`npx -y @sinfallas/mcp-qa-11x@latest install-skill`), keeping zero duplicated copies inside consumer repositories (**Pure Thin-Repo**). Ops-11X ships its dedicated sibling orchestrator skill **`ops-11x-architect`** (`skills/ops-11x-architect/SKILL.md`).

---

## The 13 QA-11X Modular Skills

| # | Skill Slug | Primary Role | Trigger Domain |
| :-: | :--- | :--- | :--- |
| 1 | [`qa-11x-architect`](qa-11x-architect.md) | Master QA-11X Orchestrator (`18` refs) | Initializing/auditing repos, 3-path routing, pre-commit certification |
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

---

## Companion Ops Skill: `ops-11x-architect`

Distributed inside [`tecno-consultores/ops-11x`](../../ops-11x/index.md) (`skills/ops-11x-architect/SKILL.md`), `ops-11x-architect` routes the **5 Constitutional Laws**, all **8/8 frozen MCP tools** (`@sinfallas/mcp-ops-11x`), Launchpad `.deb` payloads, 3-layer GitLab boundaries, Greenmask, `observability-lite`, K8s Helm (`restricted`), Ollama+Bifrost AI Gateway, and the frozen `qa-11x` contract bridge.

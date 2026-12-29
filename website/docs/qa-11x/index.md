# QA-11X Overview

**Standard QA-11X** (MIT Open Source) is a deterministic, polyglot software quality, security-by-design, and AI coding agent governance standard engineered by Tecno Consultores. Its core engine is distributed via [`@sinfallas/mcp-qa-11x`](https://www.npmjs.com/package/@sinfallas/mcp-qa-11x) (`347` SHA-256 verified blueprint artifacts, `20` MCP tools, `13` resources, `14` CLI subcommands, `15` modular skills, `6` Companion MCP categories incl. `persistent_memory` / `engram`, and `16` hydratable stacks) and verified by the standardized offline laboratory contract **`QA-LAB-11X-STD`** (`45` offline scenarios across 9 repositories alongside `28` standalone scenarios in [`qa-11x-lab`](repos/qa-11x-lab.md)).

---

## Rule Zero: Total Ephemeral Docker Isolation

Every linter, typechecker, unit test, migration check, mutation suite, SAST scanner, and E2E test runs inside **serialized, non-root, ephemeral Docker containers** ([`sinfallas/*`](docker-images.md) pinned by `@sha256:` digest):

- Zero direct host execution (`pip`, `uv`, `pytest`, `pnpm`, `vitest`, `cargo`, `go test` on host are forbidden).
- Hardened container defaults: `-u "$(id -u):$(id -g)"`, `HOME=/tmp`, `--rm --restart=no`, `--cap-drop=ALL`, `--security-opt=no-new-privileges:true`, `--network none` offline (`QA_OFFLINE=1`), and `QA_MAX_CONCURRENT_CONTAINERS=1` to eliminate OOM/thermal thrashing and Linux `veth*` storms.
- Zero live production credentials and zero autonomous `git push` (`QA-GIT-GATE-01`).

---

## The 10 Non-Negotiable Executive Laws

1. **Rule Zero:** Ephemeral serialized non-root Docker execution (`--network none` offline), delegating live browser/SAST exploration only to active Companion MCPs.
2. **Coverage & Strict Types:** `>= 95%` line/branch and diff coverage (`QA-COV-01`), strict compiler/typecheck flags (`mypy --strict`, `TreatWarningsAsErrors`, `dart analyze --fatal-infos --fatal-warnings`, `clippy -D warnings`), `CC <= 5`, and `MSI >= 80%` (`QA-STRYKER-CFG-01`).
3. **Hermetic Units vs. Live DB:** Mocks (`MockDbSession`, `AsyncMock`, HTTP stubs) are strictly confined to `.unit.*` tests — never integration or Anti-Silo tests.
4. **Anti-JSDOM, SSR & Dual Refresh:** Ban `position: fixed` floating footers (`UI-11X-01`), unguarded SSR browser globals (`QA-SSR-HYDRATION-01`), and unpinned Playwright images (`QA-PLAYWRIGHT-PIN-01`); pair WebSocket/polling with manual `[ 🔄 Refresh ]` (`?refresh=true`).
5. **Surgical Merge & Pure Thin-Repo:** Merge `.example` templates safely without overwriting app code; maintain zero duplicated local copies of global skills/rules (`reconcile-agents`).
6. **Proportional BDD, Zero Orphans & `QA-TEST-SYNC-01`:** Dynamic `Idempotency-Key` UUIDs (`QA-KARATE-IDEMP`); zero orphan UI components or API routes; co-evolve unit, integration, BATS, and Karate suites on every change.
7. **22 DISA STIG V6R5 & OWASP ASVS 5.0 Controls (48 Static Rules):** Enforce PostgreSQL 17 RLS (`NOBYPASSRLS` + `after_begin` + `security_invoker`), WORM audit chains, AES-256-GCM vaults, anti-SSRF, `NFKC` + Unicode/MCP smuggling (`SEC-17`), fail-closed HTTP `401`/`403` & timeout fallbacks (`SEC-FAIL-CLOSED-HTTP`), OSHP, Argon2id/Passkeys L3, CycloneDX + OpenVEX, SHA-40 + `zizmor` CI (`SEC-CI-*`), RSC DAL (`SEC-RSC-01`), MASVS v2.1 (`SEC-MOB-01`), KeyDB WS PubSub (`SEC-WS-PUBSUB-01`), logical CSS i18n/RTL (`QA-UI-I18N-01`), `<= 90d` inline waivers (`QA-IGNORE-EXPIRED`), and `QA-IGNORE-FORBIDDEN`.
8. **RED Pre-Chaos Telemetry:** Expose `/metrics` (`trace_id`) and OpenTelemetry spans before running load (`k6`) or zero-socket chaos (`socketless_chaos_proxy.py`, `0` `/var/run/docker.sock`) profiles.
9. **Trimodal Fixtures, Mock Parity & 3-Phase Clock:** Verify Virgin, Nominal, and Degraded states across 3 clock phases (`t < starts_at`, `starts_at <= t <= ends_at`, `t > ends_at`), anchor external OS/API/hardware mocks to sanitized real captures (`QA-MOCK-PARITY-01` — preserving distinct telemetry fields such as Linux `MemAvailable`/`memory.available` vs. `MemFree`/`memory.free` vs. `used`, degraded/unsupported backend capability paths such as `dir`/`raw` storage without snapshots, and fail-closed `401`/`403` & timeout assertions under `SEC-FAIL-CLOSED-HTTP`), enforce `100755` executable scripts (`QA-GIT-MODE-01`), and run Graphify AST blast-radius before edits + refresh after.
10. **Closure, Fresh Evidence & `QA-GIT-GATE-01`:** Require fresh Docker output before reporting PASS, keep `ACTIVE_TASK.md <= 40` lines, run `certify_11x_gate` + `clean_workspace_11x(dry_run=false)`, commit locally only, and log escapes via `propose_skill_evolution_pr`.

---

## 3 Progressive Adoption Tiers (`.qa-11x.json` v3)

| Tier | Target Audience | Mandatory Gates |
| :--- | :--- | :--- |
| **`starter`** | Day-1 brownfield onboarding (30s) | Zero secrets, Rule Zero Docker, `.qa-11x.json` v3, `AGENTS.md` Thin-Repo connector, `DOCS_ONLY` path. |
| **`standard`** *(default)* | Daily production teams | Everything in `starter` + `>= 95%` coverage, strict types, `CC <= 5`, Graphify AST blast-radius sharding (40–60% CI savings), `QA-UI-ANTI-001..005`, Lefthook + PR CI. |
| **`enterprise`** | Regulated & multi-tenant systems | Full 14-layer `FULL_11X` pyramid (`L01`–`L14` incl. Property/Stateful/Metamorphic/Fuzz + `MG-05`/`MG-06`), blocking FINOS CALM (`7` controls), EARS `REQ-NNN` specs (`requireFeatureSpecs: true`), PG17 RLS + WORM, STIG V6R5 / ASVS 5.0, 3-phase clock, Pact + k6, AI Evals, and Release Gate. |

### 3 Proportional Execution Paths

- **`DOCS_ONLY`:** Human Markdown docs (`*.md`, `docs/`) — `0` Docker QA/AST runs -> sync `CHANGELOG.md` -> `certify_11x_gate` -> local commit.
- **`MICRO_CHANGE`:** `<= 3` files, `< 5` AST callers, `0` routes/ORM changes — 3-line plan -> `inspect_ast_blast_radius` -> `QA-TEST-SYNC-01` + `run_ephemeral_qa` -> AST refresh -> `certify_11x_gate` -> `clean_workspace_11x` -> local commit.
- **`FULL_11X`:** `> 3` files, new API/UI/ORM/security, `MED`/`HIGH` blast radius — `/plan` -> approved EARS spec (`qa-11x-spec-driven`) -> `session_flight_recorder` -> full pyramid -> `verify_spec_conformance.py` -> AST refresh -> `certify_11x_gate` -> cleanup -> local commit.

Next: [Quick Start](quickstart.md) · [14-Layer Architecture & Pyramid](architecture-pyramid.md) · [Secure Coding & Best Practices](secure-coding-and-best-practices.md) · [Docker Images Catalog](docker-images.md) · [Docker Troubleshooting](docker-troubleshooting.md) · [10 QA-11X Repositories](repos/qa-11x-ecosystem.md).

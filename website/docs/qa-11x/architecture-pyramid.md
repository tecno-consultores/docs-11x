# 13-Layer Architecture & Quality Pyramid

QA-11X replaces ad-hoc test suites with a **13-layer verification pyramid** plus **4 transversal meta-gates**, engineered to prevent silent regressions, false-green mocks, and spec drift across all 16 stacks. For the exact tool mapping across all 18 matrix environments and a detailed explanation of each of the 14 testing categories, see [Testing Tools Matrix (18 Environments)](blueprints.md#3-testing-tools-matrix-18-environments) and [Detailed Guide to the 14 Testing Categories](blueprints.md#4-detailed-guide-to-the-14-testing-categories).

---

## The 13-Layer Quality Pyramid

| Layer | Name | Primary Tools / Controls | Blocking Bar |
| :---: | :--- | :--- | :--- |
| **L01** | Static Analysis, Secrets & SBOM | `ruff`, `eslint`, `shellcheck`, `clippy`, `golangci-lint`, `detekt`/`ktlint`, `tflint`/`conftest`, OpenGrep (`42` rules incl. HCL), `SEC-03` (HCL & Kotlin SQL templates), CycloneDX SBOM, Trivy | `0` lint errors, `0` secrets, `0` Trivy HIGH/CRITICAL |
| **L02** | Strict Types & Complexity | `mypy --strict`, `tsc --noEmit`, `astro check`, `PHPStan max`, Kotlin `-Werror`/`allWarningsAsErrors`, HCL `validate`, `Radon`, `SonarJS`, `cyclop`, `detekt.yml.example` | `0` type errors, `CC <= 5`, `MI >= A`, `max-params <= 4` |
| **L03** | Hermetic Unit Tests | `pytest`, `vitest`, `pest`, `xUnit`/bUnit (`.razor`), `JUnit 5`/`Kotest` (`*Spec.kt`), `.astro`, `go test -race`, `tofu`/`terraform test`, `bats + kcov` | `>= 95.0%` line, branch, and diff coverage (`QA-COV-01`) |
| **L04** | Live DB & ORM Parity | Disposable `postgres:17-alpine`, Alembic/EF/Flyway/SQLx/Prisma/Drizzle/TypeORM/JetBrains Exposed, Squawk PG17 (Gate 7) | Live `FORCE RLS`, WORM `seq_num`, zero unsafe locks |
| **L05** | Contracts & API Fuzzing | Pact V4, Schemathesis OpenAPI fuzzing, bidirectional route parity | `0` schema mismatches, `0` orphan endpoints |
| **L06** | Black-Box API BDD | Karate Labs API (`sinfallas/karatelabs`) or proportional JVM-free runners | Dynamic UUID `Idempotency-Key` (`QA-KARATE-IDEMP`) |
| **L07** | Black-Box UI / HTTP / SSG | Karate Labs UI, OWASP OSHP, Dual Refresh (`?refresh=true`), or **L07 SPA Equivalence** (Playwright Screenplay multi-role + 3 viewports `375/768/1440px` + `@axe-core/playwright` + LHCI for Vue/React SPAs) | `0` broken HTTP/cache/header or SPA behavioral contracts |
| **L08** | Mutation Testing | `mutmut`, `Stryker`, `Infection`, `Stryker.NET`, `PITest`, `gremlins`, `cargo-mutants` | **`MSI >= 80%`** (incremental AST-scoped via M46; `< 30%` production files mutated emits `PARTIAL` scope warning across Stryker & Mutmut v2/v3) |
| **L09** | Real-Browser E2E & A11y | Playwright Screenplay (pinned Noble Chromium), `@axe-core/playwright`, Lighthouse CI | `0` WCAG 2.1/2.2 AA violations, Perf `>= 90`, `CLS = 0` |
| **L10** | Load & Concurrency | `grafana/k6`, Locust, Artillery | p95/p99 latency & concurrency lock thresholds |
| **L11** | Dynamic DAST | `zaproxy/zap-stable`, OSHP headers, Fail-Secure init | `0` high/critical dynamic findings |
| **L12** | Chaos & Pre-Chaos RED | `gaiaadm/pumba` or socketless Chaos Proxy (isolated compose) + Prometheus `/metrics` (`trace_id`) | Recovery under fault injection with RED telemetry |
| **L13** | Trimodal, Mock Parity & 3-Phase Clock | Virgin / Nominal / Degraded fixtures, real OS/API telemetry (`MemAvailable`/`memory.available` vs. `MemFree`/`memory.free` vs. `used`) & degraded capability-matrix mock parity (`QA-MOCK-PARITY-01`, e.g., `dir`/`raw` storage lacking snapshots), fail-closed HTTP `401`/`403` & `UPID_TIMEOUT`/timeout reactive fallbacks (`SEC-FAIL-CLOSED-HTTP`), and Pending / Active / Expired clock phases | `0` state-blindness defects + 11 UAT Anti-Silo rules |

### 4 Transversal Meta-Gates
1. **Graphify AST + FINOS CALM + 13+1-Check Certification Gate:** Pre-edit impact analysis, topological boundaries (`.agents/boundaries.json`), FINOS CALM `7` mandatory controls, and signed `pr_verdict_attestation.json` (`generate_pr_verdict.py`).
2. **Dual-Mode AI Evals & `promptGuard`:** Mode 1 `$0` offline CI contracts + Mode 2 live DeepEval (`Hallucination <= 0.05`, `Faithfulness >= 0.90`) & Promptfoo OWASP LLM Top 10.
3. **5-Stage Vibe-Rescue:** Prototype-to-enterprise hardening (`VIBE-SEC-001`..`VIBE-QA-005`) without breaking existing UX.
4. **Enterprise TMS & Release Gate:** Zero-infra Jira/Zephyr/Xray/GitHub traceability sync and `GO`/`NO_GO` release evaluation (`exit 30` on `NO_GO`).

---

## Standardized Offline Laboratory (`QA-LAB-11X-STD`, `schema_version: "1.0.0"`)

**`QA-LAB-11X-STD`** freezes a uniform, zero-network self-verification laboratory across all `9` QA-11X repositories (`45` scenarios total, preserving `qa-11x-lab/scenarios/01..25`):

- **Standard Layout:** `tests/lab/scenarios/NN-*/expected-findings.json` covering **Virgin**, **Nominal**, **Degraded**, and adversarial **Trap** fixtures executed via `tests/lab/run-lab.{py,mjs}` (`make qa-lab`).
- **Contract Guarantees:** Supports `--scenario` and token-budgeted `--json` (`<= 2 KB` PASS), enforces `forbid_silent_skip: true`, verifies `zero_footprint_sha256: true` (worktree byte-identical before and after execution), and materializes `graph.fixture.json` strictly under `/tmp` so lab fixtures never pollute production AST graphs or security scans.

---

## Spec-Driven Development (SDD / EARS)

For `FULL_11X` changes, the [`qa-11x-spec-driven`](../mcp/skills/qa-11x-spec-driven.md) lifecycle eliminates silent requirement drift:

1. **Author (`FORWARD`):** Draft a feature spec under `<specsDir>/<slug>.spec.md` with immutable `REQ-NNN` IDs in **EARS syntax** (`Ubiquitous`, `Event-driven`, `State-driven`, `Optional`, and mandatory `Unwanted: IF ... THEN`), measurable numeric thresholds, and explicit `Out of Scope` (Anti-YAGNI).
2. **Human Approval (`DRAFT -> APPROVED`):** Obtain explicit operator approval before writing production code, and anchor `spec_path` in `session_flight_recorder`.
3. **Mechanical Verification (`verify_spec_conformance.py`):** Every `MUST` row in the Conformance Matrix requires `Status: PASS`, a real workspace `file:L<line>` implementation pointer, and a real test file pointer literally containing the `REQ-NNN` token.
4. **JIT Backfill (`BACKFILL_AS_BUILT`):** Legacy modules are documented Just-In-Time strictly as `Status: DRAFT` (never auto-approved) until human review.

---

## 11 UAT Anti-Blindness Invariants

To stop tests from passing locally while failing in production:
1. **Unmocked Cross-Module Propagation:** Mutate Module A and query Consumer Module B against a live DB without mocks.
2. **3-Phase Temporal Lifecycle:** Assert Pending (`t < starts_at`), Active (`starts_at <= t <= ends_at`), and Expired/Reverted (`t > ends_at` + audit).
3. **Audit Args, `JSONB`/`Decimal` & Human Identities:** Assert `write_audit_log` arguments; serialize `Decimal` safely without `default=str`; ban raw UUID v4 in human display fields (`UI-11X-02`).
4. **Dual Auto + Manual Refresh:** Pair `setInterval` (`clearInterval`) / WebSocket with explicit manual refresh (`?refresh=true`).
5. **Heavy-Transfer Timeouts & Batch Status:** Require `timeout >= 180s` + 0-byte purge; assert per-item `results[].status` on `200 OK` batches.
6. **Zero Hardcoded Pass:** Unverified checks must emit `SKIPPED` / `detected: false`.
7. **Post-Import `Settings` Sync (`QA-SMOKE-01`) & Prod Secrets (`SEC-15`):** Mutate env + settings object cleanly in `finally` with ephemeral `>= 32B` keys.
8. **Pre-Auth Challenge Continuity (`SEC-16`):** Certify `login -> mfa/enroll|verify` in one unmocked KeyDB test (`>= 128-bit` `challenge_id`, atomic `GETDEL`/Lua, `TTL <= 300s`).
9. **Unmocked Orchestrator Boot & Healthcheck (`QA-HEALTH-01`):** Boot real entrypoints under prod settings without mocking `OPTIONAL_WORKERS`.
10. **CLI + MCP `TTY` Anti-Hang (`QA-CLI-TTY-01`):** Bare dual CLI/MCP runs on interactive TTY without `--stdio` print help and exit `0` within `<= 5s`.
11. **SDK Transport & Lockfile Smoke (`QA-CONTRACT-SDK-01`, `QA-DOCKER-LOCK-01`):** Drive MCP/ACP over real `InMemoryTransport` and install container deps strictly from frozen lockfiles + post-build smoke tests.

---

## C4 Ecosystem Architecture (`ARCHITECTURE_C4.md`)

QA-11X models its hybrid Human + AI execution boundary across three C4 architectural views:

1. **Level 1 — System Context:** Developers and **28 AI coding agents** interact with consumer repositories strictly through `@sinfallas/mcp-qa-11x` (`stdio`) and local `Lefthook` gates; cloud CI (GitHub Actions / `qa-11x-ci-adapters`) remains strictly read-only verification (`QA-GIT-GATE-01`), while humans retain sole authority over `git push` and production releases.
2. **Level 2 — Container & MCP Ecosystem:** Separates the host IDE/MCP control layer (`promptGuard`, `TaskStateGuard`, `session_flight_recorder`) from serialized, disposable non-root `sinfallas/*` containers (`--network none`) and isolated L04/L11/L12 sidecars (`postgres:17-alpine`, `eqalpha/keydb`, `OWASP ZAP`, `Pumba`).
3. **Level 3 — Component Execution Flow:** Maps every mutating task through `inspect_project_config` → `inspect_ast_blast_radius` (Graphify AST + `.agents/boundaries.json`) → `run_ephemeral_qa` (FIFO lock, thermal `< 85°C` / RAM `>= 12%`) → `certify_11x_gate` (`pr_verdict_attestation.json` SHA-256) → `clean_workspace_11x`.

For the 14 engineering philosophy pillars, 22 secure coding patterns, and Rule Zero container troubleshooting, see [Secure Coding & Best Practices](secure-coding-and-best-practices.md) and [Docker Troubleshooting](docker-troubleshooting.md).

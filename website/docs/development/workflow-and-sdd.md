# Development Lifecycle, SDD/EARS & Git Sovereignty

This guide defines the **day-to-day engineering workflow** for human contributors and AI coding agents modifying any repository in the 11X Family — from initial orientation through spec authoring, parallel worktrees, Rule Zero verification, and certified local commits.

---

## 1. End-to-End 4-Step Multi-Repo Development Loop

Every non-trivial change across the ecosystem follows this deterministic loop:

1. **Orient Read-Only First:**
   - Read the target repository's `AGENTS.md` (`<= 8 KB`), `llms.txt` (`<= 4 KB`), and `.qa-11x.json`.
   - For multi-repo tasks, read the owning Control Plane's `ROADMAP.md` and `CONTRACTS.md` (`qa-11x-ecosystem` or `ops-11x-ecosystem`) to verify active wave order, frozen schemas, and SPDX license boundaries.
   - Inspect live Git state via `mygit context --recent 5 --with-diff-stat --json` and query `inspect_ast_blast_radius` before editing code.
2. **Spec Before Code (SDD / EARS):**
   - For `FULL_11X` work, author an EARS specification (`REQ-NNN`), obtain explicit operator approval (`DRAFT -> APPROVED`), and anchor `spec_path` in `session_flight_recorder`.
3. **Implement & Certify Inside the Target Repo:**
   - Co-evolve code, unit/integration/mutation/BDD tests (`QA-TEST-SYNC-01`), embedded `tests/lab/` scenarios, and the external Ground-Truth Lab (`*-lab`).
   - Execute all linters, typecheckers, tests, Trivy scans, CALM validation, and `certify_11x_gate` inside serialized non-root Docker (`QA_MAX_CONCURRENT_CONTAINERS=1`, `--network none`).
   - Refresh the Graphify AST graph (`./scripts/actualizar-grafos-graphify.sh`), sync `CHANGELOG.{md,es.md}` / `TESTING.{md,es.md}` / `ROADMAP.{md,es.md}`, purge L1 caches (`clean_workspace_11x`), clear `session_flight_recorder`, and create a certified local Conventional Commit (`QA-GIT-GATE-01`).
4. **Close the Loop Across Ecosystem & Docs:**
   - Update wave progress or contract freezes in `qa-11x-ecosystem` / `ops-11x-ecosystem` when a wave milestone closes.
   - If the change introduces substantive behavioral, architectural, contract, CLI/MCP, security-control, or new-repository updates, submit an evergreen proposal to `docs-11x` ([Maintaining `docs-11x`](docs-11x-maintenance.md)).

---

## 2. Proportional Execution Paths (`DOCS_ONLY` / `MICRO_CHANGE` / `FULL_11X`)

On the first mutating turn, announce `[QA-11X | Tier: <tier> | Path: <DOCS_ONLY|MICRO_CHANGE|FULL_11X>]` and execute strictly the path matching the blast radius:

| Path | Eligibility Criteria | Mandatory Verification Bar |
| :--- | :--- | :--- |
| **`DOCS_ONLY`** | Human `*.md` / `docs/**` only (never `.agents/{skills,rules,schemas}/`, code, or Docker/CI files) | `0` heavy Docker code suites (validate bilingual/roadmap parity where applicable) -> sync `CHANGELOG.{md,es.md}` -> `certify_11x_gate` -> local commit. |
| **`MICRO_CHANGE`** | `<= 3` files, `< 5` AST callers, `0` new API routes, ORM/schema, or security-boundary changes | 3-line plan -> `inspect_ast_blast_radius` -> `QA-TEST-SYNC-01` + `run_ephemeral_qa` (`lint` + `unit`) -> AST refresh -> `certify_11x_gate` -> `clean_workspace_11x` -> local commit. |
| **`FULL_11X`** | `> 3` files, new API/UI/ORM/MCP tool/security control, or `MED`/`HIGH` AST blast radius | Written plan -> `APPROVED` EARS `REQ-NNN` spec -> `session_flight_recorder` (`spec_path`) -> full pyramid + `QA-TEST-SYNC-01` + lab -> `verify_spec_conformance.py` -> AST refresh -> `certify_11x_gate` -> `clean_workspace_11x` -> local commit. |

---

## 3. Spec-Driven Development (SDD / EARS) & Living Artifacts

### Spec Locations & Authoring Rules (`qa-11x-spec-driven`)

- **Single-Repository Feature:** `<specsDir>/<slug>.spec.md` (resolved from `.qa-11x.json`).
- **Cross-Repository Feature or Contract (`2+` repos):** Stored under the owning control plane's cross-repo ecosystem specification directory (`qa-11x-ecosystem` or `ops-11x-ecosystem`).
- **EARS Requirement Syntax (`REQ-NNN`):** Every requirement uses an immutable `REQ-NNN` ID, priority (`[MUST]` / `[SHOULD]`), and one of the five EARS templates:
  - `Ubiquitous`: *THE SYSTEM SHALL ...*
  - `Event-driven`: *WHEN `<trigger>`, THE SYSTEM SHALL ...*
  - `State-driven`: *WHILE `<state>`, THE SYSTEM SHALL ...*
  - `Optional`: *WHERE `<feature>`, THE SYSTEM SHALL ...*
  - `Unwanted` *(mandatory for security & fail-closed guards)*: *IF `<undesired condition>`, THEN THE SYSTEM SHALL ...*
- **Anti-YAGNI & Mechanical Conformance:** Include an explicit `Out of Scope` section. Before closing, `verify_spec_conformance.py` verifies every `[MUST]` row in the Conformance Matrix has `Status: PASS`, a literal workspace `file:L<line>` implementation pointer (no globs), and a real test file containing the literal `REQ-NNN` token.
- **Just-In-Time Legacy Backfill (`BACKFILL_AS_BUILT`):** Undocumented legacy modules are drafted strictly with `Status: DRAFT` — never auto-approved without human review.

### Synchronized Living Governance Files

| Artifact | Purpose & Mandatory Discipline |
| :--- | :--- |
| **`CHANGELOG.{md,es.md}`** | Keep a permanent `## [Unreleased]` heading above the latest release entry (**Guard `G1`**); apply the **Hybrid `CHANGELOG.md` Contract** (`1–2` concrete lines for `MICRO_CHANGE`, structured Keep a Changelog subsections with affected files, root cause, fix, impact & verification on `FULL_11X`/convergence/vibe-rescue, zero links to `docs/QA_11X_HANDOFF.md` or `.agents/artifacts/**`, audited non-blockingly by `[CHANGELOG-DETAIL-01]`) in EN + ES parity. |
| **`ROADMAP.{md,es.md}`** | **Pattern A Living Roadmap:** tracks *only* active (`In Progress`) and planned (`Pending`) milestones; graduate completed waves into `CHANGELOG.{md,es.md}` and validate via `verify_roadmap_consistency.py --require-living-roadmap`. |
| **`TESTING.{md,es.md}`** | Keep executable Rule Zero verification commands (`make qa-lint`, `make qa-unit`, `make qa-lab`, `make certify`, and host-without-`make` Docker fallbacks) synchronized with `Makefile`. |
| **ADRs (`docs/adr/NNNN-*.md`)** | Record irreversible architectural decisions (`Context`, `Decision`, `Status`, `Consequences`) in EN + ES when introducing new subsystems, boundaries, or transports. |
| **FINOS CALM (`architecture/*.calm.json`)** | Declare architectural nodes, relationships, and all `7` mandatory security controls; validate offline via `validate_calm_architecture`. |
| **AST Graph (`graphify-out/graph.json`)** | Refresh with `./scripts/actualizar-grafos-graphify.sh` after every code edit; enforce layer boundaries in `.agents/boundaries.json`. |
| **`session_flight_recorder`** | Save atomic checkpoints (`spec_path`, `allowed_globs`, `forbidden_globs`) during `FULL_11X` work and call `clear` (`CERTIFIED_CLEAN`) right before committing. |

---

## 4. Git Workflow, Parallel Worktrees & `QA-GIT-GATE-01` (`mygit`)

All routine Git inspection, worktree isolation, and SemVer release preparation uses **`mygit`** with `--json` output (see full [`mygit` Command Reference](../mygit/reference/commands.md)):

```bash
# Compact repo context & diff inspection (read-only subagents set MYGIT_READ_ONLY=1)
mygit context --recent 5 --with-diff-stat --json
mygit diff-summary --json
mygit status-all --only-dirty --json

# Parallel worktrees for independent feature or review branches
mygit wt create feat/my-change --json
mygit wt list --json
mygit wt clean --json
```

### Parallelism vs. Rule Zero Serialization

- **Allowed in parallel:** Multiple worktrees or subagents reading code or editing **disjoint files**.
- **Strictly serialized (`1` container at a time):** Every Docker QA run (`QA_MAX_CONCURRENT_CONTAINERS=1`), build, Trivy scan, and Ground-Truth Lab execution runs through the single coordinator — never spawn parallel `docker run` processes across subagents.

### Conventional Commits, Product vs. QA-11X Separation & Human Push Boundary (`QA-GIT-GATE-01`)

1. Use concise English **Conventional Commits** (`feat(scope): ...`, `fix(scope): ...`, `docs(scope): ...`, `refactor(scope): ...`, `test(scope): ...`, `chore(scope): ...`). On `FULL_11X`, convergence, and vibe-rescue runs, include a 4-field structured body (`Why / Root cause`, `Changes`, `Impact / Breaking`, `Verified`) and separate product fixes/tests (`fix(...)`, `feat(...)`, `test(...)`) from QA-11X governance/scaffolding commits (`chore(qa-11x): ...`, `docs(handoff): ...`) so reviewers can inspect, cherry-pick, or revert product code cleanly.
2. For PR-less branch reviews in a collaborator's repository, generate the single atomic, overwriteable `docs/QA_11X_HANDOFF.md` artifact **strictly on opt-in operator request** (`convergence_loop_ctl.py render-report --write-handoff`); default runs leave zero tracked handoff files behind.
3. Never run `git push`, `mygit up`, `mygit push`, or bypass safety flags (`--allow-risky`, `--allow-protected`, `--yes`, `--force`) without **explicit human authorization** in the active session.
4. Always obtain **fresh Docker QA evidence after the final edit** and run `clean_workspace_11x(dry_run=false)` before claiming `PASS` or committing.

---

## 5. Blueprint `.example` Convention & Skill Evolution

- **Blueprints (`qa-testing-blueprints`):** Follow the 3-Category Convention documented in [Governance, Security & Licenses](../integration/governance-security-and-licenses.md#3-contributing-blueprint-example-convention-contributingmd) (Category 1 root QA infra without `.example`; Category 2 directly runnable Rule Zero suites without `.example`; Category 3 hydratable configs/samples with `.example`).
- **Consumer Rules vs. Global Skills:** Keep project-specific rules isolated in `.agents/rules/domain_<project>_rules.md`; promote universal failure modes upstream via MCP `propose_skill_evolution_pr` and prune duplicates with `npx -y @sinfallas/mcp-qa-11x@latest reconcile-agents --apply`.

Next: [Ground-Truth, Trimodal & Live Laboratories](laboratories.md) · [Pre-Release Guards & Sovereign Publishing](releases-and-publishing.md).

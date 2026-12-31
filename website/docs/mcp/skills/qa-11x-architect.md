# Skill: `qa-11x-architect`

- **Slug:** `qa-11x-architect` · **Size Budget:** `<= 12 KB` · **On-Demand References:** `20` modules (`references/01..20.md`, incl. `19-stack-iac.md` and `20-property-stateful-fuzz-determinism.md`)
- **Role:** Master QA-11X & DevSecOps routing orchestrator for `@sinfallas/mcp-qa-11x`.

## Activation Trigger
Load whenever initializing or auditing QA in a repository, merging `.example` blueprints, writing or updating unit/BDD/mutation/E2E tests, enforcing DISA STIG / OWASP ASVS controls, running ephemeral Docker QA, or certifying tasks prior to local `git commit`.

## Core Directives
- Reads `.qa-11x.json` v3 (`starter` | `standard` | `enterprise`) and opens mutating tasks with `[QA-11X | Tier: <tier> | Path: <DOCS_ONLY|MICRO_CHANGE|FULL_11X>]`.
- Routes to the 12 lazy-loaded sub-skills and 20 stack/domain references (`01`..`20.md`, incl. Layer 14 `20-property-stateful-fuzz-determinism.md`) without bloating initial prompt context.
- Enforces the [10 Executive Laws](../../qa-11x/index.md), [14-Layer Quality Pyramid](../../qa-11x/architecture-pyramid.md) (`+MG-05`/`MG-06`), 11 UAT Anti-Blindness rules, `QA-TEST-SYNC-01`, the hybrid `CHANGELOG.md` contract + 4-field structured Conventional Commits separating product vs. QA-11X scaffolding (`references/16-harness-tools-and-worktrees.md` §3 dual Human+AI branch handoff template with strictly opt-in `docs/QA_11X_HANDOFF.md`), and `QA-GIT-GATE-01` (local commit only; never auto-`git push`).
- Integrates directly with all [20 QA-11X MCP Tools](../qa-11x-tools.md).

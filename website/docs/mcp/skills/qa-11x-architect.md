# Skill: `qa-11x-architect`

- **Slug:** `qa-11x-architect` · **Size Budget:** `<= 12 KB` · **On-Demand References:** `19` modules (`references/01..19.md`, incl. `19-stack-iac.md`)
- **Role:** Master QA-11X & DevSecOps routing orchestrator for `@sinfallas/mcp-qa-11x`.

## Activation Trigger
Load whenever initializing or auditing QA in a repository, merging `.example` blueprints, writing or updating unit/BDD/mutation/E2E tests, enforcing DISA STIG / OWASP ASVS controls, running ephemeral Docker QA, or certifying tasks prior to local `git commit`.

## Core Directives
- Reads `.qa-11x.json` v3 (`starter` | `standard` | `enterprise`) and opens mutating tasks with `[QA-11X | Tier: <tier> | Path: <DOCS_ONLY|MICRO_CHANGE|FULL_11X>]`.
- Routes to the 12 lazy-loaded sub-skills and 19 stack/domain references (`01`..`19.md`) without bloating initial prompt context.
- Enforces the [10 Executive Laws](../../qa-11x/index.md), [13-Layer Quality Pyramid](../../qa-11x/architecture-pyramid.md), 11 UAT Anti-Blindness rules, `QA-TEST-SYNC-01`, and `QA-GIT-GATE-01` (local commit only; never auto-`git push`).
- Integrates directly with all [20 QA-11X MCP Tools](../qa-11x-tools.md).

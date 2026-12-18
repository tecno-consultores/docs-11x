# Skill: `qa-11x-systematic-debugging`

- **Slug:** `qa-11x-systematic-debugging` · **Role:** 4-phase root-cause debugging, regression isolation, Docker CrashLoop recovery, and `BREAKER-42` remediation.

## Activation Trigger
Load **before** applying any bug fix, test repair, flaky-test patch, Docker CrashLoop recovery, or `BREAKER-42` circuit-breaker remediation.

## The 4-Phase Protocol
1. **Reproduce & Capture Failing Evidence:** Run the exact minimal failing command inside Rule Zero Docker (`expect_red: true` for TDD `RED -> GREEN`), inspecting `.agents/.cache/qa-11x-last-failure.json` without guessing.
2. **Isolate Root Cause via AST & Data Flow:** Use `inspect_ast_blast_radius` to locate upstream callers, state mutations, or schema drift rather than patching symptoms at the leaf.
3. **Minimal Fix + Regression Lock (`QA-TEST-SYNC-01`):** Write a failing regression test proving the bug, apply the minimal root-cause fix, and verify the test flips deterministically `RED -> GREEN` across all impacted suites.
4. **CrashLoop & `BREAKER-42` Recovery:** Stop only workspace-scoped restarting containers (`docker update --restart=no <id> && docker rm -fv <id>` — never global `docker rm -f`), address all underlying gate blockers before resetting circuit-breaker state, and verify fresh full-stage PASS.

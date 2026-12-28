# Skill: `qa-11x-curia`

- **Slug:** `qa-11x-curia` · **Role:** Multi-perspective advisory panel and deterministic Instant-Runoff Voting (IRV) + single tie-breaker (`curia-arbiter`) decision engine backed by real isolated read-only subagents.

## Strict Dual Activation Modes
1. **Automatic Loop Mode:** Activated **only** inside [`qa-11x-convergence-loop`](qa-11x-convergence-loop.md) when a `DECISION_REQUIRED` ambiguity is not already settled by an `APPROVED` spec, linter/STIG rule, or reproducible PoC.
2. **Manual Advisory Mode:** Activated **only** upon explicit user request outside the loop (e.g., *"consult curia"*, *"get multiple perspectives"*); delivers the verdict and `SEC-06`-redacted `acta.md` and **waits for explicit user confirmation** before any code or file edits. Never auto-triggers during ordinary chat.

## Core Invariants & Deterministic Engine
- **Real Isolated Subagent Gate (Zero Fake Roleplay):** Requires genuine isolated read-only subagent spawning (`0` file writes, `0` Docker containers per advisor, preserving `QA_MAX_CONCURRENT_CONTAINERS=1`). Strictly forbids simulating multiple personas inside a single LLM context; returns `FALLBACK_ASK_USER` (or `DEFERRED_HUMAN` in unattended loops) when isolated subagents are unavailable or quorum `< 3`.
- **Blind Docket & Odd-Sized Panels (`3` / `5` Seats):**
  - Default `3`-seat panel: `spec-guardian`, `security-skeptic`, and `pragmatic-maintainer`.
  - High-impact `5`-seat panel adds `real-world-qa` and a bounded-catalog `domain-specialist`.
  - Evaluates neutral, stripped blind dockets (`D-01..D-k`, anonymous `OPT-A/B/...`, objective evidence) using strict JSON ballots (`rank_order`, `confidence`, `evidence_refs`, `strongest_counterargument`, optional `blocking_objection`).
- **Deterministic Engine (`.agents/scripts/curia_tally.py` & `.agents/schemas/curia-verdict.v1.schema.json`):**
  - Pure Python 3.15 stdlib (`100755`), atomic `0600` state under `.agents/.cache/curia/<session-id>/`, and `SEC-06`-redacted Markdown minutes at `.agents/artifacts/curia/<session-id>/acta.md`.
  - Subcommands: `prepare-docket`, `tally` (deterministic Instant-Runoff Voting), `record-arbiter` (single anonymized `curia-arbiter` tie-breaker on `rc=10` `TIE_BREAKER_REQUIRED`, strictly capped at `<= 1`), `render-acta`, and `export-ledger`.
- **Fail-Closed Escalation & Spec `DRAFT`-Only Invariant:**
  - Automatically escalates to `ESCALATE_TO_HUMAN` on evidence-backed security/data-loss vetoes, `>= 2` escalation votes, mean winning confidence `< 0.60`, or non-delegable human boundaries (`QA-GIT-GATE-01`, public breaking changes, dependencies/licenses).
  - **Spec `DRAFT`-Only Harmonization:** Any new spec, `BACKFILL_AS_BUILT`, `PHASE0_RATIFICATION`, or `DELTA_SPEC` stays strictly `Status: DRAFT` (`DEFERRED_HUMAN`) pending explicit human approval — harmonized in `qa-11x-convergence-loop/references/01-phase0-triad-and-curia-contract.md`.
  - Exports 1:1 `.agents/schemas/curia-decision.v1.schema.json` (`"1.0"`) envelopes ingestible directly by `convergence_loop_ctl.py record-decision --decision-file`, enforcing `rc=42` (`LOCKED_DECISION_CONFLICT`) when attempting to reopen a `LOCKED` topic without `override_poc`.

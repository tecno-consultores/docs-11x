# Skill: `qa-11x-spec-driven`

- **Slug:** `qa-11x-spec-driven` · **Role:** Spec-Driven Development (SDD / EARS) lifecycle manager (`author`, `verify`, `backfill`) preventing silent requirement drift.

## Activation Trigger
Load whenever turning chat feature requests into approved `REQ-NNN` specifications (`author`), auditing code and tests against active specs (`verify`), or drafting Just-In-Time as-built `DRAFT` specs for unspecced legacy modules (`backfill`).

## The 3 Operational Modes
1. **Mode 1 — `author` (`FORWARD`):** Disambiguates ambiguities once, drafts `<specsDir>/<slug>.spec.md` in strict **EARS syntax** (`Ubiquitous`, `Event-driven`, `State-driven`, `Optional`, mandatory `Unwanted: IF ... THEN`) with measurable numeric bounds and explicit `Out of Scope` (Anti-YAGNI), stops for human approval (`DRAFT -> APPROVED`), and registers `spec_path` in `session_flight_recorder`.
2. **Mode 2 — `verify` (Bidirectional Drift Audit):** Compares implementation and tests literally against every `REQ-NNN` (clean-context pass), populates real `file:L<line>` pointers in the Conformance Matrix where cited test files literally contain `REQ-NNN`, and passes `.agents/scripts/verify_spec_conformance.py` inside Rule Zero Docker (`0` `MUST` rows left `PENDING`/`MISSING`/`PARTIAL`/unapproved `DEVIATION`).
3. **Mode 3 — `backfill` (`BACKFILL_AS_BUILT`):** Drafts Just-In-Time specs for legacy unspecced modules strictly as `Status: DRAFT` (auto-approval is forbidden; `[INFERRED]` rules capped at `<= 20%`) pending human ratification.

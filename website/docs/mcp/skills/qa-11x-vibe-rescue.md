# Skill: `qa-11x-vibe-rescue`

- **Slug:** `qa-11x-vibe-rescue` · **Role:** 5-stage prototype-to-enterprise hardening protocol for AI-generated scaffolds without breaking existing UX.

## Activation Trigger
Load whenever rescuing, auditing, or productionizing rapid AI-generated scaffolds (Bolt.new, Lovable, v0, Replit Agent, or vibe-coded prototypes).

## The 5-Stage Rescue Protocol (`audit_vibe_prototype`)
1. **`VIBE-SEC-001` (Secrets & Auth Triage):** Strips hardcoded API keys/service-role secrets from client bundles, moves privileged operations behind authenticated backend routes, and enforces `SEC-06` redaction.
2. **`VIBE-RLS-002` (PostgreSQL 17 `FORCE RLS`):** Replaces permissive `USING (true)` policies with multi-tenant `FORCE ROW LEVEL SECURITY` using `templates/rls_hardening.sql` and `NOBYPASSRLS`.
3. **`VIBE-TYPE-003` (Strict Typing & Validation):** Eliminates `any` escapes, adds strict Zod/Pydantic DTO allowlists, and enables `mypy --strict` / `tsc --strict`.
4. **`VIBE-ARCH-004` (Boundary Extraction):** Decouples business logic and external network calls out of monolithic UI components into testable ports/services.
5. **`VIBE-QA-005` (Rule Zero Test Baseline):** Hydrates `docker-compose.qa.yml`, unit coverage `>= 95%`, and real-browser Playwright smoke tests verifying zero UX regression.

## Branch Handoff & Changelog Discipline
- Applies the **Hybrid `CHANGELOG.md` Contract** (structured Keep a Changelog subsections detailing affected files, prior symptom/root cause, fix, impact, and verification; zero links to ephemeral handoff files) and **4-field structured Conventional Commits** separating product rescue fixes/tests (`fix(...)`, `feat(...)`, `test(...)`) from QA-11X scaffolding (`chore(qa-11x): ...`).
- Emits `docs/QA_11X_HANDOFF.md` **strictly opt-in** when requested by the operator for PR-less branch reviews.

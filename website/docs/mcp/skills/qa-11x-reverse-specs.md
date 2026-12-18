# Skill: `qa-11x-reverse-specs`

- **Slug:** `qa-11x-reverse-specs` · **Role:** Zero-footprint multi-project reverse specifications, cross-project integration mapping, and AST/functional inconsistency reporting.

## Activation Trigger
Load whenever documenting sibling client repositories (API, web, mobile) inside a container workspace into an isolated analysis folder without writing to source repos or running vulnerability audits.

## Key Invariants Enforced (`analyze_ecosystem_specs`)
- **Zero-Footprint Read-Only Guarantee:** Source repositories are mounted strictly `:ro`; zero files, caches, or git artifacts are ever written inside analyzed repositories.
- **No Vulnerability Audit Overlap:** Strictly focuses on functional architecture, API contracts, DTO alignment, route inventories, and cross-project inconsistencies (distinct from `audit_security_stig_owasp`).
- **Deterministic Outputs:** Produces isolated Graphify AST summaries, OpenAPI 3.1 contract reconstructions, `00..05` architecture & integration skeletons, and a standalone interactive HTML explorer inside the designated output directory.

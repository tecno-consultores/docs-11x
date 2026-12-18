# Skill: `graphify-ast-navigator`

- **Slug:** `graphify-ast-navigator` · **Role:** AST knowledge graph navigation, pre-edit blast-radius computation, and architectural layer boundary verification.

## Activation Trigger
Load whenever answering architecture or codebase questions (Code Q&A), tracing symbol callers/callees, computing pre-edit blast radius, or checking `.agents/boundaries.json` layer constraints.

## Key Invariants Enforced
- **AST-First Token Economy:** Always call `inspect_ast_blast_radius` (`graphify-out/graph.json`, built via `sinfallas/remote-graphify@sha256:25519c83...`) BEFORE running broad `grep` or reading whole source files.
- **Differential Routing & M46 Mutation Scoping:** Uses `changed_since_ref` and `include_git_signals` to classify `MICRO_CHANGE` (`< 5` callers) vs. `FULL_11X` (`MED`/`HIGH` blast radius) and scope incremental Layer 8 mutation targets (`mutation_summary.json`).
- **Topological Boundaries (`.agents/boundaries.json`):** Flags forbidden cross-layer imports, circular dependencies (Tarjan SCC cycles), and hotspot coupling before commit.
- **Post-Edit Refresh:** Rebuilds the incremental AST graph via `./scripts/actualizar-grafos-graphify.sh` or `inspect_ast_blast_radius(refresh_graph: true)` after code changes.

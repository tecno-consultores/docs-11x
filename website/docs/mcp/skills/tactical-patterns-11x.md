# Skill: `tactical-patterns-11x`

- **Slug:** `tactical-patterns-11x` · **Size Budget:** `<= 2.5 KB` · **Role:** Just-in-time refactoring, complexity reduction, and concurrency design patterns.

## Activation Trigger
Load whenever resolving cyclomatic (`CC <= 5`) or cognitive complexity (`SonarJS <= 15`) violations, parameter-count violations (`max-params <= 4`), isolating external network ports offline, or implementing transactional outbox, atomic idempotency, and WebSocket pub/sub.

## Core Patterns
- **Complexity & Signature Reduction:** Guard clauses, dispatch tables/dictionaries instead of nested `if`/`elif`, immutable `dataclass` / typed parameter objects to keep functions `CC <= 5` and `<= 4` parameters (`Radon Grade A`).
- **Offline Port Isolation:** Hexagonal interfaces separating pure domain logic from HTTP/DB/FS adapters so `.unit.*` suites achieve `>= 95%` branch coverage hermetically under `--network none`.
- **Transactional Outbox & Atomic Idempotency:** Persist outbox events in the same DB transaction as state mutations; enforce KeyDB atomic `SET NX EX` locks keyed by `idemp:{tenant_id}:{user_id}:{key}`.
- **Multi-Tenant KeyDB WebSocket Pub/Sub (`SEC-WS-PUBSUB-01`):** Scope channels strictly by `tenant_id` (`ws:{tenant_id}:{topic}`), verify `Origin`, and pair real-time pushes with manual `[ 🔄 Refresh ]`.

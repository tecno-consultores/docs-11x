# Skill: `qa-11x-devsecops-hardener`

- **Slug:** `qa-11x-devsecops-hardener` · **Role:** Security-by-design architect for DISA ASD STIG V6R5, OWASP ASVS 5.0, PostgreSQL 17 RLS, and cryptography.

## Activation Trigger
Load whenever designing, auditing, or modifying multi-tenant PostgreSQL RLS schemas, auth/MFA/session flows, secret vaults, WORM audit logs, mutating MCP/JSON-RPC tools, SARIF findings, or non-root containers.

## Key Invariants Enforced
- **PostgreSQL 17 Multi-Tenant `FORCE RLS` (`QA-PG17-RLS`):** Requires `ENABLE` + `FORCE ROW LEVEL SECURITY`, `NOBYPASSRLS` runtime role, `security_invoker = true` views, and SQLAlchemy `after_begin` tenant context binding.
- **WORM Audit Chain (`SEC-14`):** Monotonic `seq_num` protected by `pg_advisory_xact_lock`, SHA-256 / HMAC chain verification, and 75% storage capacity alert (`APSC-DV-001090`).
- **Auth, Vaults & Pre-Auth Continuity (`SEC-15`, `SEC-16`):** Argon2id/Passkeys L3, 3-fail/15m lockouts, `10m`/`15m` idle timeouts, AES-256-GCM vaults with tenant AAD & zeroization, atomic `GETDEL`/Lua MFA challenges (`TTL <= 300s`).
- **Sanitization & Supply Chain (`SEC-06`, `SEC-17`, `SEC-CI-*`):** Zero-snippet SARIF redaction, NFKC + BiDi/Tag anti-smuggling, Anti-XXE, Anti-SSRF pre-DNS IP pinning, and SHA-40 pinned CI workflows (`zizmor`).

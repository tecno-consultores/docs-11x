# Skill: `qa-11x-devsecops-hardener`

- **Slug:** `qa-11x-devsecops-hardener` · **Rol:** Arquitecto Security-by-Design para DISA ASD STIG V6R5, OWASP ASVS 5.0, PostgreSQL 17 RLS y criptografía.

## Disparador de Activación
Cargar al diseñar, auditar o modificar esquemas PostgreSQL RLS multi-tenant, flujos de auth/MFA/sesiones, bóvedas de secretos, logs de auditoría WORM, herramientas MCP/JSON-RPC mutantes, hallazgos SARIF o contenedores no-root.

## Invariantes Clave Impuestas
- **`FORCE RLS` Multi-Tenant en PostgreSQL 17 (`QA-PG17-RLS`):** Exige `ENABLE` + `FORCE ROW LEVEL SECURITY`, rol runtime `NOBYPASSRLS`, vistas `security_invoker = true` y enlace de contexto por transacción en `after_begin`.
- **Cadena de Auditoría WORM (`SEC-14`):** `seq_num` monotónico protegido por `pg_advisory_xact_lock`, verificación criptográfica SHA-256 / HMAC y alerta de almacenamiento al 75% (`APSC-DV-001090`).
- **Auth, Bóvedas y Continuidad Pre-Auth (`SEC-15`, `SEC-16`):** Argon2id/Passkeys L3, bloqueo 3 fallos/15m, timeouts `10m`/`15m`, bóvedas AES-256-GCM con AAD por tenant y ceroización, retos MFA atómicos `GETDEL`/Lua (`TTL <= 300s`).
- **Saneamiento y Cadena de Suministro (`SEC-06`, `SEC-17`, `SEC-CI-*`):** Redacción SARIF sin fragmentos, NFKC + anti-smuggling BiDi/Tags, Anti-XXE, Anti-SSRF con pin IP pre-DNS y workflows CI SHA-40 (`zizmor`).

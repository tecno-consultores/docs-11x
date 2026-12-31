# Secure Coding & Engineering Best Practices

This guide distills the engineering philosophy (`docs/qa-philosophy.md`), mandatory day-to-day testing invariants (`docs/02_BUENAS_PRACTICAS_Y_CONSIDERACIONES.md`), and the **22 Secure Coding Patterns** (`docs/04_GUIA_DESARROLLO_SEGURO_Y_MITIGACION_DE_VULNERABILIDADES.md`) enforced across QA-11X.

---

## 1. QA-11X Engineering Philosophy (14 Pillars)

1. **`>= 95%` Coverage Is a Floor, Not a Target:** Line and branch coverage gates prevent unexercised dead code, while differential coverage (`verify_diff_coverage.py` / `make diff-cov`) ensures new PRs cannot hide behind legacy coverage.
2. **Positive Paranoia (Mutation Testing):** `MSI >= 80%` across `mutmut`, `Stryker`, `Infection`, `PITest`, `gremlins`, `Stryker.NET`, `mutation_test`, and `cargo-mutants` exposes tautological assertions.
3. **Immutability & Zero Host Pollution:** Ephemeral non-root Docker (`Rule Zero`) guarantees clean reproducible runs with zero workstation drift.
4. **AI-First Design:** Bilingual governance splits dense English agent rules (`<= 8 KB`) and `llms.txt` (`<= 4 KB`) from 1:1 EN/ES human documentation.
5. **Technical Debt Prevention:** Hard complexity ceilings (`CC <= 5`, cognitive complexity `<= 15`, `max-params <= 4`, Radon Grade A) block unmaintainable functions before merge.
6. **Strict Network Isolation & Mocking Boundary:** Unit suites run under `--network none`; external third-party APIs are isolated behind typed ports while internal DBs/caches run live in L04 integration containers.
7. **Anti-Mock Blindness:** Never mock SQLAlchemy/Alembic/ORM queries, PostgreSQL 17 `FORCE RLS`, or KeyDB ACL behavior when certifying persistence — verify against disposable `postgres:17-alpine` + `eqalpha/keydb`.
8. **Anti-JSDOM Visual Geometry:** `jsdom` cannot compute real CSS boxes, z-index collisions, or fixed-footer overlaps; certify UI layouts in real Playwright Chromium (`375px`, `768px`, `1440px`) + `@axe-core/playwright`.
9. **Terminal ↔ Frontend Parity & Mutable Tables:** Every backend mutation exposed via CLI/API must round-trip cleanly in UI tables, sorting, filtering, and non-destructive error banners (preserve form input on HTTP 4xx/5xx).
10. **Local Gates & Zero-Trust Dependencies:** Pre-commit/pre-push `Lefthook` hooks, frozen lockfiles (`--frozen-lockfile`, `ignore-scripts=true`, `pnpm-workspace.yaml` `allowBuilds`), and CycloneDX SBOMs stop supply-chain drift at the developer machine.
11. **Total Security (SAST + DAST + IaC):** Combine static analyzers (`Bandit`, `OpenGrep`, `eslint-plugin-security`, `Psalm --taint-analysis`, `gosec`), dynamic scanning (`OWASP ZAP`), and `Trivy` IaC/CVE gates.
12. **Resilience & Observability:** Pair Prometheus RED metrics (`/metrics` + `trace_id`) and OpenTelemetry spans (`InMemorySpanExporter`, `traceparent`) with isolated zero-socket fault injection (`.agents/scripts/socketless_chaos_proxy.py`, `0` `/var/run/docker.sock`).

---

## 2. Operational Engineering Guardrails

| Guardrail ID | Failure Mode Prevented | Mandatory Enforcement |
| :--- | :--- | :--- |
| **`QA-TEST-SYNC-01`** | Updating production code/contracts while leaving pre-existing tests stale or skipped. | Co-evolve unit, integration, BDD, and lab tests in the same commit; zero unverified skips. |
| **`QA-MOCK-PARITY-01` & `SEC-FAIL-CLOSED-HTTP`** | Over-simplified external mocks hiding real OS/API telemetry differences or reactive fallbacks silently degrading on wrapped HTTP `401`/`403` and `UPID_TIMEOUT` errors. | Anchor mocks to sanitized real captures preserving distinct telemetry (`MemAvailable`/`memory.available` vs. `MemFree`/`memory.free` vs. `used`) and degraded backend capability paths (`dir`/`raw` storage lacking snapshots); enforce fail-closed guards on wrapped numeric HTTP `401`/`403` and timeout errors (Rule #47, `SECURITY.md` §4.40). |
| **`verify_diff_coverage.py`** | Hiding untested PR lines under high historical repo coverage. | Multi-stack differential coverage gate (`make diff-cov`) enforcing `>= 95%` on changed lines. |
| **`QA-CI-ESCAPE-01`** | `Makefile` `$$VAR` vs. GitHub Actions `$VAR` expansion bugs or sub-Makefile `$(CURDIR)` misresolution (`QA-MAKE-CURDIR-01`). | Validate CI/Compose variable escaping statically and pass absolute host paths cleanly. |
| **`QA-GIT-MODE-01`** | Executable scripts (`scripts/*.sh`) committed as `100644` instead of `100755`, breaking Linux CI and non-root containers. | Enforce `git update-index --chmod=+x` (`100755`) on all shell entrypoints. |
| **`QA-GITIGNORE-TEST-01`** | Wildcard `.gitignore` rules accidentally hiding new test files so suites pass with 0 tests collected. | Fail certification if any test file matches `.gitignore` (`git check-ignore`). |
| **`QA-DOCKER-TTY-01`** | Interactive TTY hangs during CI/automated deploys (`docker compose run`) or Wrangler v4 writing in `read_only: true` containers. | Always pass `docker compose run -T --rm`, mount `/tmp` writable, and set `HOME=/tmp`. |
| **`UI-11X-03` & `QA-UI-I18N-01`** | Cloudflare Pages `_headers` additive inheritance duplicating `Cross-Origin-Resource-Policy` / `X-Robots-Tag`, broken Safari favicons, or physical CSS directional properties breaking RTL layouts. | Explicitly detach inherited headers (`! Header-Name`) on subpath rules, ship `favicon.ico >= 48x48` + separate `any` / `maskable` icons, and enforce W3C CSS Logical Properties on i18n/RTL projects (Rule #48 `QA-UI-I18N-01`, `0` false positives elsewhere). |
| **MCP Runtime & Suppression Debt (`outputSanitizer`, `promptGuard`, `QA-IGNORE-EXPIRED`)** | Indirect Tool Return Poisoning (*IssueTrojan*), Base64/split-line/Cyrillic prompt-injection bypasses, PII/cookie leakage, or permanent suppression waivers on critical rules. | Sanitize untrusted MCP tool outputs fail-closed (`outputSanitizer.ts`), pin Zod schemas via `mcp_tools_schema_sha256` (`tools-schemas.json`), enforce IBAN/NIF/cookie redaction (`secretRedactor.ts`), cap inline `qa-11x-ignore` waivers at `<= 90d` (`QA-IGNORE-EXPIRED`), and forbid baseline waivers on `FORBIDDEN_BASELINE_RULES`. |
| **Hybrid `CHANGELOG.md` Contract & Structured Commits (`[CHANGELOG-DETAIL-01]`)** | Vague `1–2`-line changelog bullets on major audits/refactors, broken links to ephemeral handoff files, or mixed product/scaffolding commits that hinder review and cherry-picking. | Use `1–2` concrete lines for `MICRO_CHANGE`; use Keep a Changelog subsections (`Added`, `Changed`, `Fixed`, `Security`, `Removed`) under `## [Unreleased]` on `FULL_11X`/convergence/vibe-rescue stating affected files/modules, prior symptom/root cause, fix, operational/breaking impact, and verification evidence (never linking to `docs/QA_11X_HANDOFF.md` or `.agents/artifacts/**`); use 4-field structured Conventional Commits (`Why / Root cause`, `Changes`, `Impact / Breaking`, `Verified`) separating product fixes/tests from QA-11X scaffolding. |

---

## 3. Curated Secure Coding Patterns (22-Pattern Catalog)

Every application hardened under QA-11X enforces these **22 concrete mitigation patterns** (aligned with **DISA ASD STIG V6R5**, **OWASP ASVS 5.0**, and **OWASP API Security Top 10 2023**):

| # | Pattern | Mandatory Defense |
| :-: | :--- | :--- |
| 1 | **Mass Assignment / Over-Posting** | Strictly separate input DTOs (`UserCreate`), ORM models (`UserInDB`), and output schemas (`UserPublic`); reject unknown fields (`extra="forbid"`). |
| 2 | **Anti-CSWSH (WebSockets)** | Validate `Origin` header against explicit allowlist + short-lived single-use ticket (never rely solely on ambient cookies for WS upgrades). |
| 3 | **422 Error Sanitization in Prod** | Strip internal field paths, regex patterns, and Pydantic/ORM stack traces from HTTP `422` responses in production mode. |
| 4 | **Pre-Flight DNS Anti-SSRF** | Resolve DNS first, unwrap IPv4-mapped IPv6 (`::ffff:169.254.169.254`), reject non-global CIDRs (`loopback`, RFC 1918, `100.64.0.0/10` CGNAT, `169.254.169.254` IMDS), and connect to the pinned IP while preserving TLS SNI. |
| 5 | **Parameterized SQL Only** | Never interpolate user input into SQL identifiers or `WHERE` clauses; use bound parameters and strict enum allowlists for sort columns. |
| 6 | **File Upload Quotas & Anti-DoS** | Stream uploads with hard byte caps (`413`), magic-byte MIME verification, decompression ratio caps (anti-gzip-bomb), and 0-byte purge on abort. |
| 7 | **Reverse Proxy Header Hygiene** | Strip untrusted `X-Forwarded-*` headers at the edge and trust only the rightmost `N` hops matching `TRUSTED_PROXY_CIDRS`. |
| 8 | **Decoupled Anti-CSRF Middleware** | Enforce CSRF tokens on cookie-authenticated state changes while safely bypassing stateless `Authorization: Bearer` API clients. |
| 9 | **Frontend XSS & Prototype Pollution** | Enforce strict CSP (`script-src 'self'` + SHA-256 hashes, zero `'unsafe-inline'`), Trusted Types / DOMPurify, and reject `__proto__` / `constructor` / `prototype` keys. |
| 10 | **Refresh Token 5s Race Tolerance** | Rotate refresh tokens atomically with a bounded 5-second grace window for concurrent SPA tabs while immediately revoking token families on replay outside the window. |
| 11 | **Scoped `Idempotency-Key` Isolation** | Namespace idempotency keys by `(tenant_id, user_id, route, key)` and validate payload SHA-256 hash equality before replaying cached responses. |
| 12 | **Hide OpenAPI/Swagger in Prod** | Disable `/docs`, `/redoc`, and `/openapi.json` automatically when `ENVIRONMENT=production`. |
| 13 | **Shift-Left Transitive CVE Locks** | Patch transitive vulnerabilities directly in frozen lockfiles (`uv.lock`, `pnpm-lock.yaml`, `composer.lock`, `Cargo.lock`) with `Trivy` + `pip-audit`/`pnpm audit` gates. |
| 14 | **Concurrent Sessions & Full Logout Purge** | Enforce role-tiered idle/absolute TTLs, concurrent session caps, and atomic KeyDB revocation on logout (`SEC-16`). |
| 15 | **Lockout & Constant-Time Auth** | Apply progressive account lockout and `hmac.compare_digest` / `timingSafeEqual` + dummy hash checks to eliminate user enumeration timing channels. |
| 16 | **Unicode `NFKC` & Command Safety** | Normalize inputs (`NFKC`), reject BiDi/Trojan Source control chars (`SEC-17`), strip CR/LF from headers, and forbid `shell=True` / string shell execution. |
| 17 | **Anti-XXE & Safe Deserialization** | Disable XML external entities (`defusedxml`), ban `pickle`/`yaml.load` (use `yaml.safe_load` + schema validation), and check magic bytes. |
| 18 | **Immutable WORM Audit & 75% Alert** | Serialize audit records with monotonic `seq_num BIGINT` + `pg_advisory_xact_lock`, chain via HMAC-SHA256 (`SEC-14`), strip CR/LF log injection, and alert at 75% storage capacity. |
| 19 | **Validated Crypto & Zeroization** | Use FIPS-aligned primitives (`AES-256-GCM`, `Ed25519`, `SHA-256`, `Argon2id`), wipe ephemeral secret buffers when feasible, and sanitize CSV/Excel formula injection (`=`, `+`, `-`, `@`). |
| 20 | **OWASP OSHP & Fail-Secure Boot** | Emit full OSHP headers (`HSTS`, `CSP`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`, `X-Frame-Options: DENY`), fail closed at startup when production secrets are missing or weak (`SEC-15`), and reject reactive fallbacks that swallow wrapped numeric HTTP `401`/`403` or `UPID_TIMEOUT`/timeout errors (`SEC-FAIL-CLOSED-HTTP`). |
| 21 | **OWASP API Top 10 & Anti-Mining** | Enforce strict pagination caps (`limit <= 100`), object-level ownership (`BOLA`/`BFLA`), and schema + timeout validation on outbound third-party APIs (`API10:2023`). |
| 22 | **SBOM/CBOM & Threat Model as Code** | Generate CycloneDX SBOMs (`ECMA-424`), verify Cosign signatures, and codify architecture controls in FINOS CALM (`qa-11x.calm.json`). |

### Reference Snippets (Secret-Free Safe Patterns)

=== "PostgreSQL 17 Multi-Tenant `FORCE RLS` (`SEC-13`)"

    ```sql
    -- Application role MUST be NOSUPERUSER NOBYPASSRLS
    ALTER TABLE invoices ENABLE ROW LEVEL SECURITY;
    ALTER TABLE invoices FORCE ROW LEVEL SECURITY;

    CREATE POLICY invoices_tenant_isolation ON invoices
      USING (tenant_id = current_setting('app.current_tenant_id', true)::uuid)
      WITH CHECK (tenant_id = current_setting('app.current_tenant_id', true)::uuid);
    ```

=== "FastAPI DTO Decoupling & Safe Config (`SEC-15`)"

    ```python
    from pydantic import BaseModel, ConfigDict, EmailStr


    class UserCreate(BaseModel):
        model_config = ConfigDict(extra="forbid")
        email: EmailStr
        display_name: str
        # Never accept role, is_admin, or tenant_id from untrusted client payloads


    class UserPublic(BaseModel):
        id: str
        email: EmailStr
        display_name: str
        # Never expose password_hash, mfa_secret, or internal audit metadata
    ```

=== "AES-256-GCM Authenticated Vault Helper (Python)"

    ```python
    import os
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM


    def encrypt_secret(key_32b: bytes, plaintext: bytes, aad: bytes) -> bytes:
        """Encrypt with a unique 96-bit CSPRNG nonce bound to tenant/field AAD."""
        if len(key_32b) != 32:
            raise ValueError("AES-256-GCM requires a 32-byte key")
        nonce = os.urandom(12)
        return nonce + AESGCM(key_32b).encrypt(nonce, plaintext, aad)
    ```

---

Related guides: [Security, STIG & AI Governance](security.md) · [14-Layer Architecture & Pyramid](architecture-pyramid.md) · [Docker Troubleshooting](docker-troubleshooting.md) · [Governance, Security & Licenses](../integration/governance-security-and-licenses.md).

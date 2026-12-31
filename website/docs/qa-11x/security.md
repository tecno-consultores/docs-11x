# Security, STIG V6R5, OWASP ASVS 5.0 & AI Governance

Security in QA-11X is mechanically enforced across **22 DISA ASD STIG V6R5 / OWASP ASVS 5.0 reference controls** (`42` defense-in-depth requirements in `SECURITY.md` §4.1–§4.42), **48 deterministic static scanner rules**, **7 FINOS CALM architecture controls**, **Dual-Mode AI Evals**, and the **5-Stage Vibe-Rescue** protocol.

---

## 1. The 22 DISA ASD STIG V6R5 & OWASP ASVS 5.0 Controls

| # | Control | STIG Reference | Core Invariant |
| :-: | :--- | :--- | :--- |
| 1 | Mass Assignment Prevention | `APSC-DV-002520` | Explicit DTO allowlists (`extra="forbid"`). |
| 2 | Anti-CSWSH Origin Defense | `APSC-DV-002560` | Validate WebSocket `Origin`, close unauthorized with `4403`. |
| 3 | 422 Error Sanitization in Prod | `APSC-DV-002430` | Strip stack traces, internal SQL, and paths in production. |
| 4 | Strict Anti-SSRF with Pre-DNS | `APSC-DV-002520` | Pre-resolve DNS, block loopback/RFC1918/IMDS/CGNAT, pin IP. |
| 5 | Parameterized Dynamic SQL | `APSC-DV-002510` | Zero string interpolation; bind parameters & identifier allowlists. |
| 6 | File Upload Quotas & Anti-DoS | `APSC-DV-002485` | Cap uploads `<= 10 MB` (`2 MB` JSON), validate magic bytes. |
| 7 | Reverse Proxy Header Integrity | `APSC-DV-002440` | Strict trusted proxy CIDR allowlist (never `*`). |
| 8 | Decoupled Anti-CSRF Middleware | `APSC-DV-002560` | Enforce `Sec-Fetch-Site` + SameSite/double-submit CSRF. |
| 9 | Frontend XSS & Prototype Defense | `APSC-DV-002530` | Zero `v-html`/`.innerHTML`, Trusted Types, strict CSP. |
| 10 | Refresh Token Concurrency Grace | `APSC-DV-002270` | Rotation with bounded 5s concurrency leeway & reuse revocation. |
| 11 | Tenant-Isolated Idempotency Keys | `APSC-DV-002560` | Atomic KeyDB lock `idemp:{tenant_id}:{user_id}:{key}`. |
| 12 | Hide API Docs in Production | `APSC-DV-002430` | Disable `/docs`, `/redoc`, `/openapi.json` when `APP_ENV=production`. |
| 13 | Shift-Left Lockfile CVE Audit | `APSC-DV-001430` | Frozen lockfiles (`--frozen-lockfile`, `--locked`) + Trivy `0` HIGH/CRITICAL. |
| 14 | Concurrent Sessions & Full Purge | `APSC-DV-000010/70/80` | Idle timeouts `10m` admin / `15m` standard; full logout purge. |
| 15 | Lockout & Constant-Time Auth | `APSC-DV-000290..580` | 3-fail/15m lockout, Argon2id/Passkeys L3, 15-char pwd, 72h temp pwd. |
| 16 | Unicode NFKC & Anti-Cmd Injection | `APSC-DV-002510..2530` | NFKC normalization, BiDi/Tag stripping (`SEC-17`), zero shell interpolation. |
| 17 | Anti-XXE & Magic-Bytes Validation | `APSC-DV-002390/2485` | Reject `<!ENTITY`/DTD subsets in XML/JUnit/Cobertura parsers. |
| 18 | Immutable Audit & 75% Alert | `APSC-DV-000650..1370` | WORM hash chain (`seq_num` + `pg_advisory_xact_lock`), storage alert at 75%. |
| 19 | FIPS 140-3 & Secret Zeroization | `APSC-DV-002010..2230` | AES-256-GCM vaults with tenant AAD & explicit bytearray zeroization. |
| 20 | OSHP Headers & Fail-Secure Init | `APSC-DV-002310..2770` | Strict HSTS, CSP, `X-Frame-Options: DENY`, `nosniff`, fail-closed boot. |
| 21 | OWASP API Top 10 & Anti-Mining | `APSC-DV-000450/460` | Rate quotas, BOLA/BFLA service RBAC + `ApprovalRequest`. |
| 22 | CycloneDX SBOM & Threat Modeling | `APSC-DV-001430/3230` | CycloneDX SBOM + OpenVEX, SHA-40 pinned Actions (`zizmor`), FINOS CALM. |

---

## 2. The 48 Static Scanner Rules (`audit_security_stig_owasp`)

Executed offline via `mcp-qa-11x audit --mode security` or MCP `audit_security_stig_owasp`:

- **Core Security (`18`):** `SEC-01` through `SEC-17` (including `SEC-06` SARIF/secret redaction, `SEC-10` live `.env` file permission enforcement flagging `mode > 0600` as `HIGH` even when gitignored, `SEC-14` WORM HMAC chain, `SEC-15` prod secrets, `SEC-16` Pre-Auth challenge continuity, and expanded `SEC-17` covering Unicode/BiDi/Variation-Selector smuggling, `.mcp.json` / `.codex/config.toml` poisoning, unpinned `uvx`/`bunx`/`docker run`, remote HTTP/SSE MCP endpoints, and cross-server Tool Shadowing) plus **`SEC-FAIL-CLOSED-HTTP`** (`HIGH` severity, `MEDIUM` confidence, `DISA STIG V6R5 APSC-DV-002310` / `OWASP ASVS 5.0` / `CWE-636`, `SECURITY.md` `§4.40`), which scans non-test polyglot sources (`.ts`/`.js`/`.py`/`.go`/`.java`/`.kt`/`.cs`/`.php`/`.rs`) and flags reactive fallbacks (`catch`/`except`) or auth-error helpers checking only symbolic codes (`PERMISSION_DENIED`, `UNAUTHORIZED`, `FORBIDDEN`, etc.) or degrading on transport wrappers (`TRANSPORT_ERROR`, `HTTP_CLIENT_ERROR`, `REQUEST_ERROR`) without guarding wrapped numeric HTTP `401`/`403` status/message patterns and `UPID_TIMEOUT`/timeout errors.
- **Hardening Guardrails & Suppression Debt:**
  - Expanded `SENSITIVE_HOME_SUBDIRS` path-boundary denylist (`.docker`, `.config/gh`, `.npmrc`, `.netrc`, `.gemini`) alongside fail-closed `TRIVY_OFFLINE_DB_MISSING` when air-gapped Trivy vulnerability DBs are absent.
  - Deterministic clock pinning via `QA11X_REFERENCE_DATE` for reproducible SARIF baseline and inline `qa-11x-ignore` audits, mandatory **`<= 90d` TTL cap** on inline waivers (`QA-IGNORE-EXPIRED`), non-suppressible **`FORBIDDEN_BASELINE_RULES`** (`SEC-03`, `SEC-04`, `SEC-06`, `SEC-10`, `SEC-12`, `SEC-13`, `SEC-17`, `SEC-CI-INJECT-01`, `SEC-FAIL-CLOSED-HTTP`, enforced alongside `QA-IGNORE-FORBIDDEN`), and `ENTERPRISE_HOLLOW_GATE` detection when `enterprise` repositories declare empty test/security gates.
- **MCP Runtime & Governance Script P0 Hardening:**
  - `outputSanitizer.ts`: fail-closed sanitization of untrusted MCP tool returns preventing *IssueTrojan* / indirect Tool Return Poisoning while preserving JSON structure and structural keys such as `rule_id` and `support_email`.
  - `promptGuard.ts`: removes the 64-token Base64 cap (scans past floods up to a bounded byte ceiling), adds a 5-line split exfiltration window, URL/percent-encoding + hex decoding, and Cyrillic confusables normalization.
  - `secretRedactor.ts`: IBAN mod-97 (compact + spaced `O(n)`), Spanish NIF/NIE mod-23, session cookies with idempotent negative lookahead `(?!\[REDACTED_COOKIE\])`, and RFC 2606/5737 synthetic allowlist.
  - `mcp_tools_schema_sha256` + bundled `mcp-server/tools-schemas.json`: additive cryptographic SHA-256 pinning of canonical Zod JSON Schemas for all 20 MCP tools alongside `mcp_tools_catalog_sha256`.
  - **Remote SSH Workspace Runner (`SECURITY.md` §4.42):** Operator-only precedence (`QA_REMOTE_RUNNER_*` > `.qa-11x.json#remoteRunner` > `mode: "off"`) with **zero `remote_host` MCP tool parameter** (preserving frozen `RunEphemeralQaInputSchema` and blocking prompt-injection workspace exfiltration); fail-closed schema rejection of credential/RCE keys (`password`, `privateKey`, `identityFile`, `preCommand`, `postCommand`, `sshOptions`, `proxyCommand`), leading `-` host option injection, and `strictHostKeyChecking` outside `yes|accept-new`; hardened direct `ssh`/`rsync` spawning (`shell: false`, `BatchMode=yes`, `ForwardAgent=no`, `ClearAllForwardings=yes`, `PermitLocalCommand=no`, `-- <host>`, positional `sh -s --`); mandatory `SEC-06`/`SEC-PATH-01` outbound exclusions (`.git`, `.env*`, `*.pem`, `*.key`, external symlinks); and pre-extraction `tar -tvzf` anti-zip-slip/symlink/device validation on inbound allowlisted evidence capped at `<= 10 MiB`/file and `<= 25 MiB` total (`0700`/`0600`).
  - Hardened governance scripts: `cosign_sidecar.py` (`verify-provenance` SLSA/in-toto verification), `curia_tally.py` (`session_integrity_sha256` tamper rejection), `convergence_loop_ctl.py` (fail-closed `override_poc` & `--human-attestation`), `find_test_polluter.py` (`--victim` `O(log N)` bisection), and `socketless_chaos_proxy.py` (offline zero-socket fault injection).
- **CI/CD Supply Chain (`4`):** `SEC-CI-ACTION-REF` (SHA-40 pinning), `SEC-CI-ARTIPACKED-01` (`persist-credentials: false`), `SEC-CI-INJECT-01` (unsafe expression interpolation), `SEC-CI-PR-TARGET-01` (`pull_request_target` ban).
- **Specialized Domains (`3`):** `SEC-MOB-01` (OWASP MASVS v2.1), `SEC-RSC-01` (React Server Components DAL), `SEC-WS-PUBSUB-01` (multi-tenant KeyDB WebSocket Pub/Sub).
- **QA & Container Invariants (`19`):** `QA-CI-ESCAPE-01`, `QA-CLI-TTY-01`, `QA-CONTRACT-SDK-01`, `QA-COV-01`, `QA-DOCKER-LOCK-01`, `QA-DOCKER-LOOP-01`, `QA-DOCKER-TTY-01`, `QA-HEALTH-01`, `QA-IGNORE-EXPIRED`, `QA-IGNORE-FORBIDDEN`, `QA-IGNORE-NO-TRIGGER`, `QA-KARATE-IDEMP`, `QA-MAKE-CURDIR-01`, `QA-MYPY-01`, `QA-PG17-RLS`, `QA-PLAYWRIGHT-PIN-01`, `QA-SMOKE-01`, `QA-SSR-HYDRATION-01`, `QA-STRYKER-CFG-01`.
- **UI, i18n & Edge Integrity (`4`):** `UI-11X-01` (no fixed footers), `UI-11X-02` (no raw UUIDs / catch-all badges), `UI-11X-03` (edge/CDN cache & SPA MIME integrity), and **Rule #48 `QA-UI-I18N-01`** (conditional on i18n/RTL projects with `0` false positives elsewhere, flagging physical CSS `margin-left`/`padding-right`/`text-align: left|right` in favor of W3C CSS Logical Properties).

---

## 3. FINOS CALM Architecture as Code (7 Controls)

Enterprise repositories declare trust boundaries in `architecture/<project>.calm.json` and validate offline via `validate_calm_architecture`:
1. `prompt-injection-guard` (`QA-PROMPT-GUARD`)
2. `rule-zero-ephemeral-docker` (`QA-RULE-ZERO`)
3. `postgres-rls-isolation` (`QA-PG17-RLS`)
4. `worm-hmac-audit-chain` (`SEC-14`)
5. `vault-aes-256-gcm` (`QA-VAULT-FIPS-SSRF`)
6. `git-closure-human-gate` (`QA-GIT-GATE-01`)
7. `cli-tty-anti-hang-guard` (`QA-CLI-TTY-01`)

`validate_calm_architecture` supports automatic `architecture/*.calm.json` discovery, explicit `"architecture/calm.json": "declined"` opt-out in `.qa-11x.json` **strictly scoped to docs-only / control-plane repositories** (`isDocsOnlyControlPlaneRepo`; `enterprise` repositories with runtime source code or AST graphs still require a valid FINOS CALM file), JSON duplicate-key detection, and `[UNREFERENCED_CONTROL]` / `[DANGLING_CONTROL_TARGET]` parity checks.

---

## 4. Dual-Mode AI Evals & 5-Stage Vibe-Rescue

- **Dual-Mode AI Evals (`ai-evals/`):**
  - **Mode 1 (`$0` Offline CI):** `make test-ai-offline` validates deterministic prompt contracts, RAG citations, trace adapters (`golden_from_traces.py` for LangChain/LangGraph/LlamaIndex/CrewAI/AutoGen), WebRTC voice latency (`TTFB p95 <= 500ms`), and PDF/OCR `Decimal` precision.
  - **Mode 2 (Opt-In Live):** `make audit-llm` executes DeepEval (`HallucinationMetric <= 0.05`, `FaithfulnessMetric >= 0.90`) and Promptfoo OWASP LLM Top 10 red-teaming (exits `2` if credentials are missing).
- **5-Stage Vibe-Rescue (`vibe-rescue/`):**
  - Pure-Python `audit_vibe_prototype.py` diagnoses AI scaffolds (Bolt.new, Lovable, v0, Replit Agent) across `VIBE-SEC-001` (exposed secrets/auth), `VIBE-RLS-002` (missing PG17 `FORCE RLS`), `VIBE-TYPE-003` (type safety), `VIBE-ARCH-004` (architecture boundaries), and `VIBE-QA-005` (test pyramid baseline), shipping ready-to-apply `templates/rls_hardening.sql`.

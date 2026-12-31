# Guardrails `S1`–`S8`, SecOps Suite & Official Docs Grounding

`@sinfallas/mcp-nginx-proxy-manager` combines layered anti-self-lockout guardrails (`S1`–`S8`), a deterministic `21`-check security auditor with local `0600` SARIF 2.1.0 export confined to `NPM_OUTPUT_DIR`, signed configuration drift, NVD v2.0 CVE matching, and SSRF-guarded official documentation grounding.

---

## 1. Layered Guardrails (`S1`–`S8` & `D13`)

Every write operation passes through fail-closed controls in `src/security/guardrails.ts`:

| Control | Scope & Protection Mechanism | Override / Latch |
| :--- | :--- | :--- |
| **Write Gate** | Blocks all mutations by default across global env, per-instance inventory, and HTTP RBAC. | Requires `NPM_ALLOW_WRITES=true` + instance `allow_writes: true` (+ HTTP scope `npm:mutate`). |
| **`S1` Protected Domains & Reverse Dependency Scan** | Auto-seeds the admin hostname from `NPM_URL` plus `NPM_PROTECTED_DOMAINS`; guards creates, live+incoming updates, `npm_enable_host`, and streams targeting the NPM host; matches bidirectional wildcards (excluding apex), performs a live `GET` on the target host/stream (refusing fail-closed if `domain_names` is absent), blocks deleting or renewing unattached certificates whose `domain_names` match a protected domain or malformed certificates missing `domain_names`, refuses `inet_aton` hex/octal/decimal IPv4 bypasses (`0x7f000001`, `0177.0.0.1`, `2130706433`), and scans reverse certificate and access-list dependencies across **all 4 host/stream families** (`proxy-hosts`, `redirection-hosts`, `dead-hosts`, `streams`). | Explicit `NPM_ALLOW_PROTECTED_DOMAIN_OVERRIDE=true` (legacy `NPM_ALLOW_SELF_MUTATION` accepted with stderr deprecation warning) only when MCP traffic does not traverse the target host. |
| **`advanced_config` Latch** | Prevents injection of unaudited raw Nginx directives into proxy hosts. | Opt-in `NPM_ALLOW_ADVANCED_CONFIG=true`. |
| **`S6` Account & Settings Latch** | Blocks mutations under `/users` and `/settings` by default. | Opt-in `NPM_ALLOW_ACCOUNT_MUTATION=true`. |
| **`S7` Self-Account Lock** | Blocks deleting, disabling, or demoting the MCP agent's own account (`me` ID + live email match), fails closed if `GET /users/{id}` lacks `email`, and enforces strict `user_id` (`positive int | "me"`). | **Non-overridable** (permanently enforced). |
| **`S8` Certificate Export Latch** | Blocks `npm_download_certificate` by default because certificate `.zip` bundles expose private keys; requires `NPM_OUTPUT_DIR` confinement (`O_NOFOLLOW` `0600`). | Opt-in `NPM_ALLOW_CERT_EXPORT=true` + `NPM_OUTPUT_DIR`. |
| **`D13` `/tokens` Oracle Exclusion** | Permanently blocks access to `/tokens` credential-verification oracle endpoints; `normalizeApiPath` (protecting both `D13` `/tokens` and `S6` `/users`+`/settings`) strips raw `[?#]` prior to `decodeURIComponent` and rejects control characters and backslashes (`\`, `%5c`) both before and after decoding to eliminate WHATWG `URL` parser differentials. | **Non-overridable** (permanently excluded). |

- **Hybrid Safe Mode Boundary (`REQ-012` `OPT-A`) & Input/Config Hardening:**
  - Direct mutations to `updates.enabled` inside `npm_update_proxy_host` are refused fail-closed (`SAFE_MODE_REQUIRED`); callers must use `npm_enable_host` or Hybrid Safe Mode `disable`.
  - Partial `npm_upsert_stream` updates inspect live stream state (`assertEffectiveStreamProtocols`) and refuse disabling the sole active `tcp_forwarding` or `udp_forwarding` protocol (`STREAM_PROTOCOL`).
  - `npm_upsert_access_list` and `npm_renew_certificate` enforce `S1` protected-domain + reverse-dependency checks, `dry_run=true` previews, and pre-mutation rollback snapshots (`?expand=items,clients` for access lists) without breaking `proxy-ops`/`tls-ops` workflows.
  - `inventory.ts` strictly validates YAML field types (`protected_domains` as a non-empty string array; `tls_ca_file`, `tls_fingerprint_sha256`, `log_dir`, and `*_env` as strings when set), and `SECURITY.md` documents the exact **27** redacted sensitive keys.

---

## 2. SecOps & SRE Intelligence Suite

- **Cross-Resource Lookup & TLS Verification:**
  - `npm_find_host_by_domain`: Reverse-locates an exact or wildcard domain across proxy hosts, redirection hosts, dead hosts, and certificates in one call.
  - `npm_audit_expiring_certificates`: Surfaces expired and soon-to-expire certificates with reverse `used_by` host/stream references.
  - `npm_verify_tls_deployment`: Opens a live TLS handshake on port `443` (blocking link-local/cloud metadata `169.254.0.0/16`, `fe80::/10` with hard socket + wall-clock timeouts) and compares the served leaf certificate against the certificate configured in NPM.
- **Canonical Signed Drift (`npm_diff_config`):** Captures (`save_golden`) or compares volatile-stripped declarative snapshots (`proxyHosts`, `redirectionHosts`, `deadHosts`, `streams`, `accessLists`, `settings`) strictly confined inside `NPM_OUTPUT_DIR` (`O_NOFOLLOW` `0600`), with SHA-256 digests and optional `0600` **Ed25519** signature verification (`NPM_BASELINE_PUBKEY_PATH` — accepts an exact match to the administrator-pinned key path even when stored outside `NPM_OUTPUT_DIR`, while refusing overrides to any other path with `PUBKEY_OVERRIDE_FORBIDDEN`).
- **CVE Matching (`npm_check_cves`):** Evaluates the detected NPM/OpenResty version against bundled offline advisories and opt-in **NIST NVD v2.0** queries parsing real CVSS v4.0/v3.1/v3.0/v2 severity, `en` descriptions, and CPE version ranges (automatically skipped when `NPM_OFFLINE=true`).
- **Local Compliance Export (`npm_export_compliance_sarif`):** Runs all `21` hardening checks and writes a `SEC-06` redacted **SARIF 2.1.0** file plus `.sha256` sidecar strictly inside `NPM_OUTPUT_DIR` with atomic `O_NOFOLLOW` mode `0600` (zero outbound push; ingestible by [`qa-11x-hub`](../qa-11x/repos/qa-11x-hub.md) and [`qa-11x-ui`](../qa-11x/repos/qa-11x-ui.md)).

### The `21` Deterministic Hardening Checks (`NPM-SEC-001..021`)

| Check ID | Domain | Severity | Verified Security Posture |
| :--- | :--- | :---: | :--- |
| `NPM-SEC-001` | `TLS` | `HIGH` | Every active proxy host attaches a TLS certificate. |
| `NPM-SEC-002` | `TLS` | `HIGH` | `ssl_forced` (HTTP->HTTPS redirect) enabled on TLS proxy hosts. |
| `NPM-SEC-003` | `TLS` | `MEDIUM` | `hsts_enabled` (`Strict-Transport-Security`) enabled on TLS proxy hosts. |
| `NPM-SEC-004` | `TLS` | `LOW` | `http2_support` enabled on TLS proxy hosts. |
| `NPM-SEC-005` | `WAF` | `MEDIUM` | `block_exploits` enabled on active proxy hosts. |
| `NPM-SEC-006` | `CONFIG` | `MEDIUM` | Zero unaudited raw `advanced_config` directives on active proxy hosts. |
| `NPM-SEC-007` | `CACHE` | `MEDIUM` | `caching_enabled` disabled on access-list protected proxy hosts. |
| `NPM-SEC-008` | `HYGIENE` | `LOW` | Zero stale disabled proxy hosts left behind. |
| `NPM-SEC-009` | `CERT` | `CRITICAL` | Zero expired TLS certificates. |
| `NPM-SEC-010` | `CERT` | `HIGH` | Zero TLS certificates expiring within `14` days. |
| `NPM-SEC-011` | `CERT` | `LOW` | Zero unused orphan TLS certificates. |
| `NPM-SEC-012` | `ACCESS` | `HIGH` | Zero empty access lists lacking both Basic Auth users and IP rules. |
| `NPM-SEC-013` | `ACCESS` | `MEDIUM` | Avoid forwarding `Authorization` headers (`pass_auth`) upstream. |
| `NPM-SEC-014` | `ACCESS` | `LOW` | Zero unused orphan access lists. |
| `NPM-SEC-015` | `STREAM` | `MEDIUM` | Audit active L4 TCP/UDP streams forwarding without TLS termination. |
| `NPM-SEC-016` | `REDIRECT` | `MEDIUM` | Active redirection hosts with TLS enforce `ssl_forced`. |
| `NPM-SEC-017` | `REDIRECT` | `LOW` | Active redirection hosts enable `block_exploits`. |
| `NPM-SEC-018` | `PLATFORM` | `MEDIUM` | `default-site` does not expose the stock `congratulations` page (prefer `404`/`444`). |
| `NPM-SEC-019` | `PLATFORM` | `MEDIUM` | Nginx Proxy Manager runs current `>= 2.17` release. |
| `NPM-SEC-020` | `DEAD_HOST` | `LOW` | Active 404 dead hosts attach TLS when serving HTTPS domains. |
| `NPM-SEC-021` | `ACCESS` | `HIGH` | Access lists (`?expand=items,clients`) must not contain open `allow all` / `0.0.0.0/0` / `::/0` directives. |

---

## 3. Official Documentation & OpenAPI Grounding

To prevent AI agents from guessing Nginx Proxy Manager fields or version-specific payloads, three dedicated capabilities ground answers directly against official sources:

- **Tools & Prompt:** `npm_search_docs`, `npm_get_doc_topic`, and `sop_npm_docs_grounding`.
- **Official Web Source (`https://nginxproxymanager.com/`):** Discovers topics from `sitemap.xml`, extracts clean text from VitePress HTML pages, applies **`24h` positive / `5m` negative caching** with in-flight request coalescing, and enforces a strict **HTTPS-only + DNS non-private IP SSRF guard** with a `1 MiB` response cap.
- **OpenAPI Contract Grounding:** Queries live `/api/schema` or resolves `api:<path>` against the bundled pinned **`v2.17.1` OpenAPI manifest (`70` operations)** (`schemas/npm-openapi-2.17.1.json`).
- **Air-Gap Mode (`NPM_OFFLINE=true`):** Bypasses all external network calls cleanly (`doctor --offline` reports `docs_reachable: 'skipped_offline'`) and serves results from the curated offline documentation index and pinned OpenAPI schema.

Next: [Fleet Setup, Streamable HTTP & CLI](setup-http-and-cli.md) · [NPM MCP Overview](index.md).

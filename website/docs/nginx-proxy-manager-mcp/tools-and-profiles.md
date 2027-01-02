# Tools, Profiles & Hybrid Safe Mode (`40` Tools)

`@sinfallas/mcp-nginx-proxy-manager` exposes **`40` curated MCP tools**, **`4` `npm://` resources**, and **`4` sanitized `sop_*` prompts** with explicit MCP `annotations` (`RO_LOCAL`, `RO_OPEN_WORLD`, `WRITE_SAFE`, `WRITE_DESTRUCTIVE`), Zod `outputSchema`, and dual `content` + `structuredContent` redacted envelopes.

---

## 1. Scoped Toolset Profiles & Glob Filters

Control the exposed tool surface with `NPM_TOOLSET_PROFILE` plus optional wildcard globs `NPM_TOOLS_ALLOW` and `NPM_TOOLS_DENY` (`QA-AI-TOKEN-ECON-01`):

| Profile | Tools Exposed | Posture & Scope |
| :--- | :---: | :--- |
| **`sre-ro`** *(default)* | **`25`** | Strictly read-only inventory, health, logs, cross-resource domain lookup, expiring TLS audit, live port-443 TLS probe, `21`-check security posture audit, batch fleet audit (`npm_batch_fleet_audit`), CVE matcher, signed config drift, local `0600` SARIF 2.1.0 export (`NPM_OUTPUT_DIR`), and official docs/OpenAPI grounding. |
| **`proxy-ops`** | **`33`** | `sre-ro` + `8` operational host/stream/access-list creation, merged updates, one-shot proxy + Let's Encrypt onboarding, and host re-enable tools. |
| **`tls-ops`** | **`29`** | `sre-ro` + `4` certificate lifecycle tools (adaptive `< 2.13` / `>= 2.13` Let's Encrypt request, renewal, HTTP-01 challenge test, and latched `S8` bundle download). |
| **`full`** | **`40`** | All tools across `sre-ro`, `proxy-ops`, and `tls-ops`, plus Hybrid Safe Mode (`npm_plan_destructive_change`, `npm_apply_planned_change`) and latched `S6`/`S7` account/setting management. |

!!! tip "Client-Side Collection Filtering (Anti-OOM)"
    Nginx Proxy Manager does not implement server-side pagination on list endpoints. All `6` collection tools (`npm_list_proxy_hosts`, `npm_list_redirection_hosts`, `npm_list_dead_hosts`, `npm_list_streams`, `npm_list_certificates`, `npm_list_access_lists`) support client-side `limit` (`1..500`), `offset`, `domain` (case-insensitive substring), `enabled`, and `compact` (`true` for summary fields only).

---

## 2. Complete Curated Tool Catalog (`40` Tools)

### Read-Only, Diagnostics, SecOps & Docs (`sre-ro` — `25` Tools, Default)

| Tool | Purpose |
| :--- | :--- |
| `npm_list_instances` | List configured fleet instances, write-gate posture, circuit breaker state, and protected domain count (`0` secrets). |
| `npm_get_instance_health` | Probe `/api` health, detected NPM version tuple, and host counts. |
| `npm_list_proxy_hosts` | List reverse-proxy hosts (`/nginx/proxy-hosts`) with client-side filtering. |
| `npm_get_proxy_host` | Fetch a single proxy host by positive integer ID. |
| `npm_list_redirection_hosts` | List HTTP redirection hosts (`/nginx/redirection-hosts`) with client-side filtering. |
| `npm_list_dead_hosts` | List 404 dead hosts (`/nginx/dead-hosts`) with client-side filtering. |
| `npm_list_streams` | List L4 TCP/UDP streams (`/nginx/streams`) with client-side filtering. |
| `npm_list_certificates` | List SSL/TLS certificates (`/nginx/certificates`) with client-side filtering. |
| `npm_list_access_lists` | List Basic Auth / IP CIDR access lists (`/nginx/access-lists?expand=items,clients`) with client-side filtering. |
| `npm_list_dns_providers` | List supported Certbot DNS-01 providers and credential templates. |
| `npm_list_settings` | Read global Nginx Proxy Manager settings (`/settings`). |
| `npm_list_audit_log` | Read recent NPM administrative audit log entries (`/audit-log`). |
| `npm_get_hosts_report` | Fetch NPM host summary counts (`/reports/hosts`). |
| `npm_list_log_sources` | List log sources via native `v2.17+` `/api/logs/sources` or local `log_dir` fallback (`< 2.17`). |
| `npm_get_logs_tail` | Tail bounded logs via native `v2.17+` `/api/logs/tail` or local `log_dir` (`500` lines / `50 MiB`). |
| `npm_find_host_by_domain` | Cross-resource reverse lookup (proxy/redirection/dead hosts + certificates) for exact or wildcard domains. |
| `npm_audit_expiring_certificates` | Identify expired and expiring TLS certificates with reverse `used_by` host/stream references. |
| `npm_verify_tls_deployment` | Compare configured NPM certificate expiry against the live TLS leaf certificate served on port `443` (blocks link-local/cloud metadata `169.254.0.0/16`, `fe80::/10` with hard socket + wall-clock timeouts). |
| `npm_audit_security` | Execute all `21` deterministic hardening checks (`NPM-SEC-001..021`, requires HTTP scope `npm:audit`). |
| `npm_batch_fleet_audit` | Run `NPM-SEC-001..021` security posture audits across multiple fleet instances with bounded concurrency and per-instance timeout isolation (requires HTTP scope `npm:audit`). |
| `npm_check_cves` | Match detected NPM version against offline advisories + opt-in NIST NVD v2.0 (CVSS v4.0/v3.1/v3.0/v2 + `en` descriptions + CPE version ranges; disabled in `NPM_OFFLINE=true`; requires HTTP scope `npm:audit`). |
| `npm_diff_config` | Capture (`save_golden`) or diff canonical volatile-stripped fleet snapshots confined strictly inside `NPM_OUTPUT_DIR` (`O_NOFOLLOW` `0600`), with SHA-256 and optional Ed25519 verification (`NPM_BASELINE_PUBKEY_PATH`; requires HTTP scope `npm:audit`). |
| `npm_export_compliance_sarif` | Run the `21`-check audit and write local `0600` SARIF 2.1.0 + `.sha256` sidecar strictly inside `NPM_OUTPUT_DIR` (`O_NOFOLLOW`, `SEC-06` redacted; requires HTTP scope `npm:audit`). |
| `npm_search_docs` | Search official `https://nginxproxymanager.com/` docs (`24h` cache + offline index) and OpenAPI schema. |
| `npm_get_doc_topic` | Fetch sanitized plain-text topic from `nginxproxymanager.com` or resolve local `api:<path>` OpenAPI specs. |

### Proxy, Stream & Access List Operations (`proxy-ops` — `+8` Tools -> `33`)

| Tool | Safety Posture |
| :--- | :--- |
| `npm_create_proxy_host` | Secure defaults, `dry_run=true` preview, `NPM_ALLOW_ADVANCED_CONFIG` latch. |
| `npm_update_proxy_host` | `S1` live-state check, refuses direct `updates.enabled` changes fail-closed (`SAFE_MODE_REQUIRED`; use `npm_enable_host` or Hybrid Safe Mode `disable`), serialized per-resource `PUT` merge mutex, `dry_run=true`, rollback on failure. |
| `npm_create_proxy_host_with_letsencrypt` | One-shot proxy host onboarding + Let's Encrypt certificate provisioning with `dry_run=true`. |
| `npm_enable_host` | Re-enable a disabled proxy, redirection, dead host, or stream with `S1` protected-domain checks. |
| `npm_upsert_redirection_host` | Create or update redirection host with `S1` protection, partial-update field preservation, and `dry_run=true`. |
| `npm_upsert_dead_host` | Create or update 404 dead host with `S1` protection, partial-update field preservation, and `dry_run=true`. |
| `npm_upsert_stream` | Create or update L4 TCP/UDP stream with live-state protocol validation (`assertEffectiveStreamProtocols` refusing disabling the sole active `tcp_forwarding`/`udp_forwarding` protocol with `STREAM_PROTOCOL`), `S1` host protection, partial-update preservation, and `dry_run=true`. |
| `npm_upsert_access_list` | Create or update access list with IP/CIDR validation, `S1` reverse dependent scan, pre-mutation `?expand=items,clients` rollback snapshot, partial-update preservation, and `dry_run=true`. |

### TLS Lifecycle Operations (`tls-ops` — `+4` Tools -> `29`)

| Tool | Safety Posture |
| :--- | :--- |
| `npm_request_certificate` | Auto-adapts `< 2.13` vs `>= 2.13` Let's Encrypt schema (HTTP-01 / DNS-01) with `dry_run=true`. |
| `npm_renew_certificate` | Trigger certificate renewal with `S1` protected-domain checks (including unattached/malformed certs), pre-mutation snapshot, pre-check, and `dry_run=true`. |
| `npm_test_http_challenge` | Validate HTTP-01 domain reachability prior to issuance or renewal. |
| `npm_download_certificate` | **Latched off by default (`S8`, `NPM_ALLOW_CERT_EXPORT=false`)**; exports binary `.zip` bundle via `getBinary()` strictly inside `NPM_OUTPUT_DIR` (`O_NOFOLLOW` `0600`). |

### Destructive Safe Mode & Latched Admin (`full` — `+3` Tools -> `40`)

| Tool | Safety Posture |
| :--- | :--- |
| `npm_plan_destructive_change` | Executes `S1` protected-domain + reverse dependency scan, rejects `disable` on `/nginx/certificates` and `/nginx/access-lists`, captures live pre-mutation snapshot (`snapshotSha256`), and issues a single-use **HMAC-SHA256 signed plan (`TTL <= 300s`, optional `NPM_PLAN_SIGNING_SECRET >= 32`)**. |
| `npm_apply_planned_change` | Verifies HMAC signature, live `snapshotSha256` drift, `TTL <= 300s`, single-use nonce, and adaptive approval (incl. real MCP `server.server.elicitInput(...)`) before applying `delete`/`disable` with sanitized rollback `POST` payloads on failure. |
| `npm_manage_account_or_setting` | Updates `/users` or `/settings`; gated by `S6` (`NPM_ALLOW_ACCOUNT_MUTATION=true`) and non-overridable `S7` self-account lock (fails closed if `GET /users/{id}` lacks `email`; strict `user_id` positive int or `"me"`). |

---

## 3. MCP Resources (`4`) & Sanitized SOP Prompts (`4`)

| Type | Identifiers | Details |
| :--- | :--- | :--- |
| **Resources (`npm://`)** | `npm://fleet/instances`, `npm://hosts/summary`, `npm://certs/expiring`, `npm://skill/npm-operator` | Zero-secret structured fleet context plus bundled `< 20 KB` zero-trust operator runbook (`SKILL.md`). |
| **SOP Prompts (`sop_*`)** | `sop_onboard_service_https`, `sop_certificate_renewal_triage`, `sop_security_posture_audit`, `sop_npm_docs_grounding` | Sanitized step-by-step workflows enforcing dry-run previews, docs verification, and Safe Mode discipline. |

---

## 4. Hybrid Safe Mode Workflow

1. **Read-Only Default:** All mutations fail closed unless **all** applicable gates pass: `NPM_ALLOW_WRITES=true`, per-instance `allow_writes: true`, and (over HTTP) RBAC scope `npm:mutate`.
2. **Standard Writes (`dry_run=true`, `REQ-012` `OPT-A`):** Create/update tools (`npm_upsert_access_list`, `npm_renew_certificate`, etc.) preview merged payloads, enforce `S1` protected-domain + reverse-dependency checks, capture pre-mutation rollback snapshots, and apply through the per-resource `PUT` merge mutex; direct `updates.enabled` edits inside `npm_update_proxy_host` are blocked fail-closed (`SAFE_MODE_REQUIRED`), and partial stream updates reject disabling the sole active protocol (`STREAM_PROTOCOL`).
3. **Destructive Operations (Two-Phase Signed Plan):** Deleting or disabling hosts, streams, certificates, or access lists (`disable` rejected on `/nginx/certificates` and `/nginx/access-lists`) requires `npm_plan_destructive_change` -> inspection of the single-use HMAC-SHA256 signed plan (`TTL <= 300s`, wired to optional `NPM_PLAN_SIGNING_SECRET >= 32`) -> `npm_apply_planned_change` verifying live `snapshotSha256` drift + adaptive approval (including real MCP `server.server.elicitInput(...)`) and sanitized logical rollback `POST` payloads if a live call fails.

Next: [Guardrails S1–S8, SecOps & Docs Grounding](guardrails-secops-and-docs.md) · [Fleet Setup, Streamable HTTP & CLI](setup-http-and-cli.md).

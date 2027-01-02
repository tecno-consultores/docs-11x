# Tools, Profiles & Safe Mode (`37` MCP Tools)

`@sinfallas/mcp-dockerhub-rest` exposes **37 intention-oriented tools** across **4 scoped profiles**, **4 `dockerhub://` resources**, and **4 `SEC-17` sanitized SOP prompts**. Every tool returns a dual `content` + `structuredContent` envelope validated by Zod `outputSchema`, capped at `<= 16 KiB` with bounded truncation and fail-closed `SEC-06`/`SEC-10` redaction.

---

## 1. Scoped Toolset Profiles (`DOCKERHUB_PROFILE`)

| Profile | Tools | Default Mode | Included Scope |
| :--- | :---: | :--- | :--- |
| `sre-ro` *(default)* | **`20`** | Read-Only | Account/org discovery, public search, pull rate limits, repo & tag inspection, OCI manifest, tag comparison, OCI 1.1 SBOM/DSSE attestation diffing (`hub_diff_sbom_attestations`), immutable tag audit, webhooks & audit logs, `HUB-SEC-001..016` posture audit, `hub_verify_ops11x_digest`, namespace drift diff, and `0600` SARIF 2.1.0 export |
| `release-ops` | **`29`** | Read + Release Writes (gated) | All `sre-ro` (`20`) + repo creation/update, immutable tag rules, webhook creation/delete plan, Safe Mode tag delete & policy prune plans (`hub_prune_tags_plan`), plan inspection, and plan execution (`hub_execute_safe_plan`) |
| `admin-ops` | **`36`** | Read + Admin Writes (gated) | All `release-ops` (`29`) + repository visibility changes (`D4`), PAT/OAT inventory/create/revoke plan (`D6`/`D7`), org groups/members, and repo-group RBAC management |
| `full` | **`37`** | Complete Surface (gated) | All `admin-ops` (`36`) + repository deletion planning (`hub_delete_repository_plan`, additionally gated by `D5` `DOCKERHUB_ALLOW_REPO_DELETE=true`) |

All mutating tools remain blocked by default (`DOCKERHUB_ALLOW_WRITES=false`) regardless of profile until explicit operator opt-in is enabled.

---

## 2. Complete 37-Tool Catalog

### `sre-ro` — Read-Only Diagnostics, OCI Inspection & SecOps (`20` Tools)

| Tool | Purpose |
| :--- | :--- |
| `hub_whoami` | Verify active Docker Hub identity, scopes, and account connectivity. |
| `hub_list_accounts` | List configured Docker Hub accounts from env or `0600` inventory with circuit-breaker state. |
| `hub_search_public` | Search public Docker Hub repositories with bounded pagination. |
| `hub_get_rate_limits` | Inspect live OCI pull rate limits (`RateLimit-Limit` / `RateLimit-Remaining`) and Hub API quotas. |
| `hub_list_repositories` | List repositories in a namespace with bounded pagination. |
| `hub_get_repository` | Retrieve repository metadata, visibility, pull counts, and description. |
| `hub_list_tags` | List repository tags with digest, size, architecture, and pull/push timestamps. |
| `hub_get_tag` | Inspect detailed metadata and platform digests for a specific tag. |
| `hub_inspect_oci_manifest` | Fetch raw multi-arch OCI manifest index, platform digests, config labels, and referrers via `registry-1.docker.io`. |
| `hub_compare_tags` | Compare architectures, digests, sizes, and labels across two tags. |
| `hub_diff_sbom_attestations` | Diff CycloneDX/SPDX SBOMs and DSSE attestations across two tags via OCI 1.1 Referrers API, inline index attestations, or `sha256-<hex>` tag fallback (`<= 2 MiB` cap; deterministic package/signer diffs; supports opt-in extra registries). |
| `hub_get_immutable_tags` | Read configured Docker Hub immutable tag rules for a repository. |
| `hub_verify_immutable_tags` | Verify active tags against expected immutability policies (`D3`). |
| `hub_list_webhooks` | List configured repository webhooks (redacting callback secrets). |
| `hub_get_webhook_history` | Inspect bounded delivery history for a webhook. |
| `hub_list_audit_logs` | Read bounded namespace/organization audit logs. |
| `hub_audit_security_posture` | Run deterministic `HUB-SEC-001..016` posture evaluation (returning `SKIPPED` when evidence is missing — zero hardcoded `PASS`). |
| `hub_verify_ops11x_digest` | Verify active & `N-1` rollback `@sha256:` digests against `OPS-IMG-SYNTHETIC-DIGEST` and `OPS-BACKUP-BEFORE-MUTATE-01`. |
| `hub_diff_namespace_state` | Compare live namespace state against a `0600` canonical drift snapshot (SHA-256 + optional Ed25519). |
| `hub_export_compliance_sarif` | Export `SEC-06`-redacted `0600` SARIF 2.1.0 + `.sha256` sidecar for [`qa-11x-hub`](../qa-11x/repos/qa-11x-hub.md), forwarding optional `baseline_file` and `ed25519_public_key_file` so `HUB-SEC-016` drift evaluates directly inside SARIF exports. |

### `release-ops` (`+9` → `29` Tools)

| Tool | Mode | Purpose |
| :--- | :---: | :--- |
| `hub_create_repository` | Mutating | Create a new repository (defaulting to private visibility). |
| `hub_update_repository` | Mutating | Update repository description and metadata. |
| `hub_delete_tag_plan` | Plan (RO) | Generate an HMAC-SHA256 Safe Mode plan to delete a single tag (enforcing `D1`–`D3`, `D8`; fails closed with `GUARDRAIL_BLOCKED`, exit `6`, when targeting a `D2`/`D3`-protected tag). |
| `hub_prune_tags_plan` | Plan (RO) | Generate a policy-driven Safe Mode tag pruning plan (`keep_last >= 2`, `max_delete <= 100`, `older_than_days`, `stale_pull_days`, ReDoS-safe regexes). |
| `hub_inspect_safe_plan` | Read-Only | Inspect a pending Safe Mode plan's target list, guardrail findings, and expiration before execution. |
| `hub_execute_safe_plan` | Mutating | Execute a single-use HMAC-SHA256 signed Safe Mode plan verified with `crypto.timingSafeEqual` within `TTL <= 300s`. |
| `hub_update_immutable_tags` | Mutating | Configure repository immutable tag rules. |
| `hub_create_webhook` | Mutating | Create a repository webhook with HTTPS validation. |
| `hub_delete_webhook_plan` | Plan (RO) | Generate a Safe Mode plan to delete a webhook. |

### `admin-ops` (`+7` → `36` Tools) & `full` (`+1` → `37` Tools)

| Tool | Profile / Mode | Purpose |
| :--- | :---: | :--- |
| `hub_set_repository_privacy` | `admin-ops` · Mutating | Change repository visibility (`private -> public` requires Safe Mode plan under `D4`). |
| `hub_list_access_tokens` | `admin-ops` · Read-Only | List account Personal/Organization Access Tokens (never returning secret values). |
| `hub_create_access_token` | `admin-ops` · Mutating | Create a scoped Personal or Organization Access Token (`PAT` or `OAT` via `/v2/orgs/{org}/access-tokens`, gated by `D6` `DOCKERHUB_ALLOW_TOKEN_MUTATIONS=true`). |
| `hub_revoke_access_token_plan` | `admin-ops` · Plan (RO) | Plan `PAT` or `OAT` revocation (`/v2/orgs/{org}/access-tokens/{uuid}`, `D6` gated + `D7` non-overridable self-token protection). |
| `hub_list_org_groups` | `admin-ops` · Read-Only | List organization groups/teams. |
| `hub_list_org_members` | `admin-ops` · Read-Only | List organization members and roles. |
| `hub_manage_repo_group_access` | `admin-ops` · Mutating | Grant/update repository group permissions (gated by `D6` `DOCKERHUB_ALLOW_ORG_MUTATIONS=true`). |
| `hub_delete_repository_plan` | `full` · Plan (RO) | Generate a Safe Mode plan for repository deletion (gated by `D1` + `D5` `DOCKERHUB_ALLOW_REPO_DELETE=true`). |

---

## 3. MCP Resources (`4`), Prompts (`4`) & HMAC-SHA256 Hybrid Safe Mode

- **4 `dockerhub://` Resources:** `dockerhub://accounts`, `dockerhub://guardrails`, `dockerhub://endpoints-catalog`, `dockerhub://rate-limits`.
- **4 `SEC-17` Sanitized Prompts:** `sop_safe_tag_pruning`, `sop_ops11x_release_gate`, `sop_repository_hardening`, `sop_token_rotation_audit`.
- **HMAC-SHA256 Hybrid Safe Mode:** Destructive and high-risk actions never execute directly in a single call. Planning tools emit a canonical JSON plan signed with HMAC-SHA256 (`TTL <= 300s`); `hub_execute_safe_plan` and CLI `plan execute` (`executePortableSafePlan`) verify the HMAC signature in constant time (`crypto.timingSafeEqual`), TTL (`<= 300s`), and single-use anti-replay journal state non-destructively **before** running `enforceActionGuardrails` (`D1`–`D8`) against the verified plan — rejecting tampered in-memory payloads with `SAFE_PLAN_INVALID`, enforcing `D1` across every `target.id` on `delete_repository`, and consuming the plan atomically via cross-process `DOCKERHUB_PLAN_SIGNING_SECRET` and the persistent `chmod 0600` anti-replay journal (`DOCKERHUB_PLAN_JOURNAL_FILE`, TTL eviction via `safePlanJournal.ts`).

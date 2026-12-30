# Guardrails `D1`–`D8`, SecOps & Ops-11X Integration

`@sinfallas/mcp-dockerhub-rest` enforces an 8-rule destructive guardrail chain (`D1`–`D8`), deterministic container registry security posture auditing (`HUB-SEC-001..016`), canonical drift snapshots, and direct contract integration with [`ops-11x`](../ops-11x/index.md) and [`qa-11x-hub`](../qa-11x/repos/qa-11x-hub.md).

---

## 1. Destructive Guardrail Chain (`D1`–`D8`)

| Rule | Scope | Fail-Closed Invariant |
| :---: | :--- | :--- |
| **`D1`** | Protected Repositories | Blocks destructive operations on repositories matching `DOCKERHUB_PROTECTED_REPOS` wildcard patterns. |
| **`D2`** | Critical Tag & `N-1` Protection | Protects `latest`, SemVer tags, and the active **`N-1` rollback digest** from accidental pruning or deletion (`D2_PROTECTED_LATEST`, `D2_PROTECTED_SEMVER`, `D2_PROTECTED_N_MINUS_1`); single-tag `hub_delete_tag_plan` throws fail-closed `GUARDRAIL_BLOCKED` (exit `6`) when targeting a protected tag. |
| **`D3`** | Immutable Tags | Verifies repository immutable tag rules before deletion or prune plans (`D3_IMMUTABLE_TAG`); single-tag `hub_delete_tag_plan` throws fail-closed `GUARDRAIL_BLOCKED` (exit `6`) when targeting an immutable tag. |
| **`D4`** | Visibility Escalation | Requires an HMAC-SHA256 Safe Mode plan before changing any repository from `private` to `public`. |
| **`D5`** | Repository Deletion Opt-In | Blocks `hub_delete_repository_plan` unless `DOCKERHUB_ALLOW_REPO_DELETE=true` is explicitly set. |
| **`D6`** | Token & Org Mutation Opt-In | Blocks token and organization/group mutations unless `DOCKERHUB_ALLOW_TOKEN_MUTATIONS=true` or `DOCKERHUB_ALLOW_ORG_MUTATIONS=true` is explicitly set. |
| **`D7`** | Self-Token Lockout *(Non-Overridable)* | Permanently forbids revoking or deleting the active session PAT/OAT so an operator or agent cannot lock itself out. |
| **`D8`** | Shared Digest Honesty | Detects tags sharing an OCI digest with protected tags, emitting explicit warnings and preventing false storage-reclaim assumptions. |

---

## 2. Ops-11X Contract Integration

- **`hub_verify_ops11x_digest` (`OPS-IMG-SYNTHETIC-DIGEST` & `OPS-BACKUP-BEFORE-MUTATE-01`):** Verifies directly against OCI Registry v2 that a release image digest is a real multi-arch `@sha256:<64-hex>` manifest (rejecting synthetic/placeholder digests) and confirms that a distinct retained `N-1` rollback digest exists in Docker Hub before `ops-11x gate` approves a production deployment.
- **Deterministic Posture Engine (`HUB-SEC-001..016`):** Evaluates `16` container-registry hygiene and security checks across repositories, tags, immutability, webhooks (including embedded userinfo and extended query-secret detection in `HUB-SEC-007`), audit logs, and access tokens (combined PAT + organization OAT auditing with normalized `id`/`label`/`resources`/`last_used_at` and never-used stale token checks `> 90d` via `created_at` fallback in `HUB-SEC-012`) — including OCI multi-arch child manifest config resolution (`HUB-SEC-009`), list-endpoint `full_description` hydration, aligned snapshot hydration/pagination caps (`SNAPSHOT_REPO_LIMIT`/`SNAPSHOT_TAG_LIMIT`) shared between `diffNamespaceState` and `auditSecurityPosture` to eliminate false-positive drift, and cryptographic `baseline_file` verification (SHA-256 sidecar + optional Ed25519 via `snapshotHelper.ts`) for `HUB-SEC-016` replacing spoofable `drift_detected`. Missing permissions or unavailable plan features return **`SKIPPED`** truthfully — zero hardcoded `PASS` results.
- **Canonical `0600` Drift Snapshots (`hub_diff_namespace_state`):** Captures and compares canonical namespace state snapshots protected with POSIX `0600` permissions, portable basename `.sha256` sidecars (passing `sha256sum -c` after relocation), and optional Ed25519 signature verification; over Streamable HTTP, all file paths are strictly confined inside `DOCKERHUB_DATA_DIR` (fail-closed `GUARDRAIL_BLOCKED` if unset, plus `dockerhub:mutate`/`dockerhub:admin` RBAC scope for local writes).
- **`0600` SARIF 2.1.0 Compliance Export (`hub_export_compliance_sarif`):** Writes atomic `0600` (`O_CREAT | O_EXCL | O_NOFOLLOW`) `SEC-06`-redacted SARIF 2.1.0 reports plus portable basename `.sha256` sidecars — forwarding `baseline_file` and `ed25519_public_key_file` so `HUB-SEC-016` drift evaluates directly inside SARIF exports, checking symlink ancestors before `mkdirSync` and enforcing `lstatSync` across `fileGuard.ts`, `pathConfinement.ts`, and `safePlanJournal.ts` so dangling symlinks fail closed with `FILE_PERMISSION_ERROR`, and confining all HTTP file I/O inside `DOCKERHUB_DATA_DIR` (requiring `dockerhub:mutate`/`dockerhub:admin` RBAC scope for local writes) for seamless ingestion into [`qa-11x-hub`](../qa-11x/repos/qa-11x-hub.md) and [`qa-11x-compliance-bundle`](../qa-11x/repos/qa-11x-compliance-bundle.md).

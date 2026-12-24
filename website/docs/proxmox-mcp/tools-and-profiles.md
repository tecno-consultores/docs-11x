# Tools, Profiles & Safe Mode (`29` MCP Tools)

`@sinfallas/mcp-proxmox-rest` exposes **29 intention-oriented SRE tools** (`23` read-only/plan/export + `6` opt-in fail-closed Safe Mode v2 mutations). All `29` tools enforce strict per-tool Zod input schemas (`src/mcp/toolSchemas.ts`) and return validated dual `content` + `structuredContent` envelopes (`ToolOutputEnvelopeSchema`) with zero `NOT_CONFIGURED` stubs in the live runtime.

---

## 1. Scoped Toolset Profiles (`PROXMOX_TOOLSET_PROFILE`)

| Profile | Tools & Default Mode | Included Capability Scope |
| :--- | :---: | :--- |
| `sre-ro` *(default)* | **`15`** · Read-Only | Cluster health, Ceph/ZFS storage, workloads, firewall, HA, 360 diagnostics, denylisted RO query, PBS datastores, backup coverage, snapshots/orphans, blast radius, task logs, plus official PVE/PBS API & Admin Guide docs grounding (`2`) |
| `secops-audit` | **`12`** · Read-Only / Export | `30`-directive CIS audit, offline/NVD CVE scan, Ed25519 config drift, SARIF 2.1.0 export, remediation planning & IaC/Ansible bundle export, plus official PVE/PBS docs grounding (`2`) |
| `pbs-backup` | **`10`** · Read-Only (+ opt-in snapshot/backup) | PBS datastore health, RPO/verify coverage, stale snapshots, task logs, official PVE/PBS docs grounding (`2`), plus opt-in `proxmox_manage_snapshot` and `proxmox_trigger_backup_or_verify` |
| `vmware-migration` | **`13`** · Read-Only / Plan | Pre/post VMware→Proxmox readiness audit, storage/network/workload/backup checks, blast radius, remediation planning & bundle export, plus official PVE/PBS docs grounding (`2`) |
| `full` | **`29`** · All Tools | Complete diagnostic, audit, official docs grounding (`2`), Safe Mode mutation (`6`, incl. `proxmox_provision_guest`), and optional legacy Semaphore REST surface (still gated by `PROXMOX_ALLOW_WRITES` + RBAC) |

---

## 2. Complete 29-Tool Catalog

### Read-Only Fleet Diagnostics, PBS & Official Docs Grounding (`15` Tools)

| Tool | Scope | Purpose |
| :--- | :--- | :--- |
| `proxmox_list_targets` | `proxmox:read` | List configured PVE, PBS, and read-only **PDM** (`kind: 'pdm'`) targets with live circuit-breaker state (`CLOSED`/`OPEN`/`HALF_OPEN`). |
| `proxmox_get_cluster_health` | `proxmox:read` | Corosync quorum, online/pressured nodes, failed tasks, and TLS certificate expiry (`<= 30d`). |
| `proxmox_inspect_storage_and_ceph` | `proxmox:read` | ZFS pools, Ceph health/OSDs, LVM/NFS high-usage pools (`>= 85%`), SMART failures, and orphan disks. |
| `proxmox_inspect_workloads` | `proxmox:read` | Paginated (`<= 100`) QEMU/LXC inventory flagging privileged LXCs, missing guest-agent, locked VMs, and IaC tags. |
| `proxmox_inspect_network_and_firewall` | `proxmox:read` | Datacenter/node firewall posture and broad `0.0.0.0/0` exposure on admin ports (`22`, `8006`, `8007`). |
| `proxmox_inspect_ha_and_replication` | `proxmox:read` | Quorum survival and deterministic `N+1` RAM failover headroom calculation. |
| `proxmox_run_360_diagnostics` | `proxmox:read` | One-shot correlated SRE triage combining cluster, storage, physical disks/SMART, Ceph status, workloads, firewall, VM/LXC snapshots, and automatic **cross-target PVE ↔ PBS correlation**. |
| `proxmox_query_readonly` | `proxmox:read` | 5-barrier denylisted read-only `GET /api2/json/*` accepting an allowlisted `query` parameter map, iterative 3x URL-decoding + `NFKC` delimiter blocking (`readonlyGuard.ts`), and strict pagination clamp (`limit <= 100`). |
| `proxmox_inspect_pbs_datastores` | `proxmox:read` | PBS datastore capacity, dedup factor, GC age, verify age, and prune policy posture. |
| `proxmox_audit_backup_coverage` | `proxmox:read` | Automatic **cross-target PVE ↔ PBS correlation** comparing PVE guests against PBS datastore snapshots to flag unprotected workloads, degraded datastores, and RPO/verification violations. |
| `proxmox_inspect_snapshots_and_orphans` | `proxmox:read` | Identify stale snapshots (`> threshold`), locked guests, and orphan disks. |
| `proxmox_get_task_logs` | `proxmox:read` | Fetch paginated UPID task history and redacted log tails for PVE nodes or PBS `localhost`. |
| `proxmox_semaphore_list_templates` | `proxmox:read` | Discover allowlisted curated Ansible templates on Semaphore UI over HTTPS REST (opt-in). |
| `proxmox_search_docs` | `proxmox:read` | `RO_OPEN_WORLD` (all `5` profiles): search official PVE (`pve.proxmox.com/pve-docs/api-viewer/apidoc.js`, `486` paths / `716` methods, `343 KB` gzip) and PBS (`pbs.proxmox.com/docs/api-viewer/apidoc.js`, `255` paths / `374` methods, `114 KB` gzip) REST API schemas plus curated Admin Guide chapters via zero-`eval` bracket-balanced JSON extraction, `24h` positive cache TTL, `5m` negative cooldown, in-flight coalescing, and air-gapped local PVE node fallback (`:8006/pve-docs/api-viewer/apidoc.js`, `source: 'local_node'`). |
| `proxmox_get_doc_topic` | `proxmox:read` | `RO_OPEN_WORLD` (all `5` profiles): fetch full structured REST endpoint contracts (methods, parameters, types, returns, permissions, canonical deep-link URL) or clean plain-text excerpts (`256..32000` chars) from official `pve-docs/` and `pbs.proxmox.com/docs/` HTML chapters under strict HTTPS `:443` DNS/SSRF validation (`<= 8 MiB` `apidoc.js`, `<= 2 MiB` HTML, `PROXMOX_OFFLINE=true` fail-closed). |

### Audit, Risk, Planning & Export (`8` Tools)

| Tool | Scope | Purpose |
| :--- | :--- | :--- |
| `proxmox_run_cis_audit` | `proxmox:audit` | Evaluate `30` PVE + PBS hardening directives with strict `FAIL_CLOSED` on HTTP `403`. |
| `proxmox_check_fleet_cves` | `proxmox:audit` | Match `pve-manager`, `proxmox-backup-server`, `qemu`, and `ceph` against offline + opt-in NVD v2.0 CVEs. |
| `proxmox_diff_config` | `proxmox:audit` | Normalizes baselines and current config (retaining `cpu` so CPU allocation drift is detected), failing closed whenever the adjacent `0600` `.sha256` sidecar is missing, plus optional Ed25519 signature verification. |
| `proxmox_evaluate_change_blast_radius` | `proxmox:read` | Classify quorum, `N+1` RAM, Ceph, and IaC drift impact (`LOW`, `MEDIUM`, `HIGH`, `DESTRUCTIVE`). |
| `proxmox_audit_vmware_migration` | `proxmox:read` | Verify pre/post VMware→Proxmox checklist (VirtIO/SCSI/EFI, VLAN/SDN, storage headroom, guest-agent, PBS backup). |
| `proxmox_export_compliance_sarif` | `proxmox:audit` | Computes CIS reports server-side (no client-supplied `cis_report`), confines writes via `realpath` within `PROXMOX_EXPORT_DIR`, and atomically writes `0600` (`O_CREAT \| O_EXCL \| O_NOFOLLOW`) SARIF 2.1.0 (`SEC-06` redacted) + Ops/[HostGrid](../hostgrid/index.md) Federation Bundle v1 + `.sha256` sidecars. |
| `proxmox_plan_remediation` | `proxmox:read` | **Safe Mode v2:** Stores canonical HMAC-SHA256 signed plans (binding `method`, `endpoint`, `bodySha256`, `guest`, and single-use `nonce`) server-side in a bounded single-use `PlanStore` (`<= 256` entries, `TTL <= 300s`). Returns `plan_id` only — **never** `approvalCode` or `signatureHex` — plus `bpg/proxmox` HCL snippets for IaC guests. |
| `proxmox_export_remediation_bundle` | `proxmox:audit` | Generate dynamic Ansible inventory, **`4` curated Semaphore playbooks** (`CURATED_SEMAPHORE_PLAYBOOKS`) auto-filtered by CIS domain (`PVE-SEC`, `PVE-HA`, `PVE-STOR`, `PBS-BAK`), and OpenTofu `bpg/proxmox` HCL bundle. |

### Opt-In Fail-Closed Safe Mode Mutations (`6` Tools)

| Tool | Scope | Default Guardrails |
| :--- | :--- | :--- |
| `proxmox_provision_guest` | `proxmox:mutate` | **`full` profile, `dry_run=true` default, Safe Mode v2 + `PlanStore` (`100%` `PVEAPIToken`, replacing `bpg/proxmox`):** Provisions unprivileged **LXCs** (`ostemplate` + `ssh-public-keys` using official Ubuntu 26.04 templates) and **QEMU Cloud-Init VMs** (`sshkeys` URL-encoded + `ipconfig0` + `start: true`, 100% hands-free). Because Proxmox `PVE::LXC` rejects `features` from API tokens (`500 only root can set 'features' config`), setting `require_docker_features: true` **never sends `features`**, creates the LXC stopped (`start: false`), and emits a structured `manual_next_step` so the human toggles `Nesting + keyctl` in the UI before starting. Concludes every creation with a live **PBS backup coverage** verification. |
| `proxmox_apply_planned_change` | `proxmox:mutate` | **Safe Mode v2 (Breaking, `src/proxmox/liveSafeMode.ts`):** Accepts `plan_id` only (removed caller-supplied `signed_plan` and self-approvable `explicit_approved`). Under `PROXMOX_APPROVAL_MODE=code-only` (default), an independent 128-bit Base32 code is emitted exclusively to server `stderr`; under `elicitation-required`, invokes real MCP SDK `elicitInput` (`APPROVAL_UNAVAILABLE` if unsupported); `auto` is **stdio-only** (rejected on HTTP with `EXIT_CONFIG`). Uses `guest` exclusively from the signed plan (`enable_guest_firewall` targets `/api2/json/nodes/{n}/{qemu\|lxc}/{id}/firewall/options`), preserves pre-mutation snapshots (`preSnapshotId`), returns `applied: 'unknown'` on `UPID_TIMEOUT` without destructive auto-rollback, and permanently rejects writes on `kind: 'pdm'`. |
| `proxmox_manage_snapshot` | `proxmox:mutate` | `dry_run=true` default (previews allowed without `PROXMOX_ALLOW_WRITES=true`, zero mutating network calls); `create` / `rollback` / `delete` gated by protected-tag lock and bounded UPID polling. |
| `proxmox_trigger_backup_or_verify` | `proxmox:mutate` | `dry_run=true` default (previews allowed without `PROXMOX_ALLOW_WRITES=true`); triggers PVE `vzdump` or PBS `verify` with bounded UPID polling. |
| `proxmox_live_migrate_workload` | `proxmox:mutate` | `dry_run=true` default (previews allowed without `PROXMOX_ALLOW_WRITES=true`); blocks protected tags and `DESTRUCTIVE` blast-radius assessments before live migration. |
| `proxmox_semaphore_run_template` | `proxmox:semaphore` | Optional legacy Semaphore connector (`snake_case` inputs `template_id`, `dry_run_task_id`); enforces `SEMAPHORE_ALLOWED_TEMPLATE_IDS` and requires a single-use `15m` TTL `--check` `dry_run_task_id` binding + triple-lock write gate before live `apply` (`dry_run=true` allowed without `PROXMOX_ALLOW_WRITES=true`). |

---

## 3. Triple-Lock Write Gate & Bounded UPID Polling

Every mutation checks **all three locks** before issuing a remote HTTP request:

1. Global environment flag `PROXMOX_ALLOW_WRITES=true` (defaults to `false`).
2. Per-target `allow_writes: true` inside the `0600` fleet inventory.
3. Authenticated principal RBAC scope (`proxmox:mutate` or `proxmox:semaphore`) — enforced uniformly on both HTTP and stdio via `PROXMOX_STDIO_SCOPES` (synthesizing a `ScopedPrincipal`, default `proxmox:read,proxmox:audit`).

Read-only `dry_run=true` previews are allowed without `PROXMOX_ALLOW_WRITES=true` and issue zero mutating network calls.

Live Proxmox operations returning a task UPID are tracked via `pollUpidTask` by extracting the execution node directly from the UPID (`UPID:<node>:...`), polling `/api2/json/nodes/{node}/tasks/{upid}/status` with exponential backoff up to `PROXMOX_TASK_TIMEOUT_MS` (default `600000`, minimum `180000`), treating both `OK` and `WARNINGS: <n>` as success (recording warnings), fetching redacted `/log` tails, and **never rolling back on `UPID_TIMEOUT`** (returning `applied: 'unknown'` with UPID and node for operator inspection).

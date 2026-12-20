# Tools, Profiles & Safe Mode (`26` MCP Tools)

`@sinfallas/mcp-proxmox-rest` exposes **26 intention-oriented SRE tools** (`21` read-only/plan/export + `5` opt-in fail-closed mutations). Every tool returns validated dual `content` + `structuredContent` envelopes (`ToolOutputEnvelopeSchema`) with zero `NOT_CONFIGURED` stubs in the live runtime.

---

## 1. Scoped Toolset Profiles (`PROXMOX_TOOLSET_PROFILE`)

| Profile | Tools & Default Mode | Included Capability Scope |
| :--- | :---: | :--- |
| `sre-ro` *(default)* | **`13`** · Read-Only | Cluster health, Ceph/ZFS storage, workloads, firewall, HA, 360 diagnostics, denylisted RO query, PBS datastores, backup coverage, snapshots/orphans, blast radius, task logs |
| `secops-audit` | **`10`** · Read-Only / Export | `30`-directive CIS audit, offline/NVD CVE scan, Ed25519 config drift, SARIF 2.1.0 export, remediation planning & IaC/Ansible bundle export |
| `pbs-backup` | **`8`** · Read-Only (+ opt-in snapshot/backup) | PBS datastore health, RPO/verify coverage, stale snapshots, task logs, plus opt-in `proxmox_manage_snapshot` and `proxmox_trigger_backup_or_verify` |
| `vmware-migration` | **`11`** · Read-Only / Plan | Pre/post VMware→Proxmox readiness audit, storage/network/workload/backup checks, blast radius, remediation planning & bundle export |
| `full` | **`26`** · All Tools | Complete diagnostic, audit, Safe Mode mutation (`5`), and opt-in Semaphore REST surface (still gated by `PROXMOX_ALLOW_WRITES` + RBAC) |

---

## 2. Complete 26-Tool Catalog

### Read-Only Fleet Diagnostics & PBS (`13` Tools)

| Tool | Scope | Purpose |
| :--- | :--- | :--- |
| `proxmox_list_targets` | `proxmox:read` | List configured PVE, PBS, and read-only **PDM** (`kind: 'pdm'`) targets with live circuit-breaker state (`CLOSED`/`OPEN`/`HALF_OPEN`). |
| `proxmox_get_cluster_health` | `proxmox:read` | Corosync quorum, online/pressured nodes, failed tasks, and TLS certificate expiry (`<= 30d`). |
| `proxmox_inspect_storage_and_ceph` | `proxmox:read` | ZFS pools, Ceph health/OSDs, LVM/NFS high-usage pools (`>= 85%`), SMART failures, and orphan disks. |
| `proxmox_inspect_workloads` | `proxmox:read` | Paginated (`<= 100`) QEMU/LXC inventory flagging privileged LXCs, missing guest-agent, locked VMs, and IaC tags. |
| `proxmox_inspect_network_and_firewall` | `proxmox:read` | Datacenter/node firewall posture and broad `0.0.0.0/0` exposure on admin ports (`22`, `8006`, `8007`). |
| `proxmox_inspect_ha_and_replication` | `proxmox:read` | Quorum survival and deterministic `N+1` RAM failover headroom calculation. |
| `proxmox_run_360_diagnostics` | `proxmox:read` | One-shot correlated SRE triage combining cluster, storage, physical disks/SMART, Ceph status, workloads, firewall, VM/LXC snapshots, and automatic **cross-target PVE ↔ PBS correlation**. |
| `proxmox_query_readonly` | `proxmox:read` | 5-barrier denylisted read-only `GET /api2/json/*` with strict pagination clamp (`limit <= 100`). |
| `proxmox_inspect_pbs_datastores` | `proxmox:read` | PBS datastore capacity, dedup factor, GC age, verify age, and prune policy posture. |
| `proxmox_audit_backup_coverage` | `proxmox:read` | Automatic **cross-target PVE ↔ PBS correlation** comparing PVE guests against PBS datastore snapshots to flag unprotected workloads, degraded datastores, and RPO/verification violations. |
| `proxmox_inspect_snapshots_and_orphans` | `proxmox:read` | Identify stale snapshots (`> threshold`), locked guests, and orphan disks. |
| `proxmox_get_task_logs` | `proxmox:read` | Fetch paginated UPID task history and redacted log tails for PVE nodes or PBS `localhost`. |
| `proxmox_semaphore_list_templates` | `proxmox:read` | Discover allowlisted curated Ansible templates on Semaphore UI over HTTPS REST (opt-in). |

### Audit, Risk, Planning & Export (`8` Tools)

| Tool | Scope | Purpose |
| :--- | :--- | :--- |
| `proxmox_run_cis_audit` | `proxmox:audit` | Evaluate `30` PVE + PBS hardening directives with strict `FAIL_CLOSED` on HTTP `403`. |
| `proxmox_check_fleet_cves` | `proxmox:audit` | Match `pve-manager`, `proxmox-backup-server`, `qemu`, and `ceph` against offline + opt-in NVD v2.0 CVEs. |
| `proxmox_diff_config` | `proxmox:audit` | Canonicalize volatile-stripped config and verify drift against `0600` `.sha256` + optional Ed25519 signature. |
| `proxmox_evaluate_change_blast_radius` | `proxmox:read` | Classify quorum, `N+1` RAM, Ceph, and IaC drift impact (`LOW`, `MEDIUM`, `HIGH`, `DESTRUCTIVE`). |
| `proxmox_audit_vmware_migration` | `proxmox:read` | Verify pre/post VMware→Proxmox checklist (VirtIO/SCSI/EFI, VLAN/SDN, storage headroom, guest-agent, PBS backup). |
| `proxmox_export_compliance_sarif` | `proxmox:audit` | Write local `0600` SARIF 2.1.0 (`SEC-06` redacted) + Ops/HostGrid Federation Bundle v1 + `.sha256` sidecars. |
| `proxmox_plan_remediation` | `proxmox:read` | Build HMAC-SHA256 signed remediation plan (`TTL <= 300s`), approval code, and `bpg/proxmox` HCL snippet for IaC guests. |
| `proxmox_export_remediation_bundle` | `proxmox:audit` | Generate dynamic Ansible inventory, **`4` curated Semaphore playbooks** (`CURATED_SEMAPHORE_PLAYBOOKS`) auto-filtered by CIS domain (`PVE-SEC`, `PVE-HA`, `PVE-STOR`, `PBS-BAK`), and OpenTofu `bpg/proxmox` HCL bundle. |

### Opt-In Fail-Closed Safe Mode Mutations (`5` Tools)

| Tool | Scope | Default Guardrails |
| :--- | :--- | :--- |
| `proxmox_apply_planned_change` | `proxmox:mutate` | Default live Safe Mode callbacks (`src/proxmox/liveSafeMode.ts` + `ProxmoxRestClient.putJson`) wired automatically in `serve`: HMAC & `TTL <= 300s`, `PROXMOX_APPROVAL_MODE`, protected tags, pre-mutation VM/LXC snapshot or config backup, `POST`/`PUT` + UPID polling, `GET` post-fix verify, automatic rollback, denylist guard, and permanent write rejection on `kind: 'pdm'`. |
| `proxmox_manage_snapshot` | `proxmox:mutate` | `dry_run=true` default; `create` / `rollback` / `delete` gated by protected-tag lock and bounded UPID polling. |
| `proxmox_trigger_backup_or_verify` | `proxmox:mutate` | `dry_run=true` default; triggers PVE `vzdump` or PBS `verify` with bounded UPID polling. |
| `proxmox_live_migrate_workload` | `proxmox:mutate` | `dry_run=true` default; blocks protected tags and `DESTRUCTIVE` blast-radius assessments before live migration. |
| `proxmox_semaphore_run_template` | `proxmox:semaphore` | Enforces `SEMAPHORE_ALLOWED_TEMPLATE_IDS` and requires a prior `--check` `dry_run_task_id` receipt before live `apply`. |

---

## 3. Triple-Lock Write Gate & Bounded UPID Polling

Every mutation checks **all three locks** before issuing a remote HTTP request:

1. Global environment flag `PROXMOX_ALLOW_WRITES=true` (defaults to `false`).
2. Per-target `allow_writes: true` inside the `0600` fleet inventory.
3. Authenticated principal RBAC scope (`proxmox:mutate` or `proxmox:semaphore`).

Live Proxmox operations returning a task UPID are tracked via `pollUpidTask` against `/api2/json/nodes/{node}/tasks/{upid}/status` with bounded `maxPolls <= 60`, fetching redacted `/log` tails and failing closed (`TRANSPORT_ERROR`, exit code `4`) on timeout or non-`OK` `exitstatus`.

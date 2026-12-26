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
| `proxmox_get_cluster_health` | `proxmox:read` | Corosync quorum, online/pressured nodes, additive compact `nodes[]` summary (`cpuCores`, `ramTotalGb`, `ramUsedGb`, `ramAvailGb`), failed tasks, and TLS certificate expiry (`<= 30d`). |
| `proxmox_inspect_storage_and_ceph` | `proxmox:read` | ZFS pools, Ceph health/OSDs, additive compact `storages[]` summary (`totalGb`, `usedGb`, `availGb`, `content`), LVM/NFS high-usage pools (`>= 85%`), SMART failures, and orphan disks. |
| `proxmox_inspect_workloads` | `proxmox:read` | Paginated (`<= 100`) QEMU/LXC inventory flagging privileged LXCs, missing guest-agent, locked VMs, and IaC tags. |
| `proxmox_inspect_network_and_firewall` | `proxmox:read` | Additive per-node `bridges[]` summary (`node`, `iface`, `active`, `cidr`/`address`, `vlanAware`, `bridgePorts`), datacenter/node firewall posture, and broad `0.0.0.0/0` exposure on admin ports (`22`, `8006`, `8007`). |
| `proxmox_inspect_ha_and_replication` | `proxmox:read` | Quorum survival and deterministic `N+1` RAM failover headroom calculation. |
| `proxmox_run_360_diagnostics` | `proxmox:read` | One-shot correlated SRE triage combining cluster (`nodes[]`), storage (`storages[]`), physical disks/SMART, Ceph status, workloads, network (`bridges[]`) & firewall, VM/LXC snapshots, and automatic **cross-target PVE ↔ PBS correlation**. |
| `proxmox_query_readonly` | `proxmox:read` | 5-barrier denylisted read-only `GET` requiring the mandatory `/api2/json/` prefix (strictly fail-closed, no auto-prepending), accepting an allowlisted `query` parameter map (`READONLY_ALLOWED_QUERY_KEYS`, incl. `content`, `timeframe`, `cf`, `target`), iterative 3x URL-decoding + `NFKC` delimiter blocking (`readonlyGuard.ts`), and strict pagination clamp (`limit <= 100`). |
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
| `proxmox_plan_remediation` | `proxmox:read` | **Safe Mode v2:** Stores canonical HMAC-SHA256 signed plans (binding `method`, `endpoint`, `bodySha256`, `guest`, and single-use `nonce`) alongside a frozen server-side copy of `plannedBody` in a bounded single-use `PlanStore` (`<= 256` entries, `TTL <= 300s`) for `plan_id` hydration at apply time. Returns `plan_id` and public metadata only — **never** `approvalCode`, `signatureHex`, or `plannedBody` — plus `bpg/proxmox` HCL snippets for IaC guests. |
| `proxmox_export_remediation_bundle` | `proxmox:audit` | Generate dynamic Ansible inventory, **`4` curated Semaphore playbooks** (`CURATED_SEMAPHORE_PLAYBOOKS`) auto-filtered by CIS domain (`PVE-SEC`, `PVE-HA`, `PVE-STOR`, `PBS-BAK`), and OpenTofu `bpg/proxmox` HCL bundle. |

### Opt-In Fail-Closed Safe Mode Mutations (`6` Tools)

| Tool | Scope | Default Guardrails |
| :--- | :--- | :--- |
| `proxmox_provision_guest` | `proxmox:mutate` | **`full` profile, `dry_run=true` default, Safe Mode v2 + `PlanStore` (`100%` `PVEAPIToken`, replacing `bpg/proxmox`):** Computes accurate Linux RAM headroom (`memory.available` → `total - used` → `memory.free`) so reclaimable page cache never triggers false shortages. Provisions unprivileged **LXCs** via mutually exclusive `ostemplate` (official Ubuntu 26.04 templates + `ssh-public-keys`) or **curated LXC template cloning** (`template_vmid`, `POST /api2/json/nodes/{node}/lxc/{template_vmid}/clone` with `full: 1`), and **QEMU Cloud-Init VMs** (`sshkeys` URL-encoded + `ipconfig0` + `start: true`, 100% hands-free). On LXC template clones, preflight requires `template === 1` and blocks privileged templates (`unprivileged === 0`) unless `approve_privileged_lxc: true`; `ssh_public_keys` is optional exclusively on LXC clones and rejected fail-closed (`INVALID_CONFIG`) if supplied (PVE REST API inherits keys baked into the template); grow-only `PUT /resize` on `rootfs` runs only when `disk_gb` is explicitly provided (inheriting template `rootfs` size when omitted and rejecting shrink fail-closed). Because Proxmox `PVE::LXC` rejects `features` from API tokens (`500 only root can set 'features' config`), `require_docker_features: true` **never sends `features`** — on `ostemplate` creates it leaves the CT stopped (`start: false`) with a structured `manual_next_step` (`Nesting + keyctl`), whereas on an LXC clone whose source template already declares both `nesting=1` and `keyctl=1`, `manual_next_step` is omitted and `start: true` starts the CT directly. Supports optional HMAC-signed (`bodySha256`) `swap_mb` (`0..1048576`) and `nameserver` (validated IPv4/IPv6 list) exclusively on `kind: "lxc"` (rejected fail-closed on QEMU), plus `onboot` and `description` (`<= 512` printable chars) for LXC & QEMU (`network.firewall` defaults to `true`, `firewall=1`). Concludes every creation with a live **PBS backup coverage** verification. |
| `proxmox_apply_planned_change` | `proxmox:mutate` | **Safe Mode v2 (Breaking, `src/proxmox/liveSafeMode.ts`, `src/proxmox/firewallRuleRollback.ts`):** Accepts `plan_id` only (removed caller-supplied `signed_plan` and self-approvable `explicit_approved`) and **hydrates omitted `endpoint`, `method`, and `body` directly from server-side `PlanStore`** while enforcing strict anti-tampering validation (`PERMISSION_DENIED`) if any caller-supplied value differs from the HMAC-signed plan. Under `PROXMOX_APPROVAL_MODE=code-only` (default), an independent 128-bit Base32 code is emitted exclusively to server `stderr`; under `elicitation-required`, invokes real MCP SDK `elicitInput` (`APPROVAL_UNAVAILABLE` if unsupported); `auto` is **stdio-only** (rejected on HTTP with `EXIT_CONFIG`). Uses `guest` exclusively from the signed plan (`enable_guest_firewall` targets `/api2/json/nodes/{n}/{qemu\|lxc}/{id}/firewall/options`), enforces authoritative protected-tag checks (`prod`/`protected`/`quorum`/`pinned`) before any pre-mutation snapshot, and preserves `preSnapshotId`. Eligible fallback endpoints cover `PUT /api2/json/nodes/{node}/{qemu\|lxc}/{vmid}/(config\|firewall/options)`, `POST .../firewall/rules`, and `PUT .../firewall/rules/{pos}` (strictly when `moveto` is absent): before attempting `POST .../snapshot`, runs a proactive `VM.Audit` capability check (`GET .../feature?feature=snapshot`), skipping `POST .../snapshot` directly when `hasFeature` is `0`/`false` (e.g., `ext4`/`dir`/`.raw` or thick-LVM storage) to avoid failed `vzsnapshot`/`qmsnap` Task Log entries, emitting `snapshot_fallback: "config_only_storage_unsupported"` in `warnings` and capturing a `cfg_*` fallback snapshot; only non-auth HTTP `400`/`404`/`405`/`501` unavailability on `/feature` falls through to `POST .../snapshot` (retaining reactive `SNAPSHOT_UNSUPPORTED_RE` fallback as defense-in-depth). On post-fix failure (`verifyActionPostFix` supports JSON array payloads from `GET .../firewall/rules`), restores deterministically: `executeConfigRollback` restores prior values and sends `delete` for newly added keys (`PUT .../firewall/rules/{pos}` excludes volatile `pos`/`digest`/`ipversion` and never replays stale `digest`), while `POST .../firewall/rules` verifies exact `+1` rule count, insertion index (`body.pos` or `0`), normalized body match, and 1-to-1 surrounding rules before issuing `DELETE .../firewall/rules/{pos}` (with `?digest=<sha1>` when exposed) + post-delete `GET` verification, aborting safely (`rolledBack: false`, zero `DELETE`) on any mismatch or concurrent edit. Protected tags, `moveto`, migrations, disk resize, aliases, HTTP `401`/`403`, `PERMISSION_DENIED`, `UPID_TIMEOUT`, and TLS/SSRF/network errors remain strictly `FAIL_CLOSED`. Returns `applied: 'unknown'` on `UPID_TIMEOUT` without destructive auto-rollback, and permanently rejects writes on `kind: 'pdm'`. |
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

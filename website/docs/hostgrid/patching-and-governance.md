# Governed Patching, Rollback Prefetch & Service-Layer RBAC

HostGrid enforces defense-in-depth over every package mutation: agents run **read-only by default**, dry-runs prefetch offline rollback packages before human approval, and every transition is recorded in the immutable WORM audit log.

---

## 1. 5-Stage `PatchPlan` State Machine

```text
  DRAFT ──▶ REPO_PRECHECK ──▶ DRY_RUN_READY ──▶ PENDING_APPROVAL ──▶ APPROVED
                │                  │                    │                │
                ▼                  ▼                    ▼                ▼
         FAILED_PRECHECK    FAILED_DRY_RUN     REJECTED / CANCELLED  CANARY_WAVE
                                                                         │
                                                                         ▼
                                                                ROLLOUT_IN_PROGRESS
                                                                   │            │
                                                                   ▼            ▼
                                                               COMPLETED   ROLLED_BACK
```

1. **Stage 1 — Repository & GPG Precheck (`REPO_PRECHECK` / `FAILED_PRECHECK`):** Agents verify live repository reachability (`access_ok`) and GPG signature validity (`gpg_verified`) before simulating updates.
2. **Stage 2 — Mandatory `Dry-Run` & Active Offline Prefetch (`DRY_RUN_READY` / `FAILED_DRY_RUN`):** Non-destructive simulation evaluates exact package version changes and invokes `SaveRollbackCacheWithPrefetch` to store rollback packages under `/var/lib/hostgrid/rollback/<plan_id>/`, reporting `rollback_coverage` (`full_offline`, `partial_offline`, or `online_only`) in `DryRunReport` and `AgentPatchJobResultRequest`.
3. **Stage 3 — `Maker-Checker` + Step-Up MFA (`PENDING_APPROVAL` → `APPROVED` / `REJECTED` / `CANCELLED`):** Requires an explicit human approval where **`approver != creator`** plus a live **Step-Up MFA** header (`X-HostGrid-StepUp-Code`: 6-digit TOTP or 19-character recovery code). Plans can be auditably cancelled via `POST /api/v1/patching/plans/{plan_id}/cancel`.
4. **Stage 4 — Progressive Canary Waves (`CANARY_WAVE` → `ROLLOUT_IN_PROGRESS` → `COMPLETED`):** Controlled by `canary_percent`, `max_wave_percent`, and `max_failed_hosts`. Agents only mutate packages when explicitly launched with `--allow-mutation` (`processPendingPatchJobs` honors `ctx.Err()` cancellation cleanly); `hostgrid-agent.service` and SysVinit run with `UMask=0022` (omitting `RestrictSUIDSGID` and `ProtectKernelModules` while retaining `0600` log/PID/FIFO permissions and preserving `/etc/hostgrid` `0750 root:hostgrid` on co-located relay hosts, with `/opt/hostgrid/tools` `0700`) so SUID, kernel, and `postinst` mutations succeed reliably.
5. **Stage 5 — Decoupled `Safe Mode` Rollback (`ROLLED_BACK`):** Monitors critical service health across `systemd`, `SysVinit` (with a blocklist preventing invocation of destructive control scripts `halt`, `reboot`, `rc`, `rcS`, `single`, `umountfs`), and `OpenRC`; if a service fails or a host breaches thresholds (`rollback_on_unreachable`), rollback runs inside a **decoupled context (`context.WithoutCancel`)** so cancellation or transient disconnects never abort recovery.

---

## 2. Package Manager Matrix & Real Debian Verification

| Package Manager | Distributions | Offline Rollback Prefetch (`SaveRollbackCacheWithPrefetch`) | Verification Proof |
| :--- | :--- | :--- | :--- |
| **`apt` / `dpkg`** | Debian, Ubuntu LTS | `apt-get -q download` into `/var/lib/hostgrid/rollback/<plan_id>/` (SBOM & agentless also track `apt-mark hold` / `Status: hold ok installed`) | Verified unmocked via `make test-patching-real` (`scripts/test-patching-real-distros.sh` + `agent/internal/updater/real_deb_test.go`, build tag `real_distro`): real `apt-get` upgrade, SUID `04755` / `postinst` `0644` verification under `UMask=0022`, Safe Mode failure detection, and real `dpkg -i` downgrade (`2.0.0 → 1.0.0`) inside ephemeral offline Debian. |
| **`dnf` / `yum`** | RHEL, Rocky, AlmaLinux, Fedora | `dnf download` into per-plan rollback cache (incl. `var/cache/libdnf5` for DNF5 rollback cache) | Native repo/GPG verification + version-pinned rollback execution. |
| **`zypper`** | SUSE Linux Enterprise, openSUSE | `zypper download` into per-plan rollback cache | Non-interactive precheck, global `-v` dry-run (`--non-interactive -v update --dry-run --`), and `pkg=ver` rollback syntax. |
| **`apk`** | Alpine Linux | `apk fetch` into per-plan rollback cache | Offline `.apk` cache prefetch + Safe Mode health checks. |

**`rollback_coverage` Indicators:**
- `full_offline`: Every targeted package's current version was prefetched and checksum-verified locally for air-gapped rollback.
- `partial_offline`: A subset of previous package versions is cached locally; remaining versions require repository access during rollback.
- `online_only`: Rollback depends on repository availability (surfaced prominently before `Maker-Checker` approval).

!!! info "Day-0/Day-1 (`myapt`) vs. Day-2 (`HostGrid`) Boundary (`OPS-DEPLOY-GATE-01`)"
    [`myapt`](../myapt/index.md) (`MIT`) handles Day-0/Day-1 DEB822 repository setup (`Signed-By: /etc/apt/keyrings/myapt-*.asc`) and initial package installation with zero shared code against `HostGrid` (`GPL-3.0-only`). Once `/etc/hostgrid/agent.json` is present on an enrolled node (detected via fail-closed `os.stat()`), `myapt` automatically blocks `upgrade`, `remove`, `autoremove`, `fix`, `hold`, and `unhold` (`exit 6`) and directs operators to `propose_patch_plan` (unless explicitly overridden with `--allow-managed-host`), while keeping `install` and read-only queries (incl. `list --held`) allowed.

---

## 3. Service-Layer RBAC (`4` Roles)

RBAC is enforced strictly in the Python domain service layer (`server/app/core/rbac.py`) — shared identically by the REST API, Web Console, and `hostgrid-mcp`:

| Role | Scope & Permitted Actions | Explicit Restrictions |
| :--- | :--- | :--- |
| **`viewer`** | Read-only fleet inventory, host detail, drift, findings, CVEs, EOL catalog, reports (`json`/`sarif`/`markdown`/`html`), Prometheus `/telemetry`, `list_patch_plans`, and WORM audit chain verification (`verify_worm_audit`). | Cannot create enrollment tokens, import snapshots, propose/approve patch plans, or mutate users/vault/webhooks. |
| **`operator`** | All `viewer` permissions plus host metadata edits, `.bundle`/agentless imports, registering **new** tool bundles (`POST /api/v1/bundles/register`), enrollment token lifecycle, creating/cancelling `PatchPlan` drafts (`propose_patch_plan`), executing approved rollouts, and viewing alert delivery logs. | **Cannot approve patch plans** (blocked at `APPROVER_OR_ADMIN` and `approver != creator`), **cannot overwrite or reactivate an existing `(tool_name, version, arch)` bundle** (`403 Forbidden` + WORM `AU-2` audit event), and cannot manage users, rotate Vault keys, or import CVE/EOL feeds. |
| **`approver`** | All `viewer` permissions plus **approving or rejecting `PatchPlan` proposals** (`APPROVER_OR_ADMIN` + mandatory Step-Up MFA + `approver != creator`). | Cannot create patch plans (separation of duties), manage users, or administer Vault/feeds. |
| **`admin`** | Full platform administration: RBAC user lifecycle (`/api/v1/users`), offline CVE/EOL feed imports and async fleet rescans, Vault AES-256-GCM keyring rotation (`/api/v1/vault/rotate-secrets` + Step-Up MFA), overwriting/reactivating existing tool bundles (`POST /api/v1/bundles/register`), webhook CRUD, retention pruning, and host decommissioning. | Still subject to **`approver != creator`** separation of duties (an admin who created a `PatchPlan` cannot self-approve it) and WORM immutability triggers. |

Next: [Security, DISA STIG & MCP (10)](security-and-mcp.md) · [Quickstart & HA Deployment](quickstart-and-deployment.md).

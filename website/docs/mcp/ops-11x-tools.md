# Ops-11X MCP Tools (8 Frozen Ceiling)

- **Package:** [`@sinfallas/mcp-ops-11x`](https://www.npmjs.com/package/@sinfallas/mcp-ops-11x) **`v1.0.2`** live on npmjs (`npx -y @sinfallas/mcp-ops-11x --stdio`, `bin: mcp-ops-11x`, Node `>= 22.0.0`, `tools/list <= 5 KB`)
- **Constitutional Ceiling (`OPS-DEPLOY-GATE-01`):** Strictly frozen at **`8/8` tools** (`7` read-only/plan/gate + `1` opt-in local template scaffold). Zero live SSH, zero `ansible-playbook`, zero `tofu apply`, zero remote `docker compose up`.

---

## 1. All 8 Frozen MCP Tools

| # | Tool Name | Mode | Key Parameters |
| :-: | :--- | :--- | :--- |
| 1 | `inspect_infra_topology` | Offline RO (`readOnlyHint: true`) | `workspace_path`, `topology_path?` |
| 2 | `audit_infra_hardening` | Offline RO (`readOnlyHint: true`) | `workspace_path`, `external_sarif_paths?`, `detail?: "summary"\|"full"`, `limit? (1..50)`, `offset?` |
| 3 | `evaluate_deploy_gate` | Offline RO (`readOnlyHint: true`) | `workspace_path`, `topology_path`, `target_app`, `image_digest`, `rollback_digest?`, `attestation_path?`, `fleet_lock_path?`, `backup_verified?` |
| 4 | `generate_release_runbook` | Offline RO (`readOnlyHint: true`) | `workspace_path`, `topology_path`, `verdict_path`, `format?: "json"\|"markdown"` |
| 5 | `bootstrap_or_merge_ops` | Local Scaffold (`destructiveHint: false`) | `workspace_path`, `client`, `provider?`, `profile?`, `dry_run?` (`true` default), **`confirm_local_write?`**, `write_examples_on_conflict?` |
| 6 | `analyze_plan_blast_radius` | Offline RO (`readOnlyHint: true`) | `workspace_path`, `plan_path`, `backup_override_verified?` |
| 7 | `verify_dr_backup_restore` | Offline RO (`readOnlyHint: true`) | `workspace_path`, `topology_path`, `report_path?`, `max_age_hours?`, `max_rto_seconds?` |
| 8 | `audit_live_drift` | Offline / Opt-in RO (`readOnlyHint: true`) | `workspace_path`, `topology_path`, `observed_state_path?`, `target_url?`, `allow_live_ro?`, `timeout_seconds? (<=5)`, `detail?`, `limit?`, `offset?` |

---

## 2. Security Confinement & Write Guardrails

- **`OPS11X_WORKSPACE_ROOTS` (`pathGuard.ts`):** Colon-separated env allowlist defaulting to `[process.cwd()]`. Enforces `SEC-PATH-01`: rejects NUL bytes, `..` segments, symlink chains (`> 16`), dangling symlinks, and any `realpathSync` escape outside allowed roots.
- **`confirm_local_write` Guard:** Calling `bootstrap_or_merge_ops` with `dry_run: false` without `confirm_local_write: true` fails closed with `OPS-DEPLOY-GATE-01` before writing anything. Existing production files are never overwritten (`status: "skipped_existing"`, optional `.ops-11x.example` sidecar).
- **Allowlisted Python Bridge (`engineBridge.ts`):** Executes `execFileSync("python3", ["-m", moduleName, ...])` strictly against `8` allowlisted modules with zero shell interpolation, `QA_OFFLINE=1`, `NO_COLOR=1`, 30s timeout, and 8 MiB max buffer.
- **Dual CLI/MCP Anti-Hang (`QA-CLI-TTY-01`):** `npx -y @sinfallas/mcp-ops-11x --stdio` launches MCP transport; `npx -y @sinfallas/mcp-ops-11x --json` prints the 8-tool catalog; bare TTY invocation prints help and exits `0`.

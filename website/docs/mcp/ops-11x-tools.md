# Ops-11X MCP Tools (9 Frozen Ceiling)

- **Package:** [`@sinfallas/mcp-ops-11x`](https://www.npmjs.com/package/@sinfallas/mcp-ops-11x) live on npmjs & Official MCP Registry ([`io.github.tecno-consultores/mcp-ops-11x`](https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.tecno-consultores/mcp-ops-11x), `npx -y @sinfallas/mcp-ops-11x@latest --stdio`, `bin: mcp-ops-11x`, Node `>= 22.0.0`, `tools/list <= 5 KB`, `--test-coverage-branches=95`)
- **Core Engine Prerequisite:** [`ops-11x`](https://pypi.org/project/ops-11x/) on PyPI (`Python >= 3.12` pure stdlib, `0` external deps)
- **Constitutional Ceiling (`OPS-DEPLOY-GATE-01` & `contracts/v2.1.0-freeze.json` + preserved `v2.0.0`):** Strictly frozen at **`9/9` tools** (`8` read-only/plan/gate/verify + `1` opt-in local template scaffold with `dry_run=true` default, `tools/list <= 6 KB`, explicit `openWorldHint`, `OPS11X_REQUIRE_HMAC="1"` default in `server.json`). Lightweight adapter with **zero embedded SSH client**, **zero live `tofu apply`**, and **zero remote `docker compose up`**.

---

## 1. Thin TypeScript Adapter & PyPI Prerequisite

`@sinfallas/mcp-ops-11x` is a **thin Node/TypeScript MCP adapter** (`@modelcontextprotocol/sdk` + `zod`). It **does NOT reimplement any infrastructure rules**: it validates Zod schemas, enforces `OPS11X_WORKSPACE_ROOTS` (`SEC-PATH-01`), and delegates every call to the PyPI Python engine [`ops-11x`](../ops-11x/engine-and-rules.md) via async `engineBridge.ts`:

```text
AI Agent (stdio) ─▶ @sinfallas/mcp-ops-11x (Node/TS) ─▶ engineBridge.ts ─▶ ops-11x (PyPI Python) ─▶ JSON <= 8 KB + SARIF 2.1.0 offline
```

### Mandatory Prerequisite Before Running `npx -y @sinfallas/mcp-ops-11x`

Install the pure-stdlib Python engine once on the same machine:

```bash
uv tool install ops-11x
# Alternative:
pip install ops-11x
```

### Deterministic 4-Step Resolution Order (`engineBridge.ts`)

When executing an allowlisted module, `engineBridge.ts` resolves the Python interpreter in this exact deterministic order:

1. **`OPS11X_PYTHON_BIN` environment variable** — explicit interpreter override (highest priority).
2. **Local monorepo checkout (`engine/__init__.py`)** — if running from a source checkout alongside `mcp-server/`, probes `python3.15` → `python3.14` → `python3.13` → `python3.12` → `python3` on `PATH` with `PYTHONPATH` scoped to the repo root.
3. **`ops-11x` executable on `PATH`** — verifies `isAbsolute` + `X_OK` and safely reads up to `1024 B` of its `#!` shebang to resolve isolated `uv tool` / `pipx` virtualenvs automatically without leaking `PYTHONPATH`.
4. **System `python3` fallback** — for global/venv `pip install ops-11x` installations.

### MCP Client Configuration Example

```json
{
  "mcpServers": {
    "ops-11x": {
      "command": "npx",
      "args": ["-y", "@sinfallas/mcp-ops-11x", "--stdio"],
      "env": {
        "OPS11X_WORKSPACE_ROOTS": "/path/to/client-ops"
      }
    }
  }
}
```

!!! tip "Custom Virtualenv Override"
    If `ops-11x` is installed inside a non-`PATH` virtual environment, add `"OPS11X_PYTHON_BIN": "/path/to/venv/bin/python3"` inside the `"env"` block above.

---

## 2. All 9 Frozen MCP Tools

| # | Tool Name | Mode | Key Parameters |
| :-: | :--- | :--- | :--- |
| 1 | `inspect_infra_topology` | Offline RO (`readOnlyHint: true`) | `workspace_path`, `topology_path?` |
| 2 | `audit_infra_hardening` | Offline RO (`readOnlyHint: true`) | `workspace_path`, `external_sarif_paths?`, `detail?: "summary"\|"full"`, `limit? (1..50)`, `offset?` |
| 3 | `evaluate_deploy_gate` | Offline RO (`readOnlyHint: true`) | `workspace_path`, `topology_path`, `target_app`, `image_digest`, `rollback_digest?`, `attestation_path?`, `fleet_lock_path?`, **`dr_receipt_path?`** (mandatory cryptographic receipt on stateful topologies; bare `backup_verified` self-attestation rejected) |
| 4 | `generate_release_runbook` | Offline RO (`readOnlyHint: true`) | `workspace_path`, `topology_path`, `verdict_path`, `format?: "json"\|"markdown"` |
| 5 | `bootstrap_or_merge_ops` | Local Scaffold (`destructiveHint: false`) | `workspace_path`, `client`, `provider?`, `profile?`, `forge?`, `ci_mode?`, `dry_run?` (`true` default), **`confirm_local_write?`**, `write_examples_on_conflict?` |
| 6 | `analyze_plan_blast_radius` | Offline RO (`readOnlyHint: true`) | `workspace_path`, `plan_path`, `backup_override_verified?` |
| 7 | `verify_dr_backup_restore` | Offline RO (`readOnlyHint: true`) | `workspace_path`, `topology_path`, `report_path?`, `max_age_hours?`, `max_rto_seconds?` |
| 8 | `audit_live_drift` | Offline / Opt-in RO (`readOnlyHint: true`) | `workspace_path`, `topology_path`, `observed_state_path?`, `target_url?`, `allow_live_ro?`, `timeout_seconds? (<=5)`, `detail?`, `limit?`, `offset?` |
| 9 | `verify_live_deployment` | Offline / Opt-in RO (`readOnlyHint: true`) | `workspace_path`, `topology_path`, `app`, `expected_digest`, `health_url?`, `observed_file_path?`, `backup_evidence_path?`, `allow_live_ro?`, `timeout_seconds? (<=5)` — delegates to `ops-11x verify-deploy` (container health, `@sha256:` active + `N-1`, TLS/OSHP, zero exposed datastore ports, PBS/Restic receipts; zero embedded SSH) |

---

## 3. Security Confinement & Write Guardrails

- **`OPS11X_WORKSPACE_ROOTS` (`pathGuard.ts`):** Colon-separated env allowlist defaulting to `[process.cwd()]`. Enforces `SEC-PATH-01`: rejects NUL bytes, `..` segments, symlink chains (`> 16`), dangling symlinks, and any `realpathSync` escape outside allowed roots.
- **`confirm_local_write` Guard:** Calling `bootstrap_or_merge_ops` with `dry_run: false` without `confirm_local_write: true` fails closed with `OPS-DEPLOY-GATE-01` before writing anything. Existing production files are never overwritten (`status: "skipped_existing"`, optional `.ops-11x.example` sidecar).
- **Allowlisted Async Python Bridge (`engineBridge.ts`):** Executes async `execFile(pythonBin, ["-P", "-m", moduleName, ...])` with `PYTHONSAFEPATH=1` and `realpathSync` validation using the 4-step resolver (`isAbsolute`+`X_OK` PATH guard, safe `1024 B` shebang read) strictly against `9` allowlisted modules with zero shell interpolation, minimal env allowlist (allowlisting `SSL_CERT_FILE` / `OPS11X_ALLOW_UNSIGNED_ATTESTATION` while never leaking `PYTHONPATH`), `PYTHONDONTWRITEBYTECODE=1`, `QA_OFFLINE=1`, `NO_COLOR=1`, `isError: true` propagation on timeouts/crashes, `stderr` secret redaction, 30s timeout, and 8 MiB max buffer. Verified offline via ESLint + TypeScript AST linting (`scripts/lint-mcp-ts.mjs`, `0` new `devDependencies`).
- **Dual CLI/MCP Anti-Hang (`QA-CLI-TTY-01`):** `npx -y @sinfallas/mcp-ops-11x --stdio` launches MCP transport; `npx -y @sinfallas/mcp-ops-11x --json` prints the 9-tool catalog; bare TTY invocation prints help and exits `0`.

### CLI Maintenance Subcommands (`doctor` & `upgrade`)

Preserving the frozen **`9/9` MCP tool ceiling** (zero new npm dependencies and zero silent in-memory self-updates under `OPS-DEPLOY-GATE-01`), the adapter CLI provides explicit operator maintenance subcommands:

```bash
# Offline diagnostics by default (Python engine resolution + _npx caches; zero network egress)
npx -y @sinfallas/mcp-ops-11x doctor --json

# Opt-in dual SSRF-guarded update check (npm + PyPI; respects --offline, OPS11X_OFFLINE=true, QA_OFFLINE=1)
npx -y @sinfallas/mcp-ops-11x doctor --live --json

# Preview or safely purge stale ~/.npm/_npx caches under SEC-PATH-01 anti-symlink confinement
npx -y @sinfallas/mcp-ops-11x upgrade --dry-run --json
npx -y @sinfallas/mcp-ops-11x upgrade [--cache-only] [--offline] [--json]
```

- **Dual SSRF-Guarded Allowlist (`doctor --live`):** Queries strictly `https://registry.npmjs.org/@sinfallas/mcp-ops-11x/latest` (`<= 64 KiB`) and `https://pypi.org/pypi/ops-11x/json` (`<= 128 KiB`) over HTTPS `:443`, enforcing expanded 128-bit IPv6 SSRF blocking (`::ffff:7f00:1`, RFC 2765 IPv4-translated, 6to4, Teredo server/client, NAT64, ULA, link-local, `%zone`) + Node `>= 22` `autoSelectFamily` (`opts.all`) DNS IP pinning + wall-clock `AbortSignal.timeout` (`updateCheck.ts`), `<= 5000 ms` timeout, `maxRedirects <= 1` allowlisted, URL userinfo & PEM redaction, real installed Python `ops-11x` engine probing, strict SemVer comparison, local adapter-vs-engine drift detection, and fail-soft redacted errors (`<= 200` chars). Passing `--offline`, `OPS11X_OFFLINE=true`, or `QA_OFFLINE=1` guarantees zero external egress (`skipped_offline`).
- **Assisted `upgrade` (`OPS-DEPLOY-GATE-01`):** Safely purges stale `~/.npm/_npx` caches with anti-symlink checks (`SEC-PATH-01`), excludes the active `_npx` directory during pruning, probes the real installed Python `ops-11x` engine, supports genuine offline `upgrade --cache-only`, prints the dual npm/PyPI update report alongside explicit operator commands (`npx -y @sinfallas/mcp-ops-11x@latest upgrade`, `uv tool upgrade ops-11x`, `pip install -U ops-11x`), and emits `reload_notice` for IDE MCP restart without auto-executing package installers.

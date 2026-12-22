# QA-11X Quick Start

Run a **15-second Zero-LLM security and pyramid audit** on any repository, onboard under **Pure Thin-Repo** in 30 seconds, or wire `@sinfallas/mcp-qa-11x` (`v3.24.1`) into any of the **28 supported AI coding agents** (`21` native MCP clients).

---

## 1. 15-Second Zero-LLM Audit (Zero Repo Writes)

Run the static auditor directly without installing global files or calling any LLM:

```bash
# Static security (46 rules), 13-layer pyramid, vibe-rescue & FINOS CALM audit
npx -y @sinfallas/mcp-qa-11x@latest audit --mode all --format text

# Machine-readable SARIF 2.1.0 output with severity gate
npx -y @sinfallas/mcp-qa-11x@latest audit --mode security --format sarif --fail-on high
```

---

## 2. Installation by Role

### Individual Developer (30-Second Onboarding)

```bash
# 1. Bootstrap .qa-11x.json v3, AGENTS.md Thin-Repo connector, and PR check
npx -y @sinfallas/mcp-qa-11x@latest quickstart

# 2. Install global modular skills (13 skills) without polluting consumer repos
npx -y @sinfallas/mcp-qa-11x@latest install-skill

# 3. Configure MCP server automatically across detected IDEs (Antigravity, Claude Code, Cursor, Codex, VS Code, etc.)
npx -y @sinfallas/mcp-qa-11x@latest mcp-config --client auto --install --toolset auto

# 4. Verify Docker daemon, NetworkManager unmanaged rules, skills, and MCP wiring
npx -y @sinfallas/mcp-qa-11x@latest doctor
```

!!! tip "Out-of-Repo Credentials Hygiene (`SEC-10`)"
    Store optional local environment credentials **outside** any Git repository at `~/.config/qa-11x/.env` with strict permissions (`chmod 0600 ~/.config/qa-11x/.env`). Since `v3.24.1`, `SEC-10` flags any live `.env` file inside a workspace with permissions looser than `0600` as `HIGH` even when gitignored.

### CI / Headless Pipeline (Offline Rule Zero)

Use a consumer-repository Pure Thin-Repo CI wrapper pattern (`scripts/run-qa11x-cli.sh` — maintained per consumer repo, not bundled inside `qa-testing-blueprints`; multi-forge CI uses `qa-11x-ci-adapters/core/qa-11x-ci-runner.sh`) invoking pinned `@sinfallas/mcp-qa-11x@3.24.1` inside `sinfallas/base-node-ionic:26@sha256:3349056a...` with `--network none`:

```bash
# Pre-fetch CLI once into ephemeral cache in CI
./scripts/run-qa11x-cli.sh --prefetch-dir /tmp/qa11x-cli
export QA11X_CLI_CACHE_DIR=/tmp/qa11x-cli

# Run offline security audit + full 13+1 certification gate
./scripts/run-qa11x-cli.sh audit --mode security --project-path /app --fail-on high
./scripts/run-qa11x-cli.sh certify --project-path /app --offline --strict
```

For multi-forge verification-only CI templates (GitLab CI, Azure DevOps, Bitbucket, Forgejo/Gitea), see [`qa-11x-ci-adapters`](repos/qa-11x-ci-adapters.md).

### Organization / Multi-Repo Platform Team

1. Pin and verify the container fleet with [`qa-11x-fleet-sync`](repos/qa-11x-fleet-sync.md) (`fleet.lock.json`) and check alignment via `mcp-qa-11x doctor --fleet-lock dist/fleet.lock.json`.
2. Generate zero-source NIST OSCAL 1.1.3 & SLSA evidence bundles with [`qa-11x-compliance-bundle`](repos/qa-11x-compliance-bundle.md).
3. Consolidate multi-tenant posture and SARIF trends into self-hosted [`qa-11x-hub`](repos/qa-11x-hub.md).
4. Inspect local gates, AST graphs, and forensics inside your IDE with [`qa-11x-ui`](repos/qa-11x-ui.md) (`SEP-1865`).

---

## 3. CLI Exit Codes (`@sinfallas/mcp-qa-11x`)

| Exit Code | Meaning | Typical Trigger |
| :---: | :--- | :--- |
| `0` | **PASS / OK** | Audit/certification passed, `--help`, or bare TTY anti-hang notice (`QA-CLI-TTY-01`). |
| `1` | **FAIL / Blockers** | Audit `--fail-on` exceeded, hard gate failure, or invalid Node CLI argument. |
| `2` | **CLI / Path Error** | Python operational scripts (`sarif_baseline.py`, `verify_pg_migration_safety.py`, `cosign_sidecar.py`) argument or key-in-repo violation. |
| `20` | **STRICT SKIPPED / N/A** | `certify --strict` when any check returned `SKIPPED`, or `0` SQL migrations in Squawk Gate 7. |
| `30` | **RELEASE NO_GO** | `certify --release-gate` returned `NO_GO`. |
| `42` | **BREAKER-42** | Circuit breaker tripped after repeated certification failures (forces root-cause debugging). |
| `75` | **EXIT_TEMPFAIL** | Host guardrail tripped: thermal `>= 85°C`, available RAM `< 12%`, or foreign CrashLoop detected. |

See full reference: [QA-11X MCP Tools & 14 CLI Subcommands](../mcp/qa-11x-tools.md).

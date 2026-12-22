# `qa-11x-lab` — Ground-Truth Testbed & 9-Stage Ecosystem E2E

- **Repository:** [`tecno-consultores/qa-11x-lab`](https://github.com/tecno-consultores/qa-11x-lab)
- **Version:** **`1.3.2`** · **Role:** Empirical local ground-truth testbed, 9-stage cross-repo E2E harness, `16`-image contract verifier, and opt-in agentic A/B benchmark runner · MIT License

---

## Architecture & Zero-Footprint Isolation

`qa-11x-lab` validates `@sinfallas/mcp-qa-11x` and the full 10-repo ecosystem (+ `ops-11x`) empirically without modifying any source repository:
- Strictly enforces **Rule Zero**: zero `/var/run/docker.sock` mounts, `QA_MAX_CONCURRENT_CONTAINERS=1`, all sibling repos and `scenarios/` mounted `:ro`, disposable sandboxes under `/tmp/qa-11x-sandbox`, `@sha256:`-pinned runtime images, allowlisted child env (`0o700`, `8 MiB` capture cap) in `isolation.mjs`, and `.env` `/dev/null` mask + `--read-only` + `root:*` + symlink-ancestor `--log-dir` guard in `run-lab.sh`.
- **23 Ground-Truth Scenarios (`scenarios/01`..`23`) + 4-Scenario `QA-LAB-11X-STD` Self-Lab (`1.3.2`):** Includes 4 runtime-executable suites (`01`, `04`, `07`, `23-ecosystem-e2e-golden`), 19 static fixtures (with deterministic `QA11X_REFERENCE_DATE=2026-12-15` pinning in Scenario 22 passing 3/3 stacks), **7 zero-false-positive gold benchmarks**, `16` offline OCI image contracts (`15` `sinfallas/*` incl. `base-sast-opengrep:2.2.0` with `39` OWASP rules, `base-ops-11x`, and `squawk`/`cosign`/`zizmor` in `base-python-uv`, plus Playwright), `44` total MCP checks, `17` CLI checks, self-test suites (BATS + Node + Python), root AST graph (`.graphifyignore`), `--skip-optional-siblings` in `run-ecosystem.sh`, and a `4`-scenario `QA-LAB-11X-STD` self-lab preserving `scenarios/01..23`.

## Chained Cross-Repo E2E (`harness/ecosystem/run-ecosystem.sh`)

| Suite | Coverage | Execution Profile |
| :--- | :--- | :--- |
| **E2E-01 (9 Stages)** | `stage1_core` -> `stage2_fleet_sync` -> `stage3_ci_adapters` -> `stage4_compliance_bundle` -> `stage5_hub_offline` -> `stage6_ui_stdio` -> `stage7_bench_leaderboard` -> `stage8_website_ssg` -> `stage9_ops_deploy_gate` | `< 90s`, `$0`, offline `:ro` across `10` functional repos (`10/10` Zero-Footprint) |
| **E2E-02 (Adversarial)** | Fail-closed tampering tests for `R1`–`R6`, `C-01..C-03`, and `SEC-06` redaction across Python & Node consumers | Offline fail-closed assertions |
| **Opt-In `--with-live-hub`** | `live_hub_verify.py` against ephemeral `qa-11x-hub` Compose (`internal: true`, `QA_OFFLINE=1`) | Live PG17 RLS + WORM + KeyDB |

## Runner CLI & 17 `Makefile` Targets

`./harness/run-lab.sh` supports `-q/--quiet`, `--json` (`PASS <= 2 KB`, `FAIL <= 8 KB`), `--tail`, and `--log-dir`, exiting `0` (PASS), `1` (verification FAIL), or `2` (CLI / unpinned digest / Rule Zero error):

```bash
make verify-local            # All 23 ground-truth scenarios via MCP
make verify-dual-consumer    # Python <-> TypeScript dual-consumer parity
make verify-ecosystem        # 9-stage E2E-01 + adversarial E2E-02
make benchmark-selftest      # $0 offline A/B benchmark self-test (results.json 1.2.0)
make verify-all              # Full ground-truth suite
```

### Opt-In Agentic A/B Benchmark (`benchmarks/agentic/run.mjs`)
Emits `results.json` (`schema_version: "1.2.0"`, 64-hex `arm_fingerprints`, `claude|codex|custom`, `--suite core` `N=8` or `extended` `N=12`) consumed by [`qa-11x-bench`](qa-11x-bench.md).

## Canonical Sibling Ground-Truth Laboratories (`v1.0.0`, `32` Scenarios)

Five standalone sibling laboratories extend the `qa-11x-lab` Rule Zero pattern (`QA_MAX_CONCURRENT_CONTAINERS=1`, non-root UID, `--network none --read-only --cap-drop=ALL`, `:ro` target mount, `0` `/var/run/docker.sock`, Dual-UX `--json <= 2 KB`, `0` ANSI, CALM VALID / ShellCheck `0` / Trivy `0`, negative gates `exit 2` on invalid args & `CONCURRENT=2`) across the Ops-11X & CLI ecosystem:

| Laboratory Repository | Target Sibling | Scenarios (`run-lab.sh --json all`) |
| :--- | :--- | :---: |
| [`tecno-consultores/mcp-proxmox-lab`](https://github.com/tecno-consultores/mcp-proxmox-lab) (`v1.0.0`) | `mcp-proxmox-rest` (`v1.2.1`) | **`6/6` PASS** |
| [`tecno-consultores/mcp-mikrotik-lab`](https://github.com/tecno-consultores/mcp-mikrotik-lab) (`v1.0.0`) | `mcp-mikrotik-rest` (`v2.0.1`) | **`7/7` PASS** |
| [`tecno-consultores/ops-11x-lab`](https://github.com/tecno-consultores/ops-11x-lab) (`v1.0.0`) | `ops-11x` (`v1.1.2`) | **`6/6` PASS** |
| [`tecno-consultores/hostgrid-lab`](https://github.com/tecno-consultores/hostgrid-lab) (`v1.0.0`) | `HostGrid` (`v0.3.1`) | **`7/7` PASS** |
| [`sinfallas/mygit-lab`](https://github.com/sinfallas/mygit-lab) (`v1.0.0`) | `mygit` (`v2.5.2`) | **`6/6` PASS** |

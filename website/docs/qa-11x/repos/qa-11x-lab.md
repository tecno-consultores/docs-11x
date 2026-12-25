# `qa-11x-lab` — Ground-Truth Testbed & 9-Stage Ecosystem E2E

- **Repository:** [`tecno-consultores/qa-11x-lab`](https://github.com/tecno-consultores/qa-11x-lab)
- **Role:** Empirical local ground-truth testbed, 9-stage cross-repo E2E harness, `18`-image contract verifier, and opt-in agentic A/B benchmark runner · MIT License

---

## Architecture & Zero-Footprint Isolation

`qa-11x-lab` validates `@sinfallas/mcp-qa-11x` and the full 10-repo ecosystem (+ `ops-11x`) empirically without modifying any source repository:
- Strictly enforces **Rule Zero**: zero `/var/run/docker.sock` mounts, `QA_MAX_CONCURRENT_CONTAINERS=1`, all sibling repos and `scenarios/` mounted `:ro`, disposable sandboxes under `/tmp/qa-11x-sandbox`, `@sha256:`-pinned runtime images, allowlisted child env (`0o700`, `8 MiB` capture cap) in `isolation.mjs`, and `.env` `/dev/null` mask + `--read-only` + `root:*` + symlink-ancestor `--log-dir` guard in `run-lab.sh`.
- **25 Ground-Truth Scenarios (`scenarios/01`..`25`) + 4-Scenario `QA-LAB-11X-STD` Self-Lab:** Includes 4 runtime-executable suites (`01`, `04`, `07`, `23-ecosystem-e2e-golden`), 21 static fixtures (with `scenarios/13-compliant-polyglot-stacks/iac-module/` passing `6/6` compliant polyglot stacks, `scenarios/12-polyglot-security-parity-and-debt/polyglot-sec-traps/iac/insecure.tf` HCL `SEC-03`, Scenarios `09`/`12` aligned with `QA-IGNORE-FORBIDDEN`, deterministic `QA11X_REFERENCE_DATE=2026-12-15` pinning in Scenario 22, negative `24-v326-polyglot-frameworks-and-kotlin-parity`, and Gold-Standard positive `25-compliant-v326-polyglot-frameworks-and-kotlin`), **8 zero-false-positive gold benchmarks**, `18` offline OCI image contracts (`17` `sinfallas/*` incl. `img:base-opentofu`, `img:base-terraform`, `img:base-sast-opengrep` with `42` OWASP/ASVS rules incl. HCL, `base-ops-11x`, and `squawk`/`cosign`/`zizmor` in `base-python-uv`, plus Playwright), `47`-image `fleet.lock.json` assertions in Stages 2 and 5, `44` total MCP checks, `17` CLI checks, self-test suites (BATS + Node + Python), root AST graph (`.graphifyignore`), `--skip-optional-siblings` in `run-ecosystem.sh`, and a `4`-scenario `QA-LAB-11X-STD` self-lab preserving `scenarios/01..25`.

## Chained Cross-Repo E2E (`harness/ecosystem/run-ecosystem.sh`)

| Suite | Coverage | Execution Profile |
| :--- | :--- | :--- |
| **E2E-01 (9 Stages)** | `stage1_core` -> `stage2_fleet_sync` -> `stage3_ci_adapters` -> `stage4_compliance_bundle` -> `stage5_hub_offline` -> `stage6_ui_stdio` -> `stage7_bench_leaderboard` -> `stage8_website_ssg` -> `stage9_ops_deploy_gate` | `< 90s`, `$0`, offline `:ro` across `10` functional repos (`10/10` Zero-Footprint) |
| **E2E-02 (Adversarial)** | Fail-closed tampering tests for `R1`–`R6`, `C-01..C-03`, and `SEC-06` redaction across Python & Node consumers | Offline fail-closed assertions |
| **Opt-In `--with-live-hub`** | `live_hub_verify.py` against ephemeral `qa-11x-hub` Compose (`internal: true`, `QA_OFFLINE=1`) | Live PG17 RLS + WORM + KeyDB |

## Runner CLI & 17 `Makefile` Targets

`./harness/run-lab.sh` supports `-q/--quiet`, `--json` (`PASS <= 2 KB`, `FAIL <= 8 KB`), `--tail`, and `--log-dir`, exiting `0` (PASS), `1` (verification FAIL), or `2` (CLI / unpinned digest / Rule Zero error):

```bash
make verify-local            # All 25 ground-truth scenarios via MCP
make verify-dual-consumer    # Python <-> TypeScript dual-consumer parity
make verify-ecosystem        # 9-stage E2E-01 + adversarial E2E-02
make benchmark-selftest      # $0 offline A/B benchmark self-test (results.json 1.2.0)
make verify-all              # Full ground-truth suite
```

### Opt-In Agentic A/B Benchmark (`benchmarks/agentic/run.mjs`)
Emits `results.json` (`schema_version: "1.2.0"`, 64-hex `arm_fingerprints`, `claude|codex|gemini|custom`, `--suite core` `N=8` or `extended` `N=12`) consumed by [`qa-11x-bench`](qa-11x-bench.md):
- **Native Headless `gemini` Runner:** Strict baseline isolation (`GEMINI_CLI_HOME`, `.gemini/settings.json` strictly on non-baseline arms).
- **Extended Statistics & Inspect AI Export (`compare.mjs`):** Opt-in `--bootstrap-resamples 10000`, deterministic 64-bit `PCG32` (`--prng pcg32`), exact McNemar two-sided test + Holm-Bonferroni p-value adjustment (`--stats-extended`), and sanitized Inspect AI JSONL export (`--export-inspect-jsonl <path>`, `SEC-PATH-01`/`SEC-06`).

## Canonical Sibling Ground-Truth Laboratories (`40` Scenarios + `myapt-lab`)

Seven standalone sibling laboratories extend the `qa-11x-lab` Rule Zero pattern (`QA_MAX_CONCURRENT_CONTAINERS=1`, non-root UID, `--network none --read-only --cap-drop=ALL`, `:ro` target mount, `0` `/var/run/docker.sock`, Dual-UX `--json <= 2 KB`, `0` ANSI, CALM VALID / ShellCheck `0` / Trivy `0`, negative gates `exit 2` on invalid args & `CONCURRENT=2`) across the Ops-11X & CLI ecosystem:

| Laboratory Repository | Target Sibling | Scenarios (`run-lab.sh --json all`) |
| :--- | :--- | :---: |
| [`tecno-consultores/mcp-proxmox-lab`](https://github.com/tecno-consultores/mcp-proxmox-lab) | `mcp-proxmox-rest` | **`7/7` PASS** |
| [`tecno-consultores/mcp-mikrotik-lab`](https://github.com/tecno-consultores/mcp-mikrotik-lab) | `mcp-mikrotik-rest` | **`7/7` PASS** |
| [`tecno-consultores/mcp-dockerhub-lab`](https://github.com/tecno-consultores/mcp-dockerhub-lab) | `mcp-dockerhub-rest` | **`6/6` PASS** |
| [`tecno-consultores/ops-11x-lab`](https://github.com/tecno-consultores/ops-11x-lab) | `ops-11x` | **`7/7` PASS** |
| [`tecno-consultores/hostgrid-lab`](https://github.com/tecno-consultores/hostgrid-lab) | `HostGrid` | **`7/7` PASS** |
| [`sinfallas/mygit-lab`](https://github.com/sinfallas/mygit-lab) | `mygit` | **`6/6` PASS** |
| [`tecno-consultores/myapt-lab`](https://github.com/tecno-consultores/myapt-lab) | `myapt` | **`QA-LAB-11X-STD` (Groups `A–F`)** |

Every sibling lab exposes the identical CLI contract (`./harness/run-lab.sh --json all`, `./harness/run-lab.sh scenario <id> --json`, `./harness/run-lab.sh clean`) and enforces fail-closed negative gates (`exit 2` on invalid flags or `QA_MAX_CONCURRENT_CONTAINERS=2`):

### Complete 32-Scenario Breakdown

- **`ops-11x-lab` (`6`):** `01-virgin-stateless-topology` (`GO` + `0` live mutations), `02-nominal-signed-stateful-deploy` (signed HMAC + fresh `--dr-receipt`), `03-degraded-cosign-and-hmac-forgery` (`SEG-21`), `04-degraded-dr-self-attestation-trap` (bare `backup_verified=true` / stale `>24h` fails closed), `05-synthetic-digest-and-iac-hardening-trap` (`OPS-IMG-SYNTHETIC-DIGEST`, `OPS-CNT-001`, `OPS-EXP-001`, `OPS-SOC-001`), `06-dockerfile-tofu-and-drift-ssrf-trap` (zero TOFU checksums, OpenTofu `.tftest.hcl`, drift SSRF).
- **`hostgrid-lab` (`7`):** `01-virgin-bootstrap-and-rbac` (OSHP headers, `401`, OpenAPI disabled), `02-nominal-agent-enrollment-and-worm` (acyclic CVE leaf + HMAC-SHA256 WORM), `03-degraded-xff-proto-and-multiworker-trap` (rightmost untrusted XFF + multi-worker fail-fast), `04-degraded-worm-hmac-tamper-trap` (DB tamper + `NOSUPERUSER NOBYPASSRLS`), `05-degraded-ed25519-gzipbomb-and-ssrf-trap` (Ed25519 fail-closed, gzip-bomb cap, CGNAT/IMDS SSRF), `06-degraded-session-ttl-and-mcp-poisoning` (absolute `sat` TTL, Mode 1 `$0` Tool-Poisoning, `0 docker.sock`), `07-socketless-chaos-proxy-and-ha-contracts` (socketless chaos-proxy, non-blocking `SyslogSiemSink`, `180s` upload parity).
- **`mcp-proxmox-lab` (`6`):** `01-virgin-inventory` (RO catalog & mutation isolation), `02-nominal-pve-pbs-semaphore` (real HTTPS TLS 1.3 SHA-256 pinning via `undici` `buildConnector`), `03-degraded-tls-pin-and-ssrf-trap` (MITM mismatch, IMDS/CGNAT/IPv4-mapped IPv6 SSRF, `O_NOFOLLOW`, `415`/`413`), `04-oidc-jwks-and-rbac-trap` (loopback OIDC JWKS, expiry & audience), `05-safe-mode-3phase-and-chaos-proxy` (socketless chaos-proxy, circuit breaker, 3-phase Safe Mode), `06-mcp-tool-poisoning-and-promptfoo` (Mode 1 `$0` Tool-Poisoning + Mode 2 `promptfooconfig.yaml`).
- **`mcp-mikrotik-lab` (`7`):** `01-virgin-inventory` (RO discovery & zero mutation leakage), `02-nominal-routeros-v7-capture` (sanitized RouterOS v7 REST capture parity `QA-MOCK-PARITY-01`), `03-degraded-host-header-and-jwt-trap` (`MCP_HTTP_PUBLIC_URL` `403`/`200` + JWT role↔scope consistency), `04-dns-pinning-and-ssrf-trap` (DNS-pinned `undici` Agent + IMDS/CGNAT/IPv4-mapped IPv6), `05-prompt-injection-unicode-trap` (`SEC-17` BiDi/zero-width/Tag/Variation Selector neutralization), `06-safe-mode-chaos-proxy` (socketless non-root chaos-proxy), `07-mcp-tool-poisoning-and-promptfoo` (Mode 1 `$0` Tool-Poisoning + Mode 2 Promptfoo).
- **`mygit-lab` (`6`):** `01-virgin-repo-context` (real `git init` + `mygit context --json`), `02-nominal-multi-remote-and-worktree` (`seed_worktree_files`), `03-degraded-ssrf-pre-dns-trap` (Pre-DNS SSRF blocking IMDS, CGNAT, loopback, private, IPv4-mapped IPv6), `04-worktree-secret-and-symlink-trap` (`npm_` scanning + `O_NOFOLLOW` symlink rejection), `05-malicious-git-hooks-and-ssh-trap` (weaponized `.git/config` `core.hooksPath` & `core.sshCommand` neutralization), `06-local-forge-http-and-chaos-proxy` (local HTTP mock forge with transient `503` retry recovery).

For complete setup instructions (`LAB_UPSTREAM_DIR`, `SANDBOX_DIR`, `./harness/run-lab.sh` CLI flags, Socketless Chaos Proxy, `QA-LAB-11X-STD` embedded labs, and specialized/live labs), see [Ground-Truth, Trimodal & Live Laboratories](../../development/laboratories.md).

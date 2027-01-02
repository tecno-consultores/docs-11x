# Ground-Truth, Trimodal & Live Laboratories

Beyond unit and integration tests, the 11X Family verifies real-world security boundaries, fail-closed traps, fault recovery, and cross-repository contracts using **three distinct laboratory layers** — all obeying **Rule Zero** (non-root ephemeral Docker, `QA_MAX_CONCURRENT_CONTAINERS=1`, zero `/var/run/docker.sock`, and zero mutation of source repositories).

---

## 1. Three-Layer Laboratory Taxonomy

| Layer | Purpose | Scope Across Ecosystem | Isolation & Execution Model |
| :--- | :--- | :--- | :--- |
| **Layer 1 — Standalone Ground-Truth Labs (`*-lab`)** | Independent adversarial & end-to-end verification of a sibling repository without polluting it | **`9` standalone repos** (`qa-11x-lab` + `8` Ops/CLI labs incl. `mcp-nginx-proxy-manager-lab`, `mcp-dockerhub-lab` & `myapt-lab`) | Target repo mounted `:ro`; disposable `/tmp/<lab>-sandbox`; `--network none --read-only --cap-drop=ALL`; Dual-UX `--json <= 2 KB`. |
| **Layer 2 — Embedded Trimodal Labs (`QA-LAB-11X-STD`)** | Standardized in-repo self-verification (`Virgin` / `Nominal` / `Degraded` / `Trap`) | **`10` repos** (`9` QA-11X repos `45` scenarios + `ops-11x-ecosystem` `4` scenarios) | `tests/lab/scenarios/NN-*/expected-findings.json` + `tests/lab/run-lab.{py,mjs}`; `forbid_silent_skip`, `zero_footprint_sha256`, `/tmp/graph.fixture.json`. |
| **Layer 3 — Specialized & Live Labs** | Image contract probes, internal-network Compose drills, portal trimodal checks, and real hardware/VM lab fleets | `ops-11x`, `docs-11x`, `qa-11x-hub`, `mcp-mikrotik-rest` (Live CHR `38` scenarios), `mcp-proxmox-lab` (Opt-in Live `21` RO checks + reversible mutations) | Offline `--internal` Docker networks or opt-in isolated lab fleets (`.local-lab/routers.csv` `0600` or `/run/live/*` `:ro` secrets) — never targeting production hosts. |

---

## 2. Layer 1: The 9 Independent Ground-Truth Laboratories

### Inventory & Licensing

| Laboratory Repository | Verified Upstream Target | Default `TARGET_REL` | License (SPDX) | Scenarios / Scope |
| :--- | :--- | :--- | :---: | :--- |
| [`tecno-consultores/qa-11x-lab`](https://github.com/tecno-consultores/qa-11x-lab) | `qa-11x` (`qa-testing-blueprints`) + `10` repos | `../qa-testing-blueprints` (`QA11X_UPSTREAM_DIR`) | `MIT` | **`28`** scenarios (`01..25` immutable + `26..28`) + hardened `9`-stage E2E (`N-1 -> N` + DR) + `18` OCI contracts + anti-cheat A/B benchmark (`16` tasks, `cheat_rate`) + `4` opt-in profiles + `4`-scenario self-lab |
| [`tecno-consultores/ops-11x-lab`](https://github.com/tecno-consultores/ops-11x-lab) | `ops-11x` | `../ops-11x` | `MIT` | **`8`** scenarios (`01`..`08`, incl. Scenario `07` Wave 3 simplified hybrid stack + `verify-deploy` + GitHub Actions CD and Scenario `08-v210-security-hardening-and-round1-contracts`; append-only `flock`, UID-namespaced `0700` sandboxes with `verify_lab_sentinel`, recursive `.env*` `07177` masking, `.NOTPARALLEL:` `Makefile`, `8/8` BATS self-tests) |
| [`tecno-consultores/hostgrid-lab`](https://github.com/tecno-consultores/hostgrid-lab) | `HostGrid` | `../HostGrid` | **`GPL-3.0-only`** | **`7`** scenarios (`01`..`07`) |
| [`tecno-consultores/mcp-proxmox-lab`](https://github.com/tecno-consultores/mcp-proxmox-lab) | `mcp-proxmox-rest` | `../mcp-proxmox-rest` | `MIT` | **`9`** offline scenarios (`01`..`09`, incl. Scenario `05` Safe Mode v2 `PlanStore`, Scenario `07` `proxmox_provision_guest`, Scenario `08` PDM 1.0 GA federation, and Scenario `09` guest blueprints & pre-delete tombstones, `tests/lab-selftest.mjs`, `:ro`-safe `/sandbox/.upstream-overlay`, O(1) RFC 3629 UTF-8 truncation under `LC_ALL=C`, `chaos-proxy` `agent: false`) + **opt-in `./harness/run-lab.sh live`** (`21`-check RO default + optional reversible writes/ephemeral clone + `tests/live-e2e-selftest.mjs`) |
| [`tecno-consultores/mcp-mikrotik-lab`](https://github.com/tecno-consultores/mcp-mikrotik-lab) | `mcp-mikrotik-rest` | `../mcp-mikrotik-rest` | `MIT` | **`8`** declarative scenarios (`01`..`08`, enforced fail-closed by `harness/verify-lab.mjs` against compiled `dist/`, TLS+HTTP socketless `chaos-proxy`, sentinel sandbox guard `.mcp-mikrotik-lab-sandbox`, per-UID `flock` `LAB_LOCK_FILE`, UTF-8-safe `--json <= 2 KB` PASS / `<= 8 KB` FAIL, BATS + Node self-tests, FINOS CALM 1.2 `5/4/5`) |
| [`tecno-consultores/mcp-nginx-proxy-manager-lab`](https://github.com/tecno-consultores/mcp-nginx-proxy-manager-lab) | `mcp-nginx-proxy-manager` | `../mcp-nginx-proxy-manager` | `MIT` | **`6`** offline scenarios (`01`..`06`, `QA-LAB-11X-STD`, `--network none`, `--read-only`, `--cap-drop=ALL`, BATS self-tests, FINOS CALM 1.2 `4/3/3`) |
| [`tecno-consultores/mcp-dockerhub-lab`](https://github.com/tecno-consultores/mcp-dockerhub-lab) | `mcp-dockerhub-rest` | `../mcp-dockerhub-rest` | `MIT` | **`7`** scenarios (`01`..`07`, `QA-LAB-11X-STD`, `--network none`, `--read-only`, `--cap-drop=ALL`, pre-sandbox `flock`, `--json <= 2 KB` PASS / `<= 8 KB` FAIL, Zero-Footprint SHA-256, BATS + Node `test/harness.test.mjs` self-tests, FINOS CALM 1.2 `4/3/3`: virgin TTY/fileGuard, nominal `sre-ro`/OCI/SARIF, Safe Mode prune `D1`–`D8`, adversarial `D5`/`D6`/`D7`/SSRF/retired, rate-limit/circuit-breaker, Streamable HTTP RBAC/`SEC-17`, OCI 1.1 SBOM diff & opt-in multi-registry SSRF) |
| [`sinfallas/mygit-lab`](https://github.com/sinfallas/mygit-lab) | `mygit` | `../mygit` | **`GPL-2.0-only`** | **`6`** scenarios (`01`..`06`, pure-Python stdlib chaos proxy, shared UID `flock`, recursive `.env*` masking, strict `expected-findings.json` enforcement) |
| [`tecno-consultores/myapt-lab`](https://github.com/tecno-consultores/myapt-lab) | `myapt` | `../myapt` | `MIT` | **`QA-LAB-11X-STD`** offline suite across Groups `A–F` (Dual-UX, anti-SSRF, parallel Range/SHA-256 staging, OpenPGP v4 DEB822, HostGrid Day-2 guardrails, real offline APT) |

*(All `8` Ops/CLI Ground-Truth labs are live in `ops-11x-ecosystem`, providing **`85/85`** certified offline scenarios across all Ops-11X products.)*

### Workspace Layout & Environment Variables

Each laboratory expects its target repository as a sibling directory by default, or configured explicitly via environment variables:

```text
workspace/
├── ops-11x/                # Mounted :ro by ops-11x-lab
├── ops-11x-lab/
├── HostGrid/               # Mounted :ro by hostgrid-lab
├── hostgrid-lab/
├── mcp-proxmox-rest/       # Mounted :ro by mcp-proxmox-lab
├── mcp-proxmox-lab/
├── mcp-mikrotik-rest/      # Mounted :ro by mcp-mikrotik-lab
├── mcp-mikrotik-lab/
├── mygit/                  # Mounted :ro by mygit-lab
├── mygit-lab/
├── myapt/                  # Mounted :ro by myapt-lab
└── myapt-lab/
```

| Environment Variable | Applies To | Default | Purpose |
| :--- | :--- | :--- | :--- |
| `LAB_UPSTREAM_DIR` | 5 Ops/CLI labs | `<lab-root>/<TARGET_REL>` | Explicit path to the sibling repository under test (mounted `:ro`). |
| `QA11X_UPSTREAM_DIR` | `qa-11x-lab` | `../qa-testing-blueprints` | Path to local `qa-11x` repo with compiled `mcp-server/dist/index.js`. |
| `SANDBOX_DIR` | All 6 labs | `/tmp/<lab-name>-sandbox` | Disposable mutable workspace outside the repo root (enforced by `_sandbox-path-guard.sh`). |
| `QA_MAX_CONCURRENT_CONTAINERS` | All 6 labs | `1` *(hard required)* | Any value other than `1` fails closed immediately with **exit code `2`**. |
| `QA_NODE_IMAGE` / `QA_PYTHON_IMAGE` | All 6 labs | Pinned `@sha256:<DIGEST>` | Container runtime image; unpinned tags fail closed with **exit code `2`**. |

### Unified Runner CLI (`./harness/run-lab.sh` — 5 Ops/CLI Labs)

Every Ops/CLI laboratory exposes the identical command contract and optional `Makefile` wrapper (`make all`, `make sandbox`, `make clean`, `make help`):

```bash
# Run all scenarios sequentially with compact JSON output (<= 2 KB PASS, 0 ANSI)
./harness/run-lab.sh --json all

# Run one targeted scenario against a custom upstream path
LAB_UPSTREAM_DIR=/path/to/mcp-proxmox-rest \
  ./harness/run-lab.sh scenario 03-degraded-tls-pin-and-ssrf-trap --json

# Copy immutable scenarios into disposable /tmp/<lab>-sandbox for interactive debugging
./harness/run-lab.sh sandbox --scenario 01-virgin-inventory

# Purge disposable sandbox cleanly
./harness/run-lab.sh clean
```

- **Global Options (`QA-AI-TOKEN-ECON-01`):** `-q`/`--quiet` (Pass-Quiet / Fail-Verbose), `--json` (`PASS <= 2 KB`, `FAIL <= 8 KB`, `0` ANSI), `--tail <N>` (default `40`), `--log-dir <dir>` (`0700`, outside repo root, anti-symlink ancestor check).
- **Exit Codes:** `0` = PASS · `1` = scenario assertion FAIL or upstream `SEC-01` error · `2` = CLI error, unpinned digest, or `QA_MAX_CONCURRENT_CONTAINERS != 1`.
- **Automatic `SEC-01` Upstream Secret Shielding:** Before launching the container, `run-lab.sh` verifies every live `.env*` file (excluding `*.example`/`*.sample`/`*.template`) inside the upstream repo has permissions `0600` or `0400`, and bind-mounts `/dev/null:/upstream/<.env*>:ro` so live credentials are never readable inside the lab container.

### `qa-11x-lab` Full Subcommand Reference

Before running `qa-11x-lab`, ensure `mcp-server/dist/index.js` is built inside `${QA11X_UPSTREAM_DIR}` using pinned non-root Docker (`pnpm run build`). Host `make` is optional; `./harness/run-lab.sh` exposes every suite directly:

```bash
./harness/run-lab.sh all                        # Full suite (< 90s: MCP 01..28 + CLI + grader + dual-consumer + smoke-runtime)
./harness/run-lab.sh sandbox                    # Copy scenarios/01..28 into /tmp/qa-11x-sandbox
./harness/run-lab.sh local                      # All 28 read-only scenarios (Zero-Footprint)
./harness/run-lab.sh scenario 23-ecosystem-e2e-golden
./harness/run-lab.sh ecosystem                  # Hardened 9-stage E2E-01 + adversarial E2E-02 (< 90s, $0, :ro, N-1 -> N)
./harness/run-lab.sh ecosystem --with-live-hub  # Opt-in live qa-11x-hub Compose + DR drill readiness (RTO < 30s, RPO = 0)
./harness/run-lab.sh resources                  # 13 MCP resources (?lang=en|es), 16 stacks, --toolset, promptGuard
./harness/run-lab.sh mutations                  # Read-only + mutating MCP tools (bootstrap, reconcile, clean, RED->GREEN)
./harness/run-lab.sh cli                        # End-to-end CLI suite across all 14 subcommands
./harness/run-lab.sh images                     # Socketless sequential offline probes across 18 OCI images
./harness/run-lab.sh graphs                     # Sequential host-orchestrated Graphify AST builds (:ro)
./harness/run-lab.sh reverse-specs-selftest     # Grader self-test
./harness/run-lab.sh grade-reverse-specs --scenario 01-ecosystem-python-vue-ionic \
  --analysis-dir /tmp/qa-11x-sandbox/01-ecosystem-python-vue-ionic/analisis
./harness/run-lab.sh dual-consumer              # Python <-> TypeScript dual-consumer parity (incl. convergence/curia/--victim)
./harness/run-lab.sh smoke-runtime              # Real pytest + BATS runtime checks on scenarios 01/04/07/23/27
./harness/run-lab.sh property-audit             # Opt-in Differential PBT (TS <-> Py) & metamorphic invariants
./harness/run-lab.sh frontend-e2e               # Opt-in real Chromium CDP E2E (WCAG 2.2, Reflow 320px, VRT, qps-ploc/RTL, DST, offline)
./harness/run-lab.sh runtime-stacks             # Opt-in sequential polyglot runtime checks on cached sinfallas/* images
./harness/run-lab.sh endurance                  # Opt-in Socketless Chaos Proxy loopback soak (0 RSS/FD leak)
./harness/run-lab.sh benchmark-selftest         # $0 offline anti-cheat agentic A/B self-test (16 tasks, results.json 1.2.0)
./harness/run-lab.sh clean                      # Purge /tmp/qa-11x-sandbox
```

- **Scenario Split (`01..25` immutable + `26..28`):**
  - **Runtime-executable (`5`):** `01/api-fastapi`, `04-python-cli-and-bash`, `07-compliant-enterprise-11x`, `23-ecosystem-e2e-golden`, and `27-l14-pbt-order-evolution-and-traces` (real `pytest`/`BATS` suites executed under `--read-only --network none`).
  - **Positive Gold-Standard Benchmarks (`8`, zero false positives):** `07`, `13` (incl. `iac-module/` `6/6` compliant stacks), `16`, `18`, `20`, `22`, `23`, `25` (`25-compliant-v326-polyglot-frameworks-and-kotlin`).
  - **Adversarial, Security, L14 & Frontend Fixtures (`20`):** Deliberately seeded synthetic `FAKE_TEST_ONLY_...` defects covering all `16` stacks (incl. `iac/insecure.tf` HCL `SEC-03`), Level-1 zero-new-image frameworks & Kotlin JVM (`24-v326-polyglot-frameworks-and-kotlin-parity`), SDD/Living Roadmap anti-spoofing (`19`), `SEC-17` Unicode smuggling & zizmor (`21`), vibe-rescue (`06`), MCP supply-chain & fail-closed P0 (`26-v329-security-mcp-supplychain-and-failclosed`), Layer 14 PBT/order/evolution/OTel traces (`27-l14-pbt-order-evolution-and-traces`), and frontend VRT/WCAG 2.2/i18n/RTL/DST (`28-frontend-vrt-wcag22-i18n-rtl-dst`).

### Socketless Chaos Proxy & Dual-Mode MCP Red-Teaming

- **Socketless Chaos Proxy (`harness/chaos-proxy/server.mjs` & `.agents/scripts/socketless_chaos_proxy.py`):** Used across `qa-11x` (`endurance` & L12 blueprints) and the Ops/CLI labs (`0` `/var/run/docker.sock`, runs non-root on `127.0.0.1` ephemeral port). Programmatically injects latency (`delayMs`), HTTP error statuses (`status`, e.g., transient `503` for retry/circuit-breaker verification), and abrupt TCP/TLS socket resets (`resetSocket`), returning live `{ requests, injectedFaults }` telemetry. In `mcp-mikrotik-lab`, `chaos-proxy/server.mjs` also supports optional offline HTTPS/TLS mode (ephemeral self-signed cert + SHA-256 pin) so real `MikrotikRestClient`, Safe Mode rollback, and `RouterCircuitBreaker` traverse the same socketless proxy.
- **Dual-Mode MCP Security (`hostgrid-lab`, `mcp-proxmox-lab`, `mcp-mikrotik-lab`):**
  - **Mode 1 (`$0` Offline):** Scans registered MCP tool schemas and descriptions for prompt-injection / tool-poisoning payloads inside `--network none`.
  - **Mode 2 (Opt-In Red Team):** Validates `ai-evals/promptfooconfig.yaml` OWASP LLM Top 10 suites without coupling paid LLM calls to default CI.

### Complete 35-Scenario Catalog (5 Ops/CLI Labs)

| Lab | Scenarios Verified (`expected-findings.json`) |
| :--- | :--- |
| **`ops-11x-lab` (`8`)** | `01-virgin-stateless-topology` · `02-nominal-signed-stateful-deploy` · `03-degraded-cosign-and-hmac-forgery` · `04-degraded-dr-self-attestation-trap` · `05-synthetic-digest-and-iac-hardening-trap` · `06-dockerfile-tofu-and-drift-ssrf-trap` · `07-wave3-hybrid-stack-and-verify-deploy` · `08-v210-security-hardening-and-round1-contracts` |
| **`hostgrid-lab` (`7`)** | `01-virgin-bootstrap-and-rbac` · `02-nominal-agent-enrollment-and-worm` · `03-degraded-xff-proto-and-multiworker-trap` · `04-degraded-worm-hmac-tamper-trap` · `05-degraded-ed25519-gzipbomb-and-ssrf-trap` · `06-degraded-session-ttl-and-mcp-poisoning` · `07-socketless-chaos-proxy-and-ha-contracts` |
| **`mcp-proxmox-lab` (`9` + opt-in `live`)** | `01-virgin-inventory` · `02-nominal-pve-pbs-semaphore` · `03-degraded-tls-pin-and-ssrf-trap` · `04-oidc-jwks-and-rbac-trap` · `05-safe-mode-3phase-and-chaos-proxy` · `06-mcp-tool-poisoning-and-promptfoo` · `07-provision-guest` · `08-pdm-1-0-ga-federation` · `09-guest-blueprints-and-tombstones` *(plus opt-in `./harness/run-lab.sh live`)* |
| **`mcp-mikrotik-lab` (`8`)** | `01-virgin-inventory` · `02-nominal-routeros-v7-capture` · `03-degraded-host-header-and-jwt-trap` · `04-dns-pinning-and-ssrf-trap` · `05-prompt-injection-unicode-trap` · `06-safe-mode-chaos-proxy` · `07-mcp-tool-poisoning-and-promptfoo` · `08-modern-v7-mtls-jwks-and-singletons` |
| **`mygit-lab` (`6`)** | `01-virgin-repo-context` · `02-nominal-multi-remote-and-worktree` · `03-degraded-ssrf-pre-dns-trap` · `04-worktree-secret-and-symlink-trap` · `05-malicious-git-hooks-and-ssh-trap` · `06-local-forge-http-and-chaos-proxy` |
| **`myapt-lab` (Groups `A–F`)** | **Group A** (`CLI, Dual-UX, JSON & Byte-Capping`: `--quiet-ok <= 512 B`, `context <= 4 KB`, `MYAPT_JSON=1`) · **Group B** (`Config O_NOFOLLOW, Input & Anti-SSRF`: IMDS block, RFC1918 downloader-only, proxy redaction) · **Group C** (`Parallel Download, Range 206, Same-FS Staging & Fallback`: SHA-256 tamper abort, `split=1` proxy, `apt-native`) · **Group D** (`OpenPGP v4, Release Probe & zstd`: DEB822 HostGrid parity, `focal->jammy->noble`, CRC-24/Tag 6 check) · **Group E** (`Guardrails & HostGrid Day-2`: `MYAPT_READ_ONLY=1`, non-root, protected pkgs, `/etc/hostgrid/agent.json`) · **Group F** (`Real Offline APT, 0640 Logs & agent-init`) |

---

## 3. Layer 2: Standardized In-Repo Trimodal Labs (`QA-LAB-11X-STD`)

Ten repositories (`9` QA-11X repositories totaling `45` scenarios + `ops-11x-ecosystem/tests/lab` with `4` scenarios) embed an offline self-verification laboratory conforming to frozen **`QA-LAB-11X-STD` (`schema_version: "1.0.0"`)**:

- **Repositories:** `qa-testing-blueprints` (`7`, incl. `07-polyglot-frameworks-and-kotlin-jvm`), `qa-11x-bench` (`5`), `qa-11x-ci-adapters` (`5`), `qa-11x-compliance-bundle` (`5`), `qa-11x-fleet-sync` (`5`), `qa-11x-hub` (`5`), `qa-11x-ui` (`5`), `qa-11x-ecosystem` (`4`), `qa-11x-lab` (`4` self-lab scenarios preserving `scenarios/01..25`), and `ops-11x-ecosystem` (`4`).
- **Standard Structure:**
  ```text
  tests/lab/
  ├── run-lab.py  (or run-lab.mjs)
  └── scenarios/
      ├── 01-virgin-.../expected-findings.json
      ├── 02-nominal-.../expected-findings.json
      ├── 03-degraded-.../expected-findings.json
      └── 04-trap-.../expected-findings.json
  ```
- **Execution & Contract Guarantees:**
  - Run via `make qa-lab` (or inside pinned non-root Docker with `--network none`: `run-lab.{py,mjs} --json` or `--scenario <id>`).
  - Enforces `forbid_silent_skip: true`, `zero_footprint_sha256: true` (worktree SHA-256 unchanged before and after run), compact `--json` (`<= 2 KB` PASS), and `/tmp`-only materialization of `graph.fixture.json` so synthetic lab fixtures never contaminate production AST graphs or SAST scans.

### Authoring a New `QA-LAB-11X-STD` or Ground-Truth Scenario

1. Add a numbered directory (`NN-<virgin|nominal|degraded|trap>-<slug>/`) with `expected-findings.json` declaring exact expected exit codes, diagnostic IDs, and forbidden regressions.
2. Never place real credentials in fixtures; construct synthetic test tokens dynamically or mark strictly synthetic samples per `SEC-06` rules.
3. Assert both **positive detection** (trap fails closed) and **zero false positives** (clean fixture passes cleanly), plus `zero_footprint_sha256` verification.

---

## 4. Layer 3: Specialized In-Repo & Live Hardware Laboratories

### A. `ops-11x` Trimodal Lab & Base Image Lab

- **`./scripts/run-ops-lab.sh [--json]`:** Host-orchestrated offline trimodal lab executing `8` scenarios (`virgin`, `nominal`, `nominal-proxmox-zot`, `nominal-observability-greenmask`, `nominal-k8s-ai-gateway`, `degraded`, and `dogfood-qa-11x-hub`) over an isolated Docker `--internal` network (`QA_MAX_CONCURRENT_CONTAINERS=1`, non-root, `0 docker.sock`, `0` live mutations).
- **`./scripts/run-image-lab.sh [--image <ref>] [--dry-run] [--skip-trivy] [--json]`:** Verifies the `sinfallas/base-ops-11x` toolbox image offline (`--network none`), checking `Dockerfile` + `fleet-manifest-entry.json`, non-root `UID != 0`, zero `/var/run/docker.sock`, Trivy `0 HIGH/CRITICAL`, `/opt/ops11x/bin.sha256sums`, and all `13` slimmed embedded tool binaries (`tofu`, `tflint`, `sops`, `age`, `conftest`, `trivy`, `restic`, `zstd`, `cosign`, `squawk`, `gitleaks`, `greenmask`, `ops-11x`; zero Ansible).

### B. `docs-11x` Trimodal Portal Lab

- **`./scripts/run-docs-lab.sh [--json]`:** Runs `tests/lab/run_trimodal_lab.py` inside pinned `--network none --read-only` Python Docker against Virgin, Nominal, and Degraded portal fixtures verifying CLI `--json` budgets, EN/ES parity, and fail-closed spec/secret/deploy guards.

### C. `qa-11x-hub` Live Ephemeral Compose Lab

- **`docker-compose.lab-live.yml` + `tests/lab/verify_lab_live.py`:** Boots an ephemeral PostgreSQL 17 (`FORCE RLS` + WORM) + KeyDB + FastAPI hub stack on an `internal: true` Docker network (`QA_OFFLINE=1`), exercised standalone or via `qa-11x-lab/harness/run-lab.sh ecosystem --with-live-hub`.

### D. MikroTik Live CHR Lab Suite (`38` Scenarios — `mcp-mikrotik-rest`)

`scripts/live-chr-suite.mjs` validates all `38` end-to-end RouterOS v7 scenarios — including real 30-second router-clock Safe Mode auto-rollback, `/rest/console/inspect`, WireGuard keypair rollback, `place-before` idempotent firewall restoration, UDP syslog delivery, OTLP spans, HTTP RBAC, and Ed25519 baseline tamper detection — in two modes:

1. **Offline Hermetic Self-Test (`--self-test-mock`):** Runs all `38/38` scenarios offline inside `docker-compose.qa.yml` against `MockRouterOsServer` plus ephemeral local UDP syslog and OTLP collectors (`0` hardware required).
2. **Real Dedicated CHR Lab Fleet (`--csv .local-lab/routers.csv`):**
   - Create a private gitignored directory (`mkdir -p -m 0700 .local-lab && chmod 600 .local-lab/routers.csv`).
   - Supports **6-column** (`router_id,role,host,port,ros_user,ros_password`) or **10-column** (`...,allow_writes,tags,tls_fingerprint_sha256`) CSVs; pass `--write-routers <ids>` for Category C mutation tests and `--offline-external` when the lab container has no Internet egress.

!!! warning "Dedicated Lab CHRs Only"
    Never include production routers in `.local-lab/routers.csv` or `--write-routers`. Mutation scenarios deliberately exercise live firewall, DNS, static route, and WireGuard rollbacks.

### E. Proxmox Opt-In Live Verification (`mcp-proxmox-lab`)

`./harness/run-lab.sh live` (`harness/verify-live.mjs`) preserves strict `--network none` isolation for every offline command (`all`, `scenario`, `lint`, `test`, `test-live-selftest`) while enabling opt-in real-cluster verification against a dedicated Proxmox VE/PBS lab:

- **Default Config Auto-Discovery & `SEC-01`/`SEC-06` Containment:** Auto-discovers `$PROXMOX_INVENTORY_FILE`, `~/.config/mcp-proxmox-rest/proxmox.yaml`, optional `~/.config/mcp-proxmox-rest/.env`, and `$PROXMOX_ALLOWED_CIDRS` when CLI flags are omitted; enforces existing regular non-symlink `0600`/`0400` files outside the lab repo via `resolve_and_validate_live_secret_file`, bind-mounted `:ro` at `/run/live/*` (zero secrets in CLI `argv` or `docker inspect`) with global zero-secret-leak scanning across every CLI, MCP, and SARIF output.
- **Read-Only Default (`21` Checks, `0` Server Mutations):** Runs `doctor --live`, live negative TLS SHA-256 pin mismatch check, full `30`-tool MCP RO sweep over `startMcpRuntime` + `InMemoryTransport`, local PVE `apidoc.js` docs grounding, `0600` SARIF 2.1.0 + `.sha256` + remediation bundle export, baseline `diff_config`, optional PBS datastores, and `WRITES_DISABLED` locks.
- **Opt-In Reversible Mutations (`--allow-writes --test-vmid <id> [--ephemeral-clone-from <tpl>]`):** Fail-closed preflight refuses protected tags (`prod`, `critical`, `iac-managed`, etc.); optional `--ephemeral-clone-from <tpl>` clones a real `template=1` source via `proxmox_provision_guest` (`dry_run` → wrong-code reject → apply with `start: false`), validates `proxmox_manage_snapshot` (cleanly skipping on non-snapshot storage) and Safe Mode 3-phase disabled (`enable: 0`) firewall probe + auto-rollback, and unconditionally destroys the clone in `finally` (clearing inherited `protection: 1` before `DELETE ...?purge=1&force=1`).
- **Hermetic Offline E2E Proof (`tests/live-e2e-selftest.mjs` / `make test-live-selftest`):** Validates all `4` modes (`RO`, protected-guest refusal, reversible writes, and ephemeral clone with `protection: 1` inheritance) offline over loopback TLS 1.3 under `--network none`.

Related: [`qa-11x-lab` Repository Summary](../qa-11x/repos/qa-11x-lab.md) · [Pre-Release Guards & Sovereign Publishing](releases-and-publishing.md).

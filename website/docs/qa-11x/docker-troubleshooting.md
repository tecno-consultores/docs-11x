# Docker Rule Zero Troubleshooting

Under **Rule Zero**, every linter, compiler, test suite, DAST scanner, and SBOM generator in **QA-11X** and **Ops-11X** runs inside serialized, non-root, ephemeral Docker containers (`QA_MAX_CONCURRENT_CONTAINERS=1`, `--rm --restart=no --cap-drop=ALL --network none`). This guide covers all **16 verified failure modes & delegation patterns** and their deterministic fixes without compromising non-root isolation or polluting the host workstation.

---

## Quick Diagnostic Checklist

Before debugging an individual container error, run the built-in preflight diagnostic:

```bash
# Audit Docker daemon health, orphan br-* networks, restarting CrashLoops,
# passive host temperature (< 85°C), free RAM (>= 12%), and NetworkManager rules
npx -y @sinfallas/mcp-qa-11x@latest doctor
```

---

## 1. Full Disk Syndrome & Exhausted Networks

- **Symptom:** `no space left on device` or `could not find an available, non-overlapping IPv4 address pool among the defaults`.
- **Root Cause:** Stopped containers, dangling Compose bridge networks (`br-*`), or accumulated build/package caches.
- **Fix (3-Level Sanitization — Zero `sudo`):**
  - **Level 1 (Daily / pre-commit):** Run `./scripts/limpieza.sh` (or MCP `clean_workspace_11x(dry_run=false)`). Purges technical caches (`.pytest_cache`, `.mypy_cache`, `.ruff_cache`, `site/`) while preserving human reports and offline named cache volumes (`QA_OFFLINE=1`).
  - **Level 2 (Compose reset):** `docker compose -f docker-compose.qa.yml down --remove-orphans` (add `-v` only when intentionally clearing named cache volumes).
  - **Level 3 (Deep host prune):** `docker network prune -f && docker builder prune -f` when disk or bridge subnets are exhausted.

## 2. Permission Denied on Generated Files (`UID 10001`)

- **Symptom:** Linux reports `Permission denied` when inspecting, modifying, or deleting coverage/HTML reports created by a QA container.
- **Root Cause:** Hardened `sinfallas/*` containers run as non-root `UID 10001` (`appuser`), which differs from a workstation's local `UID 1000`.
- **Fix:** Run `./scripts/limpieza.sh` or MCP `clean_workspace_11x`, which uses an ephemeral `--network none` Alpine container to purge Level-1 technical caches and normalize permissions safely without ever requiring `sudo`.

## 3. Port Conflict with Prometheus (`:9090`)

- **Symptom:** `Bind for 0.0.0.0:9090 failed: port is already allocated` when starting the observability or chaos Compose profile. *(Graphify AST analysis runs purely in-memory on JSON graphs without opening network ports.)*
- **Fix:** Stop the conflicting container and tear down the QA Compose network cleanly:

```bash
docker ps --filter publish=9090
docker compose -f docker-compose.qa.yml down --remove-orphans
```

## 4. Abrupt Exit: `Exit Code 137` (OOM Killer)

- **Symptom:** Container exits immediately with status `137`, especially during **Playwright** (`mcr.microsoft.com/playwright`, Noble Chromium), **Karate Labs** (`sinfallas/karatelabs`), or mutation testing (`Stryker` / `mutmut`).
- **Root Cause:** Parallel browser/JVM/mutation workers exceeded container `mem_limit` or Docker Engine memory allocation.
- **Fix:** Reduce worker concurrency (`--workers=1` for Playwright/Pytest, `concurrency: 1` for Stryker) or increase the Docker Engine memory ceiling while keeping `QA_MAX_CONCURRENT_CONTAINERS=1`.

## 5. Permission Errors Running Legacy Profilers (`SYS_PTRACE`)

- **Symptom:** Legacy external profilers such as `py-spy` (Python) or `Clinic.js` (Node.js) fail with `Operation not permitted` / `ptrace` errors under `cap_drop: [ALL]`.
- **Root Cause:** Standard QA-11X containers drop all Linux capabilities by default (`cap_drop: [ALL]`).
- **Fix:** Use QA-11X's default **non-root in-process profilers** — `cProfile`/`pstats` + `memray` (Python/FastAPI) and native V8 `node --cpu-prof --heap-prof` (Node.js) — which require **zero `SYS_PTRACE`** and run cleanly under `cap_drop: [ALL]`. *(Note: Bash coverage via `kcov` + `BATS` uses `BashEngine` `PS4`/`BASH_XTRACEFD` and also runs 100% rootless under `cap_drop: [ALL]` without `SYS_PTRACE`.)*

## 6. OWASP ZAP (DAST) Fails Writing `zap-report.html`

- **Symptom:** ZAP completes the API scan successfully but throws `Permission Denied` when saving `zap-report.html`.
- **Root Cause:** Setting `user: root` is forbidden by Trivy `DS002` and DISA STIG; ZAP executes as unprivileged `UID 1000` and cannot write into a host-owned read-only or `0755` directory.
- **Fix:** Keep ZAP unprivileged (`UID 1000`), pre-create a writable output directory or write reports to `/tmp/zap-report.html` before copying out.

## 7. Legacy Chaos Tools Failing with `Cannot connect to the Docker daemon`

- **Symptom:** A legacy `gaiaadm/pumba` chaos service fails immediately because it requires `/var/run/docker.sock`, which is prohibited under Rule Zero.
- **Root Cause:** Mounting `/var/run/docker.sock` grants host-root equivalence and is banned across QA-11X stacks and Zero-Footprint laboratories.
- **Fix:** Use QA-11X's non-root pure-stdlib **`.agents/scripts/socketless_chaos_proxy.py`** (`chaos-proxy`, `0` `/var/run/docker.sock`, optionally external `Toxiproxy`) across `{fastapi,node-backend,php}`, `qa-11x-lab` (`endurance`), and sibling Ground-Truth labs.

## 8. Node.js / Vue / React Native Build Blocked (`SEC-09` Zero-Trust)

- **Symptom:** `esbuild`, `prisma`, `bcrypt`, or native addons fail to compile because lifecycle scripts are blocked by `.npmrc` (`ignore-scripts=true`).
- **Root Cause:** `SEC-09` blocks arbitrary postinstall scripts by default to neutralize npm supply-chain attacks.
- **Fix:** Declare only the audited native package in `pnpm-workspace.yaml` using a **boolean `allowBuilds` map** compliant with `SEC-09` (declaring `"pnpm"` / `pnpm.onlyBuiltDependencies` inside `package.json` is forbidden by `SEC-09`).

## 9. Integration Failures Due to Unready PostgreSQL 17

- **Symptom:** `psycopg2.OperationalError: could not connect to server: Connection refused` when launching Alembic migrations or integration tests immediately after `postgres:17-alpine` starts.
- **Fix:** Wait on active readiness with `depends_on: condition: service_healthy` or an explicit `pg_isready` loop:

```bash
docker compose -f docker-compose.qa.yml exec -T postgres \
  sh -c 'until pg_isready -U "${POSTGRES_USER:-qa_user}"; do sleep 1; done'
```

## 10. KeyDB Multi-Threaded Memory Fragmentation or ACL Auth Errors

- **Symptom:** `WARNING: Memory fragmentation ratio is high`, `OOM command not allowed`, or `WRONGPASS` / `NOAUTH` errors.
- **Fix:** Declare explicit `maxmemory` and `maxmemory-policy` limits in `docker-compose.qa.yml`, and when ACL enforcement is active, mount the rendered `tmpfs` ACL file (`user default off` + explicit service user `user <svc> on ><EXAMPLE_REDACTED> ~* +@all -@dangerous`) with `FLUSHALL`/`FLUSHDB`/`CONFIG`/`DEBUG` disabled.

## 11. Trivy Blocked by Cache Directory or Legacy Volume Permissions

- **Symptom:** `./scripts/auditar-infra.sh` fails with `permission denied` on `/root/.cache/trivy/db` or `mkdir /tmp/trivy-cache/db`.
- **Root Cause:** Legacy root-owned Docker volumes or read-only container rootfs without a writable user-owned cache bind mount.
- **Fix:** `./scripts/auditar-infra.sh` and `./scripts/generar-sbom-cyclonedx.sh` bind-mount a user-owned host cache directory (`${XDG_CACHE_HOME:-${HOME}/.cache}/qa-11x-trivy`, overridable via `QA11X_TRIVY_CACHE_DIR` with automatic fallback to `${TMPDIR:-/tmp}/qa-11x-trivy-cache`). Ensure the directory is owned by your local user and writable.

## 12. Silent Visual Geometry Failures in JSDOM vs. Real Playwright

- **Symptom:** Vitest + `jsdom` tests pass at 100%, yet action buttons or footers overlap and become unclickable in real Chromium (`mcr.microsoft.com/playwright`, Noble Chromium).
- **Root Cause:** `jsdom` does not compute CSS layout, flex/grid boxes, `position: fixed`, or real `getBoundingClientRect()` geometry.
- **Fix:** Use an in-flow flex-column app shell (`<footer>` outside `<main>` to preserve the top-level `contentinfo` landmark and prevent fixed-footer overlap) and verify real bounding boxes + `@axe-core/playwright` across `375px`, `768px`, and `1440px` viewports.

## 13. `ERR_PNPM_PACKAGE_MANAGER_CREATE_SLOT_DIR` (`Permission denied`, `UID 10001`)

- **Symptom:** On GitHub Actions (`uid=1001`) or workstations (`uid=1000` / `501`) without a pre-existing `node_modules` folder, `pnpm install` fails with `os error 13` inside `UID 10001` Node/Frontend/Mobile containers.
- **Fix:**
  1. Declare a `pnpm-store-init` micro-service (`chmod -R a+rwX /pnpm`) with `depends_on: condition: service_completed_successfully`, plus `HOME: /tmp` and `pnpm_config_store_dir: /pnpm/store`.
  2. Invoke `pnpm install --frozen-lockfile` using the pre-baked image `pnpm` binary (`COREPACK_ENABLE_STRICT=0` / no runtime Corepack network fetches).

## 14. `APPIUM_HOME`, `ADB_SERVER_SOCKET` & Non-Root Driver Errors (`mobile-appium`)

- **Symptom:** `sinfallas/base-mobile-appium:26` reports `No drivers installed`, cannot locate `adb`, or fails trying to write to `/root`.
- **Fix:** Preserve the canonical non-root environment variables in `mobile-appium/docker-compose.qa.yml`:
  - `HOME: /tmp`
  - `APPIUM_HOME: /opt/appium-home`
  - `ANDROID_HOME: /opt/android-sdk` and `ANDROID_SDK_ROOT: /opt/android-sdk`
  - `NODE_PATH: /opt/qa11x/node_modules`
  - For host-bridged devices/emulators, forward `ADB_SERVER_SOCKET` explicitly rather than running the container as `privileged` or `root`.

## 15. Thermal Shutdowns, RAM Exhaustion & `veth*` / `NetworkManager` Storms (`QA-DOCKER-LOOP-01`, `exit_code=75`)

- **Symptom:** Host CPU pins at 100%, RAM reaches 95–100%, `NetworkManager` logs thousands of `new Veth device` events, `tailscaled` repeatedly triggers `LinkChange: major, rebinding`, or `run_ephemeral_qa` aborts with **`exit_code=75` (`EXIT_TEMPFAIL`)**.
- **Root Cause:**
  1. Parallel AI subagents launching concurrent `docker run` QA suites without `cpus`, `mem_limit`, `pids_limit`, or `--network none`.
  2. Containers using `restart: always` / `unless-stopped` entering CrashLoops, or Linux `NetworkManager` trying to manage transient Docker `veth*` / `br-*` interfaces.
- **Fix:**
  1. Route every QA container through serialized `run_ephemeral_qa` (`QA_MAX_CONCURRENT_CONTAINERS=1` FIFO lock, thermal `< 85°C` and free RAM `>= 12%` pre-checks returning `exit_code=75` before overloading hardware, plus automatic Compose teardown on timeout/abort).
  2. Never use `restart: always` in QA Compose files; always declare `restart: "no"`, `cpus`, `mem_limit`, `pids_limit`, and `network_mode: none` / `--network none` for offline jobs.
  3. On Linux hosts running `NetworkManager` + `tailscaled`, configure `NetworkManager` once to ignore Docker virtual interfaces:

```ini
# /etc/NetworkManager/conf.d/99-unmanaged-docker.conf
[keyfile]
unmanaged-devices=interface-name:veth*;interface-name:docker0;interface-name:br-*
```

## 16. Lightweight / Docker-Less Client Delegation (Remote SSH Workspace Runner)

- **Symptom:** Running QA-11X from a low-power LXC bridge node, thin laptop, or sandboxed workstation without a local Docker daemon fails Rule Zero pre-flight.
- **Fix:** Delegate `run_ephemeral_qa` to any standard OpenSSH + Docker host (LAN workstation, VPS, homelab, or Codespaces via `~/.ssh/config` `ProxyCommand`) with **zero** vendor SDKs and **zero** `DOCKER_HOST=ssh://`, using operator-only `QA_REMOTE_RUNNER_*` env vars (highest precedence) or `.qa-11x.json#remoteRunner` (`mode: "off" | "ssh" | "auto"`, `syncMethod: "tar" | "rsync"`, `strictHostKeyChecking: "yes" | "accept-new"`):

```bash
# Delegate QA-11X ephemeral Docker stages to an OpenSSH host alias from ~/.ssh/config
export QA_REMOTE_RUNNER_MODE=ssh
export QA_REMOTE_RUNNER_HOST=qa-runner-host
npx -y @sinfallas/mcp-qa-11x@latest doctor --json
```

- **Security & Cleanup Guarantees (`SECURITY.md` §4.42):** `RunEphemeralQaInputSchema` exposes **no `remote_host` tool parameter** (blocking prompt-injection exfiltration), rejects credential/RCE keys (`password`, `privateKey`, `identityFile`, `preCommand`, `postCommand`, `sshOptions`, `proxyCommand`), enforces `SEC-06`/`SEC-PATH-01` outbound exclusions and remote per-UID `slot-0.lock` serialization, tears down Compose and deletes the remote run directory in `finally`, and harvests allowlisted evidence via pre-extraction `tar -tvzf` anti-zip-slip checks (`<= 10 MiB`/file, `<= 25 MiB` total). When `mode: "ssh"` is healthy, `qa-11x doctor` reports `remote_runner` ready and satisfies Rule Zero without local Docker.

---

Related guides: [Docker Images Catalog](docker-images.md) · [QA-11X Quick Start](quickstart.md) · [Secure Coding & Best Practices](secure-coding-and-best-practices.md) · [Docker Certifier Skill](../mcp/skills/qa-11x-docker-certifier.md) · [Docker, Trivy & KeyDB Hardening Skill](../mcp/skills/docker-trivy-keydb-hardening.md).

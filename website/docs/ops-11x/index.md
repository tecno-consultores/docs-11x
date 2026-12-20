# Ops-11X Overview & 5 Constitutional Laws

- **Repository:** [`tecno-consultores/ops-11x`](https://github.com/tecno-consultores/ops-11x) · **Product Portal:** [ops-11x.tecnoconsultores.net](https://ops-11x.tecnoconsultores.net/)
- **Published Artifacts:** PyPI [`ops-11x@1.1.0`](https://pypi.org/project/ops-11x/) · npmjs [`@sinfallas/mcp-ops-11x@1.1.0`](https://www.npmjs.com/package/@sinfallas/mcp-ops-11x) · Docker Hub [`sinfallas/base-ops-11x:1.1.0`](https://hub.docker.com/r/sinfallas/base-ops-11x) (`linux/amd64`) · Launchpad [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) (`1.1.0-1`)
- **Frozen Contracts:** `contracts/v1.1.0-freeze.json` (historical `v1.0.0` preserved intact) · **Tier:** `enterprise` · **License:** MIT

---

## Sovereign Infrastructure & Secure Delivery

**Ops-11X** is the independent sibling product to **QA-11X**: while `qa-11x` governs **what** is delivered (offline verification, zero production credentials), `ops-11x` governs **where and how** systems are provisioned, hardened, deployed, backed up, observed, and rolled back across self-hosted GitLab, Ubuntu LTS / Debian Stable, Proxmox VE, AWS, and Azure. It operates 100% standalone or connects to `qa-11x` strictly via frozen JSON/SARIF contracts (`0` code coupling).

---

## How the 4 Distribution Pieces Fit Together (`PyPI` · `npmjs` · `Docker Hub` · `Launchpad PPA`)

`ops-11x` ships as **4 complementary distribution layers** with strict separation of responsibilities and **zero duplicated rule logic**:

```text
  AI Agent / IDE                          Human Engineer / CI Pipeline
        │ (stdio JSON-RPC)                             │ (direct CLI)
        ▼                                              ▼
┌─────────────────────────────────┐     ┌────────────────────────────────────────┐
│ @sinfallas/mcp-ops-11x@1.1.0    │────▶│ ops-11x@1.1.0 (PyPI · Python >= 3.12)  │
│ (npmjs · Node >= 22 · TS thin)  │ via │ Core rule engine & unified CLI         │
│ 8/8 tools · Zod + path guard    │bridge│ 0 external deps · single source truth │
│ 0 duplicated rules              │     └──────────────────┬─────────────────────┘
└─────────────────────────────────┘                        │ emits
                                                           ▼
                                            JSON <= 8 KB + redacted SARIF 2.1.0 (offline)
                                                           ▲
                                                           │ consumes tfplan / SARIF / Squawk / DR
                                        ┌──────────────────┴─────────────────────┐
                                        │ sinfallas/base-ops-11x:1.1.0 (Docker)  │
                                        │ UID 10001 · --network none · 15 tools  │
                                        │ tofu, tflint, sops, age, conftest,     │
                                        │ trivy, restic, zstd, cosign, squawk,   │
                                        │ gitleaks, greenmask, ansible + ops-11x │
                                        └────────────────────────────────────────┘

  Remote Linux Servers Only ──▶ Launchpad PPA ppa:sinfallas/stuff (Ubuntu 24.04/26.04 LTS)
                                • ops-11x-target-host (prod target · Conflicts: gitlab-runner)
                                • ops-11x-runner-host (isolated CI Docker executor · 0 docker.sock)
```

| Piece / Registry | Published Release | Where It Runs | Responsibility & Relationship |
| :--- | :--- | :--- | :--- |
| **PyPI (`ops-11x`)** | [`ops-11x@1.1.0`](https://pypi.org/project/ops-11x/) (`Python >= 3.12` stdlib, CI `3.12` + `3.15`) | Developer workstation or CI | **Single source of truth** for all rules, schemas, and the unified CLI (`inspect`, `audit`, `blast-radius`, `gate`, `runbook`, `bootstrap`, `dr-verify`, `drift`, `version`). Mandatory runtime prerequisite for the Node MCP adapter. |
| **npmjs (`@sinfallas/mcp-ops-11x`)** | [`@sinfallas/mcp-ops-11x@1.1.0`](https://www.npmjs.com/package/@sinfallas/mcp-ops-11x) (`Node >= 22`) | Local AI agent / IDE host | Thin TypeScript MCP adapter (`8/8` frozen tools: `7` RO/plan/gate + `1` opt-in local scaffold). Validates Zod schemas and `OPS11X_WORKSPACE_ROOTS`, then delegates every call to PyPI `ops-11x` via async `engineBridge.ts`. |
| **Docker Hub (`sinfallas/base-ops-11x`)** | [`sinfallas/base-ops-11x:1.1.0`](https://hub.docker.com/r/sinfallas/base-ops-11x) (`linux/amd64`, `sha256:c3e14331...`) | Any host with Docker (`--network none`) | Self-contained non-root (`UID 10001`) Rule Zero toolbox bundling **15/15 SHA-256 verified tools** (14 IaC/security binaries + embedded `ops-11x==1.1.0`, `0` Python CVEs, `0` secrets) with zero host installations. |
| **Launchpad PPA (`ppa:sinfallas/stuff`)** | `ops-11x-target-host` & `ops-11x-runner-host` (`1.1.0-1`, `noble`, `resolute`) | **Remote Linux servers only** | Signed `.deb` host-role packages for Ubuntu 24.04/26.04 LTS (plus Debian 12 payloads in Git): hardens production targets (`Conflicts: gitlab-runner`, SSH forced-command) and dedicated CI runners (`0` `docker.sock`). |

!!! info "You Do NOT Need All 4 Pieces on the Same Machine"
    - **Developer / AI Agent workstation:** Install `ops-11x` from PyPI (`uv tool install ops-11x`) for direct CLI use and as the prerequisite for `npx -y @sinfallas/mcp-ops-11x --stdio`.
    - **Air-gapped CI or zero-host-install audits:** Run `sinfallas/base-ops-11x:1.1.0` directly with Docker (`--network none`) — all 15 tools including `ops-11x` are already inside.
    - **Remote production & CI Linux servers:** Install the `.deb` role packages from `ppa:sinfallas/stuff` (`ops-11x-target-host` on target servers, `ops-11x-runner-host` on runner servers — never on laptops and never both on the same host).

!!! warning "Security Transparency (`base-ops-11x:1.1.0` -> `v1.1.1` Roadmap)"
    `sinfallas/base-ops-11x:1.1.0` (`linux/amd64`, `sha256:c3e143310386beddc7fc923368b740a9dca31f93c7fca9b65788fd432ff9a3e8`) passes `15/15` binary probes with **`0` Python CVEs** and **`0` secrets**, while transparently tracking **`148` Debian `13.8` OS CVEs** (inherited from `sinfallas/base-python-uv`) and **`171` Go binary CVEs** for remediation in `v1.1.1` (`ROADMAP.md`). `linux/arm64` publication remains pending QEMU or native ARM64 builder availability.

---

## The 5 Constitutional Laws (Hard Vetoes)

Every blueprint, engine rule, MCP tool, and operator runbook enforces these 5 non-negotiable invariants:

| # | Law ID | Guarantee |
| :-: | :--- | :--- |
| 1 | **`OPS-RULE-ZERO`** | All audits, linters, payload verifications, and offline labs run inside serialized non-root ephemeral Docker (`QA_MAX_CONCURRENT_CONTAINERS=1`, `--rm --restart=no --cap-drop=ALL --network none`). **NEVER mount `/var/run/docker.sock`** inside agent or CI build containers. |
| 2 | **`OPS-DEPLOY-GATE-01`** | AI agents and `@sinfallas/mcp-ops-11x` (`8/8` frozen tools: 7 RO/plan/gate + 1 opt-in local scaffold) **NEVER** execute live SSH, `ansible-playbook`, `tofu apply`, or remote `docker compose up`. They emit verdicts and deterministic runbooks for explicit human execution (or protected GitLab `when: manual` -> Semaphore API / SSH forced-command). |
| 3 | **`OPS-BACKUP-BEFORE-MUTATE-01`** | Stateful deployments fail closed at `evaluate_deploy_gate` without verified encrypted **Restic** backups + consistent logical dumps (`pg_dump`/`mysqldump`) and a distinct retained `N-1` `@sha256:` rollback digest (`< 15s` switchover). Destructive plans fail closed without verified backup overrides. |
| 4 | **`OPS-ZERO-CLEARTEXT-SECRETS-01`** | Zero `.env` files, API tokens, or private keys in Git or logs. Declarative secrets use **SOPS + age** (`ENC[AES256_GCM,...]`); execution SSH/SOPS keys live strictly in Semaphore Vault or SSH forced-command custody. Exported SARIF 2.1.0 enforces `SEC-06` redaction. |
| 5 | **`OPS-ZERO-EXPOSURE-01`** | Datastores (`PostgreSQL 17`, `KeyDB`, MySQL), OCI registries (`Zot`), observability dashboards, and AI gateways **NEVER bind to `0.0.0.0`**. Datastores live on Docker `internal: true` networks behind hardened `Traefik` (RO socket-proxy `POST=0` or per-app file provider) or optional `Nginx` with TLS 1.2+/1.3 + 6 OSHP headers and deny-by-default firewalls. **`LiteLLM Proxy` is permanently banned (`OPS-AI-001`).** |

---

## Monorepo Subsystems

- **`engine/`:** Pure Python `>= 3.12` stdlib published as [`ops-11x@1.1.0`](https://pypi.org/project/ops-11x/) on PyPI (`dependencies = []`, CI `3.12` + `3.15`, `28` modules, `32` built-in rules, `CC <= 5`, `mypy --strict`, `>= 95%` branch coverage, tiered `mutmut` `10/27` PR + `27/27` nightly).
- **`mcp-server/`:** Thin TypeScript adapter [`@sinfallas/mcp-ops-11x@1.1.0`](https://www.npmjs.com/package/@sinfallas/mcp-ops-11x) on npmjs (`Node >= 22`, `8/8` frozen tools, `tools/list <= 5 KB`, `OPS11X_WORKSPACE_ROOTS`, `confirm_local_write`, `--test-coverage-branches=95`), delegating 100% of rule execution to PyPI `ops-11x` via async `engineBridge.ts`.
- **`docker/base-ops-11x/`:** Hardened non-root image [`sinfallas/base-ops-11x:1.1.0`](https://hub.docker.com/r/sinfallas/base-ops-11x) (`linux/amd64`, `UID 10001`, `--network none`, `15/15` SHA-256 verified tools including embedded `ops-11x==1.1.0`, `0` Python CVEs, `0` secrets; OS/Go CVEs & `linux/arm64` tracked in `v1.1.1`).
- **`blueprints/`:** Ansible/Semaphore (`11` roles), hardened prod Compose, `observability-lite` (`928 MiB`), GitLab CD (`7` templates), OpenTofu (`5` modules + `3` OPA policies), Layer 2 K8s Helm (`restricted`) + ArgoCD/Flux, and Sovereign AI Gateway (`Ollama` + `Bifrost`).
- **`packaging/deb-payloads/`:** Verified manual Launchpad.net `.deb` payloads published live on [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) (`ops-11x-target-host` + `ops-11x-runner-host` for Ubuntu `24.04`/`26.04` LTS, plus Debian 12 payloads in Git).

Next: [Quick Start & CLI](quickstart.md) · [Engine, Rules & Schemas](engine-and-rules.md) · [Launchpad `.deb` Packaging](packaging-launchpad.md) · [Ops-11X MCP Tools (8)](../mcp/ops-11x-tools.md).

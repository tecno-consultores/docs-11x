# Ops-11X Overview & 5 Constitutional Laws

- **Repository:** [`tecno-consultores/ops-11x`](https://github.com/tecno-consultores/ops-11x) · **Product Portal:** [ops-11x.tecnoconsultores.net](https://ops-11x.tecnoconsultores.net/)
- **Published Artifacts:** PyPI [`ops-11x`](https://pypi.org/project/ops-11x/) · npmjs [`@sinfallas/mcp-ops-11x`](https://www.npmjs.com/package/@sinfallas/mcp-ops-11x) (Official MCP Registry [`io.github.tecno-consultores/mcp-ops-11x`](https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.tecno-consultores/mcp-ops-11x)) · Docker Hub [`sinfallas/base-ops-11x`](https://hub.docker.com/r/sinfallas/base-ops-11x) (`linux/amd64`) · Launchpad [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff)
- **Frozen Contracts:** `contracts/v2.1.0-freeze.json` (chained additively to preserved byte-for-byte `contracts/v2.0.0-freeze.json`, `v1.1.0`, and `v1.0.0`) · **Tier:** `enterprise` · **License:** MIT

---

## Sovereign Infrastructure & Simplified Hybrid Stack (Wave 3)

**Ops-11X** is the independent sibling product to **QA-11X**: while `qa-11x` governs **what** is delivered (offline verification, zero production credentials), `ops-11x` governs **where and how** systems are provisioned, hardened, deployed, backed up, verified, and rolled back across **Proxmox VE**, **AWS**, **Azure**, **Ubuntu LTS / Debian Stable**, **GitLab CI**, and **GitHub Actions**. It operates 100% standalone or connects to `qa-11x` strictly via frozen JSON/SARIF contracts (`0` code coupling).

Under **Wave 3 (Simplified Hybrid Stack)**, `ops-11x` removes redundant configuration-management layers (**Ansible** and **Semaphore**) and unofficial hypervisor IaC providers (**`bpg/proxmox`**) so both human engineers and AI coding agents execute repeatable client deployments with minimal moving parts:

| Stage | Canonical Tool | Scope & Guardrail |
| :--- | :--- | :--- |
| **1. Repo Pre-Flight** | [`mygit`](../mygit/index.md) + `qa-11x` + `ops-11x audit` | Offline Rule Zero Docker verification of Dockerfiles, Compose, secrets, and ports. |
| **2. On-Prem Provisioning** | [`@sinfallas/mcp-proxmox-rest`](../proxmox-mcp/index.md) (`29` tools) | Official `/api2/json` REST API (`PVEAPIToken`, Safe Mode v2) using official Ubuntu 26.04 templates/cloud images; Docker LXCs start stopped (`start: false`) for `Nesting + keyctl` toggle; verifies PBS backup coverage. |
| **3. Cloud Provisioning** | **OpenTofu** *(official providers only)* | AWS and Azure infrastructure + native DEB822 `cloud-init` (`myapt`, zero `software-properties-common`). |
| **4. Linux Host Hardening** | [`myapt`](../myapt/index.md) + `midocker` + `ops-11x-{target,runner}-host` | Signed `.deb` packages on `ppa:sinfallas/stuff` (CIS SSH/sysctl, hardened Docker, `ops-11x-deploy-gate`, idempotent `ops-11x-host-init` (`init-app`)). Replaces Ansible, Semaphore, `precicd`, and `cicd`. |
| **5. CI/CD & Deploy** | `ops-11x` GitLab CI (`standalone`/`include`) & **GitHub Actions** | Immutable `@sha256:` builds + manual production gate → SSH `ForceCommand` (`ops-11x-deploy-gate`). Behind client NAT: 1-LXC LAN Runner Hub (outbound HTTPS `443`, zero inbound ports) or containerized single-host fallback. |
| **6. Edge, DNS & Network** | [`mcp-nginx-proxy-manager`](../nginx-proxy-manager-mcp/index.md) (`39`) + [`mcp-mikrotik-rest`](../mikrotik-mcp/index.md) (`29`) + Cloudflare | Reverse proxy, Let's Encrypt TLS verification, NAT/WireGuard Safe Mode 60s, DNS. |
| **7. Post-Deploy & Day 2** | `ops-11x verify-deploy` + PBS + **[`HostGrid`](../hostgrid/index.md)** (`GPL-3.0-only`) | Automated read-only smoke-test & Markdown closure summary; Day-2 offline CVE/drift/patching governed by `HostGrid`. |

!!! note "Deprecation of Legacy Packages"
    `precicd` (`inicio -i instalar`) and `cicd` (`deploy`/`rundeploy`) are deprecated for new deployments and superseded by `myapt` + `midocker` + `ops-11x-target-host` + `ops-11x-runner-host`.

---

## How the 4 Distribution Pieces Fit Together (`PyPI` · `npmjs` · `Docker Hub` · `Launchpad PPA`)

`ops-11x` ships as **4 complementary distribution layers** with strict separation of responsibilities and **zero duplicated rule logic**:

```text
  AI Agent / IDE                          Human Engineer / CI Pipeline
        │ (stdio JSON-RPC)                             │ (direct CLI)
        ▼                                              ▼
┌─────────────────────────────────┐     ┌────────────────────────────────────────┐
│ @sinfallas/mcp-ops-11x          │────▶│ ops-11x (PyPI · Python >= 3.12)      │
│ (npmjs · Node >= 22 · TS thin)  │ via │ Core rule engine & unified CLI         │
│ 9/9 tools · Zod + path guard    │bridge│ 0 external deps · single source truth │
│ 0 duplicated rules · 0 SSH      │     └──────────────────┬─────────────────────┘
└─────────────────────────────────┘                        │ emits
                                                           ▼
                                            JSON <= 8 KB + redacted SARIF 2.1.0 (offline)
                                                           ▲
                                                           │ consumes tfplan / SARIF / Squawk / DR
                                        ┌──────────────────┴─────────────────────┐
                                        │ sinfallas/base-ops-11x (Docker)        │
                                        │ UID 10001 · --network none · 13 tools  │
                                        │ tofu, tflint, sops, age, conftest,     │
                                        │ trivy, restic, zstd, cosign, squawk,   │
                                        │ gitleaks, greenmask + ops-11x (0 Ans.) │
                                        └────────────────────────────────────────┘

  Remote Linux Servers Only ──▶ Launchpad PPA ppa:sinfallas/stuff (Ubuntu 24.04/26.04 LTS · DEB822)
                                • myapt + midocker (Docker Engine + official plugins)
                                • ops-11x-target-host (prod target · CIS + init-app · Conflicts: gitlab-runner)
                                • ops-11x-runner-host (1-LXC Dual-Forge LAN Runner Hub · 0 docker.sock)
```

| Piece / Registry | Published Release | Where It Runs | Responsibility & Relationship |
| :--- | :--- | :--- | :--- |
| **PyPI (`ops-11x`)** | [`ops-11x`](https://pypi.org/project/ops-11x/) (`Python >= 3.12` stdlib, CI `3.12` + `3.15`) | Developer workstation or CI | **Single source of truth** for all rules (`38` built-in incl. `OPS-GH-001..004`, `OPS-IMG-DOCKERFILE`, and `OPS-IMG-SYNTHETIC-DIGEST`), schemas (`schema_version: "2.0"` strict + `ops-verify-deploy.schema.json`), and the unified CLI (`inspect`, `audit`, `blast-radius`, `gate`, `runbook`, `bootstrap`, `dr-verify`, `drift`, `verify-deploy`, `version`). Mandatory runtime prerequisite for the Node MCP adapter. |
| **npmjs (`@sinfallas/mcp-ops-11x`)** | [`@sinfallas/mcp-ops-11x`](https://www.npmjs.com/package/@sinfallas/mcp-ops-11x) (`Node >= 22`, Official MCP Registry `io.github.tecno-consultores/mcp-ops-11x`) | Local AI agent / IDE host | Thin TypeScript MCP adapter (`9/9` frozen tools: `8` RO/plan/gate/verify + `1` opt-in local scaffold). Validates Zod schemas and `OPS11X_WORKSPACE_ROOTS`, then delegates every call to PyPI `ops-11x` via async `engineBridge.ts` (zero SSH, zero live `tofu apply`). |
| **Docker Hub (`sinfallas/base-ops-11x`)** | [`sinfallas/base-ops-11x`](https://hub.docker.com/r/sinfallas/base-ops-11x) (`linux/amd64`, pin via `imagetools inspect`) | Any host with Docker (`--network none`) | Slimmed non-root (`UID 10001`) Rule Zero toolbox bundling **13 verified tools** (12 static SHA-256 pinned binaries + embedded `ops-11x`; zero `ansible-core`/`ansible-lint`) with zero host installations. |
| **Launchpad PPA (`ppa:sinfallas/stuff`)** | `myapt`, `midocker`, `ops-11x-target-host` & `ops-11x-runner-host` (`noble`, `resolute`) | **Remote Linux servers only** | Signed `.deb` packages for Ubuntu 24.04/26.04 LTS (native DEB822 bootstrap, zero `software-properties-common`): hardens production targets (`Conflicts: gitlab-runner`, CIS SSH/sysctl, `init-app`, SSH `ForceCommand`, optional Restic timer) and Dual-Forge LAN Runner Hubs (GitLab + GitHub Actions, `0` `docker.sock`). |

!!! info "You Do NOT Need All 4 Pieces on the Same Machine"
    - **Developer / AI Agent workstation:** Install `ops-11x` from PyPI (`uv tool install ops-11x`) for direct CLI use and as the prerequisite for `npx -y @sinfallas/mcp-ops-11x --stdio`.
    - **Air-gapped CI or zero-host-install audits:** Run `sinfallas/base-ops-11x` directly with Docker (`--network none`) — all 13 slimmed tools including `ops-11x` are already inside.
    - **Remote production & CI Linux servers:** Bootstrap `ppa:sinfallas/stuff` via native DEB822 + `myapt` and install `midocker` + `ops-11x-target-host` on target servers or `midocker` + `ops-11x-runner-host` on the LAN Runner Hub (never on laptops and never both role packages on the same host).

!!! warning "Security Transparency (`base-ops-11x` & Multi-Arch Roadmap)"
    `sinfallas/base-ops-11x` (`linux/amd64`, pin live digest via `docker buildx imagetools inspect sinfallas/base-ops-11x:latest`) replaces TOFU checksum downloads with hardcoded binary SHA-256 pins and eliminates Ansible venv bloat (`13` verified binaries, zero `ansible-core`/`ansible-lint`), while `linux/arm64` publication remains pending QEMU or native ARM64 builder availability.

---

## Plain-Language Guide: What Each Piece Does & Who Controls It

If **QA-11X** is the *factory inspector checking that software is well built* (the code), **Ops-11X** is the **safety and logistics chief for your servers** — governing *where and how* that software is deployed, hardened, backed up, verified, and rolled back on real Linux hosts.

1. **`ops-11x` (PyPI) — The Infrastructure Inspector ("Brain"):** Reads your Docker Compose, GitLab CI, GitHub Actions, OpenTofu (AWS/Azure), Kubernetes, SQL migration, and backup definitions, warns if databases are exposed or backups are missing, gives a **GO / NO-GO** deploy verdict, verifies live post-deploy health (`verify-deploy`), and generates step-by-step operator runbooks.
2. **`@sinfallas/mcp-ops-11x` (npmjs) — The AI Agent Plug-in:** Thin bridge (`9` tools) letting Antigravity, VS Code, or Claude Code query the `ops-11x` brain safely. It **never** opens live SSH, runs `tofu apply`, or mutates production servers.
3. **`sinfallas/base-ops-11x` (Docker Hub) — The Portable Toolbox:** Offline, non-root Docker container bundling **13 verified security/IaC tools + `ops-11x`** (zero Ansible) so you can run full infrastructure audits without installing 13 packages on your laptop.
4. **Ubuntu `.deb` Packages (`ppa:sinfallas/stuff`) — Real Server Locks:** Native signed packages replacing Ansible/Semaphore on **remote Linux servers** (never laptops, never both role packages on the same host):
   - `myapt` + `midocker`: native DEB822 PPA bootstrap and hardened Docker Engine + official plugins.
   - `ops-11x-target-host`: hardens the **production server** running your app (CIS SSH/sysctl, `ops-11x-deploy-gate`, `ops-11x-host-init`, optional Restic timer) and blocks installing `gitlab-runner` on it.
   - `ops-11x-runner-host`: configures a dedicated **1-LXC Dual-Forge LAN Runner Hub** (GitLab Runner + GitHub Actions self-hosted runner, outbound HTTPS `443` only, zero `docker.sock`).
5. **`ops-11x-website` — Public Product Showcase:** Public landing page ([ops-11x.tecnoconsultores.net](https://ops-11x.tecnoconsultores.net/)) — nobody installs it locally.

!!! info "Golden Rule of Ownership"
    Just like QA-11X, **no third-party cloud service or autonomous AI controls your servers**. A human chooses which piece to install and where, and neither AI agents nor automated checks can run live SSH or deploy to production without explicit human approval (`OPS-DEPLOY-GATE-01`).

| Piece | Who Installs It? | Where Does It Live / Run? | Who Controls It? |
| :--- | :--- | :--- | :--- |
| **`ops-11x`** *(PyPI · CLI brain)* | **You** (developer/DevOps) via `uv tool install ops-11x`. | On **your workstation** or CI host. | **You**, running explicit commands (`audit`, `gate`, `runbook`, `dr-verify`, `drift`, `verify-deploy`). |
| **`@sinfallas/mcp-ops-11x`** *(npmjs · AI bridge)* | **You**, adding one MCP entry in your IDE/AI client (requires PyPI `ops-11x`). | On **your workstation**, inside your AI client. | **You** (AI only audits, drafts plans, and verifies read-only; live SSH and deploys are forbidden). |
| **`sinfallas/base-ops-11x`** *(Docker Hub · 13-tool box)* | **No host install** — Docker pulls it on demand. | On **any host or CI runner with Docker** (`--network none`). | **You** or your verification CI job when running an audit. |
| **`ops-11x-target-host`** *(Ubuntu PPA `.deb`)* | **Server sysadmin** (`sudo myapt install midocker ops-11x-target-host`). | **Remote production Linux servers only** (where apps run). | **Sysadmin** (rollouts execute strictly through manual CI gates → `ops-11x-deploy-gate`). |
| **`ops-11x-runner-host`** *(Ubuntu PPA `.deb`)* | **Server sysadmin** (`sudo myapt install midocker ops-11x-runner-host`). | **Dedicated 1-LXC LAN Runner Hub** (separate from prod). | **Sysadmin** & GitLab/GitHub Actions (outbound HTTPS `443` only, zero `docker.sock`). |
| **`ops-11x-website`** *(public website)* | **Nobody** (informational showcase). | On the web (`ops-11x.tecnoconsultores.net`). | **Ops-11X maintainers** (Tecno Consultores). |

---

## The 5 Constitutional Laws (Hard Vetoes)

Every blueprint, engine rule, MCP tool, and operator runbook enforces these 5 non-negotiable invariants:

| # | Law ID | Guarantee |
| :-: | :--- | :--- |
| 1 | **`OPS-RULE-ZERO`** | All audits, linters, payload verifications, and offline labs run inside serialized non-root ephemeral Docker (`QA_MAX_CONCURRENT_CONTAINERS=1`, `--rm --restart=no --cap-drop=ALL --network none`). **NEVER mount `/var/run/docker.sock`** inside agent or CI build containers. |
| 2 | **`OPS-DEPLOY-GATE-01`** | AI agents and `@sinfallas/mcp-ops-11x` (`9/9` frozen tools: 8 RO/plan/gate/verify + 1 opt-in local scaffold) **NEVER** execute live SSH, `tofu apply`, or remote `docker compose up`. They emit verdicts, post-deploy verifications, and deterministic runbooks for explicit human execution (or protected GitLab `when: manual` / GitHub Actions Environment approval → SSH `ForceCommand` `ops-11x-deploy-gate`). |
| 3 | **`OPS-BACKUP-BEFORE-MUTATE-01`** | Stateful deployments fail closed at `evaluate_deploy_gate` without verified encrypted **Restic** backups + consistent logical dumps (`pg_dump`/`mysqldump`) or **PBS** coverage and a distinct retained `N-1` `@sha256:` rollback digest (`< 15s` switchover). Destructive plans fail closed without verified backup overrides. |
| 4 | **`OPS-ZERO-CLEARTEXT-SECRETS-01`** | Zero `.env` files, API tokens, or private keys in Git or logs. Declarative secrets use **SOPS + age** (`ENC[AES256_GCM,...]`); deployment SSH keys reside strictly in protected CI/Environment secrets targeting SSH `ForceCommand` (`ops-11x-deploy-gate`) and `0600` runtime env files on the host. Exported SARIF 2.1.0 enforces `SEC-06` redaction. |
| 5 | **`OPS-ZERO-EXPOSURE-01`** | Datastores (`PostgreSQL 17`, `KeyDB`, MySQL), OCI registries (`Zot`), observability dashboards, and AI gateways **NEVER bind to `0.0.0.0`**. Datastores live on Docker `internal: true` networks (`ops11x_data_internal`) behind hardened `Traefik` / `Nginx Proxy Manager` with TLS 1.2+/1.3 + 6 OSHP headers and deny-by-default firewalls. **`LiteLLM Proxy` is permanently banned (`OPS-AI-001`).** |

---

## Monorepo Subsystems

- **`engine/`:** Pure Python `>= 3.12` stdlib published as [`ops-11x`](https://pypi.org/project/ops-11x/) on PyPI (`dependencies = []`, CI `3.12` + `3.15`, `33` built-in rules incl. `OPS-IMG-SYNTHETIC-DIGEST`, `verify-deploy` read-only post-deploy verifier, `CC <= 5`, `mypy --strict`, `>= 95%` branch coverage, `>= 80%` mutmut MSI, CALM validated).
- **`mcp-server/`:** Thin TypeScript adapter [`@sinfallas/mcp-ops-11x`](https://www.npmjs.com/package/@sinfallas/mcp-ops-11x) on npmjs & Official MCP Registry (`io.github.tecno-consultores/mcp-ops-11x`, `Node >= 22`, `9/9` frozen tools incl. `verify_live_deployment`, `tools/list <= 5 KB`, `OPS11X_WORKSPACE_ROOTS`, `confirm_local_write`, `dr_receipt_path`, `>= 95%` branch coverage), delegating 100% of rule execution to PyPI `ops-11x` via async `engineBridge.ts`.
- **`docker/base-ops-11x/`:** Slimmed non-root image [`sinfallas/base-ops-11x`](https://hub.docker.com/r/sinfallas/base-ops-11x) (`linux/amd64`, `UID 10001`, `--network none`, hardcoded binary SHA-256 pins, `13` verified binaries including embedded `ops-11x`, zero Ansible; `linux/arm64` pending builder).
- **`blueprints/`:** Hardened prod Compose (`5` real service healthchecks), `observability-lite` (`928 MiB`), GitLab CD (`--ci-mode standalone|include`), **GitHub Actions CD (`blueprints/github-cd-workflows/`)**, cloud-only **OpenTofu** (AWS + Azure with native DEB822 `myapt` `cloud-init` + `3` OPA policies), Layer 2 K8s Helm (`restricted`) + ArgoCD/Flux, and Sovereign AI Gateway (`Ollama` + `Bifrost`). *(Legacy `ansible-semaphore/` and `opentofu/modules/proxmox/` removed in Wave 3.)*
- **`packaging/deb-payloads/` & `ops-11x-lab`:** Verified manual Launchpad.net `.deb` payloads on [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) (`ops-11x-target-host` + `ops-11x-runner-host` for Ubuntu `24.04`/`26.04` LTS, BATS + `>= 95%` kcov) and standalone Ground-Truth laboratory [`tecno-consultores/ops-11x-lab`](https://github.com/tecno-consultores/ops-11x-lab) (`7` scenarios).
- **`ops-11x-website` (Unified Product Portal):** Bilingual Vue 3 pure SSG site deployed on Cloudflare Pages ([ops-11x.tecnoconsultores.net](https://ops-11x.tecnoconsultores.net/), MIT) prerendering **`48` EN/ES routes** (12 OPS-11X + 12 MikroTik MCP + 12 Proxmox MCP + 12 HostGrid) plus per-product `llms.txt` endpoints, persistent `SuiteStrip` switcher (including Nginx Proxy Manager MCP pointing to `docs-11x`), `data-product` WCAG 2.1/2.2 AA semantic accent tokens, SHA-256 CSP headers (`0` `'unsafe-inline'`), and Rule Zero Enterprise QA (`>= 95%` V8 coverage + LHCI).

Next: [Quick Start & CLI](quickstart.md) · [Engine, Rules & Schemas](engine-and-rules.md) · [Launchpad `.deb` Packaging](packaging-launchpad.md) · [Ops-11X MCP Tools (9)](../mcp/ops-11x-tools.md) · [HostGrid Day-2 Linux Fleet](../hostgrid/index.md) · [Proxmox MCP (29)](../proxmox-mcp/index.md) · [MikroTik MCP (29)](../mikrotik-mcp/index.md) · [Nginx Proxy Manager MCP (39)](../nginx-proxy-manager-mcp/index.md) · [Docker Hub MCP (36)](../dockerhub-mcp/index.md) · [`mygit` CLI](../mygit/index.md) · [`myapt` CLI](../myapt/index.md) · [`ops-11x-ecosystem` Control Plane](../development/index.md).

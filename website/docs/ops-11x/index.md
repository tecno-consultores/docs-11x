# Ops-11X Overview & 5 Constitutional Laws

- **Repository:** [`tecno-consultores/ops-11x`](https://github.com/tecno-consultores/ops-11x) · **Product Portal:** [ops-11x.tecnoconsultores.net](https://ops-11x.tecnoconsultores.net/)
- **Published Artifacts:** PyPI [`ops-11x`](https://pypi.org/project/ops-11x/) · npmjs [`@sinfallas/mcp-ops-11x`](https://www.npmjs.com/package/@sinfallas/mcp-ops-11x) (Official MCP Registry [`io.github.tecno-consultores/mcp-ops-11x`](https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.tecno-consultores/mcp-ops-11x)) · Docker Hub [`sinfallas/base-ops-11x`](https://hub.docker.com/r/sinfallas/base-ops-11x) (`linux/amd64`) · Launchpad [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff)
- **Frozen Contracts:** `contracts/v1.1.0-freeze.json` (historical `v1.0.0` preserved intact) · **Tier:** `enterprise` · **License:** MIT

---

## Sovereign Infrastructure & Secure Delivery

**Ops-11X** is the independent sibling product to **QA-11X**: while `qa-11x` governs **what** is delivered (offline verification, zero production credentials), `ops-11x` governs **where and how** systems are provisioned, hardened, deployed, backed up, observed, and rolled back across self-hosted GitLab, Ubuntu LTS / Debian Stable, Proxmox VE, AWS, and Azure. It operates 100% standalone or connects to `qa-11x` strictly via frozen JSON/SARIF contracts (`0` code coupling). Within the **Ops-11X** section you also find the companion fleet and CLI ecosystem: **[HostGrid (`GPL-3.0-only`)](../hostgrid/index.md)** (Day-2 Linux fleet posture, distro-aware CVEs/EOL & governed canary patching), **[Proxmox MCP (`28` tools)](../proxmox-mcp/index.md)**, **[MikroTik MCP (`29` tools)](../mikrotik-mcp/index.md)**, **[Nginx Proxy Manager MCP (`39` tools)](../nginx-proxy-manager-mcp/index.md)**, **[`mygit` CLI](../mygit/index.md)** (token-efficient multi-forge Git), and **[`myapt` CLI](../myapt/index.md)** (parallel zero-dependency APT provisioning).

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
│ 8/8 tools · Zod + path guard    │bridge│ 0 external deps · single source truth │
│ 0 duplicated rules              │     └──────────────────┬─────────────────────┘
└─────────────────────────────────┘                        │ emits
                                                           ▼
                                            JSON <= 8 KB + redacted SARIF 2.1.0 (offline)
                                                           ▲
                                                           │ consumes tfplan / SARIF / Squawk / DR
                                        ┌──────────────────┴─────────────────────┐
                                        │ sinfallas/base-ops-11x (Docker)        │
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
| **PyPI (`ops-11x`)** | [`ops-11x`](https://pypi.org/project/ops-11x/) (`Python >= 3.12` stdlib, CI `3.12` + `3.15`) | Developer workstation or CI | **Single source of truth** for all rules (`33` built-in incl. `OPS-IMG-SYNTHETIC-DIGEST`), schemas, and the unified CLI (`inspect`, `audit`, `blast-radius`, `gate`, `runbook`, `bootstrap`, `dr-verify`, `drift`, `version`). Mandatory runtime prerequisite for the Node MCP adapter. |
| **npmjs (`@sinfallas/mcp-ops-11x`)** | [`@sinfallas/mcp-ops-11x`](https://www.npmjs.com/package/@sinfallas/mcp-ops-11x) (`Node >= 22`, Official MCP Registry `io.github.tecno-consultores/mcp-ops-11x`) | Local AI agent / IDE host | Thin TypeScript MCP adapter (`8/8` frozen tools: `7` RO/plan/gate + `1` opt-in local scaffold). Validates Zod schemas and `OPS11X_WORKSPACE_ROOTS`, then delegates every call to PyPI `ops-11x` via async `engineBridge.ts`. |
| **Docker Hub (`sinfallas/base-ops-11x`)** | [`sinfallas/base-ops-11x`](https://hub.docker.com/r/sinfallas/base-ops-11x) (`linux/amd64`, pin via `imagetools inspect`) | Any host with Docker (`--network none`) | Self-contained non-root (`UID 10001`) Rule Zero toolbox bundling **15/15 SHA-256 verified tools** (11 hardcoded binary SHA-256 pins + embedded `ops-11x`, `17/17` probes PASS) with zero host installations. |
| **Launchpad PPA (`ppa:sinfallas/stuff`)** | `ops-11x-target-host` & `ops-11x-runner-host` (`noble`, `resolute`) | **Remote Linux servers only** | Signed `.deb` host-role packages for Ubuntu 24.04/26.04 LTS (plus Debian 12 payloads in Git): hardens production targets (`Conflicts: gitlab-runner`, SSH forced-command) and dedicated CI runners (`0` `docker.sock`). |

!!! info "You Do NOT Need All 4 Pieces on the Same Machine"
    - **Developer / AI Agent workstation:** Install `ops-11x` from PyPI (`uv tool install ops-11x`) for direct CLI use and as the prerequisite for `npx -y @sinfallas/mcp-ops-11x --stdio`.
    - **Air-gapped CI or zero-host-install audits:** Run `sinfallas/base-ops-11x` directly with Docker (`--network none`) — all 15 tools including `ops-11x` are already inside.
    - **Remote production & CI Linux servers:** Install the `.deb` role packages from `ppa:sinfallas/stuff` (`ops-11x-target-host` on target servers, `ops-11x-runner-host` on runner servers — never on laptops and never both on the same host).

!!! warning "Security Transparency (`base-ops-11x` & Multi-Arch Roadmap)"
    `sinfallas/base-ops-11x` (`linux/amd64`, pin live digest via `docker buildx imagetools inspect sinfallas/base-ops-11x:latest`) replaces TOFU checksum downloads with **11 hardcoded binary SHA-256 pins** and passes `17/17` runtime probes (`15/15` tools incl. embedded `ops-11x`), while `linux/arm64` publication remains pending QEMU or native ARM64 builder availability.

---

## Plain-Language Guide: What Each Piece Does & Who Controls It

If **QA-11X** is the *factory inspector checking that software is well built* (the code), **Ops-11X** is the **safety and logistics chief for your servers** — governing *where and how* that software is deployed, hardened, backed up, and rolled back on real Linux hosts.

1. **`ops-11x` (PyPI) — The Infrastructure Inspector ("Brain"):** Reads your Docker Compose, GitLab CI, OpenTofu/Terraform, Kubernetes, SQL migration, and backup definitions, warns if databases are exposed or backups are missing, gives a **GO / NO-GO** deploy verdict, and generates step-by-step operator runbooks.
2. **`@sinfallas/mcp-ops-11x` (npmjs) — The AI Agent Plug-in:** Thin bridge letting Antigravity, VS Code, or Claude Code query the `ops-11x` brain safely. It **never** opens live SSH or touches production servers — it only analyzes files and prepares plans.
3. **`sinfallas/base-ops-11x` (Docker Hub) — The Portable Toolbox:** Offline, non-root Docker container bundling **15 verified security/IaC tools + `ops-11x`** so you can run full infrastructure audits without installing 15 packages on your laptop.
4. **Ubuntu `.deb` Packages (`ppa:sinfallas/stuff`) — Real Server Locks:** Two role-specific packages strictly for **remote Linux servers** (never laptops, never both on the same host):
   - `ops-11x-target-host`: hardens the **production server** running your app and blocks installing CI runners on it.
   - `ops-11x-runner-host`: isolates a dedicated **CI build/test server** with zero `docker.sock` access to production.
5. **`ops-11x-website` — Public Product Showcase:** Public landing page ([ops-11x.tecnoconsultores.net](https://ops-11x.tecnoconsultores.net/)) — nobody installs it locally.

!!! info "Golden Rule of Ownership"
    Just like QA-11X, **no third-party cloud service or autonomous AI controls your servers**. A human chooses which piece to install and where, and neither AI agents nor automated checks can run live SSH or deploy to production without explicit human approval (`OPS-DEPLOY-GATE-01`).

| Piece | Who Installs It? | Where Does It Live / Run? | Who Controls It? |
| :--- | :--- | :--- | :--- |
| **`ops-11x`** *(PyPI · CLI brain)* | **You** (developer/DevOps) via `uv tool install ops-11x`. | On **your workstation** or CI host. | **You**, running explicit commands (`audit`, `gate`, `runbook`, `dr-verify`, `drift`). |
| **`@sinfallas/mcp-ops-11x`** *(npmjs · AI bridge)* | **You**, adding one MCP entry in your IDE/AI client (requires PyPI `ops-11x`). | On **your workstation**, inside your AI client. | **You** (AI only audits and drafts plans; live SSH and deploys are forbidden). |
| **`sinfallas/base-ops-11x`** *(Docker Hub · 15-tool box)* | **No host install** — Docker pulls it on demand. | On **any host or CI runner with Docker** (`--network none`). | **You** or your verification CI job when running an audit. |
| **`ops-11x-target-host`** *(Ubuntu PPA `.deb`)* | **Server sysadmin** (`apt install ops-11x-target-host`). | **Remote production Linux servers only** (where apps run). | **Sysadmin** (actual rollouts require manual human approval or Semaphore). |
| **`ops-11x-runner-host`** *(Ubuntu PPA `.deb`)* | **Server sysadmin** (`apt install ops-11x-runner-host`). | **Dedicated CI runner Linux servers only** (separate from prod). | **Sysadmin** & GitLab CI (strictly isolated from production and `docker.sock`). |
| **`ops-11x-website`** *(public website)* | **Nobody** (informational showcase). | On the web (`ops-11x.tecnoconsultores.net`). | **Ops-11X maintainers** (Tecno Consultores). |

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

- **`engine/`:** Pure Python `>= 3.12` stdlib published as [`ops-11x`](https://pypi.org/project/ops-11x/) on PyPI (`dependencies = []`, CI `3.12` + `3.15`, `28` modules, `33` built-in rules incl. `OPS-IMG-SYNTHETIC-DIGEST`, `CC <= 5`, `mypy --strict`, `>= 95%` branch coverage, `>= 80%` mutmut MSI, CALM validated).
- **`mcp-server/`:** Thin TypeScript adapter [`@sinfallas/mcp-ops-11x`](https://www.npmjs.com/package/@sinfallas/mcp-ops-11x) on npmjs & Official MCP Registry (`io.github.tecno-consultores/mcp-ops-11x`, `Node >= 22`, `8/8` frozen tools, `tools/list <= 5 KB`, `OPS11X_WORKSPACE_ROOTS`, `confirm_local_write`, `dr_receipt_path`, `>= 95%` branch coverage), delegating 100% of rule execution to PyPI `ops-11x` via async `engineBridge.ts`.
- **`docker/base-ops-11x/`:** Hardened non-root image [`sinfallas/base-ops-11x`](https://hub.docker.com/r/sinfallas/base-ops-11x) (`linux/amd64`, `UID 10001`, `--network none`, `11` hardcoded binary SHA-256 pins, `15/15` verified tools including embedded `ops-11x`, `17/17` probes PASS; `linux/arm64` pending builder).
- **`blueprints/`:** Ansible/Semaphore (`11` roles, zero synthetic `@sha256:` placeholders), hardened prod Compose (`5` real service healthchecks), `observability-lite` (`928 MiB`), GitLab CD (`7` templates), OpenTofu (`5` modules + `3` OPA policies), Layer 2 K8s Helm (`restricted`) + ArgoCD/Flux, and Sovereign AI Gateway (`Ollama` + `Bifrost`).
- **`packaging/deb-payloads/` & `ops-11x-lab`:** Verified manual Launchpad.net `.deb` payloads on [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) (`ops-11x-target-host` + `ops-11x-runner-host` for Ubuntu `24.04`/`26.04` LTS, BATS + `>= 95%` kcov) and standalone Ground-Truth laboratory [`tecno-consultores/ops-11x-lab`](https://github.com/tecno-consultores/ops-11x-lab) (`6` scenarios).
- **`ops-11x-website` (Unified Product Portal):** Bilingual Vue 3 pure SSG site deployed on Cloudflare Pages ([ops-11x.tecnoconsultores.net](https://ops-11x.tecnoconsultores.net/), MIT) prerendering **`48` EN/ES routes** (12 OPS-11X + 12 MikroTik MCP + 12 Proxmox MCP + 12 HostGrid) plus per-product `llms.txt` endpoints, persistent `SuiteStrip` switcher (including Nginx Proxy Manager MCP pointing to `docs-11x`), `data-product` WCAG 2.1/2.2 AA semantic accent tokens, SHA-256 CSP headers (`0` `'unsafe-inline'`), and Rule Zero Enterprise QA (`>= 95%` V8 coverage + LHCI).

Next: [Quick Start & CLI](quickstart.md) · [Engine, Rules & Schemas](engine-and-rules.md) · [Launchpad `.deb` Packaging](packaging-launchpad.md) · [Ops-11X MCP Tools (8)](../mcp/ops-11x-tools.md) · [HostGrid Day-2 Linux Fleet](../hostgrid/index.md) · [Proxmox MCP (28)](../proxmox-mcp/index.md) · [MikroTik MCP (29)](../mikrotik-mcp/index.md) · [Nginx Proxy Manager MCP (39)](../nginx-proxy-manager-mcp/index.md) · [`mygit` CLI](../mygit/index.md) · [`myapt` CLI](../myapt/index.md) · [`ops-11x-ecosystem` Control Plane](../development/index.md).

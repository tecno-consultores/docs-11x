# Ecosystem Map & Easy Install (Humans & AI Agents)

This guide explains **how all 5 pillars of the Tecno Consultores 11X Family connect together**, **which tool to use for each task**, and **how to install only what you need** on a workstation, CI runner, or remote Linux server — for both human engineers and AI coding agents.

---

## 1. Complete Ecosystem Interconnection Map

Every project works **100% standalone**, or connects cleanly through **zero-coupling contracts** (frozen JSON/SARIF artifacts, read-only HTTPS REST APIs, and compact `--json` CLIs) with **zero shared runtime credentials**, **zero SSH from AI agents**, and **zero `docker.sock` mounts**:

```text
                       ┌───────────────────────────────────────────────┐
                       │    Human Engineer  /  AI Coding Agent (IDE)   │
                       │  (Antigravity · Claude Code · Cursor · Codex) │
                       └───────┬──────────┬──────────┬──────────┬──────┘
                               │          │          │          │
       ┌───────────────────────┘          │          │          └──────────────────────────┐
       ▼                                  ▼          ▼                                     ▼
┌──────────────┐                  ┌──────────────┐ ┌───────────────────────────┐   ┌───────────────┐
│  mygit CLI   │                  │   QA-11X     │ │         Ops-11X           │   │  Fleet MCPs   │
│  (PyPI/PPA)  │                  │  (Rule Zero) │ │      (5 Const. Laws)      │   │  (0 SSH)      │
│              │                  │              │ │                           │   │               │
│ • Git/forges │                  │ • 20 MCP     │ │ • 8 frozen MCP tools      │   │ • Proxmox MCP │
│ • Worktrees  │                  │   tools      │ │   (@sinfallas/mcp-ops-11x)│   │   (28 tools)  │
│ • Releases   │                  │ • 13 skills  │ │ • ops-11x PyPI CLI        │   │ • MikroTik MCP│
│ • --json     │                  │ • 15 stacks  │ │ • base-ops-11x Docker     │   │   (29 tools)  │
└──────┬───────┘                  │ • 46 rules   │ │ • Launchpad .deb hosts    │   └───────┬───────┘
       │                          └──────┬───────┘ └─────────────┬─────────────┘           │
       │ Local commit /                  │                       │                         │
       │ manual push                     │ pr_verdict_           │ ops_deploy_verdict      │ SARIF 2.1.0 +
       ▼                                 │ attestation.json      │ + SARIF 2.1.0           │ Federation
  GitHub / GitLab /                      │ + fleet.lock.json     │                         │ Bundles (0600)
  Forgejo / Launchpad                    │ (.sha256/.hmac/       │                         │
                                         │  .cosign.bundle)      │                         │
                                         ├───────────────────────┘                         │
                                         ▼                                                 ▼
                         ┌───────────────────────────────┐        ┌─────────────────────────────────┐
                         │   Governance & Compliance     │        │   Heavy Executors / Planes      │
                         │ • qa-11x-hub (PG17 RLS+WORM)  │        │ • ansible-semaphore-compose     │
                         │ • qa-11x-compliance-bundle    │        │ • HostGrid (PVE/Linux fleet)    │
                         │   (NIST OSCAL 1.1.3 / SLSA)   │        │ • RoSGrid (MikroTik fleet)      │
                         │ • qa-11x-ui (SEP-1865 studio) │        │ • ops-11x-target/runner-host    │
                         └───────────────────────────────┘        └─────────────────────────────────┘
```

### What Flows Between Projects (and What Never Does)

| Integration Path | Exchanged Contract / Transport | Hard Security Boundary |
| :--- | :--- | :--- |
| **`mygit` ↔ Git Forges** | SSH (`BatchMode=yes`), HTTPS REST, compact `--json` | `MYGIT_READ_ONLY=1` for read-only subagents; `mygit up`/`push` requires explicit human approval (`QA-GIT-GATE-01`). |
| **`myapt` ↔ `HostGrid`** | DEB822 `Signed-By: /etc/apt/keyrings/myapt-*.asc` + `/etc/hostgrid/agent.json` marker | Zero shared code (`MIT` ↔ `GPL-3.0-only`); `MYAPT_READ_ONLY=1`; Day-2 `upgrade`/`remove`/`autoremove` blocked (`exit 6`) on HostGrid-enrolled hosts (`OPS-DEPLOY-GATE-01`). |
| **`QA-11X` → `Ops-11X`** | `pr_verdict_attestation.json` + `dist/fleet.lock.json` (`.sha256` / `.hmac` / `.cosign.bundle`) | Verified offline by `ops-11x gate` (fail-closed Cosign, `OPS11X_REQUIRE_HMAC=true` default, mandatory cryptographic `--dr-receipt`); zero prod credentials inside `QA-11X`. |
| **`Ops-11X` → `QA-11X`** | `SEC-06` redacted `*.sarif` (`2.1.0`) + `ops_deploy_verdict.json` | Ingested by `qa-11x-hub`, `qa-11x-ui`, and `qa-11x-compliance-bundle` with zero source upload. |
| **`Proxmox MCP` → `Semaphore` / `Hub`** | HTTPS REST (`/api2/json`), curated Semaphore REST templates, local `0600` SARIF + [HostGrid](../hostgrid/index.md) Bundle | Zero SSH; read-only default (`PROXMOX_ALLOW_WRITES=false`); triple-lock Safe Mode; Semaphore requires prior `--check` receipt. |
| **`HostGrid` ↔ `Proxmox` / `Hub`** | Pull-only TLS 1.3/mTLS agents, `hostgrid-mcp` (`10` tools, RBAC), local SARIF 2.1.0 + Federation Bundle v1 | `GPL-3.0-only` standalone; read-only agent default; `propose_patch_plan` never applies without Dry-Run + Maker-Checker + Step-Up MFA + `--allow-mutation`. |
| **`MikroTik MCP` → `RoSGrid` / `Hub`** | HTTPS REST (`/rest/*`, RouterOS `>= 7.13`), local `0600` SARIF + RoSGrid Bundle | Zero SSH; read-only default (`--read-only`); double-lock Safe Mode 60s (`1..10` ops LIFO rollback); `24` destructive menus permanently blocked. |
| **`Nginx Proxy Manager MCP` → `Hub`** | HTTP/HTTPS REST (`/api`, NPM `v2.11–v2.17+`), local `0600` SARIF 2.1.0 + `.sha256` | Zero SSH; read-only default (`sre-ro` `24`, `NPM_ALLOW_WRITES=false`); `S1`–`S8` guardrails (`S7` self-account non-overridable); Hybrid Safe Mode HMAC plans (`TTL <= 300s`). |

---

## 2. Quick Decision Matrix: Which Tool to Use?

Use this routing table (for both human engineers and AI agent dispatch):

| If you need to... | Use This Project | Primary Entrypoint |
| :--- | :--- | :--- |
| Inspect Git status/diffs/history, manage parallel worktrees, mirror forges, or cut SemVer releases | **[`mygit CLI`](../mygit/index.md)** | `mygit context --json` · `mygit diff-summary --json` · `mygit wt` · `mygit release` |
| Provision Debian/Ubuntu/Proxmox LXC packages, manage native DEB822 PPAs & signed HTTPS repos with zero `dpkg` noise | **[`myapt CLI`](../myapt/index.md)** | `myapt context --json` · `myapt install --update --clean --quiet-ok --json` · `myapt ppa add` |
| Lint, typecheck, test (`>= 95%`), SAST/STIG (`46` rules), AST blast-radius, CALM, or certify a repo pre-commit | **[`QA-11X`](../qa-11x/index.md)** | `@sinfallas/mcp-qa-11x` (`20` tools, `13` skills) · `make qa-ci` |
| Audit IaC (Compose/GitLab/OpenTofu/K8s/AI Gateway), evaluate deploy gate, check Squawk DDL blast radius, DR drill, or Anti-SSRF drift | **[`Ops-11X`](../ops-11x/index.md)** | `ops-11x` CLI (PyPI) · `@sinfallas/mcp-ops-11x` (`8` tools) · `sinfallas/base-ops-11x` |
| Diagnose Proxmox VE 8/9, PBS 3/4 & read-only PDM (`:8443`) fleets, Ceph/ZFS, `30` CIS rules, CVEs, VMware→Proxmox migration, query official PVE/PBS API docs, or trigger Semaphore templates | **[`Proxmox MCP`](../proxmox-mcp/index.md)** | `@sinfallas/mcp-proxmox-rest` (`28` tools, `5` profiles) |
| Diagnose MikroTik RouterOS v7.13+ fleets, BGP/OSPF, L2/PoE upgrades, `36` CIS rules, NVD CVEs, or apply Safe Mode 60s changes | **[`MikroTik MCP`](../mikrotik-mcp/index.md)** | `@sinfallas/mcp-mikrotik-rest` (`29` tools, `5` profiles) |
| Harden remote Ubuntu 24.04/26.04 LTS production target hosts or isolated GitLab CI runner hosts | **[`Ops-11X Launchpad PPA`](../ops-11x/packaging-launchpad.md)** | `ppa:sinfallas/stuff` (`ops-11x-target-host` / `ops-11x-runner-host`) |
| Audit Day-2 Linux fleet posture (offline/air-gapped/legacy), track distro-aware CVEs/EOL, or run Maker-Checker canary patching | **[`HostGrid`](../hostgrid/index.md)** | `sinfallas/hostgrid-{server,web,relay}` (`GPL-3.0-only`) · `hostgrid-mcp` (`10` tools) |
| Audit or govern Nginx Proxy Manager (`v2.11–v2.17+`) edge reverse-proxy hosts, Let's Encrypt TLS certificates, `20` `NPM-SEC` rules, or signed config drift | **[`Nginx Proxy Manager MCP`](../nginx-proxy-manager-mcp/index.md)** | `@sinfallas/mcp-nginx-proxy-manager` (`39` tools, `4` profiles, `sre-ro` default) |
| Inspect QA gates, Graphify AST, session forensics, and SARIF visually inside your IDE (`SEP-1865`, RO) | **[`QA-11X UI`](../qa-11x/repos/qa-11x-ui.md)** | `@sinfallas/qa-11x-ui` (`1` model tool + `5` app-only tools) |
| Consolidate multi-repo QA/security/compliance posture in a self-hosted dashboard | **[`QA-11X Hub`](../qa-11x/repos/qa-11x-hub.md)** | `docker compose -f docker-compose.prod.yml up -d` (`sinfallas/qa-11x-hub-{api,web}`) |

---

## 3. Easy Install Recipes by Role (Install Only What You Need)

You **do not** need to install every package on the same machine. Pick the profile matching your workstation or server:

### Prerequisites Summary

| Component | Host Prerequisite | Runs On |
| :--- | :--- | :--- |
| `mygit` | Python `>= 3.11` + `git` (or Ubuntu PPA `.deb`) | Developer / AI workstation |
| `myapt` | Debian/Ubuntu/Proxmox LXC with Python `>= 3.11` + `apt` (`.deb`-only PPA `ppa:sinfallas/stuff`) | Debian/Ubuntu servers & Proxmox LXCs |
| `@sinfallas/mcp-qa-11x` | Node.js `>= 24.0.0` + active **Docker Engine** | Developer / AI workstation |
| `@sinfallas/qa-11x-ui` | Node.js `>= 24.0.0` (zero Docker required; strictly read-only) | Developer / AI workstation |
| `ops-11x` + `@sinfallas/mcp-ops-11x` | Python `>= 3.12` (PyPI) + Node.js `>= 22.0.0` | Developer / DevSecOps workstation |
| `@sinfallas/mcp-proxmox-rest` | Node.js `>= 20.19.0` (or local Docker Compose) | SRE / AI workstation or NOC host |
| `@sinfallas/mcp-mikrotik-rest` | Node.js `>= 20.19.0` (or local Dockerfile) | NOC / SecOps / AI workstation |
| `ops-11x-target-host` / `runner-host` | Ubuntu 24.04 (`noble`) or 26.04 (`resolute`) | **Remote Linux servers only** (never laptops) |
| `HostGrid` (`GPL-3.0-only`) *(optional Day-2 Linux fleet)* | Docker Engine + Compose v2 (control plane) · zero-dep Go `1.27` binary or POSIX `sh` (monitored Linux hosts) | Control plane server + remote Linux fleet |
| `@sinfallas/mcp-nginx-proxy-manager` (MIT) *(optional Nginx Proxy Manager Edge Fleet)* | Node.js `>= 20.19.0` (or local Docker / Streamable HTTP) | SRE / AI workstation or NOC host |

=== "Profile A — Developer + AI Agent"

    Best for day-to-day application development with token-efficient Git and Rule Zero QA:

    ```bash
    # 1. Install mygit CLI (PyPI via uv, or Ubuntu PPA: sudo add-apt-repository ppa:sinfallas/stuff && sudo apt install mygit)
    uv tool install mygit-cli

    # 2. Install QA-11X MCP server + 13 global skills across detected IDEs (one-time per machine)
    npx -y @sinfallas/mcp-qa-11x@latest mcp-config --client auto --install --toolset auto
    npx -y @sinfallas/mcp-qa-11x@latest install-skill

    # 3. Verify readiness
    mygit doctor --json
    npx -y @sinfallas/mcp-qa-11x@latest doctor
    ```

    Then inside any project repository (one-time Thin-Repo onboarding):

    ```bash
    npx -y @sinfallas/mcp-qa-11x@latest quickstart
    ```

=== "Profile B — DevSecOps (QA-11X + Ops-11X)"

    Adds sovereign infrastructure audits, deploy gates, DR checks, and runbook generation to Profile A:

    ```bash
    # 1. Install the pure-stdlib Ops-11X Python engine (mandatory prerequisite for the Ops MCP)
    uv tool install ops-11x

    # 2. Verify CLI & offline Docker toolbox (15 SHA-256 verified IaC/security tools, zero host installs)
    ops-11x version --json
    docker run --rm --network none --cap-drop=ALL sinfallas/base-ops-11x:latest \
      -c 'tofu version && sops --version && gitleaks version && ops-11x version --json'
    ```

    Add `@sinfallas/mcp-ops-11x` to your IDE's `mcp_config.json` (see Section 4 below).

=== "Profile C — SRE / NOC (Proxmox + MikroTik)"

    Read-only zero-SSH fleet diagnostics for Proxmox VE/PBS and MikroTik RouterOS v7:

    ```bash
    # 1. Create 0600 fleet inventories (split credentials: secrets live only in env vars)
    mkdir -p -m 700 ~/.config/mcp-proxmox-rest ~/.config/mcp-mikrotik-rest
    npx -y @sinfallas/mcp-proxmox-rest init-inventory --output ~/.config/mcp-proxmox-rest/proxmox.yaml
    npx -y @sinfallas/mcp-mikrotik-rest init-inventory --output ~/.config/mcp-mikrotik-rest/routers.yaml

    # 2. Install bundled < 20 KB SRE & NOC skills
    npx -y @sinfallas/mcp-proxmox-rest install-skill --dir ~/.gemini/skills/mcp-proxmox-rest
    npx -y @sinfallas/mcp-mikrotik-rest install-skill --target auto

    # 3. Verify connectivity, TLS TOFU pins, and permissions before opening your IDE
    npx -y @sinfallas/mcp-proxmox-rest doctor --live
    npx -y @sinfallas/mcp-mikrotik-rest doctor
    ```

=== "Profile D — Remote Linux Servers (PPA)"

    Install **only on remote Ubuntu 24.04/26.04 LTS servers** (never on laptops; never install `target-host` and `runner-host` on the same machine):

    ```bash
    sudo add-apt-repository ppa:sinfallas/stuff
    sudo apt update

    # On remote production target hosts ONLY (Conflicts: gitlab-runner)
    sudo apt install ops-11x-target-host

    # On dedicated GitLab CI runner hosts ONLY (isolated BuildKit+zstd, zero docker.sock)
    sudo apt install ops-11x-runner-host

    # Optional platform CLIs on operator/compliance hosts & LXCs
    sudo apt install qa-11x-fleet-sync qa-11x-compliance-bundle mygit myapt
    ```

---

## 4. Unified `mcp_config.json` (Safe Read-Only Defaults)

Drop only the blocks you need into your IDE's MCP configuration (`~/.gemini/config/mcp_config.json`, `~/.cursor/mcp.json`, `~/.claude.json`, `.mcp.json`, `~/.codeium/windsurf/mcp_config.json`, or VS Code `.vscode/mcp.json` using `"servers"`; for Codex TOML, Gemini CLI, OpenCode, Cline/Roo Code, Zed, or offline direct-`node` local installs, see each server's setup page):

```json
{
  "mcpServers": {
    "qa-11x": {
      "command": "npx",
      "args": ["-y", "@sinfallas/mcp-qa-11x@latest", "--toolset", "auto"]
    },
    "ops-11x": {
      "command": "npx",
      "args": ["-y", "@sinfallas/mcp-ops-11x@latest", "--stdio"],
      "env": {
        "OPS11X_WORKSPACE_ROOTS": "/path/to/client-ops"
      }
    },
    "proxmox-rest": {
      "command": "npx",
      "args": ["-y", "@sinfallas/mcp-proxmox-rest@latest", "serve", "--stdio"],
      "env": {
        "PROXMOX_INVENTORY_FILE": "$HOME/.config/mcp-proxmox-rest/proxmox.yaml",
        "PROXMOX_TOOLSET_PROFILE": "sre-ro",
        "PROXMOX_ALLOW_WRITES": "false"
      }
    },
    "mikrotik-rest": {
      "command": "npx",
      "args": ["-y", "@sinfallas/mcp-mikrotik-rest@latest", "serve", "--read-only"],
      "env": {
        "MIKROTIK_INVENTORY_FILE": "~/.config/mcp-mikrotik-rest/routers.yaml",
        "MIKROTIK_TOOLSET_PROFILE": "noc-l1"
      }
    },
    "qa-11x-ui": {
      "command": "npx",
      "args": ["-y", "@sinfallas/qa-11x-ui@latest", "--stdio"],
      "env": {
        "QA11X_WORKSPACE_ROOTS": "/path/to/workspaces"
      }
    },
    "hostgrid-mcp": {
      "command": "docker",
      "args": [
        "compose",
        "-f",
        "/path/to/HostGrid/deploy/docker-compose.yml",
        "exec",
        "-i",
        "-T",
        "server",
        "python3",
        "-m",
        "app.mcp",
        "--stdio"
      ],
      "env": {
        "HOSTGRID_MCP_TOKEN": "<viewer-or-operator-jwt>"
      }
    },
    "nginx-proxy-manager": {
      "command": "npx",
      "args": ["-y", "@sinfallas/mcp-nginx-proxy-manager@latest", "serve", "--stdio"],
      "env": {
        "NPM_INVENTORY_FILE": "$HOME/.config/mcp-nginx-proxy-manager/npm-fleet.yaml",
        "NPM_TOOLSET_PROFILE": "sre-ro",
        "NPM_ALLOW_WRITES": "false"
      }
    }
  }
}
```

!!! tip "Keep Context Lean (`QA-AI-TOKEN-ECON-01`)"
    Use `--toolset auto` on `qa-11x`, `sre-ro` on `proxmox-rest` and `nginx-proxy-manager`, and `noc-l1` / `secops-audit` on `mikrotik-rest` to expose only the tools relevant to your active task instead of loading all `135` tools at once. For `hostgrid-mcp` (`GPL-3.0-only`), prefer a `viewer` JWT by default (or connect over HTTPS to `POST /api/v1/mcp`; see [HostGrid Security & MCP](../hostgrid/security-and-mcp.md)).

!!! info "Offline Direct-`node` Installs & Native Plugins"
    For zero-latency offline startup (without `npx` cache overhead), install packages into an isolated prefix (e.g., `npm --prefix "$HOME/.local/lib/qa-11x-ui" install --no-save @sinfallas/qa-11x-ui`) and point `"command": "node"` directly to `dist/server/index.js`. See [`qa-11x-ui` Installation & Multi-Agent Setup](../qa-11x/repos/qa-11x-ui.md#installation-methods-choose-one) for complete snippets across Antigravity (native plugin), VS Code, Claude Code/Desktop, Cursor, Windsurf, Codex CLI, Gemini CLI, OpenCode, Cline/Roo Code, and Zed.

---

## 5. AI Coding Agent Session Bootstrap (Zero-Guesswork Protocol)

When an AI agent opens any workspace in this ecosystem, execute this exact 4-step sequence:

1. **Discover Context Cheaply:** Read `AGENTS.md` (`<= 8 KB`) and `llms.txt` (`<= 4 KB`) first. For cross-project documentation, read [`https://docs-11x.tecnoconsultores.net/llms.txt`](https://docs-11x.tecnoconsultores.net/llms.txt) before fetching full pages.
2. **Detect Available Tooling:**
   - Git: run `mygit context --recent 5 --with-diff-stat --json` (set `MYGIT_READ_ONLY=1` in read-only subagents).
   - Code QA: call `inspect_project_config` and announce `[QA-11X | Tier: <tier> | Path: <DOCS_ONLY|MICRO_CHANGE|FULL_11X>]`.
   - Infra / Fleet: route exclusively to the owning MCP (`ops-11x`, `proxmox-rest`, `mikrotik-rest`, `nginx-proxy-manager`, or `hostgrid-mcp`) — never shell out to SSH or raw `docker run` in parallel subagents.
3. **Verify Before Mutating:** Query `inspect_ast_blast_radius` before editing code; run `dry_run=true` / `plan_*` tools before any infrastructure or fleet proposal.
4. **Respect Human Closure Gates:**
   - **Code (`QA-GIT-GATE-01`):** Certify in serialized Rule Zero Docker (`QA_MAX_CONCURRENT_CONTAINERS=1`), clean L1 caches, create a local Conventional Commit, and **stop** (never run `mygit up`/`push` or cloud deploys without explicit user approval).
   - **Infrastructure (`OPS-DEPLOY-GATE-01` & Safe Mode):** Emit signed verdicts, runbooks, or single-use Safe Mode proposals; never bypass double/triple locks.

---

## 6. Published Sibling Ground-Truth Laboratories (`32` Scenarios)

Alongside [`qa-11x-lab`](../qa-11x/repos/qa-11x-lab.md), the ecosystem ships **5 standalone Rule Zero Ground-Truth laboratories** (1:1 parity with `qa-11x-lab`: `--network none --read-only --cap-drop=ALL`, `:ro` upstream mount, zero `/var/run/docker.sock`, Dual-UX `--json <= 2 KB`, zero ANSI, Zero-Footprint):

| Laboratory Repository | Verified Upstream Target | Scenarios (`run-lab.sh --json all`) |
| :--- | :--- | :---: |
| [`tecno-consultores/mcp-proxmox-lab`](https://github.com/tecno-consultores/mcp-proxmox-lab) | `mcp-proxmox-rest` | **`6/6` PASS** |
| [`tecno-consultores/mcp-mikrotik-lab`](https://github.com/tecno-consultores/mcp-mikrotik-lab) | `mcp-mikrotik-rest` | **`7/7` PASS** |
| [`tecno-consultores/ops-11x-lab`](https://github.com/tecno-consultores/ops-11x-lab) | `ops-11x` | **`6/6` PASS** |
| [`tecno-consultores/hostgrid-lab`](https://github.com/tecno-consultores/hostgrid-lab) | `HostGrid` | **`7/7` PASS** |
| [`sinfallas/mygit-lab`](https://github.com/sinfallas/mygit-lab) | `mygit` | **`6/6` PASS** |
| [`tecno-consultores/myapt-lab`](https://github.com/tecno-consultores/myapt-lab) | `myapt` | **`QA-LAB-11X-STD` (Groups `A–F`)** |

Next: [QA-11X 9 Satellites (Plain-Language & Ownership Guide)](../qa-11x/repos/qa-11x-ecosystem.md) · [Ops-11X Pieces & Ownership Guide](../ops-11x/index.md) · [HostGrid Day-2 Linux Fleet](../hostgrid/index.md) · [Nginx Proxy Manager MCP (39)](../nginx-proxy-manager-mcp/index.md) · [Decoupled QA↔Ops Architecture](index.md) · [Frozen Contracts](contracts.md) · [MCP Catalog (`135` Tools)](../mcp/index.md) · [AI Agent Playbook](../mcp/agent-playbook.md).

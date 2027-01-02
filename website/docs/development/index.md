# Development, Control Planes & Multi-Repo Governance

This **Development** section is intentionally separated from end-user product documentation (**QA-11X** and **Ops-11X**, including HostGrid, Fleet MCPs, `mygit`, and `myapt`). Use these guides when contributing code, running offline verification laboratories, coordinating multi-repository waves, publishing sovereign releases, or maintaining `docs-11x` itself.

!!! info "Usage Documentation vs. Development Documentation"
    - **Operating or integrating a 11X tool?** Start with [Ecosystem Map & Easy Install](../integration/ecosystem-map-and-setup.md) or the owning product section.
    - **Developing, testing, auditing, or releasing 11X repositories?** Stay in this **Development** section:
        1. [Control Planes & Multi-Repo Governance](index.md) *(this page)*
        2. [Development Lifecycle, SDD/EARS & Git Sovereignty](workflow-and-sdd.md)
        3. [Ground-Truth, Trimodal & Live Laboratories](laboratories.md)
        4. [Pre-Release Guards & Sovereign Publishing](releases-and-publishing.md)
        5. [Maintaining `docs-11x` & Evergreen Policy](docs-11x-maintenance.md)

---

## 1. Two Global Control Planes (Zero Runtime Code)

The 11X Family coordinates multi-repository evolution through **two dedicated documentation-only Control Plane repositories** — one for the QA-11X suite and one for the Ops-11X sovereign infrastructure & tooling family:

| Control Plane | Scope | Managed Repositories | Permanent Guards | Key Artifacts |
| :--- | :--- | :---: | :---: | :--- |
| **[`tecno-consultores/qa-11x-ecosystem`](https://github.com/tecno-consultores/qa-11x-ecosystem)** (`MIT`) | QA-11X verification engine, satellites, benchmarks, compliance & UI | **`10` repos** | `R1–R6` (`11` shared contracts) | `ROADMAP.{md,es.md}`, `CONTRACTS.{md,es.md}`, `CHANGELOG.{md,es.md}`, cross-repo EARS specs, `AGENTS.md`, `tests/lab/` |
| **[`tecno-consultores/ops-11x-ecosystem`](https://github.com/tecno-consultores/ops-11x-ecosystem)** (`MIT`) | Ops-11X engine, HostGrid, standalone Fleet MCPs, `mygit`, `myapt`, `8` Ground-Truth labs & portal | **`17` repos** (`15` `tecno-consultores/*` + `2` governed `sinfallas/*`) | `G1–G5` + `LIC-ISO` (`scripts/pre_release_guard.py`, `7` shared contracts) | `ROADMAP.{md,es.md}`, `CONTRACTS.{md,es.md}`, `CHANGELOG.{md,es.md}`, `architecture/ops-11x-ecosystem.calm.json` (`8/8/5`), chained offline federation E2E, cross-repo EARS specs, `AGENTS.md`, `tests/lab/` |

### Strict Control-Plane Anti-Bloat Vetoes

- **Zero runtime product code:** Application engines, MCP adapters, UIs, and harnesses live exclusively in their owning repositories.
- **Zero end-user manuals or marketing pages:** Deep technical documentation lives centrally in `tecno-consultores/docs-11x`; product showcases live in `qa-11x-website` and `ops-11x-website`.
- **Zero duplicated per-repo task lists:** Control planes track only acyclic ecosystem waves, cross-repo dependencies, frozen contracts, and suite-level milestones; granular task checklists remain inside each repository's own `ROADMAP.{md,es.md}`.
- **Multi-Root Workspace Attachment:** Keep `qa-11x-ecosystem` and/or `ops-11x-ecosystem` attached in your IDE multi-root workspace so fresh AI coding sessions load their `AGENTS.md`, `ROADMAP.md`, and `CONTRACTS.md` automatically.

---

## 2. Official 17-Repository `ops-11x-ecosystem` Inventory

Complementing the [`10`-repository `qa-11x-ecosystem` inventory](../qa-11x/repos/qa-11x-ecosystem.md), `ops-11x-ecosystem` governs the following `17` live repositories across three isolated SPDX license zones:

| Role | Repository | License (SPDX) | Distribution Channel(s) |
| :--- | :--- | :---: | :--- |
| **Control Plane** | [`tecno-consultores/ops-11x-ecosystem`](https://github.com/tecno-consultores/ops-11x-ecosystem) | `MIT` | Git (`DOCS_ONLY` governance, `scripts/pre_release_guard.py`, chained federation E2E) |
| **Core Engine** | [`tecno-consultores/ops-11x`](https://github.com/tecno-consultores/ops-11x) | `MIT` | PyPI (`ops-11x`), npmjs (`@sinfallas/mcp-ops-11x`) + MCP Registry, Docker Hub multi-arch (`sinfallas/base-ops-11x`), Launchpad PPA |
| **Day-2 Fleet CP** | [`tecno-consultores/HostGrid`](https://github.com/tecno-consultores/HostGrid) | **`GPL-3.0-only`** | GitHub Releases (static Go binaries, CycloneDX 1.5 SBOM, `SHA256SUMS`), Launchpad PPA `.deb` (`ppa:sinfallas/stuff`: `hostgrid-agent`, `hostgrid-relay`), Docker Hub multi-arch (`sinfallas/hostgrid-{server,web,relay}`) |
| **Hypervisor MCP** | [`tecno-consultores/mcp-proxmox-rest`](https://github.com/tecno-consultores/mcp-proxmox-rest) | `MIT` | npmjs (`@sinfallas/mcp-proxmox-rest`) + Official MCP Registry (`30` tools) |
| **Network MCP** | [`tecno-consultores/mcp-mikrotik-rest`](https://github.com/tecno-consultores/mcp-mikrotik-rest) | `MIT` | npmjs (`@sinfallas/mcp-mikrotik-rest`) + Official MCP Registry (`30` tools) |
| **Edge Proxy MCP** | [`tecno-consultores/mcp-nginx-proxy-manager`](https://github.com/tecno-consultores/mcp-nginx-proxy-manager) | `MIT` | npmjs (`@sinfallas/mcp-nginx-proxy-manager`) + Official MCP Registry (`40` tools) |
| **Container Registry MCP** | [`tecno-consultores/mcp-dockerhub-rest`](https://github.com/tecno-consultores/mcp-dockerhub-rest) | `MIT` | npmjs (`@sinfallas/mcp-dockerhub-rest`) + Official MCP Registry (`37` tools) |
| **GitOps Peer** | [`sinfallas/mygit`](https://github.com/sinfallas/mygit) | **`GPL-2.0-only`** | PyPI (`mygit-cli`), GitHub Releases, Launchpad PPA (`ppa:sinfallas/stuff`) |
| **Parallel APT CLI** | [`tecno-consultores/myapt`](https://github.com/tecno-consultores/myapt) | `MIT` | Launchpad PPA `.deb`-only (`ppa:sinfallas/stuff`, `Architecture: all`, Guard `G5`) |
| **Ground-Truth Lab** | [`tecno-consultores/ops-11x-lab`](https://github.com/tecno-consultores/ops-11x-lab) | `MIT` | Local Git clone + Rule Zero Docker (`8` scenarios) |
| **Ground-Truth Lab** | [`tecno-consultores/hostgrid-lab`](https://github.com/tecno-consultores/hostgrid-lab) | **`GPL-3.0-only`** | Local Git clone + Rule Zero Docker (`7` scenarios) |
| **Ground-Truth Lab** | [`tecno-consultores/mcp-proxmox-lab`](https://github.com/tecno-consultores/mcp-proxmox-lab) | `MIT` | Local Git clone + Rule Zero Docker (`9` offline scenarios + opt-in `live`) |
| **Ground-Truth Lab** | [`tecno-consultores/mcp-mikrotik-lab`](https://github.com/tecno-consultores/mcp-mikrotik-lab) | `MIT` | Local Git clone + Rule Zero Docker (`8` scenarios) |
| **Ground-Truth Lab** | [`tecno-consultores/mcp-nginx-proxy-manager-lab`](https://github.com/tecno-consultores/mcp-nginx-proxy-manager-lab) | `MIT` | Local Git clone + Rule Zero Docker (`6` scenarios, `QA-LAB-11X-STD`) |
| **Ground-Truth Lab** | [`tecno-consultores/mcp-dockerhub-lab`](https://github.com/tecno-consultores/mcp-dockerhub-lab) | `MIT` | Local Git clone + Rule Zero Docker (`7` scenarios, `QA-LAB-11X-STD`) |
| **Ground-Truth Lab** | [`sinfallas/mygit-lab`](https://github.com/sinfallas/mygit-lab) | **`GPL-2.0-only`** | Local Git clone + Rule Zero Docker (`6` scenarios) |
| **Ground-Truth Lab** | [`tecno-consultores/myapt-lab`](https://github.com/tecno-consultores/myapt-lab) | `MIT` | Local Git clone + Rule Zero Docker (`QA-LAB-11X-STD`, Groups `A–F`) |
| **Public Portal** | [`tecno-consultores/ops-11x-website`](https://github.com/tecno-consultores/ops-11x-website) | `MIT` | Cloudflare Pages (`https://ops-11x.tecnoconsultores.net/`) |

*(All `8/8` Ops/CLI Ground-Truth Labs pass offline across `85/85` verified scenarios.)*

---

## 3. License Isolation & Acyclic Wave Execution

### Strict SPDX License Isolation (`MIT` ↔ `GPL-3.0-only` ↔ `GPL-2.0-only`)

- **`MIT` Zone:** All `10` `QA-11X` repos, `docs-11x`, `ops-11x-ecosystem`, `ops-11x`, `ops-11x-lab`, `ops-11x-website`, `mcp-dockerhub-rest`, `mcp-dockerhub-lab`, `mcp-proxmox-rest`, `mcp-proxmox-lab`, `mcp-mikrotik-rest`, `mcp-mikrotik-lab`, `mcp-nginx-proxy-manager`, `mcp-nginx-proxy-manager-lab`, `myapt`, and `myapt-lab`.
- **`GPL-3.0-only` Zone:** `HostGrid` and `hostgrid-lab`. Exchanges data with `MIT` repositories strictly via local `0600` JSON/SARIF artifacts (Proxmox Federation Bundle v1 and `SEC-06`-redacted SARIF 2.1.0) — **zero shared libraries or vendored code**.
- **`GPL-2.0-only` Zone:** `mygit` and `mygit-lab`. Invoked strictly as an external CLI binary (`mygit --json`) — **zero Python code imports across license zones**.

### Acyclic Wave Discipline

Never begin a downstream consumer milestone before its upstream producer contract passes its exit gate and flips to **Frozen** in the owning control plane's `CONTRACTS.md`:

```text
Wave N Producer (contract + offline tests + Ground-Truth Lab PASS)
  -> Freeze schema/contract in CONTRACTS.md
  -> Wave N+1 Consumer(s) implement against frozen contract
  -> Cross-repo E2E verification (zero live credentials, zero runtime coupling)
  -> Graduate completed wave from ROADMAP.md into CHANGELOG.md
```

---

## 4. Non-Negotiable Engineering Vetoes

Every repository across both ecosystems enforces six invariants fail-closed:

1. **Rule Zero & Zero `docker.sock`:** Every build, linter, test suite, and laboratory runs inside pinned `@sha256:<DIGEST>` non-root ephemeral Docker containers serialized `1` container at a time (`QA_MAX_CONCURRENT_CONTAINERS=1`, `--rm --restart=no --cap-drop=ALL --network none` offline).
2. **Local Sovereignty (`QA-GIT-GATE-01`):** AI agents and scripts always stop at a certified local `git commit`; GitHub Actions is verification-only (`permissions: contents: read`); pushes, registry publishes, Launchpad `.deb` uploads, and Cloudflare deploys require explicit human execution.
3. **Zero Autonomous Live Mutation (`OPS-DEPLOY-GATE-01`):** Neither coding agents nor MCP servers run live SSH deploys, `tofu apply`, unapproved patching, or destructive remote writes without human Safe Mode / Maker-Checker gates.
4. **Zero Cleartext Secrets (`SEC-06` / `SEC-10`):** Zero secrets in Git, logs, SARIF exports, or public docs; live local `.env*` files enforce `chmod 0600` and are masked with `/dev/null` inside containers.
5. **Dual-UX & AI Token Economy (`QA-CLI-DUAL-UX-01` / `QA-AI-TOKEN-ECON-01`):** Every CLI and lab harness exposes `--help` + ANSI-free minified `--json` (`PASS <= 2 KB`, `FAIL <= 8 KB`), root `llms.txt <= 4 KB`, and `AGENTS.md <= 8 KB`.
6. **1:1 Bilingual Parity & Single-Writer Technical Docs:** Human repository docs maintain EN (`*.md`) + ES (`*.es.md`) parity; centralized portal updates enter `docs-11x` strictly via its single-writer workflow ([Maintaining `docs-11x`](docs-11x-maintenance.md)).

Next: [Development Lifecycle, SDD/EARS & Git Sovereignty](workflow-and-sdd.md) · [Ground-Truth, Trimodal & Live Laboratories](laboratories.md).

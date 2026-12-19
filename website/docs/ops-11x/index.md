# Ops-11X Overview & 5 Constitutional Laws

- **Repository:** [`tecno-consultores/ops-11x`](https://github.com/tecno-consultores/ops-11x) · **Product Portal:** [ops-11x.tecnoconsultores.net](https://ops-11x.tecnoconsultores.net/)
- **Version:** `v1.0.2` (`contracts/v1.0.0-freeze.json` frozen) · **Tier:** `enterprise` · **License:** MIT

---

## Sovereign Infrastructure & Secure Delivery

**Ops-11X** is the independent sibling product to **QA-11X**: while `qa-11x` governs **what** is delivered (offline verification, zero production credentials), `ops-11x` governs **where and how** systems are provisioned, hardened, deployed, backed up, observed, and rolled back across self-hosted GitLab, Ubuntu LTS / Debian Stable, Proxmox VE, AWS, and Azure. It operates 100% standalone or connects to `qa-11x` strictly via frozen JSON/SARIF contracts (`0` code coupling).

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

- **`engine/`:** Pure Python 3.15 stdlib (`dependencies = []`, `28` modules, `32` built-in rules, `CC <= 5`, `mypy --strict`, `>= 95%` branch coverage, `mutmut MSI >= 80%`).
- **`mcp-server/`:** [`@sinfallas/mcp-ops-11x`](https://www.npmjs.com/package/@sinfallas/mcp-ops-11x) `v1.0.2` live on npmjs (`npx -y @sinfallas/mcp-ops-11x --stdio`, `8/8` frozen tools, `tools/list <= 5 KB`, `OPS11X_WORKSPACE_ROOTS`, `confirm_local_write`).
- **`blueprints/`:** Ansible/Semaphore (`11` roles), hardened prod Compose, `observability-lite` (`928 MiB`), GitLab CD (`7` templates), OpenTofu (`5` modules + `3` OPA policies), Layer 2 K8s Helm (`restricted`) + ArgoCD/Flux, and Sovereign AI Gateway (`Ollama` + `Bifrost`).
- **`packaging/deb-payloads/`:** Verified manual Launchpad.net `.deb` payloads published live on [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) (`ops-11x-target-host` + `ops-11x-runner-host` for Ubuntu `24.04`/`26.04` LTS).

Next: [Quick Start & CLI](quickstart.md) · [Sovereign Blueprints](blueprints.md) · [Ops-11X MCP Tools (8)](../mcp/ops-11x-tools.md).

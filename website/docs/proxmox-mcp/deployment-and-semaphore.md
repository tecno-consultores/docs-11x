# Deployment, Semaphore REST & SARIF 2.1.0

`@sinfallas/mcp-proxmox-rest` ships production-hardened container artifacts, multi-mode HTTP authentication, opt-in Semaphore REST orchestration, `0600` compliance exports, and a `9`-subcommand CLI.

---

## 1. Hardened Non-Root Docker & Compose Deployment

The production [`Dockerfile`](https://github.com/tecno-consultores/mcp-proxmox-rest/blob/main/Dockerfile) and [`docker-compose.yml`](https://github.com/tecno-consultores/mcp-proxmox-rest/blob/main/docker-compose.yml) enforce strict container hardening (Trivy `0` HIGH/CRITICAL):

- Multi-stage build pinned by immutable `@sha256` digest, executing strictly as **non-root UID `10001:10001`**.
- `read_only: true`, `cap_drop: [ALL]`, `no-new-privileges:true`, `/tmp` mounted `noexec,nosuid` (`64m`), `mem_limit: 256m`, `pids_limit: 128`.
- Loopback-bound port `127.0.0.1:8787:8787` and read-only `:ro` bind mount for `0600` `/config/proxmox.yaml`.
- Safe defaults baked in: `PROXMOX_ALLOW_WRITES=false`, `PROXMOX_TOOLSET_PROFILE=sre-ro`, `PROXMOX_APPROVAL_MODE=code-only`.

---

## 2. Stateless Streamable HTTP & Authentication (`serve --http`)

Launching `mcp-proxmox-rest serve --http` **fails closed (exit code `6`)** unless at least one authentication mechanism is configured:

| Environment Variable | Mechanism | Security Invariant |
| :--- | :--- | :--- |
| `PROXMOX_HTTP_TOKEN` | Static bearer token | Minimum `32` characters, constant-time comparison (`timingSafeEqual`). |
| `PROXMOX_RBAC_TOKENS_FILE` | `0600` scoped RBAC YAML | Per-principal `role` (`viewer`, `secops`, `operator`, `admin`), `scopes`, and `toolset_profile`. |
| `PROXMOX_JWT_PUBLIC_KEY_FILE` | Local `ES256`/`RS256` PEM | Offline verification with `<= 30s` clock skew; no external JWKS call required. |

HTTP endpoints exposed:
- `POST /mcp` — Authenticated stateless Streamable HTTP JSON-RPC endpoint (`401` with RFC 9728 `WWW-Authenticate` header on missing/bad auth; `403` on disallowed `Host` or client CIDR; `413` on payloads `> 1 MiB`).
- `GET /healthz` — Lightweight JSON liveness probe.
- `GET /.well-known/oauth-protected-resource` — RFC 9728 OAuth protected resource metadata.

---

## 3. Opt-In Semaphore UI HTTPS REST Connector

Instead of storing SSH private keys or embedding `ansible-core` inside the MCP server, `@sinfallas/mcp-proxmox-rest` delegates host-level OS remediation to [`ansible-semaphore-compose`](https://github.com/tecno-consultores/ansible-semaphore-compose) over HTTPS REST:

```bash
SEMAPHORE_URL=https://semaphore.corp.local
SEMAPHORE_API_TOKEN=...
SEMAPHORE_PROJECT_ID=1
SEMAPHORE_ALLOWED_TEMPLATE_IDS=10,12
```

- `proxmox_semaphore_list_templates` returns **only** templates matching `SEMAPHORE_ALLOWED_TEMPLATE_IDS`.
- `proxmox_semaphore_run_template` rejects any non-allowlisted template ID fail-closed and **requires a prior `--check` (`dry_run: true`) `dry_run_task_id` receipt** before dispatching a live `apply` task.

---

## 4. Local `0600` SARIF 2.1.0 & Ops/HostGrid Federation Export

`proxmox_export_compliance_sarif` and CLI `mcp-proxmox-rest export-compliance --output-dir <dir>` emit:

- `<target>.sarif` (`0600`) + `<target>.sarif.sha256` (`0600`): **SARIF 2.1.0** with `partialFingerprints.primaryLocationLineHash`, 4 severities (`CRITICAL`..`LOW`), and recursive `SEC-06` secret redaction — ready for ingestion by [`qa-11x-hub`](../qa-11x/repos/qa-11x-hub.md) and [`ops-11x`](../ops-11x/index.md).
- `<target>.federation.json` (`0600`) + `.sha256` (`0600`): Ops/HostGrid Federation Bundle v1 correlating PVE hypervisor FQDN inventories with HostGrid Linux patching agents.

---

## 5. CLI Lifecycle (`9` Subcommands, `QA-CLI-TTY-01`)

Bare interactive TTY invocation prints concise help and exits `0` in `< 50 ms`; cleartext secret flags (`--token-secret`, `--password`, `--api-token`, `--secret`) fail closed with exit code `6`.

| Subcommand | Purpose |
| :--- | :--- |
| `serve [--stdio \| --http] [--host H] [--port P] [--check]` | Start live MCP server or validate config (`--check`). |
| `doctor` | Print JSON runtime health (`zero_ssh: true`, `zero_external_db: true`, Node version). |
| `init-inventory [--output path]` | Emit or write a `0600` split-credential `proxmox.yaml` template. |
| `install-skill [--dir path]` | Install the bundled `< 20 KB` `assets/SKILL.md` for AI agents. |
| `mcp-config` (`print-config`) | Output ready-to-paste `mcpServers` JSON snippet. |
| `export-compliance --output-dir <dir> [--target id]` | Write local `0600` SARIF 2.1.0 + Federation Bundle v1 with `.sha256`. |
| `completion [bash\|zsh\|fish]` | Emit shell completion script. |
| `upgrade` / `uninstall` | Print deterministic `pnpm` lifecycle instructions. |

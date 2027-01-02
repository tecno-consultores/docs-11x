# Proxmox MCP (`@sinfallas/mcp-proxmox-rest`)

- **Repository:** [`tecno-consultores/mcp-proxmox-rest`](https://github.com/tecno-consultores/mcp-proxmox-rest) · **Product Portal:** [ops-11x.tecnoconsultores.net/proxmox](https://ops-11x.tecnoconsultores.net/proxmox) · **npmjs:** [`@sinfallas/mcp-proxmox-rest`](https://www.npmjs.com/package/@sinfallas/mcp-proxmox-rest) · **Official MCP Registry:** [`io.github.tecno-consultores/mcp-proxmox-rest`](https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.tecno-consultores/mcp-proxmox-rest)

Zero-trust standalone Model Context Protocol (MCP) server and CLI lifecycle manager for **Proxmox VE 8.x/9.x** (`:8006`), **Proxmox Backup Server (PBS) 3.x/4.x** (`:8007`), and read-only **Proxmox Datacenter Manager (PDM)** (`kind: 'pdm'`, default HTTPS `:8443`, `PDMAPIToken`) fleets over native HTTPS REST APIs (`/api2/json`).

- **Zero SSH / Zero Telnet / Zero WinRM** — communicates exclusively over authenticated HTTPS REST (`TLS >= 1.2` + optional SHA-256 TOFU pinning).
- **Read-Only PDM 1.0 GA Multi-Cluster Federation (`kind: 'pdm'`):** Supports Proxmox Datacenter Manager 1.0 GA targets on `:8443` via `PDMAPIToken` (`pdmCollector.ts`) across `/api2/json/{remotes,resources,ceph,sdn}` and local task telemetry, prefixing federated nodes/storages/PBS datastores as `<remote>/<name>`, aggregating worst-case Ceph health, emitting HTTP `403` Auditor RBAC hints, permanently failing closed on `allow_writes: true` (`PERMISSION_DENIED`), emitting zero synthetic `+90d` certificate telemetry, and marking all `30` CIS directives `NOT_APPLICABLE`.
- **Zero External Database / Zero Embedded Ansible** — stateless process with `0600` YAML/JSON fleet inventory referencing secrets strictly via environment variables (`token_secret_env`) and a side-effect-free `src/index.ts` library surface (`PlanStore`, `SingleUseNonceStore`, `HttpSlidingWindowRateLimiter`, `createNdjsonAuditSink`, `RuntimeSecurityState`; CLI entry isolated in `src/cli.ts` + `src/cli/runner.ts`).
- **30 Intention-Oriented SRE Tools (`24` read-only/plan/export + `6` opt-in fail-closed Safe Mode mutations)** across **5 scoped toolset profiles**, including **Curated LXC & QEMU Guest Provisioning** (`proxmox_provision_guest` over official `/api2/json` REST API using `PVEAPIToken` with optional `export_manifest: true`, supporting official Ubuntu 26.04 templates/cloud images and curated LXC template cloning via `template_vmid` — replacing `bpg/proxmox` with zero `root@pam` tickets), **Guest Blueprints & Pre-Delete Tombstones** (`proxmox_export_guest_blueprint` emitting secret-free `proxmox_guest_manifest` v1 blueprints with replayable provisioning payloads, RFC 5737/3849 `sanitize_network`, agnostic PBS/vzdump `decommission_gate`, guest `drift_baseline` for `proxmox_diff_config`, and `PROXMOX_MANIFEST_DIR` `0700`/`0600` + `.sha256` `O_EXCL` persistence), **Official Proxmox VE & PBS REST API + Admin Guide Grounding** (`proxmox_search_docs`, `proxmox_get_doc_topic` with local PVE node `:8006` air-gap fallback), server-side `PlanStore` v3 (`128-bit` Base32 `26`-char codes, `(domain, principalId)` binding, `3`-attempt lockout, `proxmox:mutate` scope on `proxmox_plan_remediation`, post-gate `onApprovedConsume`), 3-level deterministic firewall rollback (cluster, node & guest, with unconditional `config_only_firewall` on guest `/firewall/` endpoints and refreshed post-mutation `digest` verification) plus proactive `config-only` (`GET .../feature?feature=snapshot`) fallback on `PUT .../config`, out-of-band approval (`code-only` on stateless HTTP; `elicitInput` on stateful `stdio`), multi-tenant OIDC JWKS auth with OWASP OSHP headers & Prometheus RED `/metrics`, and optional legacy Semaphore REST integration.

---

## 1. Ecosystem Positioning (Zero Overlap)

| Domain | Standalone Zero-Trust MCP | Control Plane / Heavy Executor |
| :--- | :--- | :--- |
| **Code & SDLC** | `@sinfallas/mcp-qa-11x` (`20` tools) | [`qa-11x-hub`](../qa-11x/repos/qa-11x-hub.md) |
| **IaC & Delivery Gates** | `@sinfallas/mcp-ops-11x` (`9` tools) | [`ops-11x`](../ops-11x/index.md) (cloud-only OpenTofu + native `.deb` + GitLab/GitHub CD) |
| **Network Fleet (MikroTik)** | [`@sinfallas/mcp-mikrotik-rest`](../mikrotik-mcp/index.md) (`30` tools, 0 SSH) | `RoSGrid` |
| **Virtualization Fleet (Proxmox)** | **`@sinfallas/mcp-proxmox-rest` (`30` tools, 0 SSH, curated LXC/VM provisioning & blueprints)** | **[`HostGrid`](../hostgrid/index.md) (Day-2 Linux fleet) + optional legacy Semaphore REST** |

---

## 2. Six Constitutional Laws & Security Architecture

Governed by **ADRs `0001..0009`** (covering OIDC JWKS, live capture parity, docs/NVD egress allowlist, 100% local Docker publishing, Safe Mode v2, curated critical-module Stryker + Compose E2E, and curated LXC/VM provisioning & LXC template cloning over REST; see [Governance, Security & Licenses](../integration/governance-security-and-licenses.md)), `@sinfallas/mcp-proxmox-rest` enforces six non-negotiable architectural invariants:

| Law | Non-Negotiable Invariant |
| :--- | :--- |
| **`PVE-ZERO-SSH-01`** | Communicates strictly over HTTPS REST APIs (PVE `:8006`, PBS `:8007`, PDM `:8443`, optional legacy Semaphore REST). Zero SSH clients, zero embedded `ansible-core`, zero external databases. |
| **`PVE-READONLY-DEFAULT-01`** | Server boots read-only (`PROXMOX_ALLOW_WRITES=false`). All 6 mutation tools remain inaccessible unless global opt-in, per-target `allow_writes: true`, and `proxmox:mutate` / `proxmox:semaphore` RBAC scope all match. |
| **`PVE-SAFEMODE-MUTATE-01`** | Every live mutation requires a server-side signed `plan_id` (`PlanStore` v3 with `proxmox:mutate` scope on `proxmox_plan_remediation`, `(domain, principalId)` binding, `3`-attempt lockout/invalidation, post-gate `onApprovedConsume`, server-side `plannedBody` hydration, and optional signed `verify_endpoint`/`verify_field`/`verify_expected`), out-of-band approval (`stderr` `128-bit` Base32 `26`-char grouped `4-4-4-4-4-4-2` code — sole mode on stateless HTTP — or MCP `elicitInput` on stateful `stdio`), blast-radius evaluation, authoritative protected-tag clearance (`prod`/`protected`/`quorum`/`pinned`), preserved pre-mutation snapshot (`preSnapshotId` — while 3-level cluster/node/guest `/firewall/` mutations use deterministic rollback with refreshed post-mutation `digest` checks, `{ delete: "k1,k2" }` capture, and unconditional `snapshot_mode: "config_only_firewall"` on guest `/firewall/` endpoints (`PUT .../firewall/options`, `POST .../firewall/rules`, `PUT .../firewall/rules/{pos}` without `moveto`) without invoking VM/LXC disk snapshots even on ZFS/Ceph/LVM-thin, and `PUT .../config` uses proactive `GET .../feature?feature=snapshot` + `cfg_*` `config-only` fallback on snapshot-unsupported storage), post-fix verification probe, and non-destructive indeterminate-UPID handling (`UPID_TIMEOUT` and transient `UPID_POLL_ERROR` both return `applied: 'unknown'` without destructive rollback). |
| **`PVE-ZERO-CLEARTEXT-SECRETS-01`** | Fleet inventory (`0600`) stores only environment variable names (`token_secret_env`), never cleartext secrets. All outputs pass through recursive redaction (`SEC-06`). |
| **`PVE-IAC-DRIFT-AWARE-01`** | Curated on-prem guest provisioning runs natively via `proxmox_provision_guest` over official `/api2/json` (`100%` `PVEAPIToken`, zero `bpg/proxmox`, zero custom Golden Templates); workloads carrying legacy OpenTofu/Terraform metadata tags (`managed-by:opentofu`, `terraform`, `iac`) still trigger explicit drift warnings before direct API mutation. |
| **`PVE-TOKEN-ECONOMY-01`** | Compact tool surface (`30` tools), `5` scoped toolset profiles (`PROXMOX_TOOLSET_PROFILE`), strict pagination (`limit <= 100`), dual `content` + `structuredContent` validated by Zod `outputSchema`, and zero raw 1:1 REST bloat. |

### Runtime Enforcement Details

1. **Split-Credential `0600` Inventory & Hardened `fileGuard.ts` (`O_NOFOLLOW`):** `PROXMOX_INVENTORY_FILE` enforces POSIX `0600` permissions via atomic `O_RDONLY | O_NOFOLLOW` + `fstatSync` (`fileGuard.ts` with `10 MiB` file cap, UID ownership + `dev`/`ino` TOCTOU verification, and safe handling of legitimate `..`-prefixed filenames inside confined directories), rejects symlinks and cleartext secret fields (`token_secret`, `password`, `api_token`) fail-closed with exit code `6`, resolves secrets exclusively from `process.env[token_secret_env]`, and enforces mandatory `PROXMOX_BASELINE_DIR` confinement for drift diffs.
2. **HTTPS-Only, 128-Bit IPv6 SSRF Allowlist, Private CA & Native CN/SAN / TLS 1.3 TOFU:** Rejects plaintext `http://`, embedded userinfo, control characters, IPv6 site-local `fec0::/10`, and targets outside `PROXMOX_ALLOWED_CIDRS` using DNS-pinned `undici` connectors and canonical 128-bit IPv6/IPv4 SSRF matching (`ipv6Canonical.ts`, preserving explicit `:443` and clean `client.close()`); supports optional corporate private CA trust via per-target `tls_ca_file` (`0600`) and `SEMAPHORE_TLS_CA_FILE`; unpinned targets omit custom `checkServerIdentity` to restore native Node.js TLS CN/SAN hostname validation (`CWE-297` closed), while pinned targets (`tls_fingerprint_sha256`) enforce `minVersion: 'TLSv1.2'`, `rejectUnauthorized: true`, and real `undici` `buildConnector` 64-hex SHA-256 TOFU pinning with `maxCachedSessions: 0` so TLS 1.3 session-ticket resumption never clears `socket.getPeerCertificate()`.
3. **Per-Target 3-Phase Circuit Breaker:** Isolates failing PVE/PBS nodes (`CLOSED -> OPEN -> HALF_OPEN`) via `TargetClientPool` — tripping strictly on network errors, timeouts, and HTTP `5xx` (never `4xx`), allowing at most one concurrent probe in `HALF_OPEN`, and reporting `CIRCUIT_OPEN` explicitly as `FAIL_CLOSED` in CIS audits.
4. **Recursive Secret Redaction (`SEC-06`):** Linear O(N) redactor scrubbing **`41` sensitive key substrings + exact key `token` + string patterns** including `PVEAPIToken`, `PBSAPIToken`, `PDMAPIToken`, quoted JSON/KV secrets (`"password":"..."`, `api_key="..."`), URL userinfo (`://user:pass@`), `PBSAuthCookie`/`PDMAuthCookie`, bare JWTs `eyJ...`, `x-auth-token`, `ticket`, expanded query parameters (`token`, `ticket`, `api_key`, `apikey`, `secret`, `password`, `access_token`, `auth`), `Bearer`, cookies, and complete or truncated `-----BEGIN ... PRIVATE KEY-----` blocks — redacting error response bodies **before** slicing to `200` chars and preserving shared non-circular DAG objects without false `"[CIRCULAR]"` replacements.
5. **Read-Only Default (`PROXMOX_ALLOW_WRITES=false`) & Uniform Triple-Lock:** Mutations require an explicit triple-lock (global flag + per-target `allow_writes: true` + RBAC scope) enforced uniformly across both Streamable HTTP and stdio (`PROXMOX_STDIO_SCOPES`, default `proxmox:read,proxmox:audit`).
6. **Hardened Docs Grounding & Air-Gap Support:** Zero-`eval` linear O(N) bracket-balanced JSON extraction (`docsSchemaParser`, `MAX_SCHEMA_DEPTH = 32`, clean `<header>`/`&amp;` handling) for official PVE (`486` paths / `716` methods) and PBS (`255` paths / `374` methods) `apidoc.js` schemas plus curated Admin Guide chapters under strict HTTPS `:443` DNS/SSRF validation, `24h` positive cache / `5m` negative cooldown with in-flight coalescing, local PVE node `:8006/pve-docs/api-viewer/apidoc.js` air-gap fallback (`source: 'local_node'`), and `PROXMOX_OFFLINE=true` fail-closed enforcement.

---

## 3. Quick Start (Read-Only Homelab or Enterprise)

=== "Docker Compose (Streamable HTTP)"

    ```bash
    git clone https://github.com/tecno-consultores/mcp-proxmox-rest.git
    cd mcp-proxmox-rest
    cp .env.example .env && chmod 0600 .env
    # Set PVE_PROD_01_SECRET, PBS_MAIN_SECRET, and PROXMOX_HTTP_TOKEN (>= 32 chars)
    mkdir -p config
    docker compose run --rm mcp-proxmox-rest init-inventory > config/proxmox.yaml
    chmod 0600 config/proxmox.yaml
    # Mounts ${PROXMOX_CONFIG_HOST_DIR:-./config}:/config:ro and optional ${PROXMOX_ENV_FILE:-.env}
    # Defaults to UID:GID 10001:10001; pass host UID/GID to read local 0600 config without chown
    PROXMOX_UID=$(id -u) PROXMOX_GID=$(id -g) docker compose up -d --build
    ```

=== "MCP Client (`stdio`)"

    ```json
    {
      "mcpServers": {
        "proxmox-rest": {
          "command": "npx",
          "args": ["-y", "@sinfallas/mcp-proxmox-rest", "serve", "--stdio"],
          "env": {
            "PROXMOX_INVENTORY_FILE": "$HOME/.config/mcp-proxmox-rest/proxmox.yaml",
            "PROXMOX_TOOLSET_PROFILE": "sre-ro",
            "PROXMOX_ALLOW_WRITES": "false"
          }
        }
      }
    }
    ```

!!! warning "Strict Fail-Closed Defaults & Migration Checklist"
    Operators upgrading existing deployments should verify eight fail-closed defaults: (1) stateless `serve --http` permits **`PROXMOX_APPROVAL_MODE=code-only` exclusively** (`auto` and `elicitation-required` exit with `EXIT_CONFIG = 2`) and enforces fail-closed `Origin` validation (`403 FORBIDDEN_ORIGIN`) against `PROXMOX_HTTP_ALLOWED_HOSTS` / `PROXMOX_HTTP_PUBLIC_ORIGIN`; (2) `proxmox_plan_remediation` now requires **`proxmox:mutate`** scope (`PlanStore` v3 `26`-char Base32 code, `(domain, principalId)` binding, `3`-attempt lockout); (3) `proxmox_semaphore_run_template` `mode="apply"` requires explicit `target_id` with `allow_writes: true`; (4) `proxmox_diff_config` requires `PROXMOX_BASELINE_DIR` and `PROXMOX_EXPORT_DIR` defaults to `$XDG_STATE_HOME/mcp-proxmox-rest/exports`; (5) invalid env booleans/ports/timeouts/IDs fail closed with `EXIT_CONFIG = 2`; (6) JWT resolves `sub` first with numeric `iat` and strict `typ` allowlist; (7) Docker Compose mounts `${PROXMOX_CONFIG_HOST_DIR:-./config}:/config:ro` on `node:24-slim@sha256:<DIGEST>` with loopback-only `/healthz` exemption; and (8) `src/index.ts` is strictly side-effect-free on import (`src/cli.ts` / `src/cli/runner.ts` own CLI execution).

Verify runtime readiness and generate a `0600` inventory without blocking (`npx -y @sinfallas/mcp-proxmox-rest` works both bare in non-TTY auto-stdio mode and with explicit `serve --stdio` declared in `server.json` `packageArguments`, with symlink-safe `fs.realpathSync` entrypoint detection):

```bash
mcp-proxmox-rest init-inventory --output ~/.config/mcp-proxmox-rest/proxmox.yaml
mcp-proxmox-rest doctor --live
mcp-proxmox-rest serve --stdio --check
```

---

## Explore Proxmox MCP Documentation

- [Tools, Profiles & Safe Mode](tools-and-profiles.md) — Complete `30`-tool catalog (including `proxmox_export_guest_blueprint`, `proxmox_provision_guest`, `proxmox_search_docs` & `proxmox_get_doc_topic`), `5` profiles, triple-lock write gate, and bounded UPID polling.
- [CIS Audit, CVEs, Drift & VMware Migration](cis-cve-and-migration.md) — `30` PVE+PBS hardening directives, offline/NVD CVE matching, Ed25519 drift, blast radius, and VMware→Proxmox readiness.
- [Deployment, Guest Provisioning & SARIF 2.1.0](deployment-and-semaphore.md) — UID `10001` container hardening, JWT/OIDC HTTP auth with OWASP OSHP headers, direct `proxmox_provision_guest` + `proxmox_export_guest_blueprint` + SSH `myapt`/`.deb` workflow (Semaphore demoted to optional legacy connector), compliance exports, `9` CLI subcommands (`doctor --live` + `docs_reachable`), QA-11X Enterprise certification, and `mcp-proxmox-lab` (`9/9`).

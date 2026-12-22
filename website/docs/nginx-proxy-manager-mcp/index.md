# Nginx Proxy Manager MCP (`@sinfallas/mcp-nginx-proxy-manager`)

- **Repository:** [`tecno-consultores/mcp-nginx-proxy-manager`](https://github.com/tecno-consultores/mcp-nginx-proxy-manager) (`main @ ce6c4d2`, tag [`v1.0.0`](https://github.com/tecno-consultores/mcp-nginx-proxy-manager/releases/tag/v1.0.0)) · **npmjs:** [`@sinfallas/mcp-nginx-proxy-manager@1.0.0`](https://www.npmjs.com/package/@sinfallas/mcp-nginx-proxy-manager) (`Node >= 20.19.0`, MIT)
- **Official MCP Registry:** [`io.github.tecno-consultores/mcp-nginx-proxy-manager`](https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.tecno-consultores/mcp-nginx-proxy-manager) · **Tier:** `enterprise` · **License:** **MIT**

Zero-trust standalone Model Context Protocol (MCP) server and 9-subcommand CLI lifecycle manager for **Nginx Proxy Manager (`v2.11–v2.17+`)** fleets over the native REST API (`/api`) — read-only by default, multi-instance fleet support, official `nginxproxymanager.com` documentation grounding, layered `S1`–`S8` anti-self-lockout guardrails, Hybrid Safe Mode, and hardened Stateless Streamable HTTP.

---

## 1. Positioning Inside the Ops-11X Family (Zero Overlap)

Nested inside **Ops-11X** alongside [`HostGrid`](../hostgrid/index.md), `@sinfallas/mcp-nginx-proxy-manager` is the dedicated **edge reverse-proxy & TLS fleet** architectural sibling of [`@sinfallas/mcp-proxmox-rest`](../proxmox-mcp/index.md) and [`@sinfallas/mcp-mikrotik-rest`](../mikrotik-mcp/index.md):

| Operational Domain | Standalone Zero-Trust MCP | Control Plane / Heavy Executor |
| :--- | :--- | :--- |
| **IaC & Delivery Gates** | [`@sinfallas/mcp-ops-11x`](../mcp/ops-11x-tools.md) (`8` tools) | [`ops-11x`](../ops-11x/index.md) (`opentofu` + `ansible-semaphore-compose`) |
| **Day-2 Linux Fleet** | [`hostgrid-mcp`](../hostgrid/security-and-mcp.md) (`10` tools, `GPL-3.0-only`) | [`HostGrid`](../hostgrid/index.md) (`v0.3.0`) |
| **Edge Reverse Proxy & TLS** | **`@sinfallas/mcp-nginx-proxy-manager` (`39` tools, `0` SSH)** | **Nginx Proxy Manager fleet (`/api`, `v2.11–v2.17+`)** |
| **Virtualization Fleet (Proxmox)** | [`@sinfallas/mcp-proxmox-rest`](../proxmox-mcp/index.md) (`28` tools, `0` SSH) | `ansible-semaphore-compose` + [`HostGrid`](../hostgrid/index.md) |
| **Network Fleet (MikroTik)** | [`@sinfallas/mcp-mikrotik-rest`](../mikrotik-mcp/index.md) (`29` tools, `0` SSH) | `RoSGrid` |

---

## 2. Architecture & FINOS CALM Trust Boundaries

`@sinfallas/mcp-nginx-proxy-manager` communicates exclusively over the native Nginx Proxy Manager REST API (`/api`) — **zero SSH, zero direct SQLite/MySQL access, and zero host Nginx binary invocation**. Its declarative FINOS CALM 1.2 model (`architecture/mcp-nginx-proxy-manager.calm.json`) enforces **`6` nodes, `5` relationships, and `3` controls**:

- **Adaptive Multi-Instance REST Client (`v2.11–v2.17+`):**
  - Supports both **`http://`** and **`https://`** admin endpoints without protocol restrictions; when HTTPS is used, enforces strict TLS certificate validation with optional custom CA (`NPM_TLS_CA_FILE`) or 64-hex SHA-256 TOFU pinning (`NPM_TLS_FINGERPRINT_SHA256`).
  - Accepts single-instance environment variables (`NPM_URL`, `NPM_EMAIL`, `NPM_PASSWORD`) or a `chmod 0600` YAML/JSON split-credential (`*_env`) multi-instance fleet inventory (`NPM_INVENTORY_FILE`).
  - **Authentication & Resilience:** Single-flight JWT login and automatic refresh, optional **RFC 6238 TOTP 2FA** (`node:crypto`, zero extra dependencies), **Cloudflare Access Service Tokens**, per-instance **circuit breakers**, and a serialized per-resource **`PUT` merge mutex** to prevent lost updates.
  - **Version Auto-Detection:** Automatically adapts Let's Encrypt payloads between `< 2.13` and `>= 2.13` schemas, and switches from bounded local `log_dir` streaming (`500` lines / `50 MiB`, anti-symlink) to native `>= 2.17` REST logs (`/api/logs/sources` and `/api/logs/tail`).
- **Fail-Closed Redaction (`SEC-06` / `SEC-10`):** Recursively strips private keys, DNS-01 provider credentials, passwords, TOTP seeds, backup codes, and JWTs before any MCP envelope or SARIF export leaves the process.
- **Air-Gap Ready (`NPM_OFFLINE=true`):** Disables external `nginxproxymanager.com` and NIST NVD v2.0 requests cleanly, falling back to the curated offline docs index, pinned `v2.17.1` OpenAPI snapshot (`70` operations), and offline CVE advisories.

---

## 3. QA-11X Enterprise Certification Evidence (`v1.0.0` GA)

| Verification Gate | Verified Evidence (`main @ ce6c4d2`) |
| :--- | :--- |
| **Unit, Security & Protocol Suites** | `15/15` test files (`55/55` tests) over Vitest + real MCP SDK `InMemoryTransport` |
| **Coverage (`perFile: true`)** | **`99.59%`** lines · **`97.39%`** branches · **`99.63%`** functions (`>= 95%` on every file) |
| **Stryker Mutation Testing** | **`91.10%` MSI** (`706/775` killed/timed-out) across `10` security-critical modules (`fileGuard` `100%`, `outputEnvelope` `100%`, `totp` `97.14%`, `safeMode` `95.15%`) |
| **Static Security & Supply Chain** | `0` STIG/OWASP findings (`78` files), `0` HIGH/CRITICAL Trivy (secrets/IaC/CVE) & `pnpm audit` |
| **Architecture & Live E2E** | FINOS CALM valid (`6` nodes, `5` rels, `3` controls), live ephemeral Docker `jc21/nginx-proxy-manager` `v2.17.1` E2E PASS (`scripts/test-live-npm-docker.sh`), isolated `.tgz` `--prod` tarball smoke PASS |

---

## 4. Documentation Map

- [Tools, Profiles & Safe Mode](tools-and-profiles.md) — Complete catalog of all `39` tools across `4` scoped profiles (`sre-ro`, `proxy-ops`, `tls-ops`, `full`), `4` `npm://` resources, `4` `sop_*` prompts, and Hybrid Safe Mode HMAC plans.
- [Guardrails S1–S8, SecOps & Docs Grounding](guardrails-secops-and-docs.md) — Anti-self-lockout guardrails (`S1`–`S8` + `D13`), `20` `NPM-SEC-001..020` hardening checks, Ed25519 drift, CVE matching, local `0600` SARIF 2.1.0, and official `nginxproxymanager.com` grounding.
- [Fleet Setup, Streamable HTTP & CLI](setup-http-and-cli.md) — Single-instance `stdio` and `0600` multi-instance YAML inventory, hardened Stateless Streamable HTTP (`Bearer` / RBAC YAML / `ES256`–`RS256` JWT, OWASP OSHP, Prometheus `/metrics`), and all `9` CLI subcommands.

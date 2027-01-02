# Nginx Proxy Manager MCP (`@sinfallas/mcp-nginx-proxy-manager`)

- **Repository:** [`tecno-consultores/mcp-nginx-proxy-manager`](https://github.com/tecno-consultores/mcp-nginx-proxy-manager) ([GitHub Releases](https://github.com/tecno-consultores/mcp-nginx-proxy-manager/releases/latest)) · **npmjs:** [`@sinfallas/mcp-nginx-proxy-manager`](https://www.npmjs.com/package/@sinfallas/mcp-nginx-proxy-manager) (`Node >= 20.19.0`, MIT)
- **Official MCP Registry:** [`io.github.tecno-consultores/mcp-nginx-proxy-manager`](https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.tecno-consultores/mcp-nginx-proxy-manager) · **Tier:** `enterprise` · **License:** **MIT**

Zero-trust standalone Model Context Protocol (MCP) server and 9-subcommand CLI lifecycle manager for **Nginx Proxy Manager (`v2.11–v2.17+`)** fleets over the native REST API (`/api`) — read-only by default, multi-instance fleet support, official `nginxproxymanager.com` documentation grounding, layered `S1`–`S8` anti-self-lockout guardrails, Hybrid Safe Mode, and hardened Stateless Streamable HTTP.

---

## 1. Positioning Inside the Ops-11X Family (Zero Overlap)

Nested inside **Ops-11X** alongside [`HostGrid`](../hostgrid/index.md), `@sinfallas/mcp-nginx-proxy-manager` is the dedicated **edge reverse-proxy & TLS fleet** architectural sibling of [`@sinfallas/mcp-proxmox-rest`](../proxmox-mcp/index.md) and [`@sinfallas/mcp-mikrotik-rest`](../mikrotik-mcp/index.md):

| Operational Domain | Standalone Zero-Trust MCP | Control Plane / Heavy Executor |
| :--- | :--- | :--- |
| **IaC & Delivery Gates** | [`@sinfallas/mcp-ops-11x`](../mcp/ops-11x-tools.md) (`9` tools) | [`ops-11x`](../ops-11x/index.md) (cloud OpenTofu + Launchpad `.deb` hosts) |
| **Day-2 Linux Fleet** | [`hostgrid-mcp`](../hostgrid/security-and-mcp.md) (`10` tools, `GPL-3.0-only`) | [`HostGrid`](../hostgrid/index.md) |
| **Edge Reverse Proxy & TLS** | **`@sinfallas/mcp-nginx-proxy-manager` (`40` tools, `0` SSH)** | **Nginx Proxy Manager fleet (`/api`, `v2.11–v2.17+`)** |
| **Virtualization Fleet (Proxmox)** | [`@sinfallas/mcp-proxmox-rest`](../proxmox-mcp/index.md) (`30` tools, `0` SSH) | [`Proxmox VE / PBS`](../proxmox-mcp/index.md) + [`HostGrid`](../hostgrid/index.md) |
| **Network Fleet (MikroTik)** | [`@sinfallas/mcp-mikrotik-rest`](../mikrotik-mcp/index.md) (`30` tools, `0` SSH) | `RoSGrid` |

---

## 2. Architecture & FINOS CALM Trust Boundaries

`@sinfallas/mcp-nginx-proxy-manager` communicates exclusively over the native Nginx Proxy Manager REST API (`/api`) — **zero SSH, zero direct SQLite/MySQL access, and zero host Nginx binary invocation**. Its declarative FINOS CALM 1.2 model (`architecture/mcp-nginx-proxy-manager.calm.json`) enforces **`7` nodes, `6` relationships, and `3` controls**:

- **Adaptive Multi-Instance REST Client (`v2.11–v2.17+`):**
  - Supports both **`http://`** and **`https://`** admin endpoints without protocol restrictions; when HTTPS is used, a custom `undici` TLS `connect` handler (`maxCachedSessions: 0`) verifies 64-hex SHA-256 leaf TOFU fingerprints (`NPM_TLS_FINGERPRINT_SHA256`) **before sending HTTP bytes**, supporting custom CA (`NPM_TLS_CA_FILE`) + TOFU simultaneously alongside full IPv6 SSRF blocking (hex-mapped `::ffff:7f00:1`, expanded, NAT64, ULA, RFC 5737) and a pinned DNS `Agent` (`createPinnedDnsAgent`).
  - Accepts single-instance environment variables (`NPM_URL`, `NPM_EMAIL`, `NPM_PASSWORD`) or a `chmod 0600` YAML/JSON split-credential (`*_env`) multi-instance fleet inventory (`NPM_INVENTORY_FILE`).
  - **Authentication & Resilience:** Single-flight JWT login and automatic refresh, optional **RFC 6238 TOTP 2FA** (`node:crypto`, zero extra dependencies), **Cloudflare Access Service Tokens**, per-instance **circuit breakers**, serialized per-resource **`PUT` merge mutex** preserving untouched fields on partial `npm_upsert_*` updates, and `getBinary()` `.zip` certificate downloads confined to `NPM_OUTPUT_DIR`.
  - **Version Auto-Detection:** Automatically adapts Let's Encrypt payloads between `< 2.13` and `>= 2.13`, expands `?expand=items,clients` on access lists, and switches from async `O_NOFOLLOW` bounded local `log_dir` streaming (`500` lines / `50 MiB`) to native `>= 2.17` REST logs (`/api/logs/sources` and `/api/logs/tail`).
- **Fail-Closed Redaction (`SEC-06` / `SEC-10`):** Recursively strips private keys, DNS-01 provider credentials, passwords, TOTP seeds, backup codes, and JWTs before any MCP envelope or SARIF export leaves the process.
- **Air-Gap Ready (`NPM_OFFLINE=true`):** Disables external `nginxproxymanager.com` and NIST NVD v2.0 requests cleanly, falling back to the curated offline docs index, pinned `v2.17.1` OpenAPI snapshot (`70` operations, restricted to valid HTTP verbs), and offline CVE advisories.

---

## 3. QA-11X Enterprise Certification Bars & Containers

| Verification Gate | Mandatory Standard Bar |
| :--- | :--- |
| **Typecheck, Lint & Complexity** | `tsc --noEmit` (`0` errors), `eslint --max-warnings 0` (`CC <= 5`, Cognitive `<= 5`), `prettier --check` |
| **Unit, Security, Protocol & Real-World Integration** | Vitest + real MCP SDK `InMemoryTransport` + `tests/integration/realWorld.test.ts` (`make qa-integration` against pinned `jc21/nginx-proxy-manager`), `>= 95%` per-file line/branch/function coverage (`perFile: true`) |
| **Stryker Mutation Testing** | **`>= 80%` MSI** across `24` security-critical modules |
| **Shell, Packaging & Container Smoke** | `ShellCheck` + BATS (`tests/bats/scripts.bats`, `make qa-bats`), `pnpm pack` `.bin` symlink `--prod` smoke, `Dockerfile` non-root UID `10001` with `/app/output` + live `/healthz` `HEALTHCHECK` + `401`/`403` + `SIGTERM` (`make qa-docker-smoke`), `docker-compose.yml` with `config/npm-fleet.sample.yaml` + `/app/output` mount, and standalone Ground-Truth lab [`tecno-consultores/mcp-nginx-proxy-manager-lab`](https://github.com/tecno-consultores/mcp-nginx-proxy-manager-lab) (`6/6` offline scenarios) |
| **Static Security & Architecture** | `0` STIG/OWASP findings, `0` HIGH/CRITICAL Trivy (secrets/IaC/CVE) & `pnpm audit --prod`, valid FINOS CALM (`7` nodes, `6` relationships, `3` controls), `lefthook.yml`, `.agents/boundaries.json`, and `scripts/actualizar-grafos-graphify.sh` |

---

## 4. Documentation Map

- [Tools, Profiles & Safe Mode](tools-and-profiles.md) — Complete catalog of all `40` tools across `4` scoped profiles (`sre-ro`, `proxy-ops`, `tls-ops`, `full`), `4` `npm://` resources, `4` `sop_*` prompts, and Hybrid Safe Mode HMAC plans.
- [Guardrails S1–S8, SecOps & Docs Grounding](guardrails-secops-and-docs.md) — Anti-self-lockout guardrails (`S1`–`S8` + `D13`), `21` `NPM-SEC-001..021` hardening checks, Ed25519 drift, NVD v2.0 CVE matching, local `0600` SARIF 2.1.0 confined to `NPM_OUTPUT_DIR`, and official `nginxproxymanager.com` grounding.
- [Fleet Setup, Streamable HTTP & CLI](setup-http-and-cli.md) — Single-instance `stdio` and `0600` multi-instance YAML inventory, hardened Stateless Streamable HTTP (least-privilege `MCP_HTTP_TOKEN`, `npm:audit` scope, RBAC YAML / `ES256`–`RS256` JWT, OWASP OSHP, Prometheus `/metrics`), environment variables, and all `9` async-only CLI subcommands.

# Docker Hub MCP (`@sinfallas/mcp-dockerhub-rest`)

- **Repository:** [`tecno-consultores/mcp-dockerhub-rest`](https://github.com/tecno-consultores/mcp-dockerhub-rest) ([GitHub Releases](https://github.com/tecno-consultores/mcp-dockerhub-rest/releases/latest)) · **npmjs:** [`@sinfallas/mcp-dockerhub-rest`](https://www.npmjs.com/package/@sinfallas/mcp-dockerhub-rest) (`Node >= 20.19.0`, MIT)
- **Official MCP Registry:** [`io.github.tecno-consultores/mcp-dockerhub-rest`](https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.tecno-consultores/mcp-dockerhub-rest) · **Ground-Truth Lab:** [`tecno-consultores/mcp-dockerhub-lab`](https://github.com/tecno-consultores/mcp-dockerhub-lab) (`7/7` scenarios) · **Tier:** `enterprise` · **License:** **MIT**

Zero-trust standalone Model Context Protocol (MCP) server and 13-subcommand CLI lifecycle manager for **Docker Hub REST API v2** and **OCI Registry v2 / v1.1** — covering **Container Registry & Image Lifecycle Governance** inside Ops-11X with **zero `/var/run/docker.sock`, zero SSH, HTTPS `:443`-only egress**, read-only default (`sre-ro`), opt-in multi-registry OCI v1.1 inspection, layered `D1`–`D8` guardrails, and HMAC-SHA256 Hybrid Safe Mode plans.

---

## 1. Positioning Inside the Ops-11X Family (Zero Overlap)

Nested inside **Ops-11X** alongside [`HostGrid`](../hostgrid/index.md), `@sinfallas/mcp-dockerhub-rest` is the dedicated **container registry & OCI image lifecycle** sibling of [`@sinfallas/mcp-proxmox-rest`](../proxmox-mcp/index.md), [`@sinfallas/mcp-mikrotik-rest`](../mikrotik-mcp/index.md), and [`@sinfallas/mcp-nginx-proxy-manager`](../nginx-proxy-manager-mcp/index.md):

| Operational Domain | Standalone Zero-Trust MCP | Control Plane / Target |
| :--- | :--- | :--- |
| **IaC & Delivery Gates** | [`@sinfallas/mcp-ops-11x`](../mcp/ops-11x-tools.md) (`9` tools) | [`ops-11x`](../ops-11x/index.md) (cloud-only OpenTofu + native `.deb` + GitLab/GitHub CD) |
| **Container Registry & OCI Lifecycle** | **`@sinfallas/mcp-dockerhub-rest` (`37` tools, `0` `docker.sock`, `0` SSH)** | **Docker Hub API v2 + OCI Registry v2 / v1.1 (`registry-1.docker.io` + opt-in registries)** |
| **Day-2 Linux Fleet** | [`hostgrid-mcp`](../hostgrid/security-and-mcp.md) (`10` tools, `GPL-3.0-only`) | [`HostGrid`](../hostgrid/index.md) |
| **Edge Reverse Proxy & TLS** | [`@sinfallas/mcp-nginx-proxy-manager`](../nginx-proxy-manager-mcp/index.md) (`40` tools, `0` SSH) | Nginx Proxy Manager fleet (`/api`, `v2.11–v2.17+`) |
| **Virtualization Fleet (Proxmox)** | [`@sinfallas/mcp-proxmox-rest`](../proxmox-mcp/index.md) (`30` tools, `0` SSH) | Proxmox VE / PBS / PDM (`/api2/json`) + [`HostGrid`](../hostgrid/index.md) |
| **Network Fleet (MikroTik)** | [`@sinfallas/mcp-mikrotik-rest`](../mikrotik-mcp/index.md) (`30` tools, `0` SSH) | `RoSGrid` |

---

## 2. Dual Native Client & Trust Boundaries

`@sinfallas/mcp-dockerhub-rest` enforces HTTPS `:443`-only egress with zero host Docker daemon access (`/var/run/docker.sock` never mounted or invoked), zero SSH, and a declarative FINOS CALM 1.2 model (`7` nodes, `6` relationships, `7` controls):

- **Docker Hub REST API v2 Client (`hubClient.ts`):** Native `/v2/namespaces/{ns}/...` client with single-flight `POST /v2/auth/token`, full Organization Access Token (`OAT`) `POST`/`DELETE` lifecycle (`/v2/orgs/{org}/access-tokens`, `schemas/dockerhub-endpoints-v2.json`, `36` cataloged operations), `X-RateLimit-*` + `429 Retry-After` backoff, per-account circuit breakers (`CLOSED -> OPEN -> HALF_OPEN`), and bounded pagination.
- **OCI Registry v2 / v1.1 Client (`ociClient.ts`):** Native `auth.docker.io` / `registry-1.docker.io` client (plus strictly opt-in GHCR/Zot/Harbor via `DOCKERHUB_OCI_EXTRA_REGISTRIES`, `DOCKERHUB_OCI_EXTRA_AUTH_REALMS`, `DOCKERHUB_OCI_EXTRA_BLOB_HOSTS` with fail-closed `SSRF_BLOCKED` validation on untrusted `WWW-Authenticate: Bearer` realms and `cloudfront.docker.com` signed blob redirect allowlist) inspecting multi-architecture OCI indexes, child manifest config resolution (`HUB-SEC-009`), manifest digests, image config/labels (`maybeFetchConfig` routed through `401`/`429`/circuit-breaker resilience with fail-soft degradation), OCI 1.1 Referrers/SBOM/DSSE attestations (`<= 2 MiB` streaming/base64 cap), and `RateLimit-*` pull telemetry.
- **Anti-TOCTOU DNS Pinning & Stream Cutoff (`ssrfGuard.ts` + `ipRange.ts`):** Uses `undici.Agent` with a validating `connect.lookup` kept open until response body consumption or cancellation completes to block private, loopback, link-local, TEST-NET, NAT64, and mapped IPv4/IPv6 ranges at socket-connect time (eliminating DNS rebinding); cancels redirect bodies before throwing on disallowed hops and strips `Authorization`/`Cookie` headers on cross-origin redirects (such as OCI `307` blob redirects to signed CDNs); aligns `AbortSignal.any` timeout composition in direct hops; enforces `OFFLINE_MODE_ACTIVE` before DNS lookup in `createWebhook`; and enforces streaming cutoff via `ReadableStream.getReader()` on `Transfer-Encoding: chunked` responses exceeding `maxBodyBytes`.
- **Retired Endpoint Fail-Closed Block (`RETIRED_ENDPOINT_FORBIDDEN`):** `assertNotRetiredEndpoint` (`src/client/endpoints.ts`) normalizes percent-encoding, case, redundant slashes, and backslashes locally with **`0` network egress** to block all Dec-2023 retired Docker Hub Image Management endpoints (`/delete-images`, `/images-summary`, `/repositories/{repo}/images`, `/images/{digest}/tags`).
- **Recursive Secret Redaction & Deterministic Ordering (`SEC-06` / `SEC-10`):** Scrubs PATs/OATs, opaque `Bearer` values, trailing-hyphen base64url JWTs, auth headers, private keys, and error-envelope `account`/`hint` fields (`outputEnvelope.ts`) under strict UTF-8 `Buffer.byteLength <= maxBytes` bounds (surrogate-pair safe), using locale-invariant UTF-16 sorting (`compareCodeUnits`) across Safe Mode, snapshots, tags, and pruning before any MCP envelope, CLI output, or `0600` SARIF export leaves the process.

---

## 3. QA-11X Enterprise Certification Baseline

| Verification Gate | Verified Standard Bar |
| :--- | :--- |
| **Unit, Security, L13 & L14 Suites** | Vitest + real `@modelcontextprotocol/sdk` `InMemoryTransport` + unmocked local `FakeDockerHubServer` (Hub API v2 + OCI Registry v2) + real-world subprocess, network, scripts, trimodal L13, and L14 deterministic PBT/metamorphic/stateful/fuzzing (`tests/unit/propertyAndFuzz.test.ts`) |
| **Coverage (`perFile: true`)** | **`>= 95%`** lines, statements, branches, and functions enforced on every individual source file (including `src/index.ts`) |
| **Stryker Mutation Testing** | **`>= 80%` MSI** across **`29` critical modules** (security, client, HTTP, output-envelope, and service modules) |
| **Static Quality & Supply Chain** | `0` TypeScript errors, `0` ESLint warnings (`CC <= 5`, Cognitive `<= 5`, `max-params <= 4`, `max-depth <= 3`), `0` STIG/OWASP findings, `0` HIGH/CRITICAL in `pnpm audit --prod` & Trivy |
| **Architecture & Ground-Truth Lab** | FINOS CALM 1.2 valid (`7/6/7` server; `4/3/3` lab), clean-room live npmjs & Official MCP Registry smoke PASS (symlink CLI + stdio + Streamable HTTP `/healthz`/`/mcp`/`/metrics` `mcp_dockerhub_http_requests_total`/`SIGTERM`), and standalone [`mcp-dockerhub-lab`](https://github.com/tecno-consultores/mcp-dockerhub-lab) (`7/7` offline `QA-LAB-11X-STD` scenarios, `--network none`, `--read-only`, `--cap-drop=ALL`, pre-sandbox `flock`, BATS + Node `test/harness.test.mjs` self-tests, `--json <= 2 KB` PASS / `<= 8 KB` FAIL, Zero-Footprint SHA-256) |

---

## 4. Documentation Map

- [Tools, Profiles & Safe Mode](tools-and-profiles.md) — Complete `37`-tool catalog across `4` scoped profiles (`sre-ro`, `release-ops`, `admin-ops`, `full`), `4` `dockerhub://` resources, `4` `SEC-17` prompts, and HMAC-SHA256 Hybrid Safe Mode plans.
- [Guardrails D1–D8, SecOps & Ops-11X](guardrails-secops-and-ops11x.md) — Destructive guardrail chain (`D1`–`D8`), `OPS-IMG-SYNTHETIC-DIGEST` & `OPS-BACKUP-BEFORE-MUTATE-01` (`hub_verify_ops11x_digest`), `HUB-SEC-001..016` posture checks, `0600` drift snapshots, and SARIF 2.1.0 export.
- [Multi-Account Setup, Streamable HTTP & CLI](setup-http-and-cli.md) — Single-account env and `0600` multi-account YAML inventory, hardened Stateless Streamable HTTP (`Bearer` / RBAC YAML / `ES256`–`RS256` JWT, `DOCKERHUB_DATA_DIR` confinement, OWASP OSHP, `/metrics`), and all `13` agent-first CLI subcommands.

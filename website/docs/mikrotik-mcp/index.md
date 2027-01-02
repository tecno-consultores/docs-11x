# MikroTik MCP (`@sinfallas/mcp-mikrotik-rest`)

- **Repository:** [`tecno-consultores/mcp-mikrotik-rest`](https://github.com/tecno-consultores/mcp-mikrotik-rest) · **Product Portal:** [ops-11x.tecnoconsultores.net/mikrotik](https://ops-11x.tecnoconsultores.net/mikrotik) · **npmjs:** [`@sinfallas/mcp-mikrotik-rest`](https://www.npmjs.com/package/@sinfallas/mcp-mikrotik-rest) (`Node >= 20.19.0`, MIT) · **Official MCP Registry:** [`io.github.tecno-consultores/mcp-mikrotik-rest`](https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.tecno-consultores/mcp-mikrotik-rest)

Zero-trust standalone Model Context Protocol (MCP `2025-03-26` + `2026` extensions) server and CLI lifecycle manager for **MikroTik RouterOS v7.13+** fleets over the native HTTPS REST API (`/rest/*`).

- **Zero SSH / Zero Telnet / Zero External DB** — communicates exclusively over authenticated HTTPS REST (`TLS >= 1.2`, optional 64-hex SHA-256 TOFU pinning, and native paired `0600` anti-symlink RouterOS v7 REST **mTLS**).
- **30 NOC & SecOps Tools (`26` read-only by default + `4` opt-in fail-closed Safe Mode 60s mutations)** across **5 scoped toolset profiles**, paired with **9/10 SOP prompts** and **5/6 `mikrotik://` resources** (including 2 WCAG 2.1 AA SHA-256 CSP HTML/SVG widgets).
- **Multi-Step Safe Mode 60s (`1..10` Ops), `15` Curated Singletons & 9 Typed Blueprints** — automatic `/system/scheduler` LIFO rollback anchored to `/rest/system/clock`, pre-flight `/rest/console/inspect`, strict-boolean `on-link` allowlist for IPv6 ND prefixes, and **24** permanently blocked destructive menus.

---

## 1. Ecosystem Positioning (Zero Overlap)

| Domain | Standalone Zero-Trust MCP | Control Plane / Heavy Executor |
| :--- | :--- | :--- |
| **Code & SDLC** | `@sinfallas/mcp-qa-11x` (`20` tools) | [`qa-11x-hub`](../qa-11x/repos/qa-11x-hub.md) |
| **IaC & Delivery Gates** | [`@sinfallas/mcp-ops-11x`](../mcp/ops-11x-tools.md) (`9` tools) | [`ops-11x`](../ops-11x/index.md) (cloud OpenTofu + Launchpad `.deb` hosts) |
| **Network Fleet (MikroTik)** | **`@sinfallas/mcp-mikrotik-rest` (`30` tools, 0 SSH)** | **`RoSGrid`** |
| **Virtualization Fleet (Proxmox)** | [`@sinfallas/mcp-proxmox-rest`](../proxmox-mcp/index.md) (`30` tools, 0 SSH) | [`Proxmox VE / PBS`](../proxmox-mcp/index.md) + [`HostGrid`](../hostgrid/index.md) |

---

## 2. Zero-Trust Security Architecture

1. **Split-Credential `0600` Inventory & Symlink/Traversal Containment (`src/security/symlinkGuard.ts`):** `MIKROTIK_INVENTORY_FILE` (YAML/JSON) enforces `0600` permissions, rejects plaintext `password` fields and **13** secret CLI flags (`--password`, `--token`, `--bearer`, `--secret`, `--api-key`, etc.) fail-closed with exit code `2`, resolving credentials solely via `password_env` / `token_env`. Bottom-layer `symlinkGuard.ts` (`resolveSafeRootDir`, `resolveCanonicalSymlinkTarget`, `assertSafeTargetPath`, `hasRawTraversalSegment`) unifies lexical-to-real root rebasing across `resolveContainedRealPath`, `saveGoldenSnapshot`, `writeComplianceExportFile`, `initInventory`, `installSkill`, and `upgrade` — preserving symlinked trusted roots (`$HOME`, `cwd`/`PWD`, `os.tmpdir()`) while blocking raw `..` traversal segments and external ancestor symlinks in `HttpAuditLogger`; symlinked inventory/CA/RBAC/key paths (such as Kubernetes Secret/ConfigMap mounts) require explicit `MIKROTIK_ALLOW_SYMLINKS=true` (decoupled from `MIKROTIK_SKIP_PERMS_CHECK=true`).
2. **HTTPS-Only, Native REST mTLS, DNS-Pinned `undici` SSRF & TLS TOFU:** Enforces TLS 1.2+ with per-router `tls_fingerprint_sha256` pinning, optional paired `0600` anti-symlink RouterOS v7 REST client mTLS certificates across CA/TOFU/system-CA modes (never `NODE_TLS_REJECT_UNAUTHORIZED=0`), strips IPv6 brackets from TLS SNI (`RFC 6066`), validates IPv4/IPv6 CIDR SSRF rules (`src/security/ipCidr.ts`) blocking IPv6 transition/reserved prefixes (`::/96`, `64:ff9b:1::/48`, `::ffff:0:0:0/96`, `2002::/16`, `2001::/32`, `fec0::/10`, `100::/64`) and unparseable DNS records fail-closed, holds the DNS-pinned `undici` `Agent` open until response body consumption/cancellation (`ssrfGuard.ts`, `otlpExporter.ts`), validates raw-path traversal before URL normalization (`assertAllowedLlmsUrl` / `assertAllowedNvdUrl`), and enforces strict air-gap mode (`MIKROTIK_OFFLINE=true`).
3. **5-Barrier Read-Only Guard (`mikrotik_query_readonly`):** Blocks **41** sensitive REST paths (including `ppp/secret`, `radius`, `ip/ipsec/identity`, `ip/hotspot/user`, `interface/wifi/security`, `interface/wireless/security-profiles`), **44** mutating verbs + **12** prefixes, requires explicit `filters` on **5** high-cardinality tables (`ip/route`, `ipv6/route`, `routing/route`, `ip/firewall/connection`, `ipv6/firewall/connection`; `HIGH_CARDINALITY_FILTERS_REQUIRED`), enforces `.proplist`/`.query`/guided `offset` + `next_offset`/`pagination_hint` pagination and Zero-Trust in-memory `group_by` aggregation across **13** anti-OOM tables (including `ipv6/firewall/connection` and `ipv6/firewall/address-list` with `'dynamic'` default attribute parity), and recursively scrubs sensitive key patterns (`pass`/`passwd`, `cak`/`cookie`/`set_cookie`, `camelCase`, Buffer, PEM, cookies, `tcp-md5-key`).
4. **Per-Router Circuit Breaker & Disconnect Isolation:** `RouterCircuitBreaker` (`CLOSED -> OPEN -> HALF_OPEN`) isolates unreachable routers without stalling fleet triage, while isolating standard `AbortError` (`CLIENT_DISCONNECTED`) without tripping the circuit breaker and preserving wrapped HTTP `401`/`403` statuses.
5. **Double-Lock Safe Mode 60s Default-Off:** Mutations are unregistered by default (`--read-only`); enabling them requires both `MIKROTIK_ENABLE_MUTATIONS=true` and per-router `allow_writes: true`, plus principal-bound single-use 5-minute proposals (`PROPOSAL_PRINCIPAL_MISMATCH`), fail-closed `NON_RECONSTRUCTIBLE_DELETE` protection on script-bearing rows, and 60s LIFO rollback.

---

## 3. Quick Start (Single Router or Multi-Router Fleet)

=== "MCP Client (`stdio`, Fleet Read-Only)"

    ```json
    {
      "mcpServers": {
        "mikrotik-rest": {
          "command": "npx",
          "args": ["-y", "@sinfallas/mcp-mikrotik-rest", "serve", "--read-only"],
          "env": {
            "MIKROTIK_INVENTORY_FILE": "~/.config/mcp-mikrotik-rest/routers.yaml",
            "MIKROTIK_TOOLSET_PROFILE": "full",
            "MIKROTIK_PASS_R1": "<EXAMPLE_REDACTED>"
          }
        }
      }
    }
    ```

=== "Single-Router Mode (Read-Only Env Vars)"

    ```bash
    # Configure credentials strictly via environment variables (never CLI flags)
    export MIKROTIK_HOST="192.168.88.1"
    export MIKROTIK_USERNAME="mcp_ro"
    export MIKROTIK_PASSWORD="<EXAMPLE_REDACTED>"
    # Optional: 64-hex SHA-256 certificate fingerprint for self-signed RouterOS certs (TOFU)
    export MIKROTIK_TLS_FINGERPRINT_SHA256="<64-hex-sha256>"

    npx -y @sinfallas/mcp-mikrotik-rest doctor
    npx -y @sinfallas/mcp-mikrotik-rest serve --stdio
    ```

=== "CLI Bootstrap & Verification"

    ```bash
    # Generate a 0600 fleet inventory template
    npx -y @sinfallas/mcp-mikrotik-rest init-inventory --output ~/.config/mcp-mikrotik-rest/routers.yaml

    # Verify RouterOS >= 7.13, TLS TOFU, and RBAC before connecting an IDE
    MIKROTIK_INVENTORY_FILE="$HOME/.config/mcp-mikrotik-rest/routers.yaml" \
      MIKROTIK_PASS_R1="..." npx -y @sinfallas/mcp-mikrotik-rest doctor

    # Auto-install MCP config (21 clients) and bundled NOC skill (< 20 KB)
    npx -y @sinfallas/mcp-mikrotik-rest mcp-config --client auto --install
    npx -y @sinfallas/mcp-mikrotik-rest install-skill --target auto
    ```

---

## Explore MikroTik MCP Documentation

- [Tools, Profiles & Safe Mode](tools-and-profiles.md) — Complete `30`-tool catalog, `5` profiles, `9` typed change blueprints, `9/10` SOP prompts, `5/6` resources, and multi-step Safe Mode 60s.
- [CIS Audit, CVEs & Drift](cis-cve-and-drift.md) — Canonical `36`-directive RouterOS v7 CIS benchmark, NIST NVD v2.0 CVE intelligence, local `0600` SARIF 2.1.0 / RoSGrid Federation Bundle v1 export, and Ed25519-signed config drift.
- [RouterOS Setup, HTTP & CLI](setup-http-and-cli.md) — Least-privilege RouterOS v7 setup (`7.13–7.23` vs `>= 7.24`), Stateless Streamable HTTP (`POST /mcp`, RBAC/JWT/RFC 9728/OTLP), local UID `10001` Docker, and `9` CLI subcommands.

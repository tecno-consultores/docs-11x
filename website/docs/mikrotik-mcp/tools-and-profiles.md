# Tools, Profiles & Safe Mode (`30` MCP Tools)

`@sinfallas/mcp-mikrotik-rest` exposes **30 NOC and SecOps tools** (`26` read-only by default + `4` opt-in fail-closed mutation tools). Every tool declares strict JSON Schema **`outputSchema`**, runtime **`outputValidator`**, explicit MCP **`annotations`**, and dual `content` + `structuredContent` envelopes.

> **MCP Annotations & Prompt Hardening:** While `26` tools are exposed by default in read-only mode, `3` of them (`mikrotik_diff_config`, `mikrotik_export_compliance_sarif`, and `mikrotik_plan_poe_aware_upgrade`) declare `readOnlyHint: false` and `idempotentHint: false` (plus `openWorldHint: true` on the latter two) because they support opt-in local file writes, flash exports, or update checks. All SOP prompt inputs pass through a range-table **`SEC-17` Unicode prompt sanitizer** (`src/mcp/prompts.ts`, stripping BiDi overrides, Unicode Tags, Variation Selectors, and delimiter injections).

---

## 1. Five Scoped Toolset Profiles (`MIKROTIK_TOOLSET_PROFILE`)

Configure globally (`MIKROTIK_TOOLSET_PROFILE`, default `full`) or per HTTP RBAC principal / JWT claim (`toolset_profile`):

| Profile | Persona | Tool Count & Scope |
| :--- | :--- | :--- |
| `full` *(default)* | Senior NOC / NetOps Admin | All **30** tools (`26` read-only + `4` opt-in mutations when double-lock & scopes permit). |
| `noc-l1` | Tier-1 NOC Triage | **18** strictly read-only tools (inventory, health, SFP DDM, L1/L2, PoE & maintenance wave planners, `query_readonly`, live/360° probes, CPU profile, anomalies, logs, triage, schema, `modern_v7`, docs). |
| `isp-bras` | ISP BRAS / Subscriber Ops | **22** tools: all `18` `noc-l1` tools + `inspect_isp_services` + opt-in `reconnect_pppoe_session`, `plan_network_change`, `apply_planned_change`. |
| `core-routing` | Core / Backbone Routing | **23** tools: L1/L2/SFP/PoE, maintenance waves, `query_readonly`, BGP/OSPF, Looking Glass, deep routing (BFD/MPLS/filters), probes, CPU, logs, triage, `diff_config`, schema, `modern_v7`, docs + opt-in `plan`/`apply`. |
| `secops-audit` | SecOps & Compliance Audit | **15** tools: inventory, health, `query_readonly`, logs, `run_cis_audit`, `check_fleet_cves`, `diff_config`, `export_compliance_sarif`, schema, `modern_v7`, maintenance waves, docs + opt-in `plan_cis_remediation`, `apply_planned_change`. |

---

## 2. Complete 30-Tool Catalog

### Inventory, Health, L1/L2, Schema, Modern v7 & Routing (`16` Read-Only Tools)

| Tool | Purpose |
| :--- | :--- |
| `mikrotik_list_routers` | RBAC-visible fleet metadata, optional reachability probe, and per-router circuit-breaker state (0 secrets). |
| `mikrotik_get_router_health` | CPU, RAM, uptime (including linear `O(n)` parsing of glued RouterOS uptimes such as `1d02:03:04` in `normalizers.ts`), board, RouterOS/RouterBOARD versions, sensors, and zero-private-key TLS `/certificate` expiry. |
| `mikrotik_check_sfp_optical_ddm` | SFP/SFP+/QSFP optical DOM/DDM Rx/Tx power, temperature, bias, alarms, thresholds (`NO_SIGNAL > WARNING` precedence), and JSON array lane parsing. |
| `mikrotik_inspect_interfaces_and_l1` | Ethernet L1/L2 counters (degraded speed, MTU/L2MTU, link-downs, RX FCS/CRC, drops) and bounded traffic sample. |
| `mikrotik_get_l2_topology` | Consolidated MNDP/LLDP/PoE (`/interface/ethernet/poe/monitor`) L2 topology graph with cycle detection. |
| `mikrotik_plan_poe_aware_upgrade` | Passive reverse-DAG wave upgrade plan (PoE leaves first, PoE switches/core and `unknown_poe_load_parents` last; opt-in gated `check_for_updates`; never reboots). |
| `mikrotik_plan_maintenance_waves` | Deterministic acyclic-DAG fleet maintenance wave planner with live telemetry gates and fail-closed blast-radius isolation across roles/tags. |
| `mikrotik_query_readonly` | 5-barrier guarded REST `GET` / `POST .../print` (`41` denylisted paths, `44` mutating verbs + `12` prefixes, mandatory `filters` on `5` tables: `ip/route`, `ipv6/route`, `routing/route`, `ip/firewall/connection`, `ipv6/firewall/connection`) with `.proplist`, `.query`, guided `offset` + `next_offset`/`pagination_hint` (`limit` `1..100` as page size), strictly validated Zero-Trust in-memory `group_by` aggregation + `summary_only` (prototype-safe `Map`, redacted values prior to counting, `BGP_COMMUNITY_ALLOWLIST` preservation, `groups[]` + `items: []`), and `13` anti-OOM tables (incl. `'dynamic'` default attribute parity on IPv4/IPv6 `firewall/address-list`). |
| `mikrotik_inspect_menu_schema` | `/rest/console/inspect` (`syntax`\|`child`) schema discovery cached by `(version, menu_path)` with `7.13..7.25+` offline fallback and `15` curated singleton schemas (`CANONICAL_SINGLETON_MENUS`). |
| `mikrotik_inspect_modern_v7` | Inspect `9` v7 domains (`certificates`, `wireguard_vpn` filtering disabled peers and normalizing sub-second handshakes `450ms`/`0.5s`/`00:00:00.450` as `0s`, `ipsec_ikev2` + `ip/ipsec/policy` weak-cipher/`blowfish`/`pfs-group=none` audit, `containers` excl. `/container/envs`, `netwatch_v7`, `bgp_evpn_rpki` incl. `/routing/rpki/session`, `doh`, `vrf`, `ipv6_nd`). |
| `mikrotik_inspect_routing_bgp_ospf` | Parallel BGP sessions/connections (redacting `tcp-md5-key`) and OSPF neighbors/instances. |
| `mikrotik_query_bgp_looking_glass` | Exact IPv4/IPv6 prefix lookup across `/routing/route` RIB/FIB preserving BGP communities and dotted v7 attributes (`bgp.as-path`, `bgp.local-pref`, `bgp.med`, `bgp.ext-communities`, `bgp.large-communities`). |
| `mikrotik_inspect_routing_deep` | BFD sessions, BGP connections, v7 routing filters, inactive routes, MPLS/LDP/VPLS, sanitized RADIUS, passive DNS cache. |
| `mikrotik_run_live_diagnostic` | Bounded `ping` (`1..5` packets) or `traceroute` (`1..30` hops) with RTT/loss summary and `ip_version` validation. |
| `mikrotik_run_360_diagnostics` | Composite multi-MTU DF pings (`64`/`512`/`1500B`), correlated recent logs, and bounded Torch on egress. |
| `mikrotik_profile_router_performance` | `/tool/profile` (gated at CPU `>= 95%` unless forced), FastPath/FastTrack/L3HW offload, single-core alerts (`>= 90%`). |

### ISP, Anomalies, Compliance, Drift & Docs Grounding (`10` Read-Only Tools)

| Tool | Purpose |
| :--- | :--- |
| `mikrotik_detect_traffic_anomalies` | Conntrack IPv4 & `/ipv6/firewall/connection` utilization with balanced IPv4/IPv6 quotas, prototype-safe `Map` counters, real `orig-rate`/`repl-rate` + 2-sample delta top talkers (`threshold_packets`/`threshold_pps`), SYN/UDP flood indicators, and `> 5 MiB` / 2nd-sample truncation propagation via schema-valid optional `warning`. |
| `mikrotik_inspect_isp_services` | Scoped ISP/enterprise subsystems (`ppp_bras` using strict non-secret `.proplist` on `ppp/secret`, `ipam_pools`, `qos_queues`, `switching_rogue_dhcp`, `sdwan_tunnels`, `wifi_rf`). |
| `mikrotik_get_router_logs` | Severity-, topic-, and text-filtered RouterOS logs with recursive secret scrubbing. |
| `mikrotik_run_cis_audit` | Canonical `36`-directive RouterOS v7 CIS benchmark (`base`, `isp`, `corp`, `all`), strictly `FAIL_CLOSED`. |
| `mikrotik_check_fleet_cves` | Correlate fleet RouterOS versions against NIST NVD v2.0 + offline seed CVEs (CVSS `v4.0 -> v2.0`). |
| `mikrotik_export_compliance_sarif` | Export local `0600` **SARIF 2.1.0** or **RoSGrid Federation Bundle v1** with SHA-256 digest (zero outbound push). |
| `mikrotik_router_triage_snapshot` | Single-call NOC triage snapshot (health, critical logs, L1 drops, routing state, synthesized `alerts[]`). |
| `mikrotik_diff_config` | Dual-mode declarative REST snapshot & signed golden diff (`SHA-256` + detached **Ed25519** `<baseline>.sig`). |
| `mikrotik_search_docs` | DNS-pinned `undici` SSRF-allowlisted search against official MikroTik RouterOS v7 docs (`manual.mikrotik.com`). |
| `mikrotik_get_doc_topic` | Retrieve and clean a specific official MikroTik documentation topic (`manual.mikrotik.com`) over DNS-pinned `undici` `Agent`. |

### Opt-In Fail-Closed Safe Mode Mutations (`4` Tools — Unregistered by Default)

| Tool | Purpose & Built-In Guardrails |
| :--- | :--- |
| `mikrotik_plan_network_change` | Create single-use `TTL 5 min` proposal (`classic`, multi-step `1..10` ops, or `9` typed blueprints) with pre-flight `/rest/console/inspect` and LIFO rollback preview. |
| `mikrotik_apply_planned_change` | Execute Safe Mode 60s (`dry_run: true`, `principal_id` binding with `PROPOSAL_PRINCIPAL_MISMATCH`, per-router mutex & `safemode_seconds` validation before proposal consumption, `/system/clock + 60s` scheduler rollback, `NON_RECONSTRUCTIBLE_DELETE` guard + `ConsoleSchemaInspector`-intersected `DELETE` rollback, scheduler re-arm after partial REST `4xx` compensation, proportional LIFO cleanup timeouts, `verify_ping_target`, adaptive `MIKROTIK_APPROVAL_MODE` elicitation). |
| `mikrotik_plan_cis_remediation` | Compile failed CIS controls into version-aware (`7.13–7.23` vs `>= 7.24`) Safe Mode proposals (requires `mikrotik:audit` + `mikrotik:mutate`), rejecting `mgmt_interface_list="all"`, routing `CIS-1.06` to manual without `management_cidr`, and separating protected menus as manual. |
| `mikrotik_reconnect_pppoe_session` | Targeted single-subscriber PPPoE session preview/bounce (`pppoe_username`, `reason`, explicit `confirm: true`) re-verifying the active session inside the per-router mutex. |

---

## 3. Nine Typed Change Blueprints & Multi-Step Safe Mode 60s

`mikrotik_plan_network_change` supports **9 typed blueprints**:
- `firewall_address_list_entry` (`ip[v6]/firewall/address-list`) · `wireguard_peer_onboard` (`interface/wireguard/peers`) · `vlan_interface_provision` (`interface/vlan` + `ip/address`)
- `nat_port_forward` (`ip/firewall/nat`) · `bgp_peer_admin_state` (`routing/bgp/connection`) · `dhcp_static_lease` (`ip/dhcp-server/lease`)
- `dns_static_record` (`ip/dns/static`) · `ntp_client_hardening` (`system/ntp/client`) · `remote_syslog_siem` (`system/logging/action` + **1 separate `/system/logging` rule per topic** for OR semantics, fail-closed on existing `action_name`, live RouterOS version resolution when omitted so `7.13–7.17` never receives `7.18` `remote-log-format=syslog`, and post-disarm `[mcp-sm:...]` prefix stripping)

### Double-Lock & 24 Permanently Blocked Destructive Menus
Even with `MIKROTIK_ENABLE_MUTATIONS=true` + per-router `allow_writes: true` armed:
- Every LIFO inverse command is wrapped in `:do { ... } on-error={}` + `/system/scheduler remove`, using empty-string `PATCH` during active `ip/service` compensation, preserving ordered firewall/routing/queue positions (including 2-rule tail-chain `place-before=*NEXT_ID` anchors, excluding `dynamic` rows), sorting narrowed rollback scheduler steps in true LIFO order, applying proportional LIFO cleanup timeouts (`>= 15s` or `steps * 5s`), handling HTTP `500` `INSUFFICIENT_POLICY` definitively, and detecting `SAFE_MODE_ALREADY_REVERTED`.
- Adaptive approval (`MIKROTIK_APPROVAL_MODE`: `auto` | `elicitation-required` | `code-only`) prompts interactive UI `elicitation` on `stdio` clients while falling back cleanly to `confirmation_code` on Stateless HTTP, and separates fail-closed elicitation error codes (`ELICITATION_DECLINED`, `ELICITATION_CANCELED`, `ELICITATION_UNAVAILABLE_ON_TRANSPORT`, `ELICITATION_TRANSPORT_ERROR`) across `apply_planned_change` and `reconnect_pppoe_session` for headless/daemon hosts.
- **15 Curated Singletons & Strict-Boolean `on-link`:** `CANONICAL_SINGLETON_MENUS` covers `15` safe-mutable RouterOS v7 singletons (including `ipv6/nd/prefix/default`, `interface/bridge/settings`, `ip/dhcp-server/config`, `system/ntp/server`) with actionable `SINGLETON_REQUIRES_POST_SET` / `SINGLETON_DELETE_UNSUPPORTED` errors on `PATCH`/`DELETE`, and allowlists strictly boolean `on-link` (`yes|no|true|false`, RFC 4861, `SAFE_NON_SCRIPT_MENU_ATTRS`) exclusively on `ipv6/nd/prefix` and `ipv6/nd/prefix/default` while keeping non-boolean values and all real `on-*` / `*-script` attributes fail-closed (`-32602`).
- **24 destructive menus** (`system/reset-configuration`, `system/license`, `disk/format-drive`, `user`, `certificate`, `system/reboot`, `system/shutdown`, `system/backup`, `system/package`, `system/console`, `system/clock`, `system/routerboard/settings`, `file`, `console`, `import`, `system/script`, `system/scheduler`, `snmp/community`, `container`, `container/envs`, `ip/ipsec/key`, `tool/fetch`, `tool/e-mail`, `tool/sms`) and all real `on-*` / `*-script` attributes are **unconditionally rejected**.

---

## 4. SOP Prompts (`9` RO / `10` RW) & `mikrotik://` Resources (`5` RO / `6` RW)

- **Prompts (`sop_*`):** `sop_router_health_and_triage`, `sop_wan_routing_bgp_ospf_instability`, `sop_security_cis_audit_and_drift`, `sop_topology_l2_and_poe_upgrade_plan`, `sop_cve_and_log_incident_response`, `sop_mikrotik_docs_grounding`, `sop_cpu_saturation_triage`, `sop_cgnat_conntrack_exhaustion`, `sop_radius_pppoe_and_mpls_diagnostics`, plus opt-in RW `sop_safe_change_plan_and_safemode`.
- **Resources (`mikrotik://`):** `mikrotik://skill/noc-operator` (`< 20 KB`), `mikrotik://fleet/inventory`, `mikrotik://fleet/topology/l2`, `mikrotik://ui/topology-l2` (WCAG 2.1 AA SHA-256 CSP HTML/SVG widget with curved bidirectional `A <-> B` edges, explicit empty-state rows, `aria-expanded`/`aria-live="polite"`, and `prefers-color-scheme: light`), `mikrotik://ui/cis-scorecard` (WCAG 2.1 AA SHA-256 CSP scorecard widget with empty-state rows, accessible pagination, and light-theme adaptation), plus opt-in RW `mikrotik://mutation/blueprints`.

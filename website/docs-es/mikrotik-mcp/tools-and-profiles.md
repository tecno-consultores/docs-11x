# Tools, Perfiles y Safe Mode (`30` Herramientas MCP)

`@sinfallas/mcp-mikrotik-rest` expone **30 herramientas NOC y SecOps** (`26` solo lectura por defecto + `4` mutaciones opt-in fail-closed). Cada herramienta declara JSON Schema **`outputSchema`** estricto, **`outputValidator`** en tiempo de ejecución, **`annotations`** MCP explícitas y sobres duales `content` + `structuredContent`.

> **Anotaciones MCP y Sanitización de Prompts:** Aunque `26` herramientas se exponen por defecto en modo solo lectura, `3` de ellas (`mikrotik_diff_config`, `mikrotik_export_compliance_sarif` y `mikrotik_plan_poe_aware_upgrade`) declaran `readOnlyHint: false` e `idempotentHint: false` (más `openWorldHint: true` en las dos últimas) al admitir parámetros opt-in de escritura local, exportación a flash o consulta de actualizaciones. Todas las entradas de prompts SOP pasan por el **sanitizador Unicode `SEC-17` por rangos** (`src/mcp/prompts.ts`, eliminando controles BiDi, Unicode Tags, Variation Selectors e inyecciones de delimitadores).

---

## 1. Cinco Perfiles de Herramientas (`MIKROTIK_TOOLSET_PROFILE`)

Configurable globalmente (`MIKROTIK_TOOLSET_PROFILE`, por defecto `full`) o por principal RBAC HTTP / claim JWT (`toolset_profile`):

| Perfil | Rol | Cantidad y Alcance de Herramientas |
| :--- | :--- | :--- |
| `full` *(por defecto)* | Admin NOC / NetOps Senior | Las **30** herramientas (`26` solo lectura + `4` mutaciones opt-in cuando el doble bloqueo y alcances lo permiten). |
| `noc-l1` | Triaje NOC Nivel 1 | **18** herramientas estrictamente solo lectura (inventario, salud, SFP DDM, L1/L2, planificadores PoE y de oleadas de mantenimiento, `query_readonly`, sondas vivas/360°, CPU, anomalías, logs, triaje, esquema, `modern_v7`, docs). |
| `isp-bras` | Operaciones ISP BRAS / Suscriptores | **22** herramientas: las `18` de `noc-l1` + `inspect_isp_services` + opt-in `reconnect_pppoe_session`, `plan_network_change`, `apply_planned_change`. |
| `core-routing` | Enrutamiento Core / Backbone | **23** herramientas: L1/L2/SFP/PoE, oleadas de mantenimiento, `query_readonly`, BGP/OSPF, Looking Glass, routing profundo (BFD/MPLS/filtros), sondas, CPU, logs, triaje, `diff_config`, esquema, `modern_v7`, docs + opt-in `plan`/`apply`. |
| `secops-audit` | Auditoría SecOps y Cumplimiento | **15** herramientas: inventario, salud, `query_readonly`, logs, `run_cis_audit`, `check_fleet_cves`, `diff_config`, `export_compliance_sarif`, esquema, `modern_v7`, oleadas de mantenimiento, docs + opt-in `plan_cis_remediation`, `apply_planned_change`. |

---

## 2. Catálogo Completo de las 30 Herramientas

### Inventario, Salud, L1/L2, Esquema, Modern v7 y Routing (`16` Solo Lectura)

| Herramienta | Propósito |
| :--- | :--- |
| `mikrotik_list_routers` | Metadatos de flota visibles por RBAC, sonda opcional de alcance y estado del circuit-breaker por router (0 secretos). |
| `mikrotik_get_router_health` | CPU, RAM, uptime (incluyendo parseo lineal `O(n)` de uptimes pegados como `1d02:03:04` en `normalizers.ts`), placa, versiones RouterOS/RouterBOARD, sensores y expiración TLS `/certificate` sin clave privada. |
| `mikrotik_check_sfp_optical_ddm` | Potencia óptica Rx/Tx DOM/DDM en SFP/SFP+/QSFP, temperatura, bias, alarmas, umbrales (precedencia `NO_SIGNAL > WARNING`) y parseo JSON de carriles. |
| `mikrotik_inspect_interfaces_and_l1` | Contadores Ethernet L1/L2 (velocidad degradada, MTU/L2MTU, caídas, errores RX FCS/CRC, drops) y muestra de tráfico acotada. |
| `mikrotik_get_l2_topology` | Grafo consolidado L2 MNDP/LLDP/PoE (`/interface/ethernet/poe/monitor`) con detección de ciclos. |
| `mikrotik_plan_poe_aware_upgrade` | Plan pasivo de actualización en DAG inverso por oleadas (hojas PoE primero, switches PoE/core y `unknown_poe_load_parents` al final; `check_for_updates` opt-in; nunca reinicia). |
| `mikrotik_plan_maintenance_waves` | Planificador determinista en DAG acíclico de oleadas de mantenimiento de flota con compuertas de telemetría en vivo y aislamiento fail-closed de *blast-radius* por rol/etiqueta. |
| `mikrotik_query_readonly` | Consulta REST `GET` / `POST .../print` con guardia de 5 barreras (`41` rutas bloqueadas, `44` verbos mutantes + `12` prefijos, `filters` obligatorios en `5` tablas: `ip/route`, `ipv6/route`, `routing/route`, `ip/firewall/connection`, `ipv6/firewall/connection`), `.proplist`, `.query`, paginación guiada `offset` + `next_offset`/`pagination_hint` (`limit` `1..100` como tamaño de página), agregación en memoria `group_by` + `summary_only` Zero-Trust validada estrictamente (`Map` inmune a prototipos, valores redactados antes de contar, preservación de `BGP_COMMUNITY_ALLOWLIST`, `groups[]` + `items: []`) y `13` tablas anti-OOM (incl. paridad del atributo `'dynamic'` en `firewall/address-list` IPv4/IPv6). |
| `mikrotik_inspect_menu_schema` | Descubrimiento `/rest/console/inspect` (`syntax`\|`child`) cacheado por `(versión, menu_path)` con respaldo offline `7.13..7.25+` y `15` esquemas singleton curados (`CANONICAL_SINGLETON_MENUS`). |
| `mikrotik_inspect_modern_v7` | Inspecciona `9` dominios v7 (`certificates`, `wireguard_vpn` filtrando peers deshabilitados y normalizando handshakes sub-segundo `450ms`/`0.5s`/`00:00:00.450` como `0s`, auditoría `ipsec_ikev2` + `ip/ipsec/policy` contra cifrados débiles/`blowfish`/`pfs-group=none`, `containers` excl. `/container/envs`, `netwatch_v7`, `bgp_evpn_rpki` incl. `/routing/rpki/session`, `doh`, `vrf`, `ipv6_nd`). |
| `mikrotik_inspect_routing_bgp_ospf` | Sesiones/conexiones BGP (redactando `tcp-md5-key`) y vecinos/instancias OSPF en paralelo. |
| `mikrotik_query_bgp_looking_glass` | Búsqueda exacta de prefijos IPv4/IPv6 en `/routing/route` RIB/FIB preservando comunidades BGP y atributos punteados v7 (`bgp.as-path`, `bgp.local-pref`, `bgp.med`, `bgp.ext-communities`, `bgp.large-communities`). |
| `mikrotik_inspect_routing_deep` | Sesiones BFD, conexiones BGP, filtros de enrutamiento v7, rutas inactivas, MPLS/LDP/VPLS, RADIUS saneado y caché DNS pasiva. |
| `mikrotik_run_live_diagnostic` | `ping` acotado (`1..5` paquetes) o `traceroute` (`1..30` saltos) con RTT/pérdida y validación de `ip_version`. |
| `mikrotik_run_360_diagnostics` | Diagnóstico compuesto: pings DF multi-MTU (`64`/`512`/`1500B`), logs recientes correlacionados y Torch acotado en interfaz de salida. |
| `mikrotik_profile_router_performance` | `/tool/profile` (bloqueado si CPU `>= 95%` salvo forzado), FastPath/FastTrack/L3HW y alertas de núcleo único (`>= 90%`). |

### ISP, Anomalías, Cumplimiento, Drift y Documentación (`10` Solo Lectura)

| Herramienta | Propósito |
| :--- | :--- |
| `mikrotik_detect_traffic_anomalies` | Uso de conntrack IPv4 y `/ipv6/firewall/connection` con cuotas equilibradas IPv4/IPv6, contadores `Map` seguros ante prototipos, principales orígenes/destinos con `orig-rate`/`repl-rate` reales + delta de 2 muestras (`threshold_packets`/`threshold_pps`), indicadores de flood SYN/UDP y propagación de truncamiento `> 5 MiB` / 2.ª muestra vía `warning` opcional válido por esquema. |
| `mikrotik_inspect_isp_services` | Subsistemas ISP/enterprise (`ppp_bras` con `.proplist` estricto sin secretos sobre `ppp/secret`, `ipam_pools`, `qos_queues`, `switching_rogue_dhcp`, `sdwan_tunnels`, `wifi_rf`). |
| `mikrotik_get_router_logs` | Entradas de log de RouterOS filtradas por severidad, tópico y texto con redacción recursiva de secretos. |
| `mikrotik_run_cis_audit` | Benchmark canónico CIS RouterOS v7 de `36` directivas (`base`, `isp`, `corp`, `all`), estrictamente `FAIL_CLOSED`. |
| `mikrotik_check_fleet_cves` | Correlaciona versiones RouterOS de la flota con NIST NVD v2.0 + CVEs semilla offline (CVSS `v4.0 -> v2.0`). |
| `mikrotik_export_compliance_sarif` | Exporta localmente (`0600`) **SARIF 2.1.0** o **RoSGrid Federation Bundle v1** con digest SHA-256 (cero envío externo). |
| `mikrotik_router_triage_snapshot` | Instantánea NOC en una sola llamada (salud, logs críticos, drops L1, estado de routing y `alerts[]` sintetizadas). |
| `mikrotik_diff_config` | Instantánea REST declarativa dual y diff firmado (`SHA-256` + firma **Ed25519** separada `<baseline>.sig`). |
| `mikrotik_search_docs` | Búsqueda SSRF con lista blanca y agente `undici` con fijación DNS en la documentación oficial de MikroTik RouterOS v7 (`manual.mikrotik.com`). |
| `mikrotik_get_doc_topic` | Recupera y limpia una página oficial específica de documentación de MikroTik (`manual.mikrotik.com`) vía agente `undici` DNS-pinned. |

### Mutaciones Opt-In Fail-Closed Safe Mode (`4` Herramientas — Ocultas por Defecto)

| Herramienta | Propósito y Barreras Integradas |
| :--- | :--- |
| `mikrotik_plan_network_change` | Crea propuesta de un solo uso (`TTL 5 min`: clásica, multipaso `1..10` ops o `9` blueprints tipados) con `/rest/console/inspect` previo y vista de rollback LIFO. |
| `mikrotik_apply_planned_change` | Ejecuta Safe Mode 60s (`dry_run: true`, vinculación `principal_id` con `PROPOSAL_PRINCIPAL_MISMATCH`, mutex por router y validación de `safemode_seconds` antes de consumir la propuesta, rollback por scheduler `/system/clock + 60s`, guardia `NON_RECONSTRUCTIBLE_DELETE` + rollback `DELETE` intersectado con `ConsoleSchemaInspector`, rearmado de scheduler tras compensación parcial REST `4xx`, timeouts LIFO proporcionales, `verify_ping_target` y `elicitation` adaptativa `MIKROTIK_APPROVAL_MODE`). |
| `mikrotik_plan_cis_remediation` | Compila hallazgos CIS fallidos en propuestas Safe Mode conscientes de versión (`7.13–7.23` vs `>= 7.24`, exige `mikrotik:audit` + `mikrotik:mutate`), rechazando `mgmt_interface_list="all"`, derivando `CIS-1.06` a manual sin `management_cidr` y separando menús protegidos como manuales. |
| `mikrotik_reconnect_pppoe_session` | Previsualización y reconexión dirigida de una sola sesión PPPoE activa (`pppoe_username`, `reason`, `confirm: true` explícito) reverificando la sesión dentro del mutex por router. |

---

## 3. Nueve Blueprints Tipados y Safe Mode 60s Multipaso

`mikrotik_plan_network_change` incluye **9 blueprints tipados**:
- `firewall_address_list_entry` (`ip[v6]/firewall/address-list`) · `wireguard_peer_onboard` (`interface/wireguard/peers`) · `vlan_interface_provision` (`interface/vlan` + `ip/address`)
- `nat_port_forward` (`ip/firewall/nat`) · `bgp_peer_admin_state` (`routing/bgp/connection`) · `dhcp_static_lease` (`ip/dhcp-server/lease`)
- `dns_static_record` (`ip/dns/static`) · `ntp_client_hardening` (`system/ntp/client`) · `remote_syslog_siem` (`system/logging/action` + **1 regla `/system/logging` separada por tópico** para semántica OR, fail-closed si `action_name` ya existe, resolución en vivo de versión RouterOS al omitirse para no enviar `remote-log-format=syslog` a `7.13–7.17` y limpieza de prefijos `[mcp-sm:...]` tras el desarmado)

### Doble Bloqueo y 24 Menús Destructivos Bloqueados Permanentemente
Incluso con `MIKROTIK_ENABLE_MUTATIONS=true` + `allow_writes: true` por router:
- Cada comando inverso LIFO se envuelve en `:do { ... } on-error={}` + `/system/scheduler remove`, empleando `PATCH` con cadena vacía en la compensación activa de `ip/service`, preservando la posición exacta de reglas de firewall/routing/colas (incluidos anclajes `place-before=*NEXT_ID` al final de cadenas de 2 reglas, excluyendo filas `dynamic`), ordenando los pasos acotados del scheduler de rollback en orden LIFO real, aplicando timeouts de limpieza LIFO proporcionales (`>= 15s` o `steps * 5s`), gestionando HTTP `500` `INSUFFICIENT_POLICY` de forma definitiva y detectando `SAFE_MODE_ALREADY_REVERTED`.
- La aprobación adaptativa (`MIKROTIK_APPROVAL_MODE`: `auto` | `elicitation-required` | `code-only`) lanza diálogo UI `elicitation` en clientes `stdio`, cae limpiamente a `confirmation_code` en HTTP sin estado y separa códigos de error fail-closed de elicitación (`ELICITATION_DECLINED`, `ELICITATION_CANCELED`, `ELICITATION_UNAVAILABLE_ON_TRANSPORT`, `ELICITATION_TRANSPORT_ERROR`) en `apply_planned_change` y `reconnect_pppoe_session` para hosts headless/daemon.
- **15 Singletons Curados y `on-link` Booleano Estricto:** `CANONICAL_SINGLETON_MENUS` cubre `15` singletons mutables seguros de RouterOS v7 (incl. `ipv6/nd/prefix/default`, `interface/bridge/settings`, `ip/dhcp-server/config`, `system/ntp/server`) con errores accionables `SINGLETON_REQUIRES_POST_SET` / `SINGLETON_DELETE_UNSUPPORTED` en `PATCH`/`DELETE`, y habilita `on-link` estrictamente booleano (`yes|no|true|false`, RFC 4861, `SAFE_NON_SCRIPT_MENU_ATTRS`) únicamente en `ipv6/nd/prefix` e `ipv6/nd/prefix/default` manteniendo fail-closed (`-32602`) valores no booleanos y todos los atributos reales `on-*` / `*-script`.
- **24 menús destructivos** (`system/reset-configuration`, `system/license`, `disk/format-drive`, `user`, `certificate`, `system/reboot`, `system/shutdown`, `system/backup`, `system/package`, `system/console`, `system/clock`, `system/routerboard/settings`, `file`, `console`, `import`, `system/script`, `system/scheduler`, `snmp/community`, `container`, `container/envs`, `ip/ipsec/key`, `tool/fetch`, `tool/e-mail`, `tool/sms`) y todos los atributos reales `on-*` / `*-script` se **rechazan incondicionalmente**.

---

## 4. Prompts SOP (`9` RO / `10` RW) y Recursos `mikrotik://` (`5` RO / `6` RW)

- **Prompts (`sop_*`):** `sop_router_health_and_triage`, `sop_wan_routing_bgp_ospf_instability`, `sop_security_cis_audit_and_drift`, `sop_topology_l2_and_poe_upgrade_plan`, `sop_cve_and_log_incident_response`, `sop_mikrotik_docs_grounding`, `sop_cpu_saturation_triage`, `sop_cgnat_conntrack_exhaustion`, `sop_radius_pppoe_and_mpls_diagnostics`, más el opt-in RW `sop_safe_change_plan_and_safemode`.
- **Recursos (`mikrotik://`):** `mikrotik://skill/noc-operator` (`< 20 KB`), `mikrotik://fleet/inventory`, `mikrotik://fleet/topology/l2`, `mikrotik://ui/topology-l2` (widget HTML/SVG WCAG 2.1 AA con CSP SHA-256, aristas SVG curvas bidireccionales `A <-> B`, filas de estado vacío, `aria-expanded`/`aria-live="polite"` y `prefers-color-scheme: light`), `mikrotik://ui/cis-scorecard` (widget scorecard WCAG 2.1 AA con CSP SHA-256, filas de estado vacío, paginación accesible y adaptación a modo claro), más el opt-in RW `mikrotik://mutation/blueprints`.

# Tools, Perfiles y Safe Mode (`28` Tools MCP)

`@sinfallas/mcp-proxmox-rest` expone **28 tools SRE orientadas a intención** (`23` de solo lectura/planificación/exportación + `5` mutaciones *opt-in fail-closed*). Cada tool devuelve salidas duales validadas `content` + `structuredContent` (`ToolOutputEnvelopeSchema`) con cero stubs `NOT_CONFIGURED` en el runtime en vivo.

---

## 1. Perfiles de Herramientas (`PROXMOX_TOOLSET_PROFILE`)

| Perfil | Herramientas y Modo | Alcance Incluido |
| :--- | :---: | :--- |
| `sre-ro` *(por defecto)* | **`15`** · Solo Lectura | Salud del clúster, almacenamiento Ceph/ZFS, cargas, firewall, HA, diagnóstico 360, consulta RO con denylist, datastores PBS, cobertura de respaldos, snapshots/huérfanos, blast radius, logs de tareas y grounding oficial API/Admin Guide PVE/PBS (`2`) |
| `secops-audit` | **`12`** · Solo Lectura / Export | Auditoría CIS de `30` directivas, escaneo CVE offline/NVD, drift Ed25519, exportación SARIF 2.1.0, planificación de remediación, exportación IaC/Ansible y grounding oficial de docs PVE/PBS (`2`) |
| `pbs-backup` | **`10`** · Solo Lectura (+ snapshot/backup opt-in) | Salud de datastores PBS, cobertura RPO/verify, snapshots vencidos, logs de tareas, grounding oficial de docs PVE/PBS (`2`) y opt-in `proxmox_manage_snapshot` + `proxmox_trigger_backup_or_verify` |
| `vmware-migration` | **`13`** · Solo Lectura / Plan | Auditoría pre/post migración VMware→Proxmox, validaciones de storage/red/cargas/respaldos, blast radius, plan y bundle de remediación más grounding oficial de docs PVE/PBS (`2`) |
| `full` | **`28`** · Todas las Tools | Superficie completa de diagnóstico, auditoría, grounding oficial de docs (`2`), Safe Mode (`5` mutaciones) y conector REST Semaphore opt-in (siempre sujeta a `PROXMOX_ALLOW_WRITES` + RBAC) |

---

## 2. Catálogo Completo de las 28 Tools

### Diagnóstico de Flota Solo Lectura, PBS y Grounding Oficial de Docs (`15` Tools)

| Tool | Alcance | Propósito |
| :--- | :--- | :--- |
| `proxmox_list_targets` | `proxmox:read` | Lista destinos PVE, PBS y **PDM** solo lectura (`kind: 'pdm'`) configurados con el estado en vivo del *circuit breaker* (`CLOSED`/`OPEN`/`HALF_OPEN`). |
| `proxmox_get_cluster_health` | `proxmox:read` | Quorum Corosync, nodos en línea o bajo presión, tareas fallidas y expiración de certificados TLS (`<= 30d`). |
| `proxmox_inspect_storage_and_ceph` | `proxmox:read` | Pools ZFS, salud/OSDs de Ceph, pools LVM/NFS con alta ocupación (`>= 85%`), fallos SMART y discos huérfanos. |
| `proxmox_inspect_workloads` | `proxmox:read` | Inventario paginado (`<= 100`) de VMs QEMU y LXC detectando LXC privilegiados, falta de guest-agent, bloqueos y tags IaC. |
| `proxmox_inspect_network_and_firewall` | `proxmox:read` | Postura del firewall de datacenter/nodo y exposición abierta `0.0.0.0/0` en puertos administrativos (`22`, `8006`, `8007`). |
| `proxmox_inspect_ha_and_replication` | `proxmox:read` | Supervivencia de quorum y cálculo determinista de margen de falla `N+1` en RAM. |
| `proxmox_run_360_diagnostics` | `proxmox:read` | Triaje SRE correlacionado en una sola llamada combinando clúster, almacenamiento, discos físicos/SMART, estado de Ceph, cargas, firewall, snapshots VM/LXC y **correlación cruzada automática PVE ↔ PBS**. |
| `proxmox_query_readonly` | `proxmox:read` | Consulta `GET /api2/json/*` protegida por 5 barreras y denylist con decodificación URL iterativa 3x + bloqueo de delimitadores `NFKC` (`readonlyGuard.ts`) y límite estricto de paginación (`limit <= 100`). |
| `proxmox_inspect_pbs_datastores` | `proxmox:read` | Capacidad de datastores PBS, factor de deduplicación, antigüedad de GC/verify y política de *prune*. |
| `proxmox_audit_backup_coverage` | `proxmox:read` | **Correlación cruzada automática PVE ↔ PBS** contrastando huéspedes PVE contra snapshots de datastores PBS para detectar cargas desprotegidas, datastores degradados y violaciones de RPO/verificación. |
| `proxmox_inspect_snapshots_and_orphans` | `proxmox:read` | Identifica snapshots antiguos (`> umbral`), invitados bloqueados y discos huérfanos. |
| `proxmox_get_task_logs` | `proxmox:read` | Obtiene historial paginado de tareas UPID y colas de logs redactadas en nodos PVE o PBS `localhost`. |
| `proxmox_semaphore_list_templates` | `proxmox:read` | Descubre templates Ansible curados permitidos en Semaphore UI vía HTTPS REST (opt-in). |
| `proxmox_search_docs` | `proxmox:read` | `RO_OPEN_WORLD` (los `5` perfiles): busca en los esquemas REST API oficiales de PVE (`pve.proxmox.com/pve-docs/api-viewer/apidoc.js`, `486` rutas / `716` métodos, `343 KB` gzip) y PBS (`pbs.proxmox.com/docs/api-viewer/apidoc.js`, `255` rutas / `374` métodos, `114 KB` gzip) más capítulos curados de la Admin Guide con extracción JSON lineal balanceada sin `eval`, caché positiva `24h`, *cooldown* negativo `5m`, *in-flight coalescing* y soporte *air-gap* en nodo PVE local (`:8006/pve-docs/api-viewer/apidoc.js`, `source: 'local_node'`). |
| `proxmox_get_doc_topic` | `proxmox:read` | `RO_OPEN_WORLD` (los `5` perfiles): devuelve contratos completos estructurados de endpoints REST (métodos, parámetros, tipos, retornos, permisos y URL profunda canónica) o extractos limpios en texto plano (`256..32000` caracteres) de capítulos HTML oficiales `pve-docs/` y `pbs.proxmox.com/docs/` bajo validación estricta HTTPS `:443` DNS/SSRF (`<= 8 MiB` `apidoc.js`, `<= 2 MiB` HTML, `PROXMOX_OFFLINE=true` fail-closed). |

### Auditoría, Riesgo, Planificación y Exportación (`8` Tools)

| Tool | Alcance | Propósito |
| :--- | :--- | :--- |
| `proxmox_run_cis_audit` | `proxmox:audit` | Evalúa `30` directivas CIS PVE + PBS con `FAIL_CLOSED` estricto ante HTTP `403`. |
| `proxmox_check_fleet_cves` | `proxmox:audit` | Contrasta `pve-manager`, `proxmox-backup-server`, `qemu` y `ceph` contra catálogo offline + NVD v2.0 opt-in. |
| `proxmox_diff_config` | `proxmox:audit` | Normaliza configuración sin contadores volátiles y verifica *drift* contra línea base `0600` `.sha256` + firma Ed25519 opcional. |
| `proxmox_evaluate_change_blast_radius` | `proxmox:read` | Clasifica impacto en quorum, RAM `N+1`, Ceph y drift IaC (`LOW`, `MEDIUM`, `HIGH`, `DESTRUCTIVE`). |
| `proxmox_audit_vmware_migration` | `proxmox:read` | Verifica lista de chequeo pre/post migración VMware→Proxmox (VirtIO/SCSI/EFI, VLAN/SDN, almacenamiento, guest-agent, respaldo PBS). |
| `proxmox_export_compliance_sarif` | `proxmox:audit` | Escribe archivo local `0600` SARIF 2.1.0 (redactado `SEC-06`) + Bundle de Federación Ops/[HostGrid](../hostgrid/index.md) v1 + sidecars `.sha256`. |
| `proxmox_plan_remediation` | `proxmox:read` | Genera plan firmado **HMAC-SHA256 canónico** (`v1.2.1`: vincula `endpoint`, `method`, `bodySha256` y `nonce` atómico único, `TTL <= 300s`), código de aprobación con `timingSafeEqual` y snippet HCL `bpg/proxmox` para recursos gestionados por IaC. |
| `proxmox_export_remediation_bundle` | `proxmox:audit` | Genera inventario dinámico Ansible, **`4` playbooks curados de Semaphore** (`CURATED_SEMAPHORE_PLAYBOOKS`) filtrados automáticamente por dominio CIS (`PVE-SEC`, `PVE-HA`, `PVE-STOR`, `PBS-BAK`) y bundle HCL OpenTofu `bpg/proxmox`. |

### Mutaciones Safe Mode Opt-In Fail-Closed (`5` Tools)

| Tool | Alcance | Barreras por Defecto |
| :--- | :--- | :--- |
| `proxmox_apply_planned_change` | `proxmox:mutate` | Callbacks Safe Mode vivos por defecto (`src/proxmox/liveSafeMode.ts` + `ProxmoxRestClient.putJson`) cableados automáticamente en `serve`: HMAC canónico (`endpoint`/`method`/`bodySha256`/`nonce` único + `timingSafeEqual` y `TTL <= 300s`), `PROXMOX_APPROVAL_MODE`, consulta autoritativa en vivo de tags protegidos en `/config`, snapshot VM/LXC o respaldo previo, `POST`/`PUT` + polling UPID, verificación `GET` post-fix, rollback automático (`rolledBack` veraz), guardia denylist y rechazo permanente de escritura sobre `kind: 'pdm'`. |
| `proxmox_manage_snapshot` | `proxmox:mutate` | `dry_run=true` por defecto; `create` / `rollback` / `delete` protegidos por tags y polling UPID acotado. |
| `proxmox_trigger_backup_or_verify` | `proxmox:mutate` | `dry_run=true` por defecto; dispara `vzdump` en PVE o `verify` en PBS con polling UPID acotado. |
| `proxmox_live_migrate_workload` | `proxmox:mutate` | `dry_run=true` por defecto; bloquea tags protegidos y evaluaciones de blast-radius `DESTRUCTIVE` antes de migrar en vivo. |
| `proxmox_semaphore_run_template` | `proxmox:semaphore` | Exige `SEMAPHORE_ALLOWED_TEMPLATE_IDS` y un recibo previo `--check` (`dry_run_task_id`) antes de ejecutar `apply`. |

---

## 3. Triple Bloqueo de Escritura y Polling UPID Acotado

Cada mutación valida **los tres bloqueos** antes de enviar cualquier petición HTTP remota:

1. Variable global `PROXMOX_ALLOW_WRITES=true` (`false` por defecto).
2. `allow_writes: true` por destino dentro del inventario `0600`.
3. Alcance RBAC autenticado (`proxmox:mutate` o `proxmox:semaphore`).

Las operaciones reales en Proxmox que devuelven un UPID son monitoreadas mediante `pollUpidTask` sobre `/api2/json/nodes/{node}/tasks/{upid}/status` con tope `maxPolls <= 60`, recuperando colas `/log` redactadas y fallando cerrado (`TRANSPORT_ERROR`, exit code `4`) ante timeout o `exitstatus !== 'OK'`.

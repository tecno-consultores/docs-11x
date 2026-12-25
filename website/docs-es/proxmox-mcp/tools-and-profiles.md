# Tools, Perfiles y Safe Mode (`29` Tools MCP)

`@sinfallas/mcp-proxmox-rest` expone **29 tools SRE orientadas a intención** (`23` de solo lectura/planificación/exportación + `6` mutaciones Safe Mode v2 *opt-in fail-closed*). Las `29` herramientas imponen esquemas estrictos de entrada Zod por herramienta (`src/mcp/toolSchemas.ts`) y devuelven salidas duales validadas `content` + `structuredContent` (`ToolOutputEnvelopeSchema`) con cero stubs `NOT_CONFIGURED` en el runtime en vivo.

---

## 1. Perfiles de Herramientas (`PROXMOX_TOOLSET_PROFILE`)

| Perfil | Herramientas y Modo | Alcance Incluido |
| :--- | :---: | :--- |
| `sre-ro` *(por defecto)* | **`15`** · Solo Lectura | Salud del clúster, almacenamiento Ceph/ZFS, cargas, firewall, HA, diagnóstico 360, consulta RO con denylist, datastores PBS, cobertura de respaldos, snapshots/huérfanos, blast radius, logs de tareas y grounding oficial API/Admin Guide PVE/PBS (`2`) |
| `secops-audit` | **`12`** · Solo Lectura / Export | Auditoría CIS de `30` directivas, escaneo CVE offline/NVD, drift Ed25519, exportación SARIF 2.1.0, planificación de remediación, exportación IaC/Ansible y grounding oficial de docs PVE/PBS (`2`) |
| `pbs-backup` | **`10`** · Solo Lectura (+ snapshot/backup opt-in) | Salud de datastores PBS, cobertura RPO/verify, snapshots vencidos, logs de tareas, grounding oficial de docs PVE/PBS (`2`) y opt-in `proxmox_manage_snapshot` + `proxmox_trigger_backup_or_verify` |
| `vmware-migration` | **`13`** · Solo Lectura / Plan | Auditoría pre/post migración VMware→Proxmox, validaciones de storage/red/cargas/respaldos, blast radius, plan y bundle de remediación más grounding oficial de docs PVE/PBS (`2`) |
| `full` | **`29`** · Todas las Tools | Superficie completa de diagnóstico, auditoría, grounding oficial de docs (`2`), Safe Mode (`6` mutaciones incl. `proxmox_provision_guest`) y conector REST Semaphore opcional legacy (siempre sujeta a `PROXMOX_ALLOW_WRITES` + RBAC) |

---

## 2. Catálogo Completo de las 29 Tools

### Diagnóstico de Flota Solo Lectura, PBS y Grounding Oficial de Docs (`15` Tools)

| Tool | Alcance | Propósito |
| :--- | :--- | :--- |
| `proxmox_list_targets` | `proxmox:read` | Lista destinos PVE, PBS y **PDM** solo lectura (`kind: 'pdm'`) configurados con el estado en vivo del *circuit breaker* (`CLOSED`/`OPEN`/`HALF_OPEN`). |
| `proxmox_get_cluster_health` | `proxmox:read` | Quorum Corosync, nodos en línea o bajo presión, resumen compacto aditivo `nodes[]` (`cpuCores`, `ramTotalGb`, `ramUsedGb`, `ramAvailGb`), tareas fallidas y expiración de certificados TLS (`<= 30d`). |
| `proxmox_inspect_storage_and_ceph` | `proxmox:read` | Pools ZFS, salud/OSDs de Ceph, resumen compacto aditivo `storages[]` (`totalGb`, `usedGb`, `availGb`, `content`), pools LVM/NFS con alta ocupación (`>= 85%`), fallos SMART y discos huérfanos. |
| `proxmox_inspect_workloads` | `proxmox:read` | Inventario paginado (`<= 100`) de VMs QEMU y LXC detectando LXC privilegiados, falta de guest-agent, bloqueos y tags IaC. |
| `proxmox_inspect_network_and_firewall` | `proxmox:read` | Resumen aditivo por nodo `bridges[]` (`node`, `iface`, `active`, `cidr`/`address`, `vlanAware`, `bridgePorts`), postura del firewall de datacenter/nodo y exposición abierta `0.0.0.0/0` en puertos administrativos (`22`, `8006`, `8007`). |
| `proxmox_inspect_ha_and_replication` | `proxmox:read` | Supervivencia de quorum y cálculo determinista de margen de falla `N+1` en RAM. |
| `proxmox_run_360_diagnostics` | `proxmox:read` | Triaje SRE correlacionado en una sola llamada combinando clúster (`nodes[]`), almacenamiento (`storages[]`), discos físicos/SMART, estado de Ceph, cargas, red (`bridges[]`) y firewall, snapshots VM/LXC y **correlación cruzada automática PVE ↔ PBS**. |
| `proxmox_query_readonly` | `proxmox:read` | Consulta `GET` protegida por 5 barreras y denylist con prefijo obligatorio `/api2/json/` (estrictamente fail-closed, sin auto-prefijado), mapa de parámetros `query` en lista blanca (`READONLY_ALLOWED_QUERY_KEYS`, incl. `content`, `timeframe`, `cf`, `target`), decodificación URL iterativa 3x + bloqueo de delimitadores `NFKC` (`readonlyGuard.ts`) y límite estricto de paginación (`limit <= 100`). |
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
| `proxmox_diff_config` | `proxmox:audit` | Normaliza líneas base y configuración actual (conservando `cpu` para detectar deriva de asignación de CPU), fallando en cerrado si falta el sidecar `0600` `.sha256` adyacente, más verificación opcional de firma Ed25519. |
| `proxmox_evaluate_change_blast_radius` | `proxmox:read` | Clasifica impacto en quorum, RAM `N+1`, Ceph y drift IaC (`LOW`, `MEDIUM`, `HIGH`, `DESTRUCTIVE`). |
| `proxmox_audit_vmware_migration` | `proxmox:read` | Verifica lista de chequeo pre/post migración VMware→Proxmox (VirtIO/SCSI/EFI, VLAN/SDN, almacenamiento, guest-agent, respaldo PBS). |
| `proxmox_export_compliance_sarif` | `proxmox:audit` | Calcula los informes CIS en el servidor (sin `cis_report` suministrado por cliente), confina escrituras vía `realpath` dentro de `PROXMOX_EXPORT_DIR` y escribe atómicamente `0600` (`O_CREAT \| O_EXCL \| O_NOFOLLOW`) SARIF 2.1.0 (redactado `SEC-06`) + Bundle de Federación Ops/[HostGrid](../hostgrid/index.md) v1 + sidecars `.sha256`. |
| `proxmox_plan_remediation` | `proxmox:read` | **Safe Mode v2:** Almacena planes firmados **HMAC-SHA256 canónicos** (vinculando `method`, `endpoint`, `bodySha256`, `guest` y `nonce` único) junto a una copia congelada del lado servidor de `plannedBody` en un `PlanStore` acotado de un solo uso (`<= 256` entradas, `TTL <= 300s`) para hidratación por `plan_id` al aplicar. Devuelve únicamente `plan_id` y metadatos públicos — **nunca** `approvalCode`, `signatureHex` ni `plannedBody` — más snippets HCL `bpg/proxmox` para recursos IaC. |
| `proxmox_export_remediation_bundle` | `proxmox:audit` | Genera inventario dinámico Ansible, **`4` playbooks curados de Semaphore** (`CURATED_SEMAPHORE_PLAYBOOKS`) filtrados automáticamente por dominio CIS (`PVE-SEC`, `PVE-HA`, `PVE-STOR`, `PBS-BAK`) y bundle HCL OpenTofu `bpg/proxmox`. |

### Mutaciones Safe Mode Opt-In Fail-Closed (`6` Tools)

| Tool | Alcance | Barreras por Defecto |
| :--- | :--- | :--- |
| `proxmox_provision_guest` | `proxmox:mutate` | **Perfil `full`, `dry_run=true` por defecto, Safe Mode v2 + `PlanStore` (`100%` `PVEAPIToken`, reemplazando `bpg/proxmox`):** Calcula el margen real de RAM disponible en Linux (`memory.available` → `total - used` → `memory.free`) evitando falsos rechazos por *page cache* recuperable. Aprovisiona **LXCs** sin privilegios mediante `ostemplate` (plantillas oficiales Ubuntu 26.04 + `ssh-public-keys`) o **clonado curado de plantillas LXC** (`template_vmid`, mutuamente excluyente con `ostemplate`, `POST /api2/json/nodes/{node}/lxc/{template_vmid}/clone` con `full: 1`), y **VMs QEMU Cloud-Init** (`sshkeys` URL-encoded + `ipconfig0` + `start: true`, 100% desatendido). En clones de plantilla LXC, el pre-vuelo exige `template === 1` y bloquea plantillas privilegiadas (`unprivileged === 0`) salvo `approve_privileged_lxc: true`; `ssh_public_keys` es opcional exclusivamente en clones LXC y se rechaza fail-closed (`INVALID_CONFIG`) si se envía (la API REST de PVE hereda las llaves horneadas en la plantilla); `PUT /resize` (solo crecimiento) sobre `rootfs` corre únicamente cuando `disk_gb` se especifica explícitamente (heredando el tamaño de la plantilla si se omite y rechazando reducciones fail-closed). Como Proxmox `PVE::LXC` rechaza `features` desde API tokens (`500 only root can set 'features' config`), `require_docker_features: true` **nunca envía `features`**: al crear desde `ostemplate` deja el CT apagado (`start: false`) con `manual_next_step` (`Nesting + keyctl`), mientras que en clones LXC cuya plantilla ya declara `nesting=1` y `keyctl=1`, omite `manual_next_step` y `start: true` arranca el CT directamente. Soporta parámetros opcionales firmados en `bodySha256`: `swap_mb` (`0..1048576`) y `nameserver` (lista IPv4/IPv6 validada) exclusivos de `kind: "lxc"` (fail-closed en QEMU), y `onboot` y `description` (`<= 512` caracteres imprimibles) en LXC y QEMU (`network.firewall` por defecto `true`, `firewall=1`). Concluye cada creación verificando cobertura viva en **PBS**. |
| `proxmox_apply_planned_change` | `proxmox:mutate` | **Safe Mode v2 (Breaking, `src/proxmox/liveSafeMode.ts`):** Acepta únicamente `plan_id` (eliminados `signed_plan` del cliente y el auto-aprobable `explicit_approved`) e **hidrata automáticamente `endpoint`, `method` y `body` omitidos desde `PlanStore` en servidor**, manteniendo validación anti-tampering estricta (`PERMISSION_DENIED`) si cualquier campo enviado difiere del plan firmado HMAC. Bajo `PROXMOX_APPROVAL_MODE=code-only` (defecto), emite un código Base32 independiente de 128 bits exclusivamente por `stderr` del servidor; bajo `elicitation-required`, invoca `elicitInput` real del SDK MCP (`APPROVAL_UNAVAILABLE` si el cliente no lo soporta); `auto` es **exclusivo de stdio** (rechazado en HTTP con `EXIT_CONFIG`). Toma `guest` exclusivamente del plan firmado (`enable_guest_firewall` apunta a `/api2/json/nodes/{n}/{qemu\|lxc}/{id}/firewall/options`), valida tags protegidos autoritativamente antes de cualquier snapshot y conserva `preSnapshotId`. En storage sin soporte de snapshots (`dir`/`raw`), aplica **fallback reactivo `config-only` (`cfg_*`)** acotado a `PUT /api2/json/nodes/{node}/{qemu\|lxc}/{vmid}/(config\|firewall/options)`, capturando solo las claves mutadas, emitiendo `snapshot_fallback: "config_only_storage_unsupported"` en `warnings` y revirtiendo vía `executeConfigRollback` (restaurando valores previos y enviando `delete` para claves nuevas) — manteniendo `FAIL_CLOSED` estricto en `POST`, operaciones de disco, HTTP `401`/`403` y `UPID_TIMEOUT`. Devuelve `applied: 'unknown'` ante `UPID_TIMEOUT` sin auto-rollback destructivo y rechaza permanentemente escrituras en `kind: 'pdm'`. |
| `proxmox_manage_snapshot` | `proxmox:mutate` | `dry_run=true` por defecto (previsualizaciones permitidas sin `PROXMOX_ALLOW_WRITES=true`, cero llamadas mutantes); `create` / `rollback` / `delete` protegidos por tags y polling UPID acotado. |
| `proxmox_trigger_backup_or_verify` | `proxmox:mutate` | `dry_run=true` por defecto (previsualizaciones permitidas sin `PROXMOX_ALLOW_WRITES=true`); dispara `vzdump` en PVE o `verify` en PBS con polling UPID acotado. |
| `proxmox_live_migrate_workload` | `proxmox:mutate` | `dry_run=true` por defecto (previsualizaciones permitidas sin `PROXMOX_ALLOW_WRITES=true`); bloquea tags protegidos y evaluaciones de blast-radius `DESTRUCTIVE` antes de migrar en vivo. |
| `proxmox_semaphore_run_template` | `proxmox:semaphore` | Conector opcional legacy de Semaphore (`snake_case`: `template_id`, `dry_run_task_id`); impone `SEMAPHORE_ALLOWED_TEMPLATE_IDS` y exige recibo único `--check` con TTL de `15m` + triple bloqueo antes de `apply` (`dry_run=true` permitido sin `PROXMOX_ALLOW_WRITES=true`). |

---

## 3. Triple Bloqueo de Escritura y Polling UPID Acotado

Cada mutación valida **los tres bloqueos** antes de enviar cualquier petición HTTP remota:

1. Variable global `PROXMOX_ALLOW_WRITES=true` (`false` por defecto).
2. `allow_writes: true` por destino dentro del inventario `0600`.
3. Alcance RBAC autenticado (`proxmox:mutate` o `proxmox:semaphore`) — aplicado de forma uniforme tanto en HTTP como en stdio mediante `PROXMOX_STDIO_SCOPES` (que sintetiza un `ScopedPrincipal`, por defecto `proxmox:read,proxmox:audit`).

Las previsualizaciones de solo lectura (`dry_run=true`) están permitidas sin `PROXMOX_ALLOW_WRITES=true` y no ejecutan ninguna llamada mutante de red.

Las operaciones reales en Proxmox que devuelven un UPID son monitoreadas mediante `pollUpidTask` extrayendo el nodo ejecutor directamente del propio UPID (`UPID:<node>:...`), consultando `/api2/json/nodes/{node}/tasks/{upid}/status` con *backoff* exponencial hasta `PROXMOX_TASK_TIMEOUT_MS` (por defecto `600000`, mínimo `180000`), tratando tanto `OK` como `WARNINGS: <n>` como éxito (registrando las advertencias), recuperando colas `/log` redactadas y **sin ejecutar nunca rollback ante `UPID_TIMEOUT`** (devuelve `applied: 'unknown'` junto al UPID y nodo para inspección humana).

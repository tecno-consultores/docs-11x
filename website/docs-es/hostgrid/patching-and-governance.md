# Parcheo Gobernado, Prefetch de Rollback y RBAC en Capa de Servicios

HostGrid impone defensa en profundidad sobre cada mutación de paquetes: los agentes operan **en solo lectura por defecto**, la simulación pre-descarga los paquetes de rollback offline antes de la aprobación humana y cada transición queda sellada en la bitácora WORM inmutable.

---

## 1. Máquina de Estados `PatchPlan` en 5 Fases

```text
  DRAFT ──▶ REPO_PRECHECK ──▶ DRY_RUN_READY ──▶ PENDING_APPROVAL ──▶ APPROVED
                │                  │                    │                │
                ▼                  ▼                    ▼                ▼
         FAILED_PRECHECK    FAILED_DRY_RUN     REJECTED / CANCELLED  CANARY_WAVE
                                                                         │
                                                                         ▼
                                                                ROLLOUT_IN_PROGRESS
                                                                   │            │
                                                                   ▼            ▼
                                                               COMPLETED   ROLLED_BACK
```

1. **Fase 1 — Pre-verificación de Repositorios y GPG (`REPO_PRECHECK` / `FAILED_PRECHECK`):** Los agentes comprueban conectividad a repositorios (`access_ok`) y firmas GPG válidas (`gpg_verified`) antes de simular cambios.
2. **Fase 2 — `Dry-Run` Obligatorio y Prefetch Offline (`DRY_RUN_READY` / `FAILED_DRY_RUN`):** La simulación no destructiva calcula los cambios exactos de versiones e invoca `SaveRollbackCacheWithPrefetch` para almacenar los paquetes previos en `/var/lib/hostgrid/rollback/<plan_id>/`, reportando `rollback_coverage` (`full_offline`, `partial_offline` u `online_only`) en `DryRunReport` y `AgentPatchJobResultRequest`.
3. **Fase 3 — `Maker-Checker` + Step-Up MFA (`PENDING_APPROVAL` → `APPROVED` / `REJECTED` / `CANCELLED`):** Exige aprobación humana explícita con separación de funciones (**`approver != creator`**) y cabecera **Step-Up MFA** (`X-HostGrid-StepUp-Code`: TOTP de 6 dígitos o código de recuperación de 19 caracteres). Cualquier plan puede cancelarse de forma auditable con `POST /api/v1/patching/plans/{plan_id}/cancel`.
4. **Fase 4 — Oleadas Canario Progresivas (`CANARY_WAVE` → `ROLLOUT_IN_PROGRESS` → `COMPLETED`):** Controladas por `canary_percent`, `max_wave_percent` y `max_failed_hosts`. Los agentes solo mutan paquetes si fueron lanzados explícitamente con `--allow-mutation` (`processPendingPatchJobs` respeta cancelación vía `ctx.Err()`); `hostgrid-agent.service` y SysVinit operan con `UMask=0022` (omitiendo `RestrictSUIDSGID` y `ProtectKernelModules` mientras mantienen `0600` en log/PID/FIFO y preservan `/etc/hostgrid` `0750 root:hostgrid` en nodos con relay co-ubicado, conservando `/opt/hostgrid/tools` en `0700`) para que el parcheo SUID, de kernel y scripts `postinst` funcione de forma fiable.
5. **Fase 5 — Rollback `Safe Mode` Desacoplado (`ROLLED_BACK`):** Vigila la salud de servicios críticos en `systemd`, `SysVinit` (con lista negra que impide invocar scripts destructivos de control `halt`, `reboot`, `rc`, `rcS`, `single`, `umountfs`) y `OpenRC`; si falla un servicio o se supera el umbral (`rollback_on_unreachable`), el rollback corre bajo un **contexto desacoplado (`context.WithoutCancel`)** para que cortes o cancelaciones nunca interrumpan la recuperación.

---

## 2. Matriz de Gestores de Paquetes y Prueba Real en Debian

| Gestor | Distribuciones | Prefetch Offline de Rollback (`SaveRollbackCacheWithPrefetch`) | Evidencia de Verificación |
| :--- | :--- | :--- | :--- |
| **`apt` / `dpkg`** | Debian, Ubuntu LTS | `apt-get -q download` en `/var/lib/hostgrid/rollback/<plan_id>/` (SBOM y agentless rastrean también `apt-mark hold` / `Status: hold ok installed`) | Verificado sin mocks con `make test-patching-real` (`scripts/test-patching-real-distros.sh` + `agent/internal/updater/real_deb_test.go`, build tag `real_distro`): actualización real `apt-get`, verificación SUID `04755` / `postinst` `0644` bajo `UMask=0022`, detección Safe Mode y downgrade real `dpkg -i` (`2.0.0 → 1.0.0`) en Debian efímero offline. |
| **`dnf` / `yum`** | RHEL, Rocky, AlmaLinux, Fedora | `dnf download` en la caché de rollback del plan (incl. `var/cache/libdnf5` para caché de rollback DNF5) | Verificación nativa de repos/GPG y rollback fijado por versión. |
| **`zypper`** | SUSE Linux Enterprise, openSUSE | `zypper download` en la caché de rollback del plan | Precheck no interactivo, dry-run con `-v` global (`--non-interactive -v update --dry-run --`) y sintaxis de rollback `pkg=ver`. |
| **`apk`** | Alpine Linux | `apk fetch` en la caché de rollback del plan | Prefetch offline de `.apk` y comprobaciones Safe Mode. |

**Indicadores `rollback_coverage`:**
- `full_offline`: Todas las versiones instaladas de los paquetes objetivo quedaron pre-descargadas y verificadas localmente para rollback *air-gapped*.
- `partial_offline`: Parte de las versiones previas está en caché local; el resto requeriría acceso a repositorio en caso de rollback.
- `online_only`: El rollback depende de disponibilidad de repositorios (se muestra de forma visible antes de la aprobación `Maker-Checker`).

!!! info "Frontera Día 0/Día 1 (`myapt`) frente a Día 2 (`HostGrid`) (`OPS-DEPLOY-GATE-01`)"
    [`myapt`](../myapt/index.md) (`MIT`) gestiona el aprovisionamiento Día 0/Día 1 de repositorios DEB822 (`Signed-By: /etc/apt/keyrings/myapt-*.asc`) e instalación inicial sin compartir código con `HostGrid` (`GPL-3.0-only`). Al existir `/etc/hostgrid/agent.json` en un nodo enrolado (detectado vía `os.stat()` *fail-closed*), `myapt` bloquea automáticamente `upgrade`, `remove`, `autoremove`, `fix`, `hold` y `unhold` (`exit 6`) dirigiendo hacia `propose_patch_plan` (salvo `--allow-managed-host` explícito), manteniendo permitidos `install` y las consultas de solo lectura (incl. `list --held`).

---

## 3. RBAC en Capa de Servicios (`4` Roles)

El control de acceso RBAC se aplica estrictamente en los servicios de dominio Python (`server/app/core/rbac.py`), compartido de forma idéntica por la API REST, la Consola Web y `hostgrid-mcp`:

| Rol | Alcance y Acciones Permitidas | Restricciones Explícitas |
| :--- | :--- | :--- |
| **`viewer`** | Solo lectura de inventario, detalle de host, drift, hallazgos, CVEs, catálogo EOL, reportes (`json`/`sarif`/`markdown`/`html`), telemetría Prometheus `/telemetry`, `list_patch_plans` y verificación de cadena WORM (`verify_worm_audit`). | No puede emitir tokens de enrolamiento, importar snapshots, proponer/aprobar planes ni administrar usuarios, Vault o webhooks. |
| **`operator`** | Todos los permisos de `viewer` más edición de metadatos de hosts, importación `.bundle`/agentless, registro de **nuevos** bundles de herramientas (`POST /api/v1/bundles/register`), ciclo de vida de tokens de enrolamiento, creación/cancelación de borradores `PatchPlan` (`propose_patch_plan`), ejecución de despliegues aprobados y consulta de entregas de alertas. | **No puede aprobar planes** (bloqueado por `APPROVER_OR_ADMIN` y `approver != creator`), **no puede sobrescribir ni reactivar un bundle `(tool_name, version, arch)` existente** (`403 Forbidden` + evento WORM `AU-2`), ni administrar usuarios, rotar claves Vault o importar feeds CVE/EOL. |
| **`approver`** | Todos los permisos de `viewer` más **aprobación o rechazo de propuestas `PatchPlan`** (`APPROVER_OR_ADMIN` + Step-Up MFA obligatorio + `approver != creator`). | No puede crear planes de parcheo (separación de funciones), gestionar usuarios ni administrar Vault/feeds. |
| **`admin`** | Administración completa: ciclo de vida de usuarios RBAC (`/api/v1/users`), importación offline de feeds CVE/EOL y rescaneos asíncronos, rotación del keyring Vault AES-256-GCM (`/api/v1/vault/rotate-secrets` + Step-Up MFA), sobrescritura/reactivación de bundles existentes (`POST /api/v1/bundles/register`), CRUD de webhooks, purga de retención y baja de hosts. | Sigue sujeto a **`approver != creator`** (un admin que crea un `PatchPlan` no puede auto-aprobarlo) y a los triggers de inmutabilidad WORM. |

Siguiente: [Seguridad, DISA STIG y MCP (10)](security-and-mcp.md) · [Inicio Rápido y Despliegue HA](quickstart-and-deployment.md).

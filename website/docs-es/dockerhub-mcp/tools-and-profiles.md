# Tools, Perfiles y Safe Mode (`37` Tools MCP)

`@sinfallas/mcp-dockerhub-rest` expone **37 herramientas orientadas a intención** organizadas en **4 perfiles acotados**, **4 recursos `dockerhub://`** y **4 prompts SOP saneados bajo `SEC-17`**. Cada herramienta devuelve un sobre dual `content` + `structuredContent` validado con Zod `outputSchema`, acotado a `<= 16 KiB` con truncamiento determinista y redacción fail-closed `SEC-06`/`SEC-10`.

---

## 1. Perfiles de Herramientas (`DOCKERHUB_PROFILE`)

| Perfil | Herramientas | Modo por Defecto | Alcance Incluido |
| :--- | :---: | :--- | :--- |
| `sre-ro` *(por defecto)* | **`20`** | Solo Lectura | Descubrimiento de cuentas/orgs, búsqueda pública, límites de descarga, repositorios y tags, manifiestos OCI, comparación de tags, comparación SBOM/DSSE OCI 1.1 (`hub_diff_sbom_attestations`), auditoría de tags inmutables, webhooks y logs de auditoría, postura `HUB-SEC-001..016`, `hub_verify_ops11x_digest`, diff de drift y exportación SARIF 2.1.0 `0600` |
| `release-ops` | **`29`** | Lectura + Escritura Releases (bloqueada) | Todo `sre-ro` (`20`) + creación/actualización de repos, reglas de tags inmutables, creación y plan de borrado de webhooks, planes Safe Mode de borrado y poda por política (`hub_prune_tags_plan`), inspección y ejecución de planes (`hub_execute_safe_plan`) |
| `admin-ops` | **`36`** | Lectura + Escritura Admin (bloqueada) | Todo `release-ops` (`29`) + cambios de visibilidad (`D4`), inventario/creación/plan de revocación de PAT/OAT (`D6`/`D7`), grupos/miembros de org y permisos RBAC de repositorios |
| `full` | **`37`** | Superficie Completa (bloqueada) | Todo `admin-ops` (`36`) + planificación de borrado de repositorio (`hub_delete_repository_plan`, protegida adicionalmente por `D5` `DOCKERHUB_ALLOW_REPO_DELETE=true`) |

Todas las herramientas mutantes permanecen bloqueadas por defecto (`DOCKERHUB_ALLOW_WRITES=false`) independientemente del perfil hasta que el operador active explícitamente el opt-in.

---

## 2. Catálogo Completo de las 37 Herramientas

### `sre-ro` — Diagnóstico Solo Lectura, Inspección OCI y SecOps (`20` Tools)

| Tool | Propósito |
| :--- | :--- |
| `hub_whoami` | Verifica la identidad activa en Docker Hub, alcances y conectividad de la cuenta. |
| `hub_list_accounts` | Lista las cuentas configuradas desde entorno o inventario `0600` con el estado del *circuit breaker*. |
| `hub_search_public` | Busca repositorios públicos en Docker Hub con paginación acotada. |
| `hub_get_rate_limits` | Inspecciona cuotas vivas de descarga OCI (`RateLimit-Limit` / `RateLimit-Remaining`) y límites de la API Hub. |
| `hub_list_repositories` | Lista repositorios de un namespace con paginación acotada. |
| `hub_get_repository` | Recupera metadatos, visibilidad, conteo de descargas y descripción del repositorio. |
| `hub_list_tags` | Lista tags del repositorio con digest, tamaño, arquitectura y marcas temporales de push/pull. |
| `hub_get_tag` | Inspecciona metadatos detallados y digests por plataforma de un tag específico. |
| `hub_inspect_oci_manifest` | Obtiene el índice de manifiesto OCI multi-arch, digests por plataforma, etiquetas de configuración y *referrers* vía `registry-1.docker.io`. |
| `hub_compare_tags` | Compara arquitecturas, digests, tamaños y etiquetas entre dos tags. |
| `hub_diff_sbom_attestations` | Compara SBOMs CycloneDX/SPDX y attestations DSSE entre dos tags vía OCI 1.1 Referrers API, attestations embebidas en índice o fallback `sha256-<hex>` (tope `<= 2 MiB`; diffs deterministas de paquetes/firmantes; soporta registros extra opt-in). |
| `hub_get_immutable_tags` | Consulta las reglas configuradas de tags inmutables en Docker Hub. |
| `hub_verify_immutable_tags` | Verifica los tags activos contra políticas esperadas de inmutabilidad (`D3`). |
| `hub_list_webhooks` | Lista los webhooks configurados del repositorio (redactando secretos de callback). |
| `hub_get_webhook_history` | Inspecciona el historial acotado de entregas de un webhook. |
| `hub_list_audit_logs` | Consulta registros acotados de auditoría del namespace/organización. |
| `hub_audit_security_posture` | Ejecuta la evaluación determinista de postura `HUB-SEC-001..016` (devolviendo `SKIPPED` ante falta de evidencia — cero `PASS` fijos). |
| `hub_verify_ops11x_digest` | Verifica digests `@sha256:` activos y de rollback `N-1` contra `OPS-IMG-SYNTHETIC-DIGEST` y `OPS-BACKUP-BEFORE-MUTATE-01`. |
| `hub_diff_namespace_state` | Compara el estado vivo del namespace contra una instantánea canónica de drift `0600` (SHA-256 + Ed25519 opcional). |
| `hub_export_compliance_sarif` | Exporta SARIF 2.1.0 `0600` redactado bajo `SEC-06` + sidecar `.sha256` para [`qa-11x-hub`](../qa-11x/repos/qa-11x-hub.md), reenviando `baseline_file` y `ed25519_public_key_file` opcionales para evaluar la deriva `HUB-SEC-016` directamente dentro de la exportación SARIF. |

### `release-ops` (`+9` → `29` Tools)

| Tool | Modo | Propósito |
| :--- | :---: | :--- |
| `hub_create_repository` | Mutante | Crea un repositorio nuevo (privado por defecto). |
| `hub_update_repository` | Mutante | Actualiza descripción y metadatos del repositorio. |
| `hub_delete_tag_plan` | Plan (RO) | Genera un plan Safe Mode HMAC-SHA256 para borrar un tag individual (aplicando `D1`–`D3`, `D8`; falla en cerrado con `GUARDRAIL_BLOCKED`, salida `6`, al apuntar a un tag protegido por `D2`/`D3`). |
| `hub_prune_tags_plan` | Plan (RO) | Genera un plan Safe Mode de poda por política (`keep_last >= 2`, `max_delete <= 100`, `older_than_days`, `stale_pull_days`, regex seguras ante ReDoS). |
| `hub_inspect_safe_plan` | Solo Lectura | Inspecciona objetivos, hallazgos de guardrails y caducidad de un plan Safe Mode pendiente antes de ejecutarlo. |
| `hub_execute_safe_plan` | Mutante | Ejecuta un plan Safe Mode firmado con HMAC-SHA256 de un solo uso validado con `crypto.timingSafeEqual` dentro de `TTL <= 300s`. |
| `hub_update_immutable_tags` | Mutante | Configura reglas de tags inmutables del repositorio. |
| `hub_create_webhook` | Mutante | Crea un webhook de repositorio con validación HTTPS. |
| `hub_delete_webhook_plan` | Plan (RO) | Genera un plan Safe Mode para eliminar un webhook. |

### `admin-ops` (`+7` → `36` Tools) y `full` (`+1` → `37` Tools)

| Tool | Perfil / Modo | Propósito |
| :--- | :---: | :--- |
| `hub_set_repository_privacy` | `admin-ops` · Mutante | Cambia la visibilidad del repositorio (`private -> public` exige plan Safe Mode bajo `D4`). |
| `hub_list_access_tokens` | `admin-ops` · Solo Lectura | Lista Personal/Organization Access Tokens de la cuenta (nunca devuelve valores secretos). |
| `hub_create_access_token` | `admin-ops` · Mutante | Crea un token Personal u Organization Access Token acotado (`PAT` u `OAT` vía `/v2/orgs/{org}/access-tokens`, bloqueado por `D6` `DOCKERHUB_ALLOW_TOKEN_MUTATIONS=true`). |
| `hub_revoke_access_token_plan` | `admin-ops` · Plan (RO) | Planifica la revocación de un `PAT` u `OAT` (`/v2/orgs/{org}/access-tokens/{uuid}`, `D6` + protección inalterable de autocuenta `D7`). |
| `hub_list_org_groups` | `admin-ops` · Solo Lectura | Lista grupos/equipos de la organización. |
| `hub_list_org_members` | `admin-ops` · Solo Lectura | Lista miembros y roles de la organización. |
| `hub_manage_repo_group_access` | `admin-ops` · Mutante | Concede o actualiza permisos de grupos sobre repositorios (bloqueado por `D6` `DOCKERHUB_ALLOW_ORG_MUTATIONS=true`). |
| `hub_delete_repository_plan` | `full` · Plan (RO) | Genera un plan Safe Mode para eliminar un repositorio (bloqueado por `D1` + `D5` `DOCKERHUB_ALLOW_REPO_DELETE=true`). |

---

## 3. Recursos MCP (`4`), Prompts (`4`) y Safe Mode Híbrido HMAC-SHA256

- **4 Recursos `dockerhub://`:** `dockerhub://accounts`, `dockerhub://guardrails`, `dockerhub://endpoints-catalog`, `dockerhub://rate-limits`.
- **4 Prompts Saneados `SEC-17`:** `sop_safe_tag_pruning`, `sop_ops11x_release_gate`, `sop_repository_hardening`, `sop_token_rotation_audit`.
- **Safe Mode Híbrido HMAC-SHA256:** Las acciones destructivas o de alto riesgo nunca se ejecutan en una sola llamada. Las herramientas de planificación emiten un plan JSON canónico firmado con HMAC-SHA256 (`TTL <= 300s`); `hub_execute_safe_plan` y la CLI `plan execute` (`executePortableSafePlan`) verifican de forma no destructiva la firma HMAC en tiempo constante (`crypto.timingSafeEqual`), el TTL (`<= 300s`) y el estado anti-replay **antes** de ejecutar `enforceActionGuardrails` (`D1`–`D8`) sobre el plan verificado — rechazando cargas manipuladas en memoria con `SAFE_PLAN_INVALID`, aplicando `D1` sobre cada `target.id` en `delete_repository` y consumiendo el plan atómicamente mediante `DOCKERHUB_PLAN_SIGNING_SECRET` entre procesos y el diario anti-replay persistente `chmod 0600` (`DOCKERHUB_PLAN_JOURNAL_FILE`, purga por TTL vía `safePlanJournal.ts`).

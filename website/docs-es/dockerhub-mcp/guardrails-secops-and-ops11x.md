# Guardrails `D1`–`D8`, SecOps e Integración Ops-11X

`@sinfallas/mcp-dockerhub-rest` aplica una cadena de 8 guardrails destructivos (`D1`–`D8`), auditoría determinista de postura de registros de contenedores (`HUB-SEC-001..016`), instantáneas canónicas de drift e integración directa por contrato con [`ops-11x`](../ops-11x/index.md) y [`qa-11x-hub`](../qa-11x/repos/qa-11x-hub.md).

---

## 1. Cadena de Guardrails Destructivos (`D1`–`D8`)

| Regla | Alcance | Invariante Fail-Closed |
| :---: | :--- | :--- |
| **`D1`** | Repositorios Protegidos | Bloquea operaciones destructivas sobre repositorios que coincidan con patrones wildcard de `DOCKERHUB_PROTECTED_REPOS`. |
| **`D2`** | Protección de Tags Críticos y `N-1` | Protege `latest`, tags SemVer y el **digest de rollback `N-1`** activo frente a poda o borrado accidental (`D2_PROTECTED_LATEST`, `D2_PROTECTED_SEMVER`, `D2_PROTECTED_N_MINUS_1`); `hub_delete_tag_plan` sobre un solo tag falla en cerrado con `GUARDRAIL_BLOCKED` (salida `6`) si apunta a un tag protegido. |
| **`D3`** | Tags Inmutables | Verifica las reglas de tags inmutables del repositorio antes de autorizar planes de borrado o poda (`D3_IMMUTABLE_TAG`); `hub_delete_tag_plan` sobre un solo tag falla en cerrado con `GUARDRAIL_BLOCKED` (salida `6`) si apunta a un tag inmutable. |
| **`D4`** | Escalación de Visibilidad | Exige un plan Safe Mode HMAC-SHA256 antes de pasar cualquier repositorio de `private` a `public`. |
| **`D5`** | Opt-In para Borrado de Repositorios | Bloquea `hub_delete_repository_plan` salvo que `DOCKERHUB_ALLOW_REPO_DELETE=true` esté habilitado explícitamente. |
| **`D6`** | Opt-In para Mutación de Tokens y Org | Bloquea mutaciones de tokens u organización/grupos salvo `DOCKERHUB_ALLOW_TOKEN_MUTATIONS=true` o `DOCKERHUB_ALLOW_ORG_MUTATIONS=true`. |
| **`D7`** | Bloqueo de Auto-Token *(No Anulable)* | Prohíbe permanentemente revocar o borrar el PAT/OAT de la sesión activa para evitar auto-bloqueos del operador o agente. |
| **`D8`** | Honestidad en Digests Compartidos | Detecta tags que comparten digest OCI con tags protegidos, emitiendo advertencias explícitas y evitando falsas suposiciones de recuperación de espacio. |

---

## 2. Integración por Contratos con Ops-11X

- **`hub_verify_ops11x_digest` (`OPS-IMG-SYNTHETIC-DIGEST` y `OPS-BACKUP-BEFORE-MUTATE-01`):** Verifica directamente contra OCI Registry v2 que el digest de liberación corresponda a un manifiesto multi-arch real `@sha256:<64-hex>` (rechazando digests sintéticos o placeholders) y confirma la existencia de un digest `N-1` distinto retenido en Docker Hub antes de que `ops-11x gate` apruebe un despliegue a producción.
- **Motor Determinista de Postura (`HUB-SEC-001..016`):** Evalúa `16` controles de higiene y seguridad del registro sobre repositorios, tags, inmutabilidad, webhooks (incluyendo detección de credenciales *userinfo* y secretos en parámetros de consulta extendidos en `HUB-SEC-007`), logs de auditoría y tokens de acceso (auditoría combinada PAT + OAT de organización con `id`/`label`/`resources`/`last_used_at` normalizados y detección de tokens nunca usados `> 90d` vía respaldo `created_at` en `HUB-SEC-012`) — incluyendo resolución de configuración en manifiestos hijos OCI multi-arch (`HUB-SEC-009`), hidratación de `full_description` desde endpoints de listado, límites alineados de hidratación/paginación (`SNAPSHOT_REPO_LIMIT`/`SNAPSHOT_TAG_LIMIT`) compartidos entre `diffNamespaceState` y `auditSecurityPosture` para eliminar falsos positivos de deriva, y verificación criptográfica de `baseline_file` (sidecar SHA-256 + firma Ed25519 opcional vía `snapshotHelper.ts`) para `HUB-SEC-016` en lugar del booleano falsificable `drift_detected`. Si faltan permisos o evidencia del plan, devuelve **`SKIPPED`** de forma veraz — cero resultados `PASS` codificados en duro.
- **Instantáneas Canónicas de Drift `0600` (`hub_diff_namespace_state`):** Captura y compara el estado canónico del namespace con permisos POSIX `0600`, sidecars `.sha256` portables por nombre base (que superan `sha256sum -c` tras mover archivos) y verificación opcional de firma Ed25519; sobre Streamable HTTP, todas las rutas locales quedan estrictamente confinadas en `DOCKERHUB_DATA_DIR` (`GUARDRAIL_BLOCKED` en cerrado si no está definida, más alcance RBAC `dockerhub:mutate`/`dockerhub:admin` para escrituras).
- **Exportación de Cumplimiento SARIF 2.1.0 `0600` (`hub_export_compliance_sarif`):** Escribe atómicamente (`O_CREAT | O_EXCL | O_NOFOLLOW`, modo `0600`) reportes SARIF 2.1.0 redactados bajo `SEC-06` junto a sidecars `.sha256` portables por nombre base — reenviando `baseline_file` y `ed25519_public_key_file` para evaluar la deriva `HUB-SEC-016` dentro del SARIF, validando ancestros symlink antes de `mkdirSync` y aplicando `lstatSync` en `fileGuard.ts`, `pathConfinement.ts` y `safePlanJournal.ts` para rechazar enlaces simbólicos colgantes en cerrado con `FILE_PERMISSION_ERROR`, y confinando toda E/S HTTP dentro de `DOCKERHUB_DATA_DIR` (exigiendo alcance RBAC `dockerhub:mutate`/`dockerhub:admin` para escrituras locales) para ingesta directa en [`qa-11x-hub`](../qa-11x/repos/qa-11x-hub.md) y [`qa-11x-compliance-bundle`](../qa-11x/repos/qa-11x-compliance-bundle.md).

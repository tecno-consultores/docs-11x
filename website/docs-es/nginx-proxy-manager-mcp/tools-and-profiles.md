# Tools, Perfiles y Safe Mode Híbrido (`40` Herramientas)

`@sinfallas/mcp-nginx-proxy-manager` expone **`40` herramientas MCP curadas**, **`4` recursos `npm://`** y **`4` prompts `sop_*` saneados**, con `annotations` explícitas MCP (`RO_LOCAL`, `RO_OPEN_WORLD`, `WRITE_SAFE`, `WRITE_DESTRUCTIVE`), `outputSchema` en Zod y sobres duales redactados `content` + `structuredContent`.

---

## 1. Perfiles de Herramientas y Filtros Glob

Controla la superficie expuesta mediante `NPM_TOOLSET_PROFILE` y los filtros opcionales `NPM_TOOLS_ALLOW` / `NPM_TOOLS_DENY` (`QA-AI-TOKEN-ECON-01`):

| Perfil | Tools Expuestas | Postura y Alcance |
| :--- | :---: | :--- |
| **`sre-ro`** *(por defecto)* | **`25`** | Estrictamente solo lectura: inventario, salud, logs, búsqueda inversa por dominio, auditoría de certificados por vencer, sonda TLS en puerto 443, auditoría de `21` reglas de seguridad, auditoría batch de flota (`npm_batch_fleet_audit`), CVEs, drift firmado, exportación local `0600` SARIF 2.1.0 (`NPM_OUTPUT_DIR`) y grounding de docs/OpenAPI. |
| **`proxy-ops`** | **`33`** | `sre-ro` + `8` herramientas operativas para creación, actualización fusionada de hosts/streams/access-lists, alta en un paso con Let's Encrypt y reactivación de hosts. |
| **`tls-ops`** | **`29`** | `sre-ro` + `4` herramientas de ciclo de vida TLS (emisión adaptativa Let's Encrypt `< 2.13` / `>= 2.13`, renovación, prueba HTTP-01 y descarga bloqueada `S8`). |
| **`full`** | **`40`** | Todas las herramientas de `sre-ro`, `proxy-ops` y `tls-ops`, más Safe Mode Híbrido (`npm_plan_destructive_change`, `npm_apply_planned_change`) y gestión bloqueada `S6`/`S7` de cuentas y ajustes. |

!!! tip "Filtrado de Colecciones en Cliente (Anti-OOM)"
    Nginx Proxy Manager no ofrece paginación del lado servidor en sus listados. Las `6` herramientas de colecciones (`npm_list_proxy_hosts`, `npm_list_redirection_hosts`, `npm_list_dead_hosts`, `npm_list_streams`, `npm_list_certificates`, `npm_list_access_lists`) soportan filtrado en cliente mediante `limit` (`1..500`), `offset`, `domain` (subcadena insensible a mayúsculas), `enabled` y `compact` (`true` para campos resumidos).

---

## 2. Catálogo Completo de Herramientas (`40` Tools)

### Solo Lectura, Diagnóstico, SecOps y Docs (`sre-ro` — `25` Tools, Por Defecto)

| Herramienta | Propósito |
| :--- | :--- |
| `npm_list_instances` | Lista instancias configuradas, postura de escritura, estado del circuit breaker y conteo de dominios protegidos (`0` secretos). |
| `npm_get_instance_health` | Sondea `/api`, detecta la tupla de versión NPM y obtiene conteos de hosts. |
| `npm_list_proxy_hosts` | Lista hosts de proxy inverso (`/nginx/proxy-hosts`) con filtrado en cliente. |
| `npm_get_proxy_host` | Obtiene un proxy host específico por ID entero positivo. |
| `npm_list_redirection_hosts` | Lista hosts de redirección HTTP (`/nginx/redirection-hosts`) con filtrado en cliente. |
| `npm_list_dead_hosts` | Lista hosts 404 (`/nginx/dead-hosts`) con filtrado en cliente. |
| `npm_list_streams` | Lista streams TCP/UDP L4 (`/nginx/streams`) con filtrado en cliente. |
| `npm_list_certificates` | Lista certificados SSL/TLS (`/nginx/certificates`) con filtrado en cliente. |
| `npm_list_access_lists` | Lista listas de acceso Basic Auth / CIDR IP (`/nginx/access-lists?expand=items,clients`) con filtrado en cliente. |
| `npm_list_dns_providers` | Lista proveedores Certbot DNS-01 soportados y plantillas de credenciales. |
| `npm_list_settings` | Lee la configuración global de Nginx Proxy Manager (`/settings`). |
| `npm_list_audit_log` | Lee las entradas recientes del registro de auditoría administrativo (`/audit-log`). |
| `npm_get_hosts_report` | Obtiene resumen de conteo de hosts (`/reports/hosts`). |
| `npm_list_log_sources` | Lista fuentes de logs vía REST nativo `v2.17+` (`/api/logs/sources`) o respaldo local `log_dir` (`< 2.17`). |
| `npm_get_logs_tail` | Lee cola acotada de logs vía `/api/logs/tail` (`v2.17+`) o `log_dir` local (`500` líneas / `50 MiB`). |
| `npm_find_host_by_domain` | Búsqueda inversa entre recursos (proxy/redirección/dead hosts + certificados) para dominios exactos o comodín. |
| `npm_audit_expiring_certificates` | Detecta certificados vencidos o por vencer con referencias inversas `used_by` de hosts/streams. |
| `npm_verify_tls_deployment` | Compara el vencimiento configurado en NPM con el certificado hoja servido en vivo en el puerto `443` (bloquea link-local/metadatos cloud `169.254.0.0/16`, `fe80::/10` con timeouts estrictos de socket y reloj). |
| `npm_audit_security` | Ejecuta las `21` verificaciones deterministas de endurecimiento (`NPM-SEC-001..021`, exige alcance HTTP `npm:audit`). |
| `npm_batch_fleet_audit` | Ejecuta auditorías de postura `NPM-SEC-001..021` sobre múltiples instancias de flota con concurrencia acotada y aislamiento de timeouts por instancia (exige alcance HTTP `npm:audit`). |
| `npm_check_cves` | Cruza la versión detectada de NPM con avisos offline + NIST NVD v2.0 opt-in (severidad CVSS v4.0/v3.1/v3.0/v2 + descripciones `en` + rangos CPE; desactivado en `NPM_OFFLINE=true`; exige alcance HTTP `npm:audit`). |
| `npm_diff_config` | Captura (`save_golden`) o compara snapshots declarativos canónicos confinados estrictamente dentro de `NPM_OUTPUT_DIR` (`O_NOFOLLOW` `0600`), con SHA-256 y verificación Ed25519 opcional (`NPM_BASELINE_PUBKEY_PATH`; exige alcance HTTP `npm:audit`). |
| `npm_export_compliance_sarif` | Ejecuta la auditoría de `21` controles y escribe SARIF 2.1.0 local `0600` + `.sha256` estrictamente dentro de `NPM_OUTPUT_DIR` (`O_NOFOLLOW`, redactado `SEC-06`; exige alcance HTTP `npm:audit`). |
| `npm_search_docs` | Busca en la documentación oficial `https://nginxproxymanager.com/` (caché `24h` + índice offline) y esquema OpenAPI. |
| `npm_get_doc_topic` | Extrae texto limpio de `nginxproxymanager.com` o resuelve contratos OpenAPI locales `api:<ruta>`. |

### Operaciones de Proxy, Streams y Listas de Acceso (`proxy-ops` — `+8` Tools -> `33`)

| Herramienta | Postura de Seguridad |
| :--- | :--- |
| `npm_create_proxy_host` | Valores seguros por defecto, vista previa `dry_run=true` y cerrojo `NPM_ALLOW_ADVANCED_CONFIG`. |
| `npm_update_proxy_host` | Validación en vivo `S1`, rechaza cambios directos en `updates.enabled` *fail-closed* (`SAFE_MODE_REQUIRED`; usar `npm_enable_host` o `disable` en Hybrid Safe Mode), mutex serializado de fusión `PUT`, `dry_run=true` y rollback ante fallos. |
| `npm_create_proxy_host_with_letsencrypt` | Alta en un paso de proxy host + emisión Let's Encrypt con soporte `dry_run=true`. |
| `npm_enable_host` | Reactiva un proxy host, redirección, dead host o stream deshabilitado con controles `S1` de dominios protegidos. |
| `npm_upsert_redirection_host` | Crea o actualiza host de redirección con protección `S1`, preservación de campos en updates parciales y `dry_run=true`. |
| `npm_upsert_dead_host` | Crea o actualiza host 404 con protección `S1`, preservación de campos en updates parciales y `dry_run=true`. |
| `npm_upsert_stream` | Crea o actualiza stream L4 TCP/UDP con validación viva de protocolo (`assertEffectiveStreamProtocols` rechazando deshabilitar el único protocolo activo `tcp_forwarding`/`udp_forwarding` con `STREAM_PROTOCOL`), protección `S1`, preservación de campos en updates parciales y `dry_run=true`. |
| `npm_upsert_access_list` | Crea o actualiza lista de acceso con validación IP/CIDR, escaneo inverso `S1`, snapshot de rollback previo (`?expand=items,clients`), preservación de campos en updates parciales y `dry_run=true`. |

### Ciclo de Vida TLS (`tls-ops` — `+4` Tools -> `29`)

| Herramienta | Postura de Seguridad |
| :--- | :--- |
| `npm_request_certificate` | Adapta automáticamente el esquema Let's Encrypt `< 2.13` vs `>= 2.13` (HTTP-01 / DNS-01) con `dry_run=true`. |
| `npm_renew_certificate` | Lanza renovación de certificado con controles `S1` (incluidos certificados no adjuntos o malformados), snapshot previo a mutar, pre-chequeo y `dry_run=true`. |
| `npm_test_http_challenge` | Verifica accesibilidad HTTP-01 del dominio antes de emitir o renovar. |
| `npm_download_certificate` | **Bloqueada por defecto (`S8`, `NPM_ALLOW_CERT_EXPORT=false`)**; exporta bundle binario `.zip` vía `getBinary()` estrictamente dentro de `NPM_OUTPUT_DIR` (`O_NOFOLLOW` `0600`). |

### Safe Mode Destructivo y Administración con Cerrojo (`full` — `+3` Tools -> `40`)

| Herramienta | Postura de Seguridad |
| :--- | :--- |
| `npm_plan_destructive_change` | Ejecuta validación `S1` y dependencias inversas, rechaza `disable` en `/nginx/certificates` y `/nginx/access-lists`, captura snapshot en vivo previo a mutar (`snapshotSha256`) y emite un **plan firmado HMAC-SHA256 de un solo uso (`TTL <= 300s`, `NPM_PLAN_SIGNING_SECRET >= 32` opcional)**. |
| `npm_apply_planned_change` | Verifica firma HMAC, deriva en vivo de `snapshotSha256`, `TTL <= 300s`, nonce único y aprobación adaptativa (incl. `server.server.elicitInput(...)` MCP real) antes de ejecutar `delete`/`disable` con payloads `POST` saneados de rollback ante fallos. |
| `npm_manage_account_or_setting` | Actualiza `/users` o `/settings`; protegida por cerrojo `S6` (`NPM_ALLOW_ACCOUNT_MUTATION=true`) y bloqueo inalterable `S7` de autocuenta (falla cerrado si `GET /users/{id}` carece de `email`; `user_id` estricto entero positivo o `"me"`). |

---

## 3. Recursos MCP (`4`) y Prompts SOP Saneados (`4`)

| Tipo | Identificadores | Detalles |
| :--- | :--- | :--- |
| **Recursos (`npm://`)** | `npm://fleet/instances`, `npm://hosts/summary`, `npm://certs/expiring`, `npm://skill/npm-operator` | Contexto estructurado sin secretos más el runbook de operador `SKILL.md` empaquetado (`< 20 KB`). |
| **Prompts SOP (`sop_*`)** | `sop_onboard_service_https`, `sop_certificate_renewal_triage`, `sop_security_posture_audit`, `sop_npm_docs_grounding` | Flujos saneados paso a paso que exigen vistas previas `dry_run`, verificación documental y Safe Mode. |

---

## 4. Flujo de Safe Mode Híbrido

1. **Solo Lectura por Defecto:** Toda mutación falla cerrada salvo que se cumplan **todas** las compuertas: `NPM_ALLOW_WRITES=true`, `allow_writes: true` en la instancia y (por HTTP) alcance RBAC `npm:mutate`.
2. **Escrituras Estándar (`dry_run=true`, `REQ-012` `OPT-A`):** Las herramientas de alta y actualización (`npm_upsert_access_list`, `npm_renew_certificate`, etc.) previsualizan el payload fusionado, validan dominios protegidos y dependencias inversas `S1`, capturan snapshots previos de rollback y aplican bajo el mutex `PUT` por recurso; las mutaciones directas de `updates.enabled` en `npm_update_proxy_host` se rechazan *fail-closed* (`SAFE_MODE_REQUIRED`) y los updates parciales de stream rechazan deshabilitar el único protocolo activo (`STREAM_PROTOCOL`).
3. **Operaciones Destructivas (Plan Firmado en Dos Fases):** Eliminar o deshabilitar hosts, streams, certificados o listas de acceso (`disable` rechazado en `/nginx/certificates` y `/nginx/access-lists`) requiere `npm_plan_destructive_change` -> revisión del plan firmado HMAC-SHA256 de un solo uso (`TTL <= 300s`, conectado opcionalmente a `NPM_PLAN_SIGNING_SECRET >= 32`) -> `npm_apply_planned_change` verificando deriva en vivo de `snapshotSha256` + aprobación adaptativa (incluido `server.server.elicitInput(...)` MCP real) y rollback lógico con payloads `POST` saneados si falla la llamada en vivo.

Siguiente: [Guardrails S1–S8, SecOps y Docs Grounding](guardrails-secops-and-docs.md) · [Flota, Streamable HTTP y CLI](setup-http-and-cli.md).

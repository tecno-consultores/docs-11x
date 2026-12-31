# Guardrails `S1`–`S8`, Suite SecOps y Grounding Oficial de Docs

`@sinfallas/mcp-nginx-proxy-manager` combina guardrails en capas anti-autobloqueo (`S1`–`S8`), un auditor determinista de `21` reglas con exportación local `0600` SARIF 2.1.0 confinada a `NPM_OUTPUT_DIR`, detección de deriva firmada, cruce de CVEs NVD v2.0 y grounding oficial de documentación protegido contra SSRF.

---

## 1. Guardrails en Capas (`S1`–`S8` y `D13`)

Toda operación de escritura atraviesa controles *fail-closed* en `src/security/guardrails.ts`:

| Control | Alcance y Mecanismo de Protección | Anulación / Cerrojo |
| :--- | :--- | :--- |
| **Compuerta de Escritura** | Bloquea todas las mutaciones por defecto en entorno global, inventario por instancia y RBAC HTTP. | Exige `NPM_ALLOW_WRITES=true` + `allow_writes: true` en la instancia (+ alcance HTTP `npm:mutate`). |
| **`S1` Dominios Protegidos y Dependencias Inversas** | Siembra automáticamente el dominio admin desde `NPM_URL` más `NPM_PROTECTED_DOMAINS`; protege altas, actualizaciones (estado vivo + entrante), `npm_enable_host` y streams dirigidos al host NPM; evalúa comodines bidireccionales (excluyendo ápice), consulta `GET` en vivo (falla cerrado si falta `domain_names`), bloquea eliminar o renovar certificados no adjuntos cuyos `domain_names` coincidan con dominios protegidos o certificados malformados sin `domain_names`, rechaza evasiones IPv4 `inet_aton` en hex/octal/decimal (`0x7f000001`, `0177.0.0.1`, `2130706433`), y rastrea dependencias inversas de certificados y listas de acceso en **las 4 familias de hosts/streams** (`proxy-hosts`, `redirection-hosts`, `dead-hosts`, `streams`). | `NPM_ALLOW_PROTECTED_DOMAIN_OVERRIDE=true` explícito (el alias legado `NPM_ALLOW_SELF_MUTATION` sigue aceptándose con aviso de deprecación en `stderr`) únicamente cuando el tráfico MCP no atraviesa dicho host. |
| **Cerrojo `advanced_config`** | Impide inyectar directivas Nginx crudas sin auditar en proxy hosts. | Opt-in `NPM_ALLOW_ADVANCED_CONFIG=true`. |
| **Cerrojo `S6` Cuentas y Ajustes** | Bloquea mutaciones bajo `/users` y `/settings` por defecto. | Opt-in `NPM_ALLOW_ACCOUNT_MUTATION=true`. |
| **Bloqueo `S7` de Autocuenta** | Impide eliminar, deshabilitar o degradar la propia cuenta del agente MCP (`me` + coincidencia de email en vivo), falla cerrado si `GET /users/{id}` carece de `email` e impone `user_id` estricto (`entero positivo | "me"`). | **No anulable** (impuesto permanentemente). |
| **Cerrojo `S8` Exportación de Certificados** | Bloquea `npm_download_certificate` por defecto porque el paquete `.zip` incluye llaves privadas; exige confinamiento en `NPM_OUTPUT_DIR` (`O_NOFOLLOW` `0600`). | Opt-in `NPM_ALLOW_CERT_EXPORT=true` + `NPM_OUTPUT_DIR`. |
| **Exclusión `D13` del Oráculo `/tokens`** | Bloquea permanentemente el acceso al endpoint `/tokens` como oráculo de credenciales; `normalizeApiPath` (que protege tanto `D13` `/tokens` como `S6` `/users`+`/settings`) elimina `[?#]` antes de `decodeURIComponent` y rechaza caracteres de control y barras invertidas (`\`, `%5c`) antes y después de decodificar, eliminando diferenciales del parser WHATWG `URL`. | **No anulable** (excluido permanentemente). |

- **Alcance de Hybrid Safe Mode (`REQ-012` `OPT-A`) y Endurecimiento de Entrada/Configuración:**
  - Las mutaciones directas de `updates.enabled` en `npm_update_proxy_host` se rechazan *fail-closed* (`SAFE_MODE_REQUIRED`); debe usarse `npm_enable_host` o `disable` bajo Hybrid Safe Mode.
  - Las actualizaciones parciales de `npm_upsert_stream` inspeccionan el estado vivo del stream (`assertEffectiveStreamProtocols`) y rechazan deshabilitar el único protocolo activo (`tcp_forwarding` o `udp_forwarding`) con `STREAM_PROTOCOL`.
  - `npm_upsert_access_list` y `npm_renew_certificate` aplican controles `S1` (dominios protegidos + dependencias inversas), previsualizaciones `dry_run=true` y snapshots de rollback previos (`?expand=items,clients` en listas de acceso) sin romper los perfiles `proxy-ops`/`tls-ops`.
  - `inventory.ts` valida estrictamente los tipos YAML (`protected_domains` como arreglo de cadenas no vacías; `tls_ca_file`, `tls_fingerprint_sha256`, `log_dir` y `*_env` como cadenas cuando se definen), y `SECURITY.es.md` documenta el conteo exacto de **27** claves sensibles redactadas.

---

## 2. Suite de Inteligencia SecOps y SRE

- **Búsqueda Transversal y Verificación TLS:**
  - `npm_find_host_by_domain`: Localiza de forma inversa un dominio exacto o comodín entre proxy hosts, redirecciones, dead hosts y certificados en una sola llamada.
  - `npm_audit_expiring_certificates`: Reporta certificados vencidos o próximos a vencer con sus referencias inversas `used_by`.
  - `npm_verify_tls_deployment`: Abre un handshake TLS vivo en el puerto `443` (bloqueando link-local/metadatos cloud `169.254.0.0/16`, `fe80::/10` con timeouts estrictos de socket y reloj) y compara el certificado hoja servido frente al configurado en NPM.
- **Deriva Canónica Firmada (`npm_diff_config`):** Captura (`save_golden`) o compara snapshots declarativos sin campos volátiles (`proxyHosts`, `redirectionHosts`, `deadHosts`, `streams`, `accessLists`, `settings`) confinados estrictamente dentro de `NPM_OUTPUT_DIR` (`O_NOFOLLOW` `0600`), con resumen SHA-256 y verificación opcional **Ed25519** (`NPM_BASELINE_PUBKEY_PATH` — acepta la ruta exacta fijada por el administrador aunque resida fuera de `NPM_OUTPUT_DIR`, rechazando cualquier otra ruta con `PUBKEY_OVERRIDE_FORBIDDEN`).
- **Cruce de CVEs (`npm_check_cves`):** Evalúa la versión detectada de NPM/OpenResty contra avisos offline empaquetados y consultas opt-in a **NIST NVD v2.0** procesando severidad real CVSS v4.0/v3.1/v3.0/v2, descripciones `en` y rangos de versión CPE (desactivadas automáticamente con `NPM_OFFLINE=true`).
- **Exportación Local de Cumplimiento (`npm_export_compliance_sarif`):** Ejecuta las `21` reglas de endurecimiento y guarda un **SARIF 2.1.0** redactado bajo `SEC-06` + sidecar `.sha256` estrictamente dentro de `NPM_OUTPUT_DIR` con escritura atómica `O_NOFOLLOW` en modo `0600` (cero envío externo; compatible con [`qa-11x-hub`](../qa-11x/repos/qa-11x-hub.md) y [`qa-11x-ui`](../qa-11x/repos/qa-11x-ui.md)).

### Las `21` Verificaciones Deterministas de Endurecimiento (`NPM-SEC-001..021`)

| Regla | Dominio | Severidad | Postura de Seguridad Verificada |
| :--- | :--- | :---: | :--- |
| `NPM-SEC-001` | `TLS` | `HIGH` | Todo proxy host activo tiene un certificado TLS asignado. |
| `NPM-SEC-002` | `TLS` | `HIGH` | `ssl_forced` (redirección HTTP->HTTPS) activo en proxy hosts TLS. |
| `NPM-SEC-003` | `TLS` | `MEDIUM` | `hsts_enabled` (`Strict-Transport-Security`) activo en proxy hosts TLS. |
| `NPM-SEC-004` | `TLS` | `LOW` | `http2_support` activo en proxy hosts TLS. |
| `NPM-SEC-005` | `WAF` | `MEDIUM` | `block_exploits` habilitado en proxy hosts activos. |
| `NPM-SEC-006` | `CONFIG` | `MEDIUM` | Cero directivas `advanced_config` crudas sin auditar en proxy hosts activos. |
| `NPM-SEC-007` | `CACHE` | `MEDIUM` | `caching_enabled` desactivado en proxy hosts protegidos por lista de acceso. |
| `NPM-SEC-008` | `HYGIENE` | `LOW` | Cero proxy hosts deshabilitados abandonados en la configuración. |
| `NPM-SEC-009` | `CERT` | `CRITICAL` | Cero certificados TLS vencidos. |
| `NPM-SEC-010` | `CERT` | `HIGH` | Cero certificados TLS con vencimiento dentro de `14` días. |
| `NPM-SEC-011` | `CERT` | `LOW` | Cero certificados TLS huérfanos sin uso. |
| `NPM-SEC-012` | `ACCESS` | `HIGH` | Cero listas de acceso vacías sin usuarios Basic Auth ni reglas IP. |
| `NPM-SEC-013` | `ACCESS` | `MEDIUM` | Evitar reenvío de cabeceras `Authorization` (`pass_auth`) al upstream. |
| `NPM-SEC-014` | `ACCESS` | `LOW` | Cero listas de acceso huérfanas sin asignar. |
| `NPM-SEC-015` | `STREAM` | `MEDIUM` | Auditar streams L4 TCP/UDP activos que reenvían sin terminación TLS. |
| `NPM-SEC-016` | `REDIRECT` | `MEDIUM` | Hosts de redirección con TLS imponen `ssl_forced`. |
| `NPM-SEC-017` | `REDIRECT` | `LOW` | Hosts de redirección activos habilitan `block_exploits`. |
| `NPM-SEC-018` | `PLATFORM` | `MEDIUM` | `default-site` no expone la página por defecto `congratulations` (preferir `404`/`444`). |
| `NPM-SEC-019` | `PLATFORM` | `MEDIUM` | Nginx Proxy Manager ejecuta una versión vigente `>= 2.17`. |
| `NPM-SEC-020` | `DEAD_HOST` | `LOW` | Hosts 404 activos adjuntan certificado TLS para dominios HTTPS. |
| `NPM-SEC-021` | `ACCESS` | `HIGH` | Las listas de acceso (`?expand=items,clients`) no deben contener reglas abiertas `allow all` / `0.0.0.0/0` / `::/0`. |

---

## 3. Grounding de Documentación Oficial y OpenAPI

Para evitar que los agentes IA adivinen campos o esquemas dependientes de la versión de Nginx Proxy Manager, tres capacidades fundamentan cada respuesta contra fuentes oficiales:

- **Herramientas y Prompt:** `npm_search_docs`, `npm_get_doc_topic` y `sop_npm_docs_grounding`.
- **Fuente Web Oficial (`https://nginxproxymanager.com/`):** Descubre temas vía `sitemap.xml`, extrae texto limpio de páginas VitePress, aplica **caché positiva de `24h` / negativa de `5m`** con coalescencia de peticiones en vuelo e impone un **guardia SSRF solo-HTTPS + DNS no privado** con límite de `1 MiB`.
- **Contratos OpenAPI:** Consulta `/api/schema` en vivo o resuelve `api:<ruta>` contra el manifiesto **OpenAPI `v2.17.1` fijado (`70` operaciones)** (`schemas/npm-openapi-2.17.1.json`).
- **Modo Air-Gap (`NPM_OFFLINE=true`):** Omite toda salida a red externa (`doctor --offline` reporta `docs_reachable: 'skipped_offline'`) y responde desde el índice curado offline y el esquema OpenAPI empaquetado.

Siguiente: [Flota, Streamable HTTP y CLI](setup-http-and-cli.md) · [Visión General NPM MCP](index.md).

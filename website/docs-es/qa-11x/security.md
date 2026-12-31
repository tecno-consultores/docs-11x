# Seguridad, STIG V6R5, OWASP ASVS 5.0 y Gobernanza IA

La seguridad en QA-11X se impone mecánicamente a través de **22 controles de referencia DISA ASD STIG V6R5 / OWASP ASVS 5.0** (`42` requisitos de defensa en profundidad en `SECURITY.es.md` §4.1–§4.42), **48 reglas estáticas deterministas**, **7 controles de arquitectura FINOS CALM**, **Evaluaciones IA Dual-Mode** y el protocolo **Vibe-Rescue de 5 Etapas**.

---

## 1. Los 22 Controles DISA ASD STIG V6R5 y OWASP ASVS 5.0

| # | Control | Referencia STIG | Invariante Clave |
| :-: | :--- | :--- | :--- |
| 1 | Prevención de Mass Assignment | `APSC-DV-002520` | Listas explícitas en DTOs (`extra="forbid"`). |
| 2 | Defensa de Origen Anti-CSWSH | `APSC-DV-002560` | Validar `Origin` en WebSocket y cerrar con `4403`. |
| 3 | Saneamiento de Errores 422 en Prod | `APSC-DV-002430` | Suprimir trazas, SQL interno y rutas en producción. |
| 4 | Anti-SSRF Estricto con Pre-DNS | `APSC-DV-002520` | Resolver DNS previo, bloquear loopback/RFC1918/IMDS/CGNAT y fijar IP. |
| 5 | SQL Dinámico Parametrizado | `APSC-DV-002510` | Cero interpolación de cadenas; parámetros enlazados y allowlists. |
| 6 | Cuotas de Carga y Anti-DoS | `APSC-DV-002485` | Límite `<= 10 MB` (`2 MB` JSON) y validación por magic bytes. |
| 7 | Integridad de Cabeceras Proxy | `APSC-DV-002440` | Lista estricta de CIDRs de proxy confiable (nunca `*`). |
| 8 | Middleware Anti-CSRF Desacoplado | `APSC-DV-002560` | Exigir `Sec-Fetch-Site` + SameSite/double-submit CSRF. |
| 9 | Defensa XSS y Prototipos Frontend | `APSC-DV-002530` | Cero `v-html`/`.innerHTML`, Trusted Types y CSP estricto. |
| 10 | Gracia de Concurrencia en Refresh | `APSC-DV-002270` | Rotación con margen de 5s y revocación por reutilización. |
| 11 | Claves de Idempotencia por Tenant | `APSC-DV-002560` | Bloqueo atómico KeyDB `idemp:{tenant_id}:{user_id}:{key}`. |
| 12 | Ocultar Docs API en Producción | `APSC-DV-002430` | Deshabilitar `/docs`, `/redoc`, `/openapi.json` en `APP_ENV=production`. |
| 13 | Auditoría Shift-Left de Lockfiles | `APSC-DV-001430` | Lockfiles congelados (`--frozen-lockfile`, `--locked`) + Trivy `0` HIGH/CRITICAL. |
| 14 | Sesiones Concurrentes y Purga Total | `APSC-DV-000010/70/80` | Timeouts de inactividad `10m` admin / `15m` estándar; purga completa. |
| 15 | Bloqueo y Auth Tiempo Constante | `APSC-DV-000290..580` | Bloqueo 3 fallos/15m, Argon2id/Passkeys L3, 15 chars, temp 72h. |
| 16 | Unicode NFKC y Anti-Inyección Cmd | `APSC-DV-002510..2530` | Normalización NFKC, limpieza BiDi/Tags (`SEC-17`), cero interpolación shell. |
| 17 | Anti-XXE y Validación Magic-Bytes | `APSC-DV-002390/2485` | Rechazar `<!ENTITY`/DTD en parsers XML/JUnit/Cobertura. |
| 18 | Auditoría Inmutable y Alerta 75% | `APSC-DV-000650..1370` | Cadena WORM (`seq_num` + `pg_advisory_xact_lock`), alerta al 75%. |
| 19 | FIPS 140-3 y Ceroización Secretos | `APSC-DV-002010..2230` | Bóvedas AES-256-GCM con AAD por tenant y borrado explícito de memoria. |
| 20 | Cabeceras OSHP e Inicio Fail-Secure | `APSC-DV-002310..2770` | HSTS, CSP, `X-Frame-Options: DENY`, `nosniff`, arranque fail-closed. |
| 21 | OWASP API Top 10 y Anti-Mining | `APSC-DV-000450/460` | Cuotas de tasa, RBAC de servicio BOLA/BFLA y `ApprovalRequest`. |
| 22 | SBOM CycloneDX y Threat Modeling | `APSC-DV-001430/3230` | SBOM CycloneDX + OpenVEX, Actions SHA-40 (`zizmor`), FINOS CALM. |

---

## 2. Las 48 Reglas del Escáner Estático (`audit_security_stig_owasp`)

Se ejecutan offline mediante `mcp-qa-11x audit --mode security` o la herramienta MCP `audit_security_stig_owasp`:

- **Seguridad Central (`18`):** `SEC-01` hasta `SEC-17` (incluyendo `SEC-06` redacción SARIF/secretos, `SEC-10` verificación de permisos en `.env` activos marcando `mode > 0600` como `HIGH` aunque estén en `.gitignore`, `SEC-14` cadena WORM HMAC, `SEC-15` secretos prod, `SEC-16` continuidad de reto Pre-Auth y `SEC-17` ampliada sobre smuggling Unicode/BiDi/Variation-Selector, envenenamiento de `.mcp.json` / `.codex/config.toml`, `uvx`/`bunx`/`docker run` sin pineo, endpoints MCP remotos HTTP/SSE y Tool Shadowing entre servidores), más **`SEC-FAIL-CLOSED-HTTP`** (severidad `HIGH`, confianza `MEDIUM`, `DISA STIG V6R5 APSC-DV-002310` / `OWASP ASVS 5.0` / `CWE-636`, `SECURITY.es.md` `§4.40`), que inspecciona código fuente políglota no-test (`.ts`/`.js`/`.py`/`.go`/`.java`/`.kt`/`.cs`/`.php`/`.rs`) y detecta fallbacks reactivos (`catch`/`except`) o helpers de autorización que validan solo códigos simbólicos (`PERMISSION_DENIED`, `UNAUTHORIZED`, `FORBIDDEN`, etc.) o degradan sobre envoltorios de transporte (`TRANSPORT_ERROR`, `HTTP_CLIENT_ERROR`, `REQUEST_ERROR`) sin proteger respuestas numéricas HTTP `401`/`403` envueltas ni errores `UPID_TIMEOUT`/timeout.
- **Guardias de Endurecimiento y Deuda de Supresión:**
  - Lista ampliada `SENSITIVE_HOME_SUBDIRS` en fronteras de rutas (`.docker`, `.config/gh`, `.npmrc`, `.netrc`, `.gemini`) junto a `TRIVY_OFFLINE_DB_MISSING` fail-closed cuando faltan bases locales air-gapped de Trivy.
  - Reloj determinista mediante `QA11X_REFERENCE_DATE` para auditorías reproducibles de líneas base SARIF y supresiones inline `qa-11x-ignore`, tope obligatorio **`TTL <= 90d`** en excepciones inline (`QA-IGNORE-EXPIRED`), conjunto no suprimible **`FORBIDDEN_BASELINE_RULES`** (`SEC-03`, `SEC-04`, `SEC-06`, `SEC-10`, `SEC-12`, `SEC-13`, `SEC-17`, `SEC-CI-INJECT-01`, `SEC-FAIL-CLOSED-HTTP`, reforzado junto a `QA-IGNORE-FORBIDDEN`), además de detección `ENTERPRISE_HOLLOW_GATE` cuando un repositorio `enterprise` declara compuertas vacías.
- **Endurecimiento P0 en Runtime MCP y Scripts de Gobernanza:**
  - `outputSanitizer.ts`: saneamiento fail-closed de retornos no confiables de herramientas MCP para neutralizar *IssueTrojan* / *Tool Return Poisoning* indirecto preservando estructura JSON y claves estructurales como `rule_id` y `support_email`.
  - `promptGuard.ts`: elimina el límite de 64 tokens Base64 (analiza más allá de inundaciones hasta un techo acotado de bytes), ventana de exfiltración dividida en 5 líneas, decodificación URL/percent-encoding + hex y normalización de *confusables* cirílicos.
  - `secretRedactor.ts`: IBAN mod-97 (compacto y espaciado `O(n)`), NIF/NIE español mod-23, cookies de sesión con *negative lookahead* idempotente `(?!\[REDACTED_COOKIE\])` y lista blanca sintética RFC 2606/5737.
  - `mcp_tools_schema_sha256` + `mcp-server/tools-schemas.json`: fijado criptográfico SHA-256 aditivo de los esquemas JSON Zod canónicos de las 20 herramientas MCP junto a `mcp_tools_catalog_sha256`.
  - **Remote SSH Workspace Runner (`SECURITY.es.md` §4.42):** Precedencia exclusiva del operador (`QA_REMOTE_RUNNER_*` > `.qa-11x.json#remoteRunner` > `mode: "off"`) con **cero parámetro MCP `remote_host`** (preservando `RunEphemeralQaInputSchema` congelado e impidiendo la exfiltración del workspace por *prompt injection*); rechazo fail-closed de claves de credenciales y RCE (`password`, `privateKey`, `identityFile`, `preCommand`, `postCommand`, `sshOptions`, `proxyCommand`), inyección de opciones `-` en host y `strictHostKeyChecking` fuera de `yes|accept-new`; invocación directa endurecida de `ssh`/`rsync` (`shell: false`, `BatchMode=yes`, `ForwardAgent=no`, `ClearAllForwardings=yes`, `PermitLocalCommand=no`, `-- <host>`, `sh -s --` posicional); exclusiones salientes obligatorias `SEC-06`/`SEC-PATH-01` (`.git`, `.env*`, `*.pem`, `*.key`, symlinks externos); y validación entrante previa `tar -tvzf` anti-zip-slip/symlinks/dispositivos sobre evidencias permitidas con topes `<= 10 MiB`/archivo y `<= 25 MiB` totales (`0700`/`0600`).
  - Scripts endurecidos: `cosign_sidecar.py` (`verify-provenance` SLSA/in-toto), `curia_tally.py` (`session_integrity_sha256` contra alteración), `convergence_loop_ctl.py` (`override_poc` y `--human-attestation` fail-closed), `find_test_polluter.py` (`--victim` en `O(log N)`) y `socketless_chaos_proxy.py` (inyección de fallos offline sin socket).
- **Cadena de Suministro CI/CD (`4`):** `SEC-CI-ACTION-REF` (pineo SHA-40), `SEC-CI-ARTIPACKED-01` (`persist-credentials: false`), `SEC-CI-INJECT-01` (interpolación insegura), `SEC-CI-PR-TARGET-01` (prohibición de `pull_request_target`).
- **Dominios Especializados (`3`):** `SEC-MOB-01` (OWASP MASVS v2.1), `SEC-RSC-01` (DAL en React Server Components), `SEC-WS-PUBSUB-01` (KeyDB WebSocket Pub/Sub multi-tenant).
- **Invariantes QA y Contenedores (`19`):** `QA-CI-ESCAPE-01`, `QA-CLI-TTY-01`, `QA-CONTRACT-SDK-01`, `QA-COV-01`, `QA-DOCKER-LOCK-01`, `QA-DOCKER-LOOP-01`, `QA-DOCKER-TTY-01`, `QA-HEALTH-01`, `QA-IGNORE-EXPIRED`, `QA-IGNORE-FORBIDDEN`, `QA-IGNORE-NO-TRIGGER`, `QA-KARATE-IDEMP`, `QA-MAKE-CURDIR-01`, `QA-MYPY-01`, `QA-PG17-RLS`, `QA-PLAYWRIGHT-PIN-01`, `QA-SMOKE-01`, `QA-SSR-HYDRATION-01`, `QA-STRYKER-CFG-01`.
- **Integridad UI, i18n y Edge (`4`):** `UI-11X-01` (sin footers fijos), `UI-11X-02` (sin UUIDs crudos ni badges genéricos), `UI-11X-03` (caché edge/CDN e integridad MIME SPA) y **Regla #48 `QA-UI-I18N-01`** (condicional en proyectos con i18n/RTL y `0` falsos positivos en el resto, marcando propiedades CSS físicas `margin-left`/`padding-right`/`text-align: left|right` en favor de W3C CSS Logical Properties).

---

## 3. Arquitectura como Código FINOS CALM (7 Controles)

Los repositorios de nivel empresarial declaran fronteras de confianza en `architecture/<proyecto>.calm.json` y se validan offline con `validate_calm_architecture`:
1. `prompt-injection-guard` (`QA-PROMPT-GUARD`)
2. `rule-zero-ephemeral-docker` (`QA-RULE-ZERO`)
3. `postgres-rls-isolation` (`QA-PG17-RLS`)
4. `worm-hmac-audit-chain` (`SEC-14`)
5. `vault-aes-256-gcm` (`QA-VAULT-FIPS-SSRF`)
6. `git-closure-human-gate` (`QA-GIT-GATE-01`)
7. `cli-tty-anti-hang-guard` (`QA-CLI-TTY-01`)

`validate_calm_architecture` soporta autodescubrimiento de `architecture/*.calm.json`, exclusión explícita `"architecture/calm.json": "declined"` en `.qa-11x.json` **acotada estrictamente a repositorios solo-documentación / plano de control** (`isDocsOnlyControlPlaneRepo`; los repositorios `enterprise` con código runtime o grafo AST siguen obligados a mantener un archivo FINOS CALM válido), detección de claves JSON duplicadas y paridad `[UNREFERENCED_CONTROL]` / `[DANGLING_CONTROL_TARGET]`.

---

## 4. Evaluaciones IA Dual-Mode y Vibe-Rescue (5 Etapas)

- **Evaluaciones IA Dual-Mode (`ai-evals/`):**
  - **Modo 1 (CI Offline `$0`):** `make test-ai-offline` valida contratos deterministas de prompts, citas RAG, adaptadores de trazas (`golden_from_traces.py` para LangChain/LangGraph/LlamaIndex/CrewAI/AutoGen), latencia de voz WebRTC (`TTFB p95 <= 500ms`) y precisión `Decimal` en PDF/OCR.
  - **Modo 2 (Vivo Opt-In):** `make audit-llm` ejecuta DeepEval (`HallucinationMetric <= 0.05`, `FaithfulnessMetric >= 0.90`) y red-teaming OWASP LLM Top 10 con Promptfoo (retorna `exit 2` si faltan credenciales).
- **Vibe-Rescue en 5 Etapas (`vibe-rescue/`):**
  - `audit_vibe_prototype.py` (Python stdlib) diagnostica prototipos IA (Bolt.new, Lovable, v0, Replit Agent) en `VIBE-SEC-001` (secretos/auth expuestos), `VIBE-RLS-002` (falta de PG17 `FORCE RLS`), `VIBE-TYPE-003` (tipado), `VIBE-ARCH-004` (fronteras arquitectónicas) y `VIBE-QA-005` (línea base de pruebas), incluyendo plantillas `templates/rls_hardening.sql`.

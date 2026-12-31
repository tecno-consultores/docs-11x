# Desarrollo Seguro y Buenas Prácticas de Ingeniería

Esta guía sintetiza la filosofía de calidad (`docs/qa-philosophy.md`), las invariantes diarias de pruebas (`docs/02_BUENAS_PRACTICAS_Y_CONSIDERACIONES.md`) y los **22 Patrones de Código Seguro** (`docs/04_GUIA_DESARROLLO_SEGURO_Y_MITIGACION_DE_VULNERABILIDADES.md`) exigidos en QA-11X.

---

## 1. Filosofía de Ingeniería QA-11X (14 Pilares)

1. **`>= 95 %` de Cobertura Es un Piso, No una Meta:** Las compuertas de líneas y ramas eliminan código muerto sin probar, mientras la cobertura diferencial (`verify_diff_coverage.py` / `make diff-cov`) impide ocultar líneas nuevas sin pruebas detrás de la cobertura histórica.
2. **Paranoia Positiva (Pruebas de Mutación):** `MSI >= 80 %` en `mutmut`, `Stryker`, `Infection`, `PITest`, `gremlins`, `Stryker.NET`, `mutation_test` y `cargo-mutants` expone aserciones tautológicas.
3. **Inmutabilidad y Cero Contaminación del Host:** Docker efímero no-root (`Regla Cero`) garantiza ejecuciones limpias y reproducibles sin ensuciar la estación de trabajo.
4. **Diseño AI-First:** La gobernanza bilingüe separa reglas compactas en inglés para agentes (`<= 8 KB`) y `llms.txt` (`<= 4 KB`) de documentación humana espejo 1:1 EN/ES.
5. **Prevención de Deuda Técnica:** Techos estrictos de complejidad (`CC <= 5`, complejidad cognitiva `<= 15`, `max-params <= 4`, Radon Grado A) bloquean funciones inmanejables antes del merge.
6. **Aislamiento Estricto de Red y Frontera de Mocks:** Las suites unitarias corren bajo `--network none`; las APIs de terceros se aíslan tras puertos tipados mientras las bases de datos y cachés internos corren vivos en contenedores L04.
7. **Anti-Ceguera de Mocks:** Nunca mockees consultas SQLAlchemy/Alembic/ORM, `FORCE RLS` de PostgreSQL 17 ni ACLs de KeyDB al certificar persistencia — verifica contra `postgres:17-alpine` + `eqalpha/keydb` efímeros.
8. **Geometría Visual Anti-JSDOM:** `jsdom` no calcula cajas CSS reales, colisiones `z-index` ni solapamientos de pie fijo; certifica diseños UI en Chromium Playwright real (`375px`, `768px`, `1440px`) + `@axe-core/playwright`.
9. **Paridad Terminal ↔ Frontend y Tablas Mutables:** Cada mutación expuesta por CLI/API debe reflejarse fielmente en tablas UI, ordenación, filtrado y errores no destructivos (preservar los datos del formulario ante HTTP 4xx/5xx).
10. **Compuertas Locales y Dependencias Zero-Trust:** Hooks locales `Lefthook`, lockfiles congelados (`--frozen-lockfile`, `ignore-scripts=true`, `allowBuilds` en `pnpm-workspace.yaml`) y SBOMs CycloneDX frenan riesgos de cadena de suministro desde el equipo local.
11. **Seguridad Total (SAST + DAST + IaC):** Combina analizadores estáticos (`Bandit`, `OpenGrep`, `eslint-plugin-security`, `Psalm --taint-analysis`, `gosec`), escaneo dinámico (`OWASP ZAP`) y compuertas `Trivy` IaC/CVE.
12. **Resiliencia y Observabilidad:** Empareja métricas RED de Prometheus (`/metrics` + `trace_id`) y trazas OpenTelemetry (`InMemorySpanExporter`, `traceparent`) con inyección de fallos aislada sin socket (`.agents/scripts/socketless_chaos_proxy.py`, `0` `/var/run/docker.sock`).

---

## 2. Guardrails Operativos de Ingeniería

| ID del Guardrail | Modo de Fallo Prevenido | Aplicación Obligatoria |
| :--- | :--- | :--- |
| **`QA-TEST-SYNC-01`** | Actualizar código/contratos productivos dejando obsoletas u omitidas las pruebas preexistentes. | Co-evolucionar pruebas unitarias, de integración, BDD y de laboratorio en el mismo commit; cero skips sin verificar. |
| **`QA-MOCK-PARITY-01` y `SEC-FAIL-CLOSED-HTTP`** | Mocks externos simplificados que ocultan diferencias reales de telemetría SO/API o fallbacks reactivos que degradan silenciosamente ante HTTP `401`/`403` envueltos y errores `UPID_TIMEOUT`. | Anclar mocks a capturas reales saneadas preservando campos distintos de telemetría (`MemAvailable`/`memory.available` vs. `MemFree`/`memory.free` vs. `used`) y rutas de capacidades degradadas (almacenamiento `dir`/`raw` sin snapshots); exigir guardias fail-closed frente a HTTP `401`/`403` numéricos envueltos y timeouts (Regla #47, `SECURITY.es.md` §4.40). |
| **`verify_diff_coverage.py`** | Esconder líneas nuevas sin probar bajo una cobertura histórica alta del repositorio. | Compuerta diferencial multi-stack (`make diff-cov`) exigiendo `>= 95 %` en líneas modificadas. |
| **`QA-CI-ESCAPE-01`** | Errores de expansión `$$VAR` en `Makefile` vs. `$VAR` en GitHub Actions o resolución errónea de `$(CURDIR)` (`QA-MAKE-CURDIR-01`). | Validar estáticamente el escapado CI/Compose y pasar rutas absolutas del host de forma determinista. |
| **`QA-GIT-MODE-01`** | Scripts ejecutables (`scripts/*.sh`) versionados como `100644` en vez de `100755`, rompiendo CI Linux y contenedores no-root. | Exigir `git update-index --chmod=+x` (`100755`) en todos los scripts shell ejecutables. |
| **`QA-GITIGNORE-TEST-01`** | Reglas comodín en `.gitignore` ocultando archivos de prueba nuevos y generando falsos verdes con 0 tests recolectados. | Fallar la certificación si cualquier archivo de prueba coincide con `.gitignore` (`git check-ignore`). |
| **`QA-DOCKER-TTY-01`** | Bloqueos por TTY interactivo en despliegues CI (`docker compose run`) o Wrangler v4 intentando escribir en contenedores `read_only: true`. | Pasar siempre `docker compose run -T --rm`, montar `/tmp` escribible y fijar `HOME=/tmp`. |
| **`UI-11X-03` y `QA-UI-I18N-01`** | Herencia aditiva en `_headers` de Cloudflare Pages duplicando `Cross-Origin-Resource-Policy` / `X-Robots-Tag`, favicons rotos en Safari o propiedades CSS físicas rompiendo vistas RTL. | Desacoplar explícitamente cabeceras heredadas (`! Header-Name`) en subrutas, incluir `favicon.ico >= 48x48` e iconos `any` / `maskable` separados, y exigir W3C CSS Logical Properties en proyectos i18n/RTL (Regla #48 `QA-UI-I18N-01`, `0` falsos positivos en el resto). |
| **Runtime MCP y Deuda de Supresión (`outputSanitizer`, `promptGuard`, `QA-IGNORE-EXPIRED`)** | *Tool Return Poisoning* indirecto (*IssueTrojan*), evasiones Base64/multilínea/cirílicas, fugas PII/cookies o excepciones permanentes sobre reglas críticas. | Sanear retornos MCP no confiables en modo fail-closed (`outputSanitizer.ts`), fijar esquemas Zod vía `mcp_tools_schema_sha256` (`tools-schemas.json`), aplicar redacción IBAN/NIF/cookies (`secretRedactor.ts`), acotar waivers `qa-11x-ignore` a `<= 90d` (`QA-IGNORE-EXPIRED`) y prohibir baselines en `FORBIDDEN_BASELINE_RULES`. |
| **Contrato Híbrido `CHANGELOG.md` y Commits Estructurados (`[CHANGELOG-DETAIL-01]`)** | Viñetas vagas de `1–2` líneas en auditorías/refactors mayores, enlaces rotos hacia archivos efímeros de handoff o commits mezclando producto y scaffolding QA-11X. | Usar `1–2` líneas concretas en `MICRO_CHANGE`; usar subsecciones Keep a Changelog (`Added`/`Añadido`, `Changed`/`Cambiado`, `Fixed`/`Corregido`, `Security`/`Seguridad`, `Removed`/`Eliminado`) bajo `## [Unreleased]` en `FULL_11X`/convergencia/vibe-rescue detallando archivos/módulos afectados, síntoma/causa raíz, corrección, impacto operativo/breaking y verificación (nunca enlazar a `docs/QA_11X_HANDOFF.md` ni `.agents/artifacts/**`); usar Conventional Commits estructurados de 4 campos (`Why / Root cause`, `Changes`, `Impact / Breaking`, `Verified`) separando producto/pruebas del scaffolding QA-11X. |

---

## 3. Catálogo Curado de Patrones de Código Seguro (22 Patrones)

Toda aplicación endurecida bajo QA-11X aplica estos **22 patrones concretos de mitigación** (alineados con **DISA ASD STIG V6R5**, **OWASP ASVS 5.0** y **OWASP API Security Top 10 2023**):

| # | Patrón | Defensa Obligatoria |
| :-: | :--- | :--- |
| 1 | **Asignación Masiva (Mass Assignment)** | Separar estrictamente DTOs de entrada (`UserCreate`), modelos ORM (`UserInDB`) y esquemas de salida (`UserPublic`); rechazar campos desconocidos (`extra="forbid"`). |
| 2 | **Protección Anti-CSWSH (WebSockets)** | Validar cabecera `Origin` contra lista blanca explícita + ticket efímero de un solo uso (nunca confiar solo en cookies ambientales en upgrades WS). |
| 3 | **Saneamiento de Errores 422 en Prod** | Eliminar rutas internas de campos, expresiones regulares y trazas Pydantic/ORM en respuestas HTTP `422` en modo producción. |
| 4 | **Anti-SSRF con Resolución DNS Pre-Flight** | Resolver DNS antes de conectar, desenvolver IPv6 mapeadas a IPv4 (`::ffff:169.254.169.254`), rechazar CIDRs no globales (`loopback`, RFC 1918, `100.64.0.0/10` CGNAT, `169.254.169.254` IMDS) y conectar a la IP fijada preservando TLS SNI. |
| 5 | **Consultas SQL Parametrizadas** | Nunca interpolar entradas de usuario en identificadores SQL ni cláusulas `WHERE`; usar parámetros enlazados y listas blancas enum para columnas de ordenación. |
| 6 | **Cuotas de Subida y Anti-DoS** | Procesar subidas en streaming con topes estrictos de bytes (`413`), validación MIME por *magic bytes*, límites de descompresión (anti-gzip-bomb) y purga de archivos 0-byte al abortar. |
| 7 | **Higiene de Cabeceras en Proxy Inverso** | Limpiar cabeceras `X-Forwarded-*` no confiables en el borde y confiar únicamente en los `N` saltos más a la derecha coincidentes con `TRUSTED_PROXY_CIDRS`. |
| 8 | **Middleware Anti-CSRF Desacoplado** | Exigir tokens CSRF en mutaciones autenticadas por cookie y eximir limpiamente clientes API sin estado con `Authorization: Bearer`. |
| 9 | **Prevención XSS y Prototype Pollution** | Aplicar CSP estricto (`script-src 'self'` + hashes SHA-256, cero `'unsafe-inline'`), Trusted Types / DOMPurify y rechazar claves `__proto__`, `constructor` y `prototype`. |
| 10 | **Gracia de 5s en Rotación de Refresh Tokens** | Rotar tokens de refresco atómicamente con ventana de gracia acotada de 5 segundos para pestañas SPA concurrentes y revocar toda la familia ante reuso fuera de ventana. |
| 11 | **Aislamiento de `Idempotency-Key`** | Aislar claves de idempotencia por `(tenant_id, user_id, route, key)` y verificar igualdad del hash SHA-256 del payload antes de reenviar respuestas cacheadas. |
| 12 | **Ocultar OpenAPI/Swagger en Producción** | Deshabilitar automáticamente `/docs`, `/redoc` y `/openapi.json` cuando `ENVIRONMENT=production`. |
| 13 | **Mitigación Shift-Left de CVEs Transitivos** | Parchear vulnerabilidades transitivas directamente en lockfiles congelados (`uv.lock`, `pnpm-lock.yaml`, `composer.lock`, `Cargo.lock`) con compuertas `Trivy` + `pip-audit`/`pnpm audit`. |
| 14 | **Límite de Sesiones y Purga Total en Logout** | Aplicar TTLs absolutos/de inactividad por rol, tope de sesiones concurrentes y revocación atómica en KeyDB al cerrar sesión (`SEC-16`). |
| 15 | **Bloqueo de Cuentas y Tiempo Constante** | Aplicar bloqueo progresivo y `hmac.compare_digest` / `timingSafeEqual` + hash ficticio para eliminar canales laterales de enumeración de usuarios. |
| 16 | **Canonicalización `NFKC` y Comandos Seguros** | Normalizar entradas (`NFKC`), rechazar caracteres BiDi/Trojan Source (`SEC-17`), sanear CR/LF en cabeceras y prohibir `shell=True` o invocación shell por cadenas. |
| 17 | **Anti-XXE y Deserialización Segura** | Desactivar entidades externas XML (`defusedxml`), prohibir `pickle`/`yaml.load` (usar `yaml.safe_load` + validación de esquema) y validar *magic bytes*. |
| 18 | **Auditoría WORM Inmutable y Alerta al 75 %** | Serializar registros con `seq_num BIGINT` monotónico + `pg_advisory_xact_lock`, encadenar con HMAC-SHA256 (`SEC-14`), sanear inyección CR/LF y alertar al 75 % de capacidad. |
| 19 | **Criptografía Validada y Exportación Segura** | Usar primitivas alineadas a FIPS (`AES-256-GCM`, `Ed25519`, `SHA-256`, `Argon2id`), limpiar búferes efímeros cuando proceda y neutralizar inyección de fórmulas CSV/Excel (`=`, `+`, `-`, `@`). |
| 20 | **Cabeceras OWASP OSHP y Arranque Fail-Secure** | Emitir todas las cabeceras OSHP (`HSTS`, `CSP`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`, `X-Frame-Options: DENY`), fallar en cerrado al arrancar si faltan secretos de producción (`SEC-15`) y rechazar fallbacks reactivos que degraden ante HTTP `401`/`403` numéricos envueltos o errores `UPID_TIMEOUT`/timeout (`SEC-FAIL-CLOSED-HTTP`). |
| 21 | **OWASP API Top 10 y Anti-Data-Mining** | Exigir límites de paginación (`limit <= 100`), verificación de propiedad por objeto (`BOLA`/`BFLA`) y validación de esquemas + timeouts en APIs externas (`API10:2023`). |
| 22 | **SBOM/CBOM y Modelado de Amenazas en Código** | Generar SBOMs CycloneDX (`ECMA-424`), verificar firmas Cosign y codificar controles de arquitectura en FINOS CALM (`qa-11x.calm.json`). |

### Fragmentos de Referencia (Patrones Seguros Sin Secretos)

=== "PostgreSQL 17 Multi-Tenant `FORCE RLS` (`SEC-13`)"

    ```sql
    -- El rol de aplicación DEBE ser NOSUPERUSER NOBYPASSRLS
    ALTER TABLE invoices ENABLE ROW LEVEL SECURITY;
    ALTER TABLE invoices FORCE ROW LEVEL SECURITY;

    CREATE POLICY invoices_tenant_isolation ON invoices
      USING (tenant_id = current_setting('app.current_tenant_id', true)::uuid)
      WITH CHECK (tenant_id = current_setting('app.current_tenant_id', true)::uuid);
    ```

=== "Desacoplamiento de DTOs en FastAPI (`SEC-15`)"

    ```python
    from pydantic import BaseModel, ConfigDict, EmailStr


    class UserCreate(BaseModel):
        model_config = ConfigDict(extra="forbid")
        email: EmailStr
        display_name: str
        # Nunca aceptar role, is_admin ni tenant_id desde payloads no confiables


    class UserPublic(BaseModel):
        id: str
        email: EmailStr
        display_name: str
        # Nunca exponer password_hash, mfa_secret ni metadatos internos de auditoría
    ```

=== "Bóveda Autenticada AES-256-GCM (Python)"

    ```python
    import os
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM


    def encrypt_secret(key_32b: bytes, plaintext: bytes, aad: bytes) -> bytes:
        """Cifra con nonce CSPRNG único de 96 bits ligado al AAD de tenant/campo."""
        if len(key_32b) != 32:
            raise ValueError("AES-256-GCM requiere una clave de 32 bytes")
        nonce = os.urandom(12)
        return nonce + AESGCM(key_32b).encrypt(nonce, plaintext, aad)
    ```

---

Guías relacionadas: [Seguridad, STIG y Gobernanza IA](security.md) · [Arquitectura y Pirámide de 14 Capas](architecture-pyramid.md) · [Solución de Problemas Docker](docker-troubleshooting.md) · [Gobernanza, Seguridad y Licencias](../integration/governance-security-and-licenses.md).

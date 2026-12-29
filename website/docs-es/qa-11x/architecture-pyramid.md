# Arquitectura y Pirámide de Calidad (14 Capas)

QA-11X reemplaza las suites ad-hoc por una **pirámide de verificación de 14 capas** más **6 meta-compuertas transversales**, diseñada para eliminar regresiones silenciosas, falsos verdes por mocks y deriva de requisitos en los 16 stacks. Para ver el mapa exacto de herramientas en los 18 entornos y la explicación detallada de cada uno de los 14 tipos de pruebas, consulta la [Matriz de Herramientas de Pruebas (18 Entornos)](blueprints.md#3-matriz-de-herramientas-de-pruebas-18-entornos) y la [Guía Detallada de los 14 Tipos de Pruebas](blueprints.md#4-guia-detallada-de-los-14-tipos-de-pruebas).

---

## La Pirámide de Calidad de 14 Capas

| Capa | Nombre | Herramientas / Controles Principales | Umbral Bloqueante |
| :---: | :--- | :--- | :--- |
| **L01** | Análisis Estático, Secretos y SBOM | `ruff`, `eslint`, `shellcheck`, `clippy`, `golangci-lint`, `detekt`/`ktlint`, `tflint`/`conftest`, OpenGrep (`42` reglas incl. HCL), `SEC-03` (HCL y plantillas SQL Kotlin), detección de cambios rompientes OpenAPI/AsyncAPI (`oasdiff`), CycloneDX SBOM, Trivy | `0` errores lint, `0` secretos, `0` Trivy HIGH/CRITICAL |
| **L02** | Tipado Estricto y Complejidad | `mypy --strict`, `tsc --noEmit`, `astro check`, `PHPStan max`, Kotlin `-Werror`/`allWarningsAsErrors`, HCL `validate`, `Radon`, `SonarJS`, `cyclop`, `detekt.yml.example` | `0` errores de tipos, `CC <= 5`, `MI >= A`, `max-params <= 4` |
| **L03** | Pruebas Unitarias Herméticas y Orden Aleatorio | `pytest` (`pytest-randomly`/`PYTEST_SHUFFLE_SEED`), `vitest` (`--sequence.shuffle`), `pest`, `xUnit`/bUnit (`.razor`), `JUnit 5`/`Kotest` (`*Spec.kt`), `.astro`, `go test -race -shuffle=on`, `tofu`/`terraform test`, `bats + kcov`, `find_test_polluter.py --victim` (`O(log N)`) | `>= 95.0%` cobertura de líneas, ramas y diff (`QA-COV-01`), cero fallos por orden de ejecución |
| **L04** | BD Viva y Paridad ORM | `postgres:17-alpine` efímero, Alembic (`downgrade()` reversible + AST `lock_timeout`)/EF/Flyway/SQLx/Prisma/Drizzle/TypeORM/JetBrains Exposed, Squawk PG17 (Gate 7) | `FORCE RLS` vivo, WORM `seq_num`, migraciones reversibles, cero bloqueos inseguros |
| **L05** | Contratos y Fuzzing API | Pact V4, fuzzing OpenAPI con Schemathesis, diffs rompientes `oasdiff`/AsyncAPI, paridad bidireccional de rutas | `0` discrepancias de esquema, `0` cambios rompientes, `0` endpoints huérfanos |
| **L06** | BDD Caja Negra de API | Karate Labs API (`sinfallas/karatelabs`) o runners proporcionales sin JVM | UUID dinámico en `Idempotency-Key` (`QA-KARATE-IDEMP`) |
| **L07** | Caja Negra UI / HTTP / SSG | Karate Labs UI, contratos OWASP OSHP, Refresco Dual (`?refresh=true`), resiliencia frontend (`resilience.e2e.ts` offline/`503`) o **Equivalencia L07 SPA** (Playwright Screenplay multi-rol + 3 viewports `375/768/1440px` + `@axe-core/playwright` + LHCI para SPAs Vue/React) | `0` contratos HTTP/caché/cabeceras, resiliencia offline o SPA rotos |
| **L08** | Pruebas de Mutación | `mutmut`, `Stryker`, `Infection`, `Stryker.NET`, `PITest`, `gremlins`, `cargo-mutants` | **`MSI >= 80%`** (incremental por grafo AST con M46; `< 30%` de archivos productivos mutados emite advertencia `PARTIAL` en Stryker y Mutmut v2/v3) |
| **L09** | E2E Navegador Real, VRT y A11y | Playwright Screenplay (Noble Chromium pineado), `@axe-core/playwright`, VRT determinista `$0` (`animations: 'disabled'`), Reflow `320px`, pseudo-localización (`qps-ploc`) y RTL, Lighthouse CI | `0` violaciones WCAG 2.1/2.2 AA, Perf `>= 90`, `CLS = 0` |
| **L10** | Carga, Concurrencia e Integridad Supply-Chain | `grafana/k6`, Locust, Artillery, procedencia SLSA/in-toto offline (`cosign_sidecar.py verify-provenance`), OpenVEX alcanzable y guardia contra fuga PII | Umbrales p95/p99 y bloqueos, `0` VEX alcanzables ni fugas PII |
| **L11** | DAST Dinámico | `zaproxy/zap-stable`, cabeceras OSHP, inicio Fail-Secure | `0` hallazgos dinámicos altos/críticos |
| **L12** | Caos sin Socket y Telemetría Pre-Caos | `.agents/scripts/socketless_chaos_proxy.py` no-root (`chaos-proxy`, `0` `/var/run/docker.sock`, opt. `Toxiproxy` externo) + Prometheus `/metrics` (`trace_id`) + OpenTelemetry `InMemorySpanExporter` (`traceparent`) | Recuperación verificada ante inyección de fallos con métricas RED y trazas |
| **L13** | Fixtures Trimodales, Paridad de Mocks, Reloj y DST | Estados Virgin / Nominal / Degraded, paridad de telemetría real SO/API (`MemAvailable`/`memory.available` vs. `MemFree`/`memory.free` vs. `used`) y matriz de capacidades degradadas (`QA-MOCK-PARITY-01`, p. ej. almacenamiento `dir`/`raw` sin snapshots), fallbacks reactivos fail-closed ante HTTP `401`/`403` y `UPID_TIMEOUT`/timeout (`SEC-FAIL-CLOSED-HTTP`), fases Pending / Active / Expired y transiciones de zona horaria/DST (*spring-forward*/*fall-back*) | `0` defectos de ceguera de estado o fronteras DST + 11 reglas Anti-Silo |
| **L14** | Propiedades, Modelo con Estado, Metamórficas y Fuzzing Acotado *(Solo Enterprise)* | `L14_PROPERTY_STATEFUL_METAMORPHIC`: Property-Based Testing (`Hypothesis`, `fast-check`, `proptest`, `jqwik`, `FsCheck`, Go fuzz), Model-Based Testing con estado (`RuleBasedStateMachine`, `fc.modelRun`), pruebas metamórficas y fuzzing acotado con semilla (`@seed` / `-fuzztime=10s`); referencia #20 (`20-property-stateful-fuzz-determinism.md`) | Invariantes deterministas con semilla en `enterprise` (`NOT_APPLICABLE` en tiers `standard` e `iac` puro) |

### 6 Meta-Compuertas Transversales
1. **Graphify AST + FINOS CALM + Compuerta de Certificación 13+1 Checks:** Análisis de impacto previo a editar, fronteras topológicas (`.agents/boundaries.json`), `7` controles obligatorios FINOS CALM y `pr_verdict_attestation.json` firmado (`generate_pr_verdict.py`).
2. **Evaluaciones IA Dual-Mode y `promptGuard`:** Modo 1 contratos CI offline `$0` (incl. pruebas metamórficas de RAG/redacción) + Modo 2 vivo DeepEval (`Hallucination <= 0.05`, `Faithfulness >= 0.90`) y Promptfoo OWASP LLM Top 10.
3. **Vibe-Rescue en 5 Etapas:** Endurecimiento de prototipos IA a estándar empresarial (`VIBE-SEC-001`..`VIBE-QA-005`) sin romper su UX.
4. **TMS Empresarial y Release Gate:** Sincronización sin infraestructura con Jira/Zephyr/Xray/GitHub y compuerta `GO`/`NO_GO` (`exit 30` en `NO_GO`).
5. **`MG-05` (`release_evolution_dr` — Evolución, Rollback y DR):** Compuerta transversal en `standardReadiness.ts` y señal aditiva en `evaluate_release_gate` que valida compatibilidad `N-1 -> N`, reversibilidad de rollback, DR `RTO <= max_rto_seconds`, `RPO == 0` e integridad de checkpoint WORM post-restauración (`N_MINUS_1_INCOMPATIBLE`, `ROLLBACK_NOT_VERIFIED`, `DR_RTO_EXCEEDED`, `DR_RPO_VIOLATION`, `WORM_POST_RESTORE_FAILED`).
6. **`MG-06` (`supply_chain_privacy_mcp` — Supply-Chain, Privacidad e Integridad MCP):** Compuerta transversal en `standardReadiness.ts` y señal aditiva en `evaluate_release_gate` que verifica procedencia SLSA/in-toto, paridad de build reproducible, violaciones OpenVEX alcanzables `== 0`, fugas PII `== 0` e integridad del digest de esquemas MCP (`SLSA_PROVENANCE_FAILED`, `REPRODUCIBLE_BUILD_FAILED`, `REACHABLE_VEX_VIOLATION`, `PII_LEAKAGE_DETECTED`).

---

## Laboratorio Offline Estandarizado (`QA-LAB-11X-STD`, `schema_version: "1.0.0"`)

**`QA-LAB-11X-STD`** congela un laboratorio de autoverificación offline uniforme en los `9` repositorios QA-11X (`45` escenarios en total, preservando los inmutables `qa-11x-lab/scenarios/01..25` junto a los escenarios extendidos `26..28`):

- **Estructura Estándar:** `tests/lab/scenarios/NN-*/expected-findings.json` con fixtures **Virgin**, **Nominal**, **Degraded** y **Trap** adversariales ejecutados vía `tests/lab/run-lab.{py,mjs}` (`make qa-lab`).
- **Garantías del Contrato:** Soporta `--scenario` y `--json` acotado (`<= 2 KB` PASS), exige `forbid_silent_skip: true`, verifica `zero_footprint_sha256: true` (árbol de trabajo idéntico byte a byte antes y después) y materializa `graph.fixture.json` estrictamente bajo `/tmp` para evitar contaminar grafos AST o escaneos de seguridad productivos.

---

## Desarrollo Guiado por Especificaciones (SDD / EARS)

Para cambios `FULL_11X`, el ciclo [`qa-11x-spec-driven`](../mcp/skills/qa-11x-spec-driven.md) erradica la deriva silenciosa de requisitos:

1. **Redacción (`FORWARD`):** Redactar la especificación con IDs inmutables `REQ-NNN` en **sintaxis EARS** (`Ubiquitous`, `Event-driven`, `State-driven`, `Optional` y `Unwanted: IF ... THEN` obligatorio), umbrales numéricos medibles y sección explícita `Out of Scope` (Anti-YAGNI).
2. **Aprobación Humana (`DRAFT -> APPROVED`):** Obtener confirmación explícita del operador antes de escribir código productivo y registrar `spec_path` en `session_flight_recorder`.
3. **Verificación Mecánica (`verify_spec_conformance.py`):** Cada fila `MUST` de la Matriz de Conformidad exige `Status: PASS`, puntero real `archivo:L<línea>` de implementación y puntero de prueba que contenga literalmente el token `REQ-NNN`.
4. **Backfill JIT (`BACKFILL_AS_BUILT`):** Los módulos legados se documentan Just-In-Time estrictamente como `Status: DRAFT` (nunca autoaprobados) hasta revisión humana.

---

## 11 Invariantes UAT Anti-Ceguera

Para impedir pruebas verdes en local que fallan en producción:
1. **Propagación Entre Módulos Sin Mocks:** Mutar Módulo A y consultar Módulo Consumidor B contra BD viva sin mocks.
2. **Ciclo Temporal de 3 Fases:** Verificar Pendiente (`t < starts_at`), Activo (`starts_at <= t <= ends_at`) y Expirado/Revertido (`t > ends_at` + auditoría).
3. **Argumentos de Auditoría, `JSONB`/`Decimal` e Identidades Humanas:** Verificar argumentos de `write_audit_log`; serializar `Decimal` sin `default=str`; prohibir UUID v4 crudo en nombres visibles (`UI-11X-02`).
4. **Refresco Dual Automático y Manual:** Emparejar `setInterval` (`clearInterval`) / WebSocket con refresco manual (`?refresh=true`).
5. **Timeouts de Transferencia Pesada y Lotes:** Exigir `timeout >= 180s` + purga de archivos 0-byte; validar `results[].status` en lotes `200 OK`.
6. **Cero PASS Hardcodeado:** Todo chequeo no ejecutado debe devolver `SKIPPED` / `detected: false`.
7. **Sincronización Post-Import de `Settings` (`QA-SMOKE-01`) y Secretos Prod (`SEC-15`):** Mutar env + objeto de configuración y restaurar en `finally` con claves efímeras `>= 32B`.
8. **Continuidad de Reto Pre-Auth (`SEC-16`):** Certificar `login -> mfa/enroll|verify` en una prueba KeyDB sin mocks (`challenge_id >= 128 bits`, `GETDEL`/Lua atómico, `TTL <= 300s`).
9. **Arranque Real y Healthcheck (`QA-HEALTH-01`):** Arrancar entrypoints reales con configuración productiva sin mockear `OPTIONAL_WORKERS`.
10. **Anti-Bloqueo TTY en CLI + MCP (`QA-CLI-TTY-01`):** Invocaciones sin `--stdio` en TTY interactivo imprimen ayuda y salen con `0` (`<= 5s`).
11. **Transporte SDK y Smoke de Lockfiles (`QA-CONTRACT-SDK-01`, `QA-DOCKER-LOCK-01`):** Probar servidores de protocolo sobre `InMemoryTransport` real e instalar dependencias en Docker exclusivamente desde lockfiles congelados + smoke post-build.

---

## Arquitectura C4 del Ecosistema (`ARCHITECTURE_C4.md`)

QA-11X modela su frontera híbrida Humano + IA en tres vistas arquitectónicas C4:

1. **Nivel 1 — Contexto de Sistema:** Desarrolladores y **28 agentes IA de programación** interactúan con repositorios consumidores a través de `@sinfallas/mcp-qa-11x` (`stdio`) y compuertas locales `Lefthook`; la CI en la nube (GitHub Actions / `qa-11x-ci-adapters`) es estrictamente de verificación en solo lectura (`QA-GIT-GATE-01`), mientras los humanos conservan la autoridad exclusiva de `git push` y lanzamientos.
2. **Nivel 2 — Contenedores y Ecosistema MCP:** Separa la capa de control del IDE/MCP (`promptGuard`, `outputSanitizer`, `TaskStateGuard`, `session_flight_recorder`) de los contenedores efímeros no-root `sinfallas/*` serializados (`--network none`, profiling in-process `cProfile`/`memray` y V8 nativo `--cpu-prof --heap-prof`) y los sidecars L04/L11/L12 aislados (`postgres:17-alpine`, `eqalpha/keydb`, `OWASP ZAP`, `socketless_chaos_proxy.py` con `0` `docker.sock`).
3. **Nivel 3 — Flujo Interno de Componentes:** Encadena toda tarea mutante por `inspect_project_config` → `inspect_ast_blast_radius` (Graphify AST + `.agents/boundaries.json`) → `run_ephemeral_qa` (candado FIFO, temperatura `< 85°C` / RAM `>= 12%`) → `certify_11x_gate` (`pr_verdict_attestation.json` SHA-256) → `clean_workspace_11x`.

Para los 14 pilares de filosofía, 22 patrones de código seguro y solución de fallos Docker Regla Cero, consulta [Desarrollo Seguro y Buenas Prácticas](secure-coding-and-best-practices.md) y [Solución de Problemas Docker](docker-troubleshooting.md).

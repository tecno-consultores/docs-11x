# Visión General de QA-11X

El **Estándar QA-11X** (MIT Open Source) es un estándar determinista y políglota de calidad de software, seguridad por diseño y gobernanza para agentes IA de programación desarrollado por Tecno Consultores. Su motor central se distribuye mediante [`@sinfallas/mcp-qa-11x`](https://www.npmjs.com/package/@sinfallas/mcp-qa-11x) (`347` artefactos verificados con SHA-256, `20` herramientas MCP, `13` recursos, `14` subcomandos CLI, `15` skills modulares, `6` categorías Companion MCP incl. `persistent_memory` / `engram` y `16` stacks hidratables) y se verifica mediante el contrato estandarizado de laboratorio offline **`QA-LAB-11X-STD`** (`45` escenarios offline en 9 repositorios junto a los `28` escenarios independientes de [`qa-11x-lab`](repos/qa-11x-lab.md)).

---

## Regla Cero: Aislamiento Total en Docker Efímero

Cada linter, verificador de tipos, prueba unitaria, validación de migraciones, suite de mutación, escáner SAST y prueba E2E corre dentro de **contenedores Docker efímeros no-root serializados** ([`sinfallas/*`](docker-images.md) pineados por digest `@sha256:`):

- Cero ejecución directa en el host (`pip`, `uv`, `pytest`, `pnpm`, `vitest`, `cargo`, `go test` en el host están prohibidos).
- Endurecimiento obligatorio: `-u "$(id -u):$(id -g)"`, `HOME=/tmp`, `--rm --restart=no`, `--cap-drop=ALL`, `--security-opt=no-new-privileges:true`, `--network none` offline (`QA_OFFLINE=1`) y `QA_MAX_CONCURRENT_CONTAINERS=1` para evitar OOM, estrangulamiento térmico y tormentas `veth*` en Linux.
- Cero credenciales reales de producción y cero `git push` autónomo (`QA-GIT-GATE-01`).

---

## Las 10 Leyes Ejecutivas Innegociables

1. **Regla Cero:** Ejecución serializada en Docker efímero no-root (`--network none` offline), delegando exploración viva de navegador/SAST únicamente a Companion MCP activos.
2. **Cobertura y Tipado Estricto:** `>= 95%` de cobertura de líneas/ramas y diff (`QA-COV-01`), compilación estricta (`mypy --strict`, `TreatWarningsAsErrors`, `dart analyze --fatal-infos --fatal-warnings`, `clippy -D warnings`), `CC <= 5` y `MSI >= 80%` (`QA-STRYKER-CFG-01`).
3. **Unidades Herméticas vs. BD Viva:** Los mocks (`MockDbSession`, `AsyncMock`, stubs HTTP) se restringen exclusivamente a `.unit.*` — nunca en pruebas de integración ni Anti-Silo.
4. **Anti-JSDOM, SSR y Refresco Dual:** Prohibidos pies de página `position: fixed` (`UI-11X-01`), globales de navegador sin guardia en SSR (`QA-SSR-HYDRATION-01`) e imágenes Playwright sin pinear (`QA-PLAYWRIGHT-PIN-01`); emparejar WebSocket/temporizadores con `[ 🔄 Refrescar ]` (`?refresh=true`).
5. **Fusión Quirúrgica y Pure Thin-Repo:** Fusionar `.example` sin sobreescribir código de aplicación; cero copias locales duplicadas de skills/reglas globales (`reconcile-agents`).
6. **BDD Proporcional, Cero Huérfanos y `QA-TEST-SYNC-01`:** UUIDs dinámicos en `Idempotency-Key` (`QA-KARATE-IDEMP`); cero componentes UI o rutas API huérfanas; coevolución obligatoria de suites unitarias, integración, BATS y Karate.
7. **22 Controles DISA STIG V6R5 y OWASP ASVS 5.0 (48 Reglas Estáticas):** PostgreSQL 17 RLS (`NOBYPASSRLS` + `after_begin` + `security_invoker`), cadenas de auditoría WORM, bóvedas AES-256-GCM, anti-SSRF, `NFKC` + smuggling Unicode/MCP (`SEC-17`), fallbacks reactivos fail-closed HTTP `401`/`403` y timeouts (`SEC-FAIL-CLOSED-HTTP`), OSHP, Argon2id/Passkeys L3, CycloneDX + OpenVEX, CI SHA-40 + `zizmor` (`SEC-CI-*`), RSC DAL (`SEC-RSC-01`), MASVS v2.1 (`SEC-MOB-01`), KeyDB WS PubSub (`SEC-WS-PUBSUB-01`), CSS lógico i18n/RTL (`QA-UI-I18N-01`), waivers inline `<= 90d` (`QA-IGNORE-EXPIRED`) y `QA-IGNORE-FORBIDDEN`.
8. **Telemetría RED Pre-Caos:** Exponer `/metrics` (`trace_id`) y trazas OpenTelemetry antes de perfiles de carga (`k6`) o caos sin socket (`socketless_chaos_proxy.py`, `0` `/var/run/docker.sock`).
9. **Fixtures Trimodales, Paridad de Mocks y Reloj de 3 Fases:** Validar estados Virgin, Nominal y Degraded en 3 fases temporales (`t < starts_at`, `starts_at <= t <= ends_at`, `t > ends_at`), anclar mocks externos SO/API/hardware a capturas reales saneadas (`QA-MOCK-PARITY-01` — preservando campos distintos de telemetría como Linux `MemAvailable`/`memory.available` vs. `MemFree`/`memory.free` vs. `used`, rutas de capacidades degradadas/no soportadas como almacenamiento `dir`/`raw` sin snapshots y aserciones fail-closed HTTP `401`/`403` y timeouts bajo `SEC-FAIL-CLOSED-HTTP`), exigir modo `100755` en scripts ejecutables (`QA-GIT-MODE-01`) y ejecutar Graphify AST antes y después de editar.
10. **Cierre, Evidencia Fresca y `QA-GIT-GATE-01`:** Exigir salida fresca de Docker antes de reportar PASS, mantener `ACTIVE_TASK.md <= 40` líneas, ejecutar `certify_11x_gate` + `clean_workspace_11x(dry_run=false)`, hacer solo commit local y registrar escapes con `propose_skill_evolution_pr`.

---

## 3 Niveles de Adopción Progresiva (`.qa-11x.json` v3)

| Nivel | Perfil Objetivo | Compuertas Obligatorias |
| :--- | :--- | :--- |
| **`starter`** | Adopción Día 1 en brownfield (30s) | Cero secretos, Docker Rule Zero, `.qa-11x.json` v3, conector Thin-Repo en `AGENTS.md`, ruta `DOCS_ONLY`. |
| **`standard`** *(predeterminado)* | Equipos en producción diaria | Todo `starter` + cobertura `>= 95%`, tipado estricto, `CC <= 5`, sharding CI por Graphify AST (40–60% de ahorro), `QA-UI-ANTI-001..005`, Lefthook y PR CI. |
| **`enterprise`** | Sistemas regulados y multi-tenant | Pirámide `FULL_11X` de 14 capas (`L01`–`L14` incl. Propiedades/Modelo/Metamórficas/Fuzzing + `MG-05`/`MG-06`), FINOS CALM bloqueante (`7` controles), specs EARS `REQ-NNN` (`requireFeatureSpecs: true`), PG17 RLS + WORM, STIG V6R5 / ASVS 5.0, reloj 3 fases, Pact + k6, AI Evals y Release Gate. |

### 3 Rutas de Ejecución Proporcional

- **`DOCS_ONLY`:** Documentación Markdown humana (`*.md`, `docs/`) — `0` ejecuciones Docker QA/AST -> sincronizar `CHANGELOG.md` -> `certify_11x_gate` -> commit local.
- **`MICRO_CHANGE`:** `<= 3` archivos, `< 5` llamadores AST, `0` cambios de rutas/ORM — plan de 3 líneas -> `inspect_ast_blast_radius` -> `QA-TEST-SYNC-01` + `run_ephemeral_qa` -> refresco AST -> `certify_11x_gate` -> `clean_workspace_11x` -> commit local.
- **`FULL_11X`:** `> 3` archivos, nuevas API/UI/ORM/seguridad o blast radius `MED`/`HIGH` — `/plan` -> spec EARS aprobada (`qa-11x-spec-driven`) -> `session_flight_recorder` -> pirámide completa -> `verify_spec_conformance.py` -> refresco AST -> `certify_11x_gate` -> limpieza -> commit local.

Siguiente: [Inicio Rápido](quickstart.md) · [Arquitectura y Pirámide (14 Capas)](architecture-pyramid.md) · [Desarrollo Seguro y Buenas Prácticas](secure-coding-and-best-practices.md) · [Catálogo de Imágenes Docker](docker-images.md) · [Solución de Problemas Docker](docker-troubleshooting.md) · [10 Repositorios QA-11X](repos/qa-11x-ecosystem.md).

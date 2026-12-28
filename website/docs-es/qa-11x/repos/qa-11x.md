# `qa-11x` (`qa-testing-blueprints`) — Motor Central y Servidor MCP

- **Repositorio:** [`tecno-consultores/qa-11x`](https://github.com/tecno-consultores/qa-11x) *(carpeta local: `qa-testing-blueprints`)*
- **Paquete:** [`@sinfallas/mcp-qa-11x`](https://www.npmjs.com/package/@sinfallas/mcp-qa-11x) · MCP Registry: `io.github.tecno-consultores/mcp-qa-11x` · Node `>= 24.0.0` · Licencia MIT

---

## Arquitectura y Manifiesto

`qa-11x` es el motor central autoritativo que empaqueta:
- **`manifest.json` (`schema_version: "1.0.0"`):** Índice criptográfico SHA-256 de **`341` artefactos de blueprints** en **16 stacks hidratables** (incluyendo `iac/` doble motor y `java/detekt.yml.example`) + `architecture/` + `mcp-server/`, junto a `mcp_tools_catalog_sha256`.
- **`mcp-server/`:** Servidor MCP en TypeScript y CLI headless (`bin: mcp-qa-11x`) con **20 herramientas MCP**, **13 recursos MCP** (`?lang=en|es`, incl. `blueprint://iac/readme` bilingüe), **14 subcomandos CLI**, **6 categorías Companion MCP** (`detectCompanionMcps`, incorporando `persistent_memory` / `engram`) y filtrado de tokens `--toolset=core|auto|full`.
- **`.agents/skills/`:** **15 skills modulares de carga progresiva** (`19` referencias en `qa-11x-architect`, incl. `19-stack-iac.md`, junto a [`qa-11x-convergence-loop`](../../mcp/skills/qa-11x-convergence-loop.md) y [`qa-11x-curia`](../../mcp/skills/qa-11x-curia.md)) instaladas globalmente en los IDEs mediante `install-skill` (cero duplicación en repositorios consumidores).
- **`.agents/scripts/` y `.agents/schemas/`:** **`41` scripts de automatización** (sumando `convergence_loop_ctl.py` y `curia_tally.py` en Python 3.15 stdlib, modo `100755`) y **`12` esquemas JSON Draft 2020-12** que rigen `.qa-11x.json` v3, `pr_verdict_attestation.json`, `qa-evidence`, `sarif-profile`, `sarif-baseline`, `mutation-summary`, `session-diagnosis`, `session_checkpoint`, `boundaries`, `convergence-state.v1`, `curia-decision.v1` y `curia-verdict.v1`.

## Capacidades Principales

- **Certificación Headless (`certify`) y Atestación Firmada (`generate_pr_verdict.py`):** `mcp-qa-11x certify` ejecuta la compuerta de `13+1` chequeos (incl. chequeo opt-in criptográfico TDD `RED -> GREEN`) y Release Gate opcional; `.agents/scripts/generate_pr_verdict.py` (`make pr-verdict`) emite `.agents/artifacts/pr_verdict_attestation.json` firmado (`"APTO PARA MERGE"` o `"BLOQUEADO"`), `attestation_sha256`, `.hmac` opcional y sidecar desacoplado `.cosign.bundle` Wave 5 (`I1`).
- **Auditor Estático de Seguridad (`audit`):** Evalúa **47** reglas deterministas (`+QA-IGNORE-FORBIDDEN`, `+SEC-FAIL-CLOSED-HTTP`) mapeadas a 22 controles DISA ASD STIG V6R5 y OWASP ASVS 5.0 (`40` requisitos de defensa en profundidad en `SECURITY.es.md` §4.40) con salida SARIF 2.1.0 (redactada bajo `SEC-06`), saneamiento aditivo sin código fuente de `codeFlows`/`threadFlows` en `_sarif_sanitizer.py` y `sarif-profile.v1.schema.json` (`MAX_CODE_FLOWS=5`, `MAX_THREAD_FLOWS=3`, `MAX_THREAD_FLOW_LOCATIONS=32`, URIs POSIX relativas, cero claves prohibidas `snippet`/`contextRegion`/`contents`/`rendered`, omitido si no existe), Línea Base SARIF Día 1 (`M45`) y validación FINOS CALM (`7` controles obligatorios).
- **Endurecimiento Central, `QA-LAB-11X-STD` y Empaquetador Antigravity Nativo:** Incluye verificación `SEC-10` de permisos en `.env` activos (`mode > 0600`), lista ampliada `SENSITIVE_HOME_SUBDIRS`, `TRIVY_OFFLINE_DB_MISSING` fail-closed, `ENTERPRISE_HOLLOW_GATE`, autodescubrimiento CALM + `"architecture/calm.json": "declined"` (acotado estrictamente a repositorios solo-documentación / plano de control; los repos `enterprise` con código runtime siguen exigiendo FINOS CALM válido) + chequeos de claves duplicadas/controles colgantes, detección ORM L04 refinada (`isPlainDtoOnlyModelFile`, manteniendo DTOs puros `@dataclass`/`TypedDict`/`BaseModel` en `NOT_APPLICABLE` `CON-26` sin suprimir modelos SQLAlchemy/Laravel/Doctrine/Alembic), `QA11X_REFERENCE_DATE`, guardia de alcance L08 `<30%`, equivalencia Playwright SPA L07, `0` ciclos AST (`jsonDuplicateKey.ts`), laboratorio offline `QA-LAB-11X-STD` de `7` escenarios (`tests/lab/run-lab.mjs`, añadiendo `07-polyglot-frameworks-and-kotlin-jvm`), paridad zero-new-image para frameworks políglotas Nivel-1 (Astro, Remix/RRv7, TanStack Start, Drizzle/TypeORM, Litestar, Blazor/Razor, Quarkus/Micronaut/Ktor) y Kotlin JVM de primera clase (`java/detekt.yml.example`, JetBrains Exposed, inyección SQL por plantillas `SEC-03`), `scripts/package-antigravity-plugin.sh`, `scripts/install-skill.sh` fail-closed sin `grep`, guardia DNS rebinding en 2 pasos para clientes HTTP TMS y módulos Wave 4–5 (`squawk`, `sinfallas/base-sast-opengrep`, `M46`, `cosign v3` y `diagnose-session`).

## Ejemplos Rápidos de CLI

```bash
# Auditoría estática headless (text / json / sarif)
npx -y @sinfallas/mcp-qa-11x@latest audit --mode all --format json

# Inspeccionar blast radius AST respecto a main
npx -y @sinfallas/mcp-qa-11x@latest blast-radius --changed-since main --git-signals

# Ejecutar compuerta completa de certificación + release gate
npx -y @sinfallas/mcp-qa-11x@latest certify --strict --release-gate
```

Ver también: [Herramientas MCP QA-11X (20) y 14 Subcomandos CLI](../../mcp/qa-11x-tools.md) · [16 Blueprints Políglotas y Matriz de 18 Entornos](../blueprints.md#3-matriz-de-herramientas-de-pruebas-18-entornos) · [Guía de los 14 Tipos de Pruebas](../blueprints.md#4-guia-detallada-de-los-14-tipos-de-pruebas) · [Índice de 18 Skills](../../mcp/skills/index.md).

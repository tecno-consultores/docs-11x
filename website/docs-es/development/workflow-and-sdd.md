# Ciclo de Desarrollo, SDD/EARS y Soberanía Git

Esta guía define el **flujo de ingeniería diario** para contribuidores humanos y agentes de código IA al modificar cualquier repositorio de la Familia 11X — desde la orientación inicial hasta la redacción de especificaciones, worktrees paralelos, verificación Regla Cero y commits locales certificados.

---

## 1. Bucle de Desarrollo Multi-Repo en 4 Pasos

Todo cambio no trivial en el ecosistema sigue este bucle determinista:

1. **Orientación en Solo Lectura Primero:**
   - Lee `AGENTS.md` (`<= 8 KB`), `llms.txt` (`<= 4 KB`) y `.qa-11x.json` en el repositorio destino.
   - En tareas multi-repositorio, consulta `ROADMAP.md` y `CONTRACTS.md` en el Plano de Control propietario (`qa-11x-ecosystem` u `ops-11x-ecosystem`) para confirmar el orden de olas, esquemas congelados y límites SPDX.
   - Inspecciona el estado Git con `mygit context --recent 5 --with-diff-stat --json` y consulta `inspect_ast_blast_radius` antes de editar código.
2. **Especificación Antes de Código (SDD / EARS):**
   - Para trabajo `FULL_11X`, redacta una especificación EARS (`REQ-NNN`), obtén aprobación explícita del operador (`DRAFT -> APPROVED`) y ancla `spec_path` en `session_flight_recorder`.
3. **Implementar y Certificar en el Repositorio Destino:**
   - Coevoluciona código, pruebas unitarias/integración/mutación/BDD (`QA-TEST-SYNC-01`), escenarios embebidos `tests/lab/` y el laboratorio Ground-Truth externo (`*-lab`).
   - Ejecuta linters, typecheckers, tests, escaneos Trivy, validación CALM y `certify_11x_gate` dentro de Docker no-root serializado (`QA_MAX_CONCURRENT_CONTAINERS=1`, `--network none`).
   - Actualiza el grafo AST Graphify (`./scripts/actualizar-grafos-graphify.sh`), sincroniza `CHANGELOG.{md,es.md}` / `TESTING.{md,es.md}` / `ROADMAP.{md,es.md}`, purga cachés L1 (`clean_workspace_11x`), limpia `session_flight_recorder` y crea un Conventional Commit local certificado (`QA-GIT-GATE-01`).
4. **Cerrar el Bucle en el Ecosistema y Documentación:**
   - Actualiza el progreso de olas o congelación de contratos en `qa-11x-ecosystem` / `ops-11x-ecosystem` cuando se cierre un hito de ola.
   - Si el cambio introduce modificaciones sustantivas de comportamiento, arquitectura, contratos, CLI/MCP, controles de seguridad o nuevos repositorios, envía una propuesta evergreen a `docs-11x` ([Mantenimiento de `docs-11x`](docs-11x-maintenance.md)).

---

## 2. Rutas Proporcionales de Ejecución (`DOCS_ONLY` / `MICRO_CHANGE` / `FULL_11X`)

En el primer turno mutante, anuncia `[QA-11X | Tier: <tier> | Path: <DOCS_ONLY|MICRO_CHANGE|FULL_11X>]` y aplica estrictamente la ruta correspondiente al radio de impacto:

| Ruta | Criterios de Elegibilidad | Barra Obligatoria de Verificación |
| :--- | :--- | :--- |
| **`DOCS_ONLY`** | Solo `*.md` humanos / `docs/**` (nunca `.agents/{skills,rules,schemas}/`, código ni archivos Docker/CI) | `0` suites Docker pesadas de código (validar paridad bilingüe/roadmap si aplica) -> sincronizar `CHANGELOG.{md,es.md}` -> `certify_11x_gate` -> commit local. |
| **`MICRO_CHANGE`** | `<= 3` archivos, `< 5` llamadores AST, `0` rutas API nuevas, cambios ORM/esquema o fronteras de seguridad | Plan de 3 líneas -> `inspect_ast_blast_radius` -> `QA-TEST-SYNC-01` + `run_ephemeral_qa` (`lint` + `unit`) -> refresco AST -> `certify_11x_gate` -> `clean_workspace_11x` -> commit local. |
| **`FULL_11X`** | `> 3` archivos, nueva API/UI/ORM/tool MCP/control de seguridad o radio de impacto AST `MED`/`HIGH` | Plan escrito -> spec EARS `REQ-NNN` `APPROVED` -> `session_flight_recorder` (`spec_path`) -> pirámide completa + `QA-TEST-SYNC-01` + lab -> `verify_spec_conformance.py` -> refresco AST -> `certify_11x_gate` -> `clean_workspace_11x` -> commit local. |

---

## 3. Desarrollo Guiado por Especificaciones (SDD / EARS) y Artefactos Vivos

### Ubicación y Reglas de Redacción (`qa-11x-spec-driven`)

- **Funcionalidad de un Solo Repositorio:** `<specsDir>/<slug>.spec.md` (resuelto desde `.qa-11x.json`).
- **Funcionalidad o Contrato Inter-Repositorio (`2+` repos):** Alojada en el directorio de especificaciones cross-repo del plano de control propietario (`qa-11x-ecosystem` u `ops-11x-ecosystem`).
- **Sintaxis de Requisitos EARS (`REQ-NNN`):** Cada requisito usa un ID inmutable `REQ-NNN`, prioridad (`[MUST]` / `[SHOULD]`) y una de las cinco plantillas EARS:
  - `Ubiquitous`: *THE SYSTEM SHALL ...*
  - `Event-driven`: *WHEN `<evento>`, THE SYSTEM SHALL ...*
  - `State-driven`: *WHILE `<estado>`, THE SYSTEM SHALL ...*
  - `Optional`: *WHERE `<funcionalidad>`, THE SYSTEM SHALL ...*
  - `Unwanted` *(obligatoria para seguridad y guardas fail-closed)*: *IF `<condición indeseada>`, THEN THE SYSTEM SHALL ...*
- **Anti-YAGNI y Conformidad Mecánica:** Incluye una sección explícita `Out of Scope`. Antes del cierre, `verify_spec_conformance.py` verifica que cada fila `[MUST]` en la Matriz de Conformidad tenga `Status: PASS`, un puntero literal `archivo:L<línea>` del workspace (sin globs) y un archivo de prueba real que contenga el token literal `REQ-NNN`.
- **Backfill Just-In-Time de Legado (`BACKFILL_AS_BUILT`):** Los módulos legados sin spec se documentan estrictamente con `Status: DRAFT` — nunca auto-aprobados sin revisión humana.

### Archivos Vivos de Gobernanza Sincronizados

| Artefacto | Propósito y Disciplina Obligatoria |
| :--- | :--- |
| **`CHANGELOG.{md,es.md}`** | Conservar permanentemente el encabezado `## [Unreleased]` encima del último release (**Guardia `G1`**); aplicar el **Contrato Híbrido `CHANGELOG.md`** (`1–2` líneas concretas en `MICRO_CHANGE`, subsecciones Keep a Changelog con archivos afectados, causa raíz, corrección, impacto y verificación en `FULL_11X`/convergencia/vibe-rescue, cero enlaces a `docs/QA_11X_HANDOFF.md` o `.agents/artifacts/**`, verificado de forma no bloqueante por `[CHANGELOG-DETAIL-01]`) con paridad EN + ES. |
| **`ROADMAP.{md,es.md}`** | **Living Roadmap Patrón A:** rastrea *únicamente* hitos activos (`In Progress`) y planificados (`Pending`); gradúa las olas completadas hacia `CHANGELOG.{md,es.md}` y valida con `verify_roadmap_consistency.py --require-living-roadmap`. |
| **`TESTING.{md,es.md}`** | Mantener los comandos ejecutables Regla Cero (`make qa-lint`, `make qa-unit`, `make qa-lab`, `make certify` y alternativas Docker sin `make`) sincronizados con `Makefile`. |
| **ADRs (`docs/adr/NNNN-*.md`)** | Registrar decisiones arquitectónicas irreversibles (`Contexto`, `Decisión`, `Estado`, `Consecuencias`) en EN + ES al introducir subsistemas, fronteras o transportes nuevos. |
| **FINOS CALM (`architecture/*.calm.json`)** | Declarar nodos arquitectónicos, relaciones y los `7` controles de seguridad obligatorios; validar offline mediante `validate_calm_architecture`. |
| **Grafo AST (`graphify-out/graph.json`)** | Refrescar con `./scripts/actualizar-grafos-graphify.sh` tras cada edición de código; aplicar fronteras de capa en `.agents/boundaries.json`. |
| **`session_flight_recorder`** | Guardar checkpoints atómicos (`spec_path`, `allowed_globs`, `forbidden_globs`) durante tareas `FULL_11X` y ejecutar `clear` (`CERTIFIED_CLEAN`) justo antes del commit. |

---

## 4. Flujo Git, Worktrees Paralelos y `QA-GIT-GATE-01` (`mygit`)

Toda inspección rutinaria de Git, aislamiento en worktrees y preparación de releases SemVer utiliza **`mygit`** con salida `--json` (ver [Referencia de Comandos `mygit`](../mygit/reference/commands.md)):

```bash
# Contexto compacto e inspección de diffs (subagentes RO activan MYGIT_READ_ONLY=1)
mygit context --recent 5 --with-diff-stat --json
mygit diff-summary --json
mygit status-all --only-dirty --json

# Worktrees paralelos para ramas independientes de desarrollo o revisión
mygit wt create feat/mi-cambio --json
mygit wt list --json
mygit wt clean --json
```

### Paralelismo vs. Serialización Regla Cero

- **Permitido en paralelo:** Múltiples worktrees o subagentes leyendo código o editando **archivos disjuntos**.
- **Estrictamente serializado (`1` contenedor a la vez):** Toda ejecución de Docker QA (`QA_MAX_CONCURRENT_CONTAINERS=1`), compilación, escaneo Trivy y laboratorio Ground-Truth corre desde un único coordinador — nunca lances procesos `docker run` paralelos entre subagentes.

### Conventional Commits, Separación Producto vs. QA-11X y Frontera Humana de Push (`QA-GIT-GATE-01`)

1. Utiliza **Conventional Commits** concisos en inglés (`feat(scope): ...`, `fix(scope): ...`, `docs(scope): ...`, `refactor(scope): ...`, `test(scope): ...`, `chore(scope): ...`). En corridas `FULL_11X`, convergencia y vibe-rescue, incluye un cuerpo estructurado de 4 campos (`Why / Root cause`, `Changes`, `Impact / Breaking`, `Verified`) y separa los commits de correcciones/pruebas de producto (`fix(...)`, `feat(...)`, `test(...)`) del scaffolding de QA-11X (`chore(qa-11x): ...`, `docs(handoff): ...`) para facilitar revisiones, cherry-picks o reversiones limpias.
2. Para entregas de rama sin Pull Request en repositorios colaboradores, genera el único archivo atómico y sobrescribible `docs/QA_11X_HANDOFF.md` **estrictamente bajo petición opt-in del operador** (`convergence_loop_ctl.py render-report --write-handoff`); por defecto no se crean archivos de handoff rastreados.
3. Nunca ejecutes `git push`, `mygit up`, `mygit push` ni desactives protecciones (`--allow-risky`, `--allow-protected`, `--yes`, `--force`) sin **autorización humana explícita** en la sesión activa.
4. Obtén siempre **evidencia Docker QA fresca tras la última edición** y ejecuta `clean_workspace_11x(dry_run=false)` antes de declarar `PASS` o hacer commit.

---

## 5. Convención `.example` en Blueprints y Evolución de Skills

- **Blueprints (`qa-testing-blueprints`):** Sigue la Convención en 3 Categorías documentada en [Gobernanza, Seguridad y Licencias](../integration/governance-security-and-licenses.md) (Categoría 1 infraestructura QA raíz sin `.example`; Categoría 2 suites Regla Cero ejecutables directamente sin `.example`; Categoría 3 plantillas/configs hidratables con `.example`).
- **Reglas del Consumidor vs. Skills Globales:** Aísla reglas específicas del proyecto en `.agents/rules/domain_<project>_rules.md`; promueve modos de fallo universales aguas arriba mediante MCP `propose_skill_evolution_pr` y poda duplicados con `npx -y @sinfallas/mcp-qa-11x@latest reconcile-agents --apply`.

Siguiente: [Laboratorios Ground-Truth, Trimodales y en Vivo](laboratories.md) · [Compuertas Pre-Release y Publicación Soberana](releases-and-publishing.md).

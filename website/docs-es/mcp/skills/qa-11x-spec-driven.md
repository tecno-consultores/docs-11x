# Skill: `qa-11x-spec-driven`

- **Slug:** `qa-11x-spec-driven` · **Rol:** Gestor del ciclo de vida Spec-Driven Development (SDD / EARS: `author`, `verify`, `backfill`) para eliminar deriva silenciosa de requisitos.

## Disparador de Activación
Cargar al convertir solicitudes en especificaciones `REQ-NNN` aprobadas (`author`), auditar código y pruebas frente a especificaciones activas (`verify`) o redactar borradores Just-In-Time `DRAFT` para módulos legados (`backfill`).

## Los 3 Modos Operativos
1. **Modo 1 — `author` (`FORWARD`):** Desambigua requisitos una sola vez, redacta `<specsDir>/<slug>.spec.md` en **sintaxis EARS** estricta (`Ubiquitous`, `Event-driven`, `State-driven`, `Optional` e `Unwanted: IF ... THEN` obligatorio) con umbrales numéricos medibles y `Out of Scope` explícito (Anti-YAGNI), solicita aprobación humana (`DRAFT -> APPROVED`) y registra `spec_path` en `session_flight_recorder`.
2. **Modo 2 — `verify` (Auditoría Bidireccional de Deriva):** Compara código y pruebas literalmente contra cada `REQ-NNN`, completa punteros reales `archivo:L<línea>` en la Matriz de Conformidad donde las pruebas citadas contienen literalmente `REQ-NNN`, y certifica con `.agents/scripts/verify_spec_conformance.py` en Docker Rule Zero (`0` filas `MUST` en `PENDING`/`MISSING`/`PARTIAL`/`DEVIATION` no aprobada).
3. **Modo 3 — `backfill` (`BACKFILL_AS_BUILT`):** Redacta especificaciones Just-In-Time para módulos legados estrictamente como `Status: DRAFT` (auto-aprobación prohibida; reglas `[INFERRED]` limitadas a `<= 20%`) hasta ratificación humana.

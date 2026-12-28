# Skill: `qa-11x-curia`

- **Slug:** `qa-11x-curia` · **Rol:** Panel asesor multiperspectiva y motor determinista de votación Instant-Runoff Voting (IRV) + árbitro único de desempate (`curia-arbiter`) respaldado por subagentes reales aislados de solo lectura.

## Dos Modos Estrictos de Activación
1. **Modo Automático de Loop:** Activado **solo** dentro de [`qa-11x-convergence-loop`](qa-11x-convergence-loop.md) cuando una ambigüedad `DECISION_REQUIRED` no está ya resuelta por una spec `APPROVED`, una regla linter/STIG o una PoC reproducible.
2. **Modo Asesor Manual:** Activado **solo** cuando el usuario lo solicita explícitamente fuera del bucle (p. ej. *"consulta curia"*, *"dame múltiples perspectivas"*); entrega el veredicto junto al acta `acta.md` redactada bajo `SEC-06` y **espera confirmación humana explícita** antes de editar código o archivos. Nunca se auto-dispara en chats ordinarios.

## Invariantes Principales y Motor Determinista
- **Compuerta de Subagentes Reales Aislados (Cero Roleplay Simulado):** Exige lanzamiento real de subagentes aislados de solo lectura (`0` escrituras, `0` contenedores Docker por asesor, preservando `QA_MAX_CONCURRENT_CONTAINERS=1`). Prohíbe simular múltiples personas dentro de un mismo contexto LLM; devuelve `FALLBACK_ASK_USER` (o `DEFERRED_HUMAN` en bucles desatendidos) si no hay subagentes aislados o el quórum es `< 3`.
- **Expediente Ciego y Paneles Impares (`3` / `5` Asientos):**
  - Panel por defecto de `3` asientos: `spec-guardian`, `security-skeptic` y `pragmatic-maintainer`.
  - Panel de alto impacto de `5` asientos sumando `real-world-qa` y un `domain-specialist` de catálogo acotado.
  - Evalúa expedientes ciegos neutrales (`D-01..D-k`, opciones anónimas `OPT-A/B/...`, evidencia objetiva) con boletas JSON estrictas (`rank_order`, `confidence`, `evidence_refs`, `strongest_counterargument` y `blocking_objection` opcional).
- **Motor Determinista (`.agents/scripts/curia_tally.py` y `.agents/schemas/curia-verdict.v1.schema.json`):**
  - Python 3.15 stdlib puro (`100755`), estado atómico `0600` en `.agents/.cache/curia/<session-id>/` y acta Markdown redactada `SEC-06` en `.agents/artifacts/curia/<session-id>/acta.md`.
  - Subcomandos: `prepare-docket`, `tally` (Instant-Runoff Voting determinista), `record-arbiter` (árbitro único anonimizado `curia-arbiter` ante `rc=10` `TIE_BREAKER_REQUIRED`, tope estricto `<= 1`), `render-acta` y `export-ledger`.
- **Escalado Fail-Closed e Invariante `DRAFT`-Only para Specs:**
  - Escala automáticamente a `ESCALATE_TO_HUMAN` ante vetos con evidencia de seguridad/pérdida de datos, `>= 2` votos de escalado, confianza media ganadora `< 0.60` o fronteras humanas no delegables (`QA-GIT-GATE-01`, cambios rupturistas públicos, dependencias/licencias).
  - **Armonización `DRAFT`-Only:** Toda spec nueva, `BACKFILL_AS_BUILT`, `PHASE0_RATIFICATION` o `DELTA_SPEC` permanece estrictamente en `Status: DRAFT` (`DEFERRED_HUMAN`) pendiente de aprobación humana explícita — armonizado en `qa-11x-convergence-loop/references/01-phase0-triad-and-curia-contract.md`.
  - Exporta sobres 1:1 `.agents/schemas/curia-decision.v1.schema.json` (`"1.0"`) directamente ingeribles por `convergence_loop_ctl.py record-decision --decision-file`, imponiendo `rc=42` (`LOCKED_DECISION_CONFLICT`) al intentar reabrir un tópico `LOCKED` sin `override_poc`.

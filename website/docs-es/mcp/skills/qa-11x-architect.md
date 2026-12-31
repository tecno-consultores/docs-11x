# Skill: `qa-11x-architect`

- **Slug:** `qa-11x-architect` · **Presupuesto de Tamaño:** `<= 12 KB` · **Referencias Bajo Demanda:** `20` módulos (`references/01..20.md`, incl. `19-stack-iac.md` y `20-property-stateful-fuzz-determinism.md`)
- **Rol:** Orquestador maestro QA-11X y DevSecOps para `@sinfallas/mcp-qa-11x`.

## Disparador de Activación
Cargar al inicializar o auditar QA en un repositorio, fusionar blueprints `.example`, crear/actualizar pruebas unitarias/BDD/mutación/E2E, imponer controles DISA STIG / OWASP ASVS, ejecutar Docker QA efímero o certificar tareas antes del `git commit` local.

## Directivas Principales
- Lee `.qa-11x.json` v3 (`starter` | `standard` | `enterprise`) y abre tareas mutantes con `[QA-11X | Tier: <tier> | Path: <DOCS_ONLY|MICRO_CHANGE|FULL_11X>]`.
- Enruta hacia las 12 sub-skills de carga perezosa y 20 referencias por stack/dominio (`01`..`20.md`, incl. Capa 14 `20-property-stateful-fuzz-determinism.md`) sin inflar el contexto inicial.
- Impone las [10 Leyes Ejecutivas](../../qa-11x/index.md), la [Pirámide de Calidad de 14 Capas](../../qa-11x/architecture-pyramid.md) (`+MG-05`/`MG-06`), las 11 reglas UAT Anti-Ceguera, `QA-TEST-SYNC-01`, el contrato híbrido `CHANGELOG.md` + Conventional Commits estructurados de 4 campos separando producto vs. scaffolding QA-11X (`references/16-harness-tools-and-worktrees.md` §3 plantilla dual Humano+IA de handoff con `docs/QA_11X_HANDOFF.md` estrictamente opt-in) y `QA-GIT-GATE-01` (solo commit local; nunca auto-`git push`).
- Se integra directamente con las [20 Herramientas MCP de QA-11X](../qa-11x-tools.md).

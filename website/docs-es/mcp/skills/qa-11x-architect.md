# Skill: `qa-11x-architect`

- **Slug:** `qa-11x-architect` · **Presupuesto de Tamaño:** `<= 12 KB` · **Referencias Bajo Demanda:** `19` módulos (`references/01..19.md`, incl. `19-stack-iac.md`)
- **Rol:** Orquestador maestro QA-11X y DevSecOps para `@sinfallas/mcp-qa-11x`.

## Disparador de Activación
Cargar al inicializar o auditar QA en un repositorio, fusionar blueprints `.example`, crear/actualizar pruebas unitarias/BDD/mutación/E2E, imponer controles DISA STIG / OWASP ASVS, ejecutar Docker QA efímero o certificar tareas antes del `git commit` local.

## Directivas Principales
- Lee `.qa-11x.json` v3 (`starter` | `standard` | `enterprise`) y abre tareas mutantes con `[QA-11X | Tier: <tier> | Path: <DOCS_ONLY|MICRO_CHANGE|FULL_11X>]`.
- Enruta hacia las 12 sub-skills de carga perezosa y 19 referencias por stack/dominio (`01`..`19.md`) sin inflar el contexto inicial.
- Impone las [10 Leyes Ejecutivas](../../qa-11x/index.md), la [Pirámide de Calidad de 13 Capas](../../qa-11x/architecture-pyramid.md), las 11 reglas UAT Anti-Ceguera, `QA-TEST-SYNC-01` y `QA-GIT-GATE-01` (solo commit local; nunca auto-`git push`).
- Se integra directamente con las [20 Herramientas MCP de QA-11X](../qa-11x-tools.md).

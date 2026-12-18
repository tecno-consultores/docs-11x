# Skill: `graphify-ast-navigator`

- **Slug:** `graphify-ast-navigator` · **Rol:** Navegación por grafo de conocimiento AST, cálculo de blast radius previo a editar y verificación de fronteras de capas.

## Disparador de Activación
Cargar al responder preguntas sobre arquitectura o código (Code Q&A), rastrear llamadores/llamados de símbolos, calcular blast radius previo a editar o validar reglas de `.agents/boundaries.json`.

## Invariantes Clave Impuestas
- **Economía de Tokens AST-First:** Invocar siempre `inspect_ast_blast_radius` (`graphify-out/graph.json`, generado con `sinfallas/remote-graphify@sha256:25519c83...`) ANTES de ejecutar `grep` amplio o leer archivos enteros.
- **Enrutamiento Diferencial y Mutación Incremental M46:** Usa `changed_since_ref` e `include_git_signals` para clasificar `MICRO_CHANGE` (`< 5` llamadores) frente a `FULL_11X` (`MED`/`HIGH`) y acotar objetivos de mutación Capa 8 (`mutation_summary.json`).
- **Fronteras Topológicas (`.agents/boundaries.json`):** Detecta importaciones prohibidas entre capas, dependencias circulares (ciclos SCC Tarjan) y hotspots de acoplamiento antes del commit.
- **Refresco Post-Edición:** Actualiza el grafo incrementalmente vía `./scripts/actualizar-grafos-graphify.sh` o `inspect_ast_blast_radius(refresh_graph: true)` tras modificar código.

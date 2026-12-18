# Skill: `qa-11x-reverse-specs`

- **Slug:** `qa-11x-reverse-specs` · **Rol:** Especificaciones inversas multi-proyecto sin huella, mapeo de integración inter-repositorio y reporte de inconsistencias funcionales/AST.

## Disparador de Activación
Cargar al documentar repositorios hermanos de un cliente (API, web, móvil) dentro de una carpeta de análisis aislada sin escribir en los repositorios fuente ni ejecutar auditorías de vulnerabilidades.

## Invariantes Clave Impuestas (`analyze_ecosystem_specs`)
- **Garantía Cero Huella Solo Lectura:** Los repositorios fuente se montan estrictamente `:ro`; jamás se escriben archivos, cachés ni artefactos Git dentro de los repositorios analizados.
- **Sin Solapamiento de Auditoría de Vulnerabilidades:** Se concentra estrictamente en arquitectura funcional, contratos API, alineación de DTOs, inventarios de rutas e inconsistencias entre proyectos (separado de `audit_security_stig_owasp`).
- **Salidas Deterministas:** Genera resúmenes Graphify AST aislados, reconstrucción de contratos OpenAPI 3.1, esqueletos `00..05` de arquitectura/integración y un explorador HTML autónomo en la carpeta de salida designada.

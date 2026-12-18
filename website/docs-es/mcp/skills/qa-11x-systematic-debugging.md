# Skill: `qa-11x-systematic-debugging`

- **Slug:** `qa-11x-systematic-debugging` · **Rol:** Depuración de causa raíz en 4 fases, aislamiento de regresiones, recuperación de CrashLoop Docker y remediación `BREAKER-42`.

## Disparador de Activación
Cargar **antes** de aplicar cualquier corrección de bugs, reparación de pruebas, parche de pruebas inestables, recuperación de CrashLoop Docker o remediación del disyuntor `BREAKER-42`.

## El Protocolo de 4 Fases
1. **Reproducir y Capturar Evidencia de Fallo:** Ejecutar el comando mínimo que falla en Docker Rule Zero (`expect_red: true` para TDD `RED -> GREEN`), inspeccionando `.agents/.cache/qa-11x-last-failure.json` sin adivinar.
2. **Aislar Causa Raíz vía AST y Flujo de Datos:** Usar `inspect_ast_blast_radius` para localizar llamadores aguas arriba, mutaciones de estado o deriva de esquemas en lugar de parchar síntomas.
3. **Corrección Mínima + Prueba de Regresión (`QA-TEST-SYNC-01`):** Escribir una prueba que demuestre el defecto, aplicar la corrección mínima en la raíz y confirmar transición determinista `RED -> GREEN` en todas las suites afectadas.
4. **Recuperación de CrashLoop y `BREAKER-42`:** Detener únicamente contenedores del workspace en reinicio (`docker update --restart=no <id> && docker rm -fv <id>`, nunca `docker rm -f` global), resolver las causas reales antes de reiniciar el disyuntor y verificar PASS fresco completo.

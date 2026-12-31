# Skill: `qa-11x-vibe-rescue`

- **Slug:** `qa-11x-vibe-rescue` · **Rol:** Protocolo de endurecimiento en 5 etapas para llevar prototipos generados por IA a estándar empresarial sin romper su UX.

## Disparador de Activación
Cargar al rescatar, auditar o llevar a producción prototipos generados con Bolt.new, Lovable, v0, Replit Agent o código rápido de prototipado.

## El Protocolo de Rescate en 5 Etapas (`audit_vibe_prototype`)
1. **`VIBE-SEC-001` (Triaje de Secretos y Auth):** Elimina llaves API y secretos `service_role` incrustados en el cliente, traslada lógica privilegiada a rutas backend autenticadas e impone redacción `SEC-06`.
2. **`VIBE-RLS-002` (`FORCE RLS` en PostgreSQL 17):** Sustituye políticas permisivas `USING (true)` por `FORCE ROW LEVEL SECURITY` multi-tenant con `templates/rls_hardening.sql` y `NOBYPASSRLS`.
3. **`VIBE-TYPE-003` (Tipado Estricto y Validación):** Erradica escapes `any`, añade listas explícitas DTO en Zod/Pydantic y activa `mypy --strict` / `tsc --strict`.
4. **`VIBE-ARCH-004` (Extracción de Fronteras):** Desacopla lógica de negocio y llamadas de red desde componentes UI monolíticos hacia puertos y servicios testeables.
5. **`VIBE-QA-005` (Línea Base de Pruebas Rule Zero):** Hidrata `docker-compose.qa.yml`, cobertura unitaria `>= 95%` y pruebas Playwright en navegador real asegurando cero regresión visual.

## Disciplina de Handoff de Rama y `CHANGELOG.md`
- Aplica el **Contrato Híbrido `CHANGELOG.md`** (subsecciones Keep a Changelog detallando archivos afectados, síntoma/causa raíz, corrección, impacto y verificación; cero enlaces a archivos efímeros de handoff) y **Conventional Commits estructurados de 4 campos** separando las correcciones/pruebas de producto (`fix(...)`, `feat(...)`, `test(...)`) del scaffolding QA-11X (`chore(qa-11x): ...`).
- Genera `docs/QA_11X_HANDOFF.md` **estrictamente en modo opt-in** cuando el operador lo solicita para revisiones de rama sin Pull Request.

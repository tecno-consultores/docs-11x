# Skill: `tactical-patterns-11x`

- **Slug:** `tactical-patterns-11x` · **Presupuesto de Tamaño:** `<= 2.5 KB` · **Rol:** Patrones Just-In-Time de refactorización, reducción de complejidad y concurrencia.

## Disparador de Activación
Cargar al resolver violaciones de complejidad ciclomática (`CC <= 5`) o cognitiva (`SonarJS <= 15`), exceso de parámetros (`max-params <= 4`), aislar puertos de red offline o implementar outbox transaccional, idempotencia atómica y pub/sub WebSocket.

## Patrones Principales
- **Reducción de Complejidad y Firmas:** Cláusulas de guarda, tablas de despacho/diccionarios en lugar de `if`/`elif` anidados y objetos `dataclass`/DTO inmutables para mantener `CC <= 5` y `<= 4` parámetros (`Radon Grado A`).
- **Aislamiento de Puertos Offline:** Interfaces hexagonales separando dominio puro de adaptadores HTTP/BD/FS para lograr `>= 95%` de cobertura de ramas herméticamente bajo `--network none`.
- **Outbox Transaccional e Idempotencia Atómica:** Persistir eventos outbox dentro de la misma transacción BD que la mutación; aplicar bloqueos atómicos KeyDB `SET NX EX` con clave `idemp:{tenant_id}:{user_id}:{key}`.
- **KeyDB WebSocket Pub/Sub Multi-Tenant (`SEC-WS-PUBSUB-01`):** Acotar canales estrictamente por `tenant_id` (`ws:{tenant_id}:{topic}`), validar `Origin` y emparejar eventos con refresco manual `[ 🔄 Refrescar ]`.

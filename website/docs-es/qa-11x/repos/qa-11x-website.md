# `qa-11x-website` — Portal de Producto y Observatorio

- **Repositorio:** [`tecno-consultores/qa-11x-website`](https://github.com/tecno-consultores/qa-11x-website)
- **URL Publicada:** [`https://qa-11x.tecnoconsultores.net/es/`](https://qa-11x.tecnoconsultores.net/es/) · **Versión:** `v2.0.0` (lanzamiento `ADR-002` de `10` rutas; `main` `Unreleased` incluye monograma `11X` Dirección C + sincronización `@3.24.0`) · **Licencia:** MIT

---

## Arquitectura y Diseño Edge Estático

`qa-11x-website` es el portal de producto bilingüe (EN/ES) en **Vue 3.5 + Vue Router 4.6 + Pinia 2.3 + Vite 6.4** con prerenderizado SSG propio desplegado en **Cloudflare Pages** (`wrangler.jsonc`, `pages_build_output_dir: "./dist"`):
- **Arquitectura de Producto Simplificada (`10` Rutas Canónicas y `5` Enlaces en Cabecera):** Prerenderiza `10` rutas canónicas bilingües (`/` · `/ecosystem/` · `/benchmarks/` · `/updates/` · `/faq/` + espejos `/es/` + `404`) con una cabecera fija acotada a `5` enlaces de escritorio (`Inicio` · `Ecosistema` · `Benchmarks` · `Novedades` · `Documentación ↗`) y una portada orientada a propuesta de valor con pilares de capacidad, beneficios por perfil, modos de adopción independiente/IA/Ops-11X y `5` KPIs de impacto.
- **Garantías Cero Riesgo en Runtime:** `0` fuentes externas, `0` elementos `<form>`, `0` `v-html` y `0` llamadas `fetch()` en navegador.
- **Markdown-for-Agents (`_worker.js`):** Prerenderiza HTML con CSS inline junto a gemelos `.md` por ruta, devolviendo `text/markdown` cuando un agente IA envía `Accept: text/markdown`.
- **Seguridad Edge y Sindicación (`scripts/edge-policy.mjs`):** Publica cabeceras OWASP OSHP en `public/_headers`, hash CSP anti-FOUC, `X-Robots-Tag: noindex, nofollow` en previews, redirecciones `301` por lista blanca, RSS 2.0 (`/rss.xml`, `/es/rss.xml`), JSON Feed 1.1 (`/feed.json`, `/es/feed.json`) y `/.well-known/security.txt`.
- **Sincronización Offline en Build e Identidad Unificada (`v2.0.0` / `main`):** Las compilaciones offline (`--offline-fallback`) consumen `src/data/upstream-snapshot.json` mediante `scripts/sync-upstream-metadata.mjs` para generar `src/data/metrics.generated.json` (`@sinfallas/mcp-qa-11x@3.24.0`, `46` reglas estáticas incl. `QA-IGNORE-FORBIDDEN`, `321` artefactos SHA-256); el modo online `--fetch` sincroniza directamente desde GitHub raw (`package.json`, `manifest.json`, `server.json`) y la API de descargas de npm junto a `qa-11x-bench/dist/leaderboard.json` (`sync-leaderboard.mjs`). Adopta el monograma geométrico `11X` Dirección C + favicons/OpenGraph `UI-11X-03`, scripts de despliegue local Docker solo-operador (`scripts/deploy.sh`, alias `scripts/publicar-cloudflare.sh`, `scripts/purge-cloudflare-cache.sh`, `scripts/smoke-prod.sh`) y línea base QA certificada (`Node >= 22`, `pnpm@12.18.0`, `16` componentes `.vue`, `35` suites Vitest, `84.90%` Stryker MSI, `17/17` Playwright+Axe, `18/18` LHCI, `4/4` Karate BDD).

## Relación con `docs-11x` (`ADR-002` Activo)

En la arquitectura web 11X (`ADR-002`), `qa-11x.tecnoconsultores.net` actúa como **Portal de Producto y Observatorio** (`Inicio`, `Ecosistema`, `Benchmarks`, `Novedades/RSS`, `FAQ`), mientras `docs-11x.tecnoconsultores.net` centraliza el manual técnico unificado. `scripts/edge-policy.mjs` aplica redirecciones **HTTP `301 Moved Permanently`** desde una única lista blanca en las tres capas de entrega (Cloudflare Pages `_worker.js`, `public/_redirects` y `nginx/default.conf`) para las `56` rutas técnicas EN/ES retiradas, devolviendo HTTP `404` estricto ante slugs desconocidos (cero redirecciones abiertas):

| Ruta Retirada (`qa-11x.tecnoconsultores.net`) | Destino `301` Permanente (`docs-11x.tecnoconsultores.net`) |
| :--- | :--- |
| `/quickstart/` · `/es/quickstart/` | `/qa-11x/quickstart/` · `/es/qa-11x/quickstart/` |
| `/blueprints/` · `/es/blueprints/` | `/qa-11x/blueprints/` · `/es/qa-11x/blueprints/` |
| `/security/` · `/es/security/` | `/qa-11x/security/` · `/es/qa-11x/security/` |
| `/mcp/` · `/es/mcp/` | `/mcp/` · `/es/mcp/` |
| `/mcp/skills/` · `/es/mcp/skills/` | `/mcp/skills/` · `/es/mcp/skills/` |
| `/mcp/skills/<slug>/` · `/es/mcp/skills/<slug>/` | `/mcp/skills/<slug>/` · `/es/mcp/skills/<slug>/` |
| `/ecosystem/<slug>/` · `/es/ecosystem/<slug>/` | `/qa-11x/repos/<slug>/` · `/es/qa-11x/repos/<slug>/` |

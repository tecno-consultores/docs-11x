# `qa-11x-website` — Portal de Producto y Observatorio

- **Repositorio:** [`tecno-consultores/qa-11x-website`](https://github.com/tecno-consultores/qa-11x-website)
- **URL Publicada:** [`https://qa-11x.tecnoconsultores.net/es/`](https://qa-11x.tecnoconsultores.net/es/) · **Versión:** `v1.5.0` · **Licencia:** MIT

---

## Arquitectura y Diseño Edge Estático

`qa-11x-website` es el portal de producto bilingüe (EN/ES) en **Vue 3.5 + Vue Router 4.6 + Pinia 2.3 + Vite 6.4** con prerenderizado SSG propio desplegado en **Cloudflare Pages** (`wrangler.jsonc`, `pages_build_output_dir: "./dist"`):
- **Garantías Cero Riesgo en Runtime:** `0` fuentes externas, `0` elementos `<form>`, `0` `v-html` y `0` llamadas `fetch()` en navegador.
- **Markdown-for-Agents (`_worker.js`):** Prerenderiza HTML con CSS inline junto a gemelos `.md` por ruta, devolviendo `text/markdown` cuando un agente IA envía `Accept: text/markdown`.
- **Seguridad Edge (`scripts/edge-policy.mjs`):** Publica cabeceras OWASP OSHP en `public/_headers`, hash CSP anti-FOUC, `X-Robots-Tag: noindex, nofollow` en previews, RSS 2.0 (`/rss.xml`, `/es/rss.xml`), JSON Feed 1.1 (`/feed.json`, `/es/feed.json`) y `/.well-known/security.txt`.
- **Sincronización Offline en Build:** Consume métricas verificadas de `qa-testing-blueprints/manifest.json` (`sync-upstream-metadata.mjs`) y `qa-11x-bench/dist/leaderboard.json` (`sync-leaderboard.mjs`).

## Relación con `docs-11x` (Fase 2 `ADR-002`)

En la arquitectura web 11X, `qa-11x.tecnoconsultores.net` actúa como **Portal de Producto y Observatorio** (`Inicio`, `Ecosistema`, `Benchmarks`, `Novedades/RSS`, `FAQ`), mientras `docs-11x.tecnoconsultores.net` centraliza el manual técnico unificado. La Fase 2 (`ADR-002`, posterior a la publicación de `docs-11x`) establece redirecciones `301` permanentes hacia los slugs exactos de este portal:

| Ruta Retirada (`qa-11x.tecnoconsultores.net`) | Destino `301` Permanente (`docs-11x.tecnoconsultores.net`) |
| :--- | :--- |
| `/quickstart/` · `/es/quickstart/` | `/qa-11x/quickstart/` · `/es/qa-11x/quickstart/` |
| `/blueprints/` · `/es/blueprints/` | `/qa-11x/blueprints/` · `/es/qa-11x/blueprints/` |
| `/security/` · `/es/security/` | `/qa-11x/security/` · `/es/qa-11x/security/` |
| `/mcp/` · `/es/mcp/` | `/mcp/` · `/es/mcp/` |
| `/mcp/skills/<slug>/` · `/es/mcp/skills/<slug>/` | `/mcp/skills/<slug>/` · `/es/mcp/skills/<slug>/` |
| `/ecosystem/<slug>/` · `/es/ecosystem/<slug>/` | `/qa-11x/repos/<slug>/` · `/es/qa-11x/repos/<slug>/` |

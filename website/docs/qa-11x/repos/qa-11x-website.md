# `qa-11x-website` — Product Portal & Observatory

- **Repository:** [`tecno-consultores/qa-11x-website`](https://github.com/tecno-consultores/qa-11x-website)
- **Live URL:** [`https://qa-11x.tecnoconsultores.net/`](https://qa-11x.tecnoconsultores.net/) · **Version:** `v1.5.0` · **License:** MIT

---

## Architecture & Static Edge Design

`qa-11x-website` is the bilingual (EN/ES) **Vue 3.5 + Vue Router 4.6 + Pinia 2.3 + Vite 6.4** custom SSG product portal hosted on **Cloudflare Pages** (`wrangler.jsonc`, `pages_build_output_dir: "./dist"`):
- **Zero-Runtime-Risk Guarantees:** `0` external web fonts, `0` `<form>` elements, `0` `v-html`, and `0` browser runtime `fetch()` calls.
- **Markdown-for-Agents (`_worker.js`):** Pre-renders HTML with inlined CSS alongside `.md` twins for every route, serving `text/markdown` automatically when AI clients send `Accept: text/markdown`.
- **Edge Security (`scripts/edge-policy.mjs`):** Ships OWASP OSHP `public/_headers`, CSP anti-FOUC theme init hash, preview `X-Robots-Tag: noindex, nofollow`, RSS 2.0 (`/rss.xml`, `/es/rss.xml`), JSON Feed 1.1 (`/feed.json`, `/es/feed.json`), and `/.well-known/security.txt`.
- **Build-Time Data Sync:** Consumes verified metrics offline from `qa-testing-blueprints/manifest.json` (`sync-upstream-metadata.mjs`) and `qa-11x-bench/dist/leaderboard.json` (`sync-leaderboard.mjs`).

## Relationship with `docs-11x` (Phase 2 `ADR-002`)

Under the 11X web architecture, `qa-11x.tecnoconsultores.net` serves as the **Product & Observatory Portal** (`Home`, `Ecosystem`, `Benchmarks`, `Updates/RSS`, `FAQ`), while `docs-11x.tecnoconsultores.net` owns the unified technical manual. Phase 2 (`ADR-002`, executed after `docs-11x` is live) sets permanent `301` redirects from legacy technical routes to their exact stable slugs here:

| Legacy Route (`qa-11x.tecnoconsultores.net`) | Permanent `301` Target (`docs-11x.tecnoconsultores.net`) |
| :--- | :--- |
| `/quickstart/` · `/es/quickstart/` | `/qa-11x/quickstart/` · `/es/qa-11x/quickstart/` |
| `/blueprints/` · `/es/blueprints/` | `/qa-11x/blueprints/` · `/es/qa-11x/blueprints/` |
| `/security/` · `/es/security/` | `/qa-11x/security/` · `/es/qa-11x/security/` |
| `/mcp/` · `/es/mcp/` | `/mcp/` · `/es/mcp/` |
| `/mcp/skills/<slug>/` · `/es/mcp/skills/<slug>/` | `/mcp/skills/<slug>/` · `/es/mcp/skills/<slug>/` |
| `/ecosystem/<slug>/` · `/es/ecosystem/<slug>/` | `/qa-11x/repos/<slug>/` · `/es/qa-11x/repos/<slug>/` |

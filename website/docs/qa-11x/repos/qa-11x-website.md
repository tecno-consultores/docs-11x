# `qa-11x-website` — Product Portal & Observatory

- **Repository:** [`tecno-consultores/qa-11x-website`](https://github.com/tecno-consultores/qa-11x-website)
- **Live URL:** [`https://qa-11x.tecnoconsultores.net/`](https://qa-11x.tecnoconsultores.net/) · **Version:** `v2.0.0` (`ADR-002` `10`-route release; `main` `Unreleased` carries Direction C `11X` monogram + `@3.24.0` sync) · **License:** MIT

---

## Architecture & Static Edge Design

`qa-11x-website` is the bilingual (EN/ES) **Vue 3.5 + Vue Router 4.6 + Pinia 2.3 + Vite 6.4** custom SSG product portal hosted on **Cloudflare Pages** (`wrangler.jsonc`, `pages_build_output_dir: "./dist"`):
- **Streamlined Product IA (`10` Canonical Routes & `5` Header Links):** Pre-renders `10` bilingual product routes (`/` · `/ecosystem/` · `/benchmarks/` · `/updates/` · `/faq/` + `/es/` mirrors + `404`) with a single sticky header capped at `5` desktop links (`Overview` · `Ecosystem` · `Benchmarks` · `Updates` · `Docs ↗`) and a value-proposition homepage covering capability pillars, audience benefits, standalone-vs-AI/Ops-11X adoption modes, and `5` outcome-driven KPIs.
- **Zero-Runtime-Risk Guarantees:** `0` external web fonts, `0` `<form>` elements, `0` `v-html`, and `0` browser runtime `fetch()` calls.
- **Markdown-for-Agents (`_worker.js`):** Pre-renders HTML with inlined CSS alongside `.md` twins for every route, serving `text/markdown` automatically when AI clients send `Accept: text/markdown`.
- **Edge Security & Syndication (`scripts/edge-policy.mjs`):** Ships OWASP OSHP `public/_headers`, CSP anti-FOUC theme init hash, preview `X-Robots-Tag: noindex, nofollow`, allowlisted `301` redirects, RSS 2.0 (`/rss.xml`, `/es/rss.xml`), JSON Feed 1.1 (`/feed.json`, `/es/feed.json`), and `/.well-known/security.txt`.
- **Build-Time Data Sync & Unified Brand (`v2.0.0` / `main`):** Offline builds (`--offline-fallback`) consume `src/data/upstream-snapshot.json` via `scripts/sync-upstream-metadata.mjs` to emit `src/data/metrics.generated.json` (`@sinfallas/mcp-qa-11x@3.24.0`, `46` static rules incl. `QA-IGNORE-FORBIDDEN`, `321` SHA-256 artifacts); online `--fetch` syncs directly from GitHub raw (`package.json`, `manifest.json`, `server.json`) and the npm downloads API alongside `qa-11x-bench/dist/leaderboard.json` (`sync-leaderboard.mjs`). Ships Direction C `11X` geometric monogram + `UI-11X-03` favicons/OpenGraph, operator-only local Docker deploy scripts (`scripts/deploy.sh`, alias `scripts/publicar-cloudflare.sh`, `scripts/purge-cloudflare-cache.sh`, `scripts/smoke-prod.sh`), and certified QA baseline (`Node >= 22`, `pnpm@12.18.0`, `16` `.vue` components, `35` Vitest suites, `84.90%` Stryker MSI, `17/17` Playwright+Axe, `18/18` LHCI, `4/4` Karate BDD).

## Relationship with `docs-11x` (`ADR-002` Active)

Under the 11X web architecture (`ADR-002`), `qa-11x.tecnoconsultores.net` serves as the **Product & Observatory Portal** (`Home`, `Ecosystem`, `Benchmarks`, `Updates/RSS`, `FAQ`), while `docs-11x.tecnoconsultores.net` owns the unified technical manual. `scripts/edge-policy.mjs` enforces single-source allowlisted **HTTP `301 Moved Permanently`** redirects across all three delivery layers (Cloudflare Pages `_worker.js`, `public/_redirects`, and `nginx/default.conf`) for all `56` retired EN/ES technical routes while returning strict HTTP `404` on unknown slugs (zero open redirects):

| Legacy Route (`qa-11x.tecnoconsultores.net`) | Permanent `301` Target (`docs-11x.tecnoconsultores.net`) |
| :--- | :--- |
| `/quickstart/` · `/es/quickstart/` | `/qa-11x/quickstart/` · `/es/qa-11x/quickstart/` |
| `/blueprints/` · `/es/blueprints/` | `/qa-11x/blueprints/` · `/es/qa-11x/blueprints/` |
| `/security/` · `/es/security/` | `/qa-11x/security/` · `/es/qa-11x/security/` |
| `/mcp/` · `/es/mcp/` | `/mcp/` · `/es/mcp/` |
| `/mcp/skills/` · `/es/mcp/skills/` | `/mcp/skills/` · `/es/mcp/skills/` |
| `/mcp/skills/<slug>/` · `/es/mcp/skills/<slug>/` | `/mcp/skills/<slug>/` · `/es/mcp/skills/<slug>/` |
| `/ecosystem/<slug>/` · `/es/ecosystem/<slug>/` | `/qa-11x/repos/<slug>/` · `/es/qa-11x/repos/<slug>/` |

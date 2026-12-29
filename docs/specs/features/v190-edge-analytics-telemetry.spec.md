<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (C) 2026 Tecno Consultores -->

# Feature Spec: First-Party Edge Telemetry (`Workers Analytics Engine`) & Cloudflare Pages Routing (`docs-11x`)

- **Spec-ID:** SPEC-DOCS-11X-V190
- **Status:** APPROVED
- **Origin:** FORWARD
- **Scope:** `wrangler.toml`, `website/docs/_routes.json`, `functions/_middleware.ts`, `scripts/deploy-cloudflare.sh`, `scripts/validate-docs.py`, `docker-compose.qa.yml`, `Makefile`, `architecture/docs-11x.calm.json`, `website/docs/development/docs-11x-maintenance.md`, `website/docs-es/development/docs-11x-maintenance.md`, `website/docs/llms.txt`, `website/docs/llms-full.txt`, `TESTING.md`, `TESTING.es.md`, `tests/unit/edge_middleware.unit.ts`, `tests/unit/test_docs_site.unit.py`, `tests/bats/deploy_cloudflare.bats`, `tests/lab/run_trimodal_lab.py`, `CHANGELOG.md`, `CHANGELOG.es.md`
- **Updated:** 2026-12-29
- **Approved-By:** User (`2026-12-29` — approve SPEC-DOCS-11X-V190 REQ-057..REQ-060, keep https://cloudflareinsights.com in connect-src)

## 1. Requirements (EARS)

- **REQ-057** `[MUST]` (`Ubiquitous`): THE SYSTEM SHALL declare the Workers Analytics Engine binding (`[[analytics_engine_datasets]]`, `binding = "WEBS_ANALYTICS"`, `dataset = "webs_telemetry"`) in `wrangler.toml` and provide `website/docs/_routes.json` (`version = 1`, `include = ["/*"]`, `<= 100` combined rules, `<= 100` chars per rule) excluding static non-document routes (`/assets/*`, `/es/assets/*`, `/favicons/*`, `/es/favicons/*`, `/brand/*`, `/downloads/*`, `/stylesheets/*`, `/es/stylesheets/*`, `/search.json`, `/es/search.json`, `/favicon.ico`, `/robots.txt`, `/sitemap.xml`, `/es/sitemap.xml`), ensuring `site/_routes.json` is emitted by offline builds and enforced as a required artifact by `scripts/validate-docs.py`, `Makefile`, `scripts/deploy-cloudflare.sh`, and `tests/lab/run_trimodal_lab.py`.
- **REQ-058** `[MUST]` (`Event-driven`): WHEN a `GET` or `HEAD` request reaches `functions/_middleware.ts` (`onRequest`) on a non-preview hostname (excluding `*.pages.dev`), THE SYSTEM SHALL call `await context.next()` and write a cookieless, zero-PII (`SEC-06`) data point to `context.env.WEBS_ANALYTICS.writeDataPoint(...)` using the shared `webs_telemetry` schema: `indexes = [hostname]` (`<= 96` chars), 12 `blobs` (`[hostname, pathname (<= 160), content_kind (html|markdown|llms|feed|redirect|not_found|other), country (<= 8, default XX), colo (<= 16, default UNK), referer_host (direct|self|<= 96), utm_source (<= 48), utm_medium (<= 48), utm_campaign (<= 64), lang (<= 8), client_class (ai_agent|search_bot|feed_reader|script|browser), method]`), and 2 `doubles` (`[response.status, isValidPageview]` where `isValidPageview` is `1` only for `GET` + `200` + `html|markdown` and `0` otherwise), stripping all non-UTM query parameters and storing zero raw IPs, raw `User-Agent` strings, or cookies.
- **REQ-059** `[MUST]` (`Unwanted`): IF `context.env?.WEBS_ANALYTICS` is undefined, lacks a callable `writeDataPoint`, or throws at runtime, OR the request uses a method other than `GET`/`HEAD` or targets `*.pages.dev`, THEN `functions/_middleware.ts` SHALL fail open and return the upstream `Response` unaltered without writing telemetry or raising unhandled errors; AND IF `scripts/deploy-cloudflare.sh` runs without `functions/_middleware.ts` or `site/_routes.json`, THEN it SHALL abort fail-closed with exit code `2`, while live deploy runs SHALL mount `functions/` read-only at `/app/functions:ro` inside the hardened Wrangler container.
- **REQ-060** `[MUST]` (`Ubiquitous`): THE SYSTEM SHALL lint, strict-typecheck, and unit-test `functions/_middleware.ts` offline under Rule Zero (`docker-compose.qa.yml` non-root `--network none` `qa-edge` service reusing the pinned `sinfallas/base-node-ionic:26` digest with zero root `node_modules`) enforcing `tsc --noEmit --strict`, `prettier --check`, and `node --test --experimental-test-coverage` (`>= 95%` line/branch/function coverage) in `tests/unit/edge_middleware.unit.ts`, co-evolve Python (`>= 95%`), BATS/kcov (`>= 95%`), trimodal lab, FINOS CALM (`architecture/docs-11x.calm.json`), evergreen EN/ES maintenance docs, `TESTING.{md,es.md}`, `CHANGELOG.{md,es.md}`, and `website/docs/llms*.txt` (`llms.txt <= 4,096 B`), stop at a certified local commit (`QA-GIT-GATE-01`), and archive the processed proposal to `propuestas/implementados-no-tocar/`.

## 2. Out of Scope (Anti-YAGNI)

- Narrowing `website/docs/_headers` `connect-src` by removing `https://cloudflareinsights.com` (retained to stay compatible with Cloudflare Insights beacons, matching sibling portals `qa-11x-website`, `website`, and `rosgrid-web`).
- Modifying `website/overrides/` templates (audited with zero `target="_blank"` attributes; Zensical social footer links already emit `rel="noopener"`).
- Adding a root `package.json` or `node_modules/` directory or changing `.qa-11x.json` declared stacks (`["python", "bash-scripts"]`).
- Executing `git push`, running `./scripts/deploy-cloudflare.sh --production`, or modifying Cloudflare Pages dashboard/zone bindings remotely (`QA-GIT-GATE-01`).

## 3. Contracts & Behavioral Invariants

- **Shared `webs_telemetry` Contract:** Matches sibling portals (`rosgrid-web`, `qa-11x-website`, `website`, `condominio-app-website`): `indexes[0] = hostname`, `blobs[0..11] = [hostname, pathname, content_kind, country, colo, referer_host, utm_source, utm_medium, utm_campaign, lang, client_class, method]`, `doubles[0..1] = [status, isValidPageview]`.
- **Security & Isolation (`SEC-06` / Rule Zero):** Zero raw IP, zero raw `User-Agent`, zero cookies, zero non-UTM query parameters; fail-open telemetry; read-only `/app/functions:ro` mount in Wrangler deployer; zero host test execution (`QA_MAX_CONCURRENT_CONTAINERS=1`, `--network none`).

## 4. Conformance Matrix

| REQ-ID | Priority | Status | Implementation | Verification Test | Notes |
| :--- | :---: | :---: | :--- | :--- | :--- |
| REQ-057 | MUST | PASS | `wrangler.toml:L9`, `website/docs/_routes.json:L1`, `scripts/validate-docs.py:L64`, `Makefile:L65`, `Makefile:L81` | `tests/unit/test_docs_site.unit.py:L3238`, `tests/bats/deploy_cloudflare.bats:L95` | `WEBS_ANALYTICS -> webs_telemetry` binding, 14 static `_routes.json` excludes incl. `/es/stylesheets/*` & `/search.json`, Zensical auto-copy + `docs-check` PASS |
| REQ-058 | MUST | PASS | `functions/_middleware.ts:L188`, `functions/_middleware.ts:L211` | `tests/unit/edge_middleware.unit.ts:L21`, `tests/unit/test_docs_site.unit.py:L3276` | Cookieless zero-PII `webs_telemetry` schema (1 index, 12 blobs, 2 doubles), UTM sanitization, AI/bot/script/browser classification, 100% line / 95.95% branch / 100% func cov |
| REQ-059 | MUST | PASS | `functions/_middleware.ts:L188`, `scripts/deploy-cloudflare.sh:L150`, `scripts/deploy-cloudflare.sh:L225` | `tests/unit/edge_middleware.unit.ts:L132`, `tests/bats/deploy_cloudflare.bats:L95`, `tests/unit/test_docs_site.unit.py:L3292` | Fail-open middleware (`*.pages.dev`/non-GET-HEAD/missing/throwing), fail-closed exit-2 guards + `/app/functions:ro` Wrangler mount + offline `pages functions build` PASS |
| REQ-060 | MUST | PASS | `docker-compose.qa.yml:L87`, `Makefile:L30`, `Makefile:L43`, `architecture/docs-11x.calm.json:L61`, `website/docs/development/docs-11x-maintenance.md:L14`, `website/docs-es/development/docs-11x-maintenance.md:L14`, `TESTING.md:L14`, `TESTING.es.md:L14`, `CHANGELOG.md:L12`, `CHANGELOG.es.md:L12` | `tests/unit/edge_middleware.unit.ts:L211`, `tests/unit/test_docs_site.unit.py:L3307` | Serialized Rule Zero `qa-edge` (`tsc --strict`, `prettier`, Node 26 cov >=95%), Python 100%, Bash kcov 96.4%, CALM, evergreen EN/ES docs, `llms.txt` 3970 B |

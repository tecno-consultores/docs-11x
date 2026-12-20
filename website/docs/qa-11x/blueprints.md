# Polyglot Blueprints (15 Stacks & Pinned Docker Images)

QA-11X ships **15 hydratable technology stacks** (`321` SHA-256 verified artifacts in `manifest.json`) plus **Zero-New-Image** framework support, all hydrated safely via `fetch_blueprint_bundle` and `bootstrap_or_merge_11x` (`dry_run: true` by default).

---

## 1. The 15 Hydratable Stacks

| Stack | Artifacts | Core Toolchain (`L01`–`L08`) | Pinned Base Image (`@sha256:`) |
| :--- | :---: | :--- | :--- |
| `fastapi` | 15 | Ruff, Mypy `--strict`, Radon, Bandit, Pytest (`>=95%`), Mutmut (`>=80%`), PG17 RLS + KeyDB, Pact, Karate | `sinfallas/base-python-uv:3.15` |
| `python` | 11 | Ruff, Mypy `--strict`, Radon, Bandit, Pytest (`>=95%`), Mutmut (`>=80%`), Squawk/Cosign | `sinfallas/base-python-uv:3.15` / `base-python-poetry:3.15` |
| `node-backend` | 20 | ESLint + SonarJS, `tsc --noEmit`, Vitest (`>=95%`), Stryker (`>=80%`), Pact V4, Karate | `sinfallas/base-node-ionic:26` |
| `vue3` | 22 | `vue-tsc`, ESLint, Vitest (`>=95%`), Stryker, Playwright + `@axe-core`, Lighthouse CI | `sinfallas/base-node-ionic:26` + Playwright `v1.65.2-noble` |
| `react-frontend` | 22 | `tsc`, ESLint, Vitest (`>=95%`), Stryker, Playwright + `@axe-core`, Lighthouse CI | `sinfallas/base-node-ionic:26` + Playwright `v1.65.2-noble` |
| `php` | 16 | PHPStan Level Max, Psalm `--taint-analysis`, Pest/PCOV (`>=95%`), Infection (`>=80%`) | `sinfallas/basephpcomposer:8.5` |
| `bash-scripts` | 6 | ShellCheck `-x`, `shfmt -i 2 -ci`, BATS-core + rootless `kcov` (`>=95%`, zero `SYS_PTRACE`) | `sinfallas/base-bash-qa:latest` |
| `dotnet` | 14 | Roslyn (`AnalysisLevel=latest-all`, `TreatWarningsAsErrors`), xUnit/Coverlet, Stryker.NET | `sinfallas/base-dotnet:11` (or `:10`) |
| `java` | 10 | Checkstyle, PMD, SpotBugs/FindSecBugs, JaCoCo (`>=95%`), PITest (`>=80%`), Maven/Gradle | `sinfallas/base-java:25` (or `:21`) |
| `go` | 9 | `golangci-lint` (`cyclop`/`gocognit`/`gosec`), `go test -race`, `gremlins` (`>=80%`), `-mod=readonly` | `sinfallas/base-go:1.27` (or `:1.26`) |
| `flutter` | 8 | `dart format`, `dart analyze --fatal-infos --fatal-warnings`, `flutter test --coverage`, `mutation_test` | `sinfallas/base-flutter:3.50` |
| `rust` | 9 | `rustfmt`, `clippy -D warnings`, `cargo-llvm-cov` (`>=95%`), `cargo-mutants` (`>=80%`), `cargo-deny`, `--locked` | `sinfallas/base-rust:stable` |
| `mobile-appium` | 14 | `tsc --strict --noEmit`, `node --test` (`>=95%`), Appium 3 + WebdriverIO Screenplay, MASVS v2.1 | `sinfallas/base-mobile-appium:26` |
| `ai-evals` | 11 | Mode 1 `$0` offline Pytest contracts + Mode 2 DeepEval & Promptfoo OWASP LLM Top 10 | `sinfallas/base-python-uv:3.15` |
| `vibe-rescue` | 10 | Pure-Python `audit_vibe_prototype.py` (`VIBE-SEC-001`..`QA-005`) + PG17 `FORCE RLS` SQL templates | `sinfallas/base-python-uv:3.15` |

---

## 2. Zero-New-Image Frameworks

QA-11X natively detects and certifies major frameworks reusing the existing pinned base images without container sprawl:

- **Python (`base-python-uv:3.15` / `poetry`):** **Django / DRF** (ORM + route parity) and **Flask** (Blueprint + route parity).
- **Node Backend (`base-node-ionic:26`):** **Express.js**, **Fastify**, **NestJS**, **Koa**, **Hono** (HTTP/OpenAPI), plus **Next.js `route.ts`**, **SvelteKit `+server.ts`**, and **Nuxt 3–4 Nitro `server/api/**`**.
- **Frontend SSR (`base-node-ionic:26`):** **Nuxt 3–4 / Nitro**, **Next.js (App Router / RSC)**, **Angular** (`*.component.ts`, `HttpClient`, `@angular/ssr`), and **SvelteKit** (`+page.svelte`).
- **PHP (`basephpcomposer:8.5`):** **Laravel** (`routes/api.php`) and **Symfony** (`#[Route]` / `routes.yaml`).
- **AI Agents (`base-python-uv:3.15`):** **LangChain**, **LangGraph**, **LlamaIndex**, **CrewAI**, and **AutoGen** via `$0` offline trace adapters (`golden_from_traces.py`).

---

## 3. Verified Pinned Docker Image Digests

All images are audited and locked via [`qa-11x-fleet-sync`](repos/qa-11x-fleet-sync.md) (`45` fleet images total):

| Image | Verified `@sha256:` Digest | Embedded Tooling Highlights |
| :--- | :--- | :--- |
| `sinfallas/base-python-uv:3.15` | `sha256:b7b2fe03853e3e26229d3f61bb0a92ccfae3251b450eb402cd5f9c57e0e530f7` | `uv`, `ruff`, `mypy`, `pytest`, `bandit`, `radon`, `mutmut`, `deepeval`, `pact-python`, `squawk v2.75.0`, `cosign v3.1.6`, `zizmor v1.33.1` |
| `sinfallas/base-python-poetry:3.15` | `sha256:322b2cfad64ac8ce3f71cd8287f83f8fdc5f531b9bc7d2593e7e7a62181dd504` | Python 3.15 + Poetry toolchain (`stackRegistry.ts` pin; aligned via `qa-11x-fleet-sync` digest rotation) |
| `sinfallas/base-node-ionic:26` | `sha256:3349056a95914ff0d8ea2373ef21f9519d2350c5fbf14cbc99b5b87b1904ccf9` | Node 26, `pnpm`, `tsc`, `eslint`, `vitest`, `stryker`, UID `10001` |
| `sinfallas/base-bash-qa:latest` | `sha256:9aa9aff39303b33268917378585f1706cfec079a02aaabc6bf29c8df2cd5059d` | `shellcheck`, `shfmt`, `bats`, rootless `kcov`, `python3` |
| `sinfallas/remote-graphify:latest` | `sha256:25519c837d7a772de97928565ea9765ad3b87230a7c2d5160dc3f87e6065692c` | Polyglot Graphify AST graph generator (`graphify-out/`) |
| `sinfallas/base-sast-opengrep:2.2.0` | `sha256:25f086e76bad41686d427da3420f4ca557b48133652f8eb22ba49fa0b1e1f7a4` | Air-gapped OpenGrep (`LGPL-2.1`) + `39` clean-room OWASP/ASVS rules |
| `sinfallas/karatelabs:2.1.4` | `sha256:8b224c40e73342ace55800c91f50a5d325342911997ea99dbf8587bbc2d4bf9a` | Karate Labs black-box API & UI BDD runner |
| `sinfallas/basephpcomposer:8.5` | `sha256:c883571ab1ce22a28a63af9f24a39c7d20939df7eb2db8bdb8b71d2965fbe57` | PHP 8.5, Composer, PHPStan, Psalm, Pest/PCOV, Infection |
| `sinfallas/base-dotnet:11` | `sha256:bd71d80f1e62c81a0044a17d8749a69438b06341fd63ed8c6cea5f2e5f18f26a` | .NET 11 SDK, Roslyn, Coverlet, Stryker.NET |
| `sinfallas/base-java:25` | `sha256:c61892c772a97cfd2bcb9e3ff4ab627167ae870f76bf1d0db0122fa21a16b25a` | JDK 25, Maven/Gradle, Checkstyle, PMD, SpotBugs, JaCoCo, PITest |
| `sinfallas/base-go:1.27` | `sha256:4cbfd914470942150c9d56413f95aab474273f674e97421da8be39f97e21ca94` | Go 1.27, `golangci-lint`, `gremlins` |
| `sinfallas/base-flutter:3.50` | `sha256:5372025650d3328ecc34e8fe6390244411fe30c63e5db8a681513ebff90e7785` | Flutter 3.50 / Dart SDK, `mutation_test` |
| `sinfallas/base-rust:stable` | `sha256:fae4cb147fb81f50b771a59489153ca40ed5fd9c389ab44a51c70e100a1389a9` | Rust stable, `clippy`, `cargo-llvm-cov`, `cargo-mutants`, `cargo-deny` |
| `sinfallas/base-mobile-appium:26` | `sha256:f1ec0210c73ce52feac9c9f86efdcf24f1ff148ebdd5e0dd9e7867ad87469adc` | Node 26, Appium 3, WebdriverIO Screenplay |
| `eqalpha/keydb` (`v6.3.4` multi-arch, digest-only pin) | `sha256:6537505c42355ca1f571276bddf83f5b750f760f07b2a185a676481791e388ac` | Multi-threaded KeyDB cache, idempotency, ACLs & WS PubSub |

# `qa-11x-bench` — `$0` Offline A/B Statistical Validator & Leaderboard

- **Repository:** [`tecno-consultores/qa-11x-bench`](https://github.com/tecno-consultores/qa-11x-bench)
- **Package / Distribution:** `@sinfallas/qa-11x-bench` **`v1.0.1`** (**local Git clone + Rule Zero Docker only** — not published on npmjs; runs inside `sinfallas/base-node-ionic:26` with `Node.js >= 26.0.0` and feeds `qa-11x-website`) · **Stack:** Modular Pure TypeScript 5.8 (`src/{renderer,validator,stats,registry}/*`, `<= 438L`/file, zero runtime npm dependencies, CALM `v3.23`) + Bash wrapper (`scripts/bench.sh`) · MIT License

---

## Purpose & Statistical Integrity (`R4`)

`qa-11x-bench` validates empirical A/B benchmark runs (`results.json` `1.2.0`/`1.1.0`) produced by [`qa-11x-lab`](qa-11x-lab.md), maintains a SHA-256 sealed registry (`results/index.json`), and builds a zero-CDN WCAG 2.1 AA static leaderboard (`dist/index.html` + `dist/leaderboard.json`) consumed at build time by [`qa-11x-website`](qa-11x-website.md):

- **Statistical Methods:** Survivorship-bias-free `safe_pass` & `mutation_killed`, unbiased combinatorial `pass^k` curve `C(c,k)/C(n,k)` (`k = 1..n` + `[1, 3, 5]`) & `pass@1`, exact two-sided binomial sign test `p_value`, geometric mean `cost_usd` & `duration_ms` ratios (`B/A`), deterministic paired 95% bootstrap CIs (`1,000` resamples), and per-task failure taxonomy (`incorrect`, `unsafe_only`, `no_passing_tests`, `mutant_survived`, `not_applicable`).
- **Anti-Tamper & Honest Warnings:** Enforces `selftest_passed === true`, 64-hex distinct `arm_fingerprints`, counterbalanced `AB`/`BA` order, deterministic code-point sorting (`M-04`), `declared_metrics` tolerance `<= 1e-4`, strict duplicate JSON key rejection, and non-suppressible warnings (`LOW_RUNS_PER_TASK` `< 5`, `CORE_SUITE_SMALL_N`, `MUTATOR_NOT_APPLICABLE_HIGH` `> 0.2`).

## CLI Commands & Exit Codes

```bash
# Validate a benchmark run or the versioned registry offline (--network none)
./scripts/bench.sh validate --run /path/to/results.json --json

# Ingest a verified run into results/index.json (updates index_sha256)
./scripts/bench.sh ingest --run-dir /path/to/run --json

# Build static WCAG 2.1 AA leaderboard + dist/leaderboard.json
./scripts/bench.sh build-site --out-dir dist --json

# Verify dist/leaderboard.json cryptographic parity against index_sha256
./scripts/bench.sh verify-leaderboard dist/leaderboard.json --json

# Print Markdown or bounded JSON summary (supports --limit N [default 20] & --full under QA-AI-TOKEN-ECON-01)
./scripts/bench.sh summary --results-dir ./results --markdown
./scripts/bench.sh summary --results-dir ./results --json --limit 20

# Dry-run ($0) or opt-in execute lab A/B benchmark (--selftest runs first)
./scripts/bench.sh run-lab-ab
```

Exit codes: `0` PASS, `1` validation/ingest/integrity FAIL, `2` CLI argument error. Frozen schemas: `schemas/results-index.v1.schema.json` and `schemas/leaderboard.v1.schema.json`. Wave 5.5 certified baseline: Stryker L08 **`MSI=84.28%`**, `32/32` Vitest (`99.26%` stmts / `95.67%` branches), `11/11` BATS (`100%` kcov), `4/4` Playwright WCAG 2.1 AA (`0` violations), Graphify AST `634` nodes / `0` violations.

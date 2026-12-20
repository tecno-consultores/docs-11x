# `qa-11x-bench` — Validador Estadístico A/B `$0` Offline y Leaderboard

- **Repositorio:** [`tecno-consultores/qa-11x-bench`](https://github.com/tecno-consultores/qa-11x-bench)
- **Paquete / Distribución:** `@sinfallas/qa-11x-bench` **`v1.0.1`** (**solo clon Git local + Docker Regla Cero** — no publicado en npmjs; se ejecuta en `sinfallas/base-node-ionic:26` con `Node.js >= 26.0.0` y alimenta `qa-11x-website`) · **Stack:** TypeScript 5.8 puro modular (`src/{renderer,validator,stats,registry}/*`, `<= 438L`/archivo, cero dependencias npm en runtime, CALM `v3.23`) + wrapper Bash (`scripts/bench.sh`) · Licencia MIT

---

## Propósito e Integridad Estadística (`R4`)

`qa-11x-bench` valida corridas empíricas A/B (`results.json` `1.2.0`/`1.1.0`) emitidas por [`qa-11x-lab`](qa-11x-lab.md), mantiene un registro sellado con SHA-256 (`results/index.json`) y construye un leaderboard estático WCAG 2.1 AA sin CDN (`dist/index.html` + `dist/leaderboard.json`) consumido en build por [`qa-11x-website`](qa-11x-website.md):

- **Métodos Estadísticos:** `safe_pass` y `mutation_killed` libres de sesgo de supervivencia, curva combinatoria insesgada `pass^k` `C(c,k)/C(n,k)` (`k = 1..n` + `[1, 3, 5]`) y `pass@1`, prueba exacta de signos binomial bilateral `p_value`, razones de media geométrica `cost_usd` y `duration_ms` (`B/A`), IC bootstrap pareado determinista al 95% (`1,000` remuestreos) y taxonomía de fallos por tarea (`incorrect`, `unsafe_only`, `no_passing_tests`, `mutant_survived`, `not_applicable`).
- **Anti-Manipulación y Advertencias Honestas:** Exige `selftest_passed === true`, `arm_fingerprints` 64-hex distintos, orden contrabalanceado `AB`/`BA`, ordenación determinista por code-point (`M-04`), tolerancia `<= 1e-4` en `declared_metrics`, rechazo de claves JSON duplicadas y advertencias no suprimibles (`LOW_RUNS_PER_TASK` `< 5`, `CORE_SUITE_SMALL_N`, `MUTATOR_NOT_APPLICABLE_HIGH` `> 0.2`).

## Comandos CLI y Códigos de Salida

```bash
# Validar una corrida o el registro versionado offline (--network none)
./scripts/bench.sh validate --run /ruta/results.json --json

# Ingerir una corrida verificada en results/index.json (actualiza index_sha256)
./scripts/bench.sh ingest --run-dir /ruta/corrida --json

# Construir leaderboard estático WCAG 2.1 AA + dist/leaderboard.json
./scripts/bench.sh build-site --out-dir dist --json

# Verificar paridad criptográfica de dist/leaderboard.json contra index_sha256
./scripts/bench.sh verify-leaderboard dist/leaderboard.json --json

# Imprimir resumen Markdown o JSON acotado (soporta --limit N [por defecto 20] y --full bajo QA-AI-TOKEN-ECON-01)
./scripts/bench.sh summary --results-dir ./results --markdown
./scripts/bench.sh summary --results-dir ./results --json --limit 20

# Simular ($0) o ejecutar opt-in el benchmark A/B en lab (corre --selftest primero)
./scripts/bench.sh run-lab-ab
```

Códigos de salida: `0` PASS, `1` fallo de validación/ingesta/integridad, `2` error CLI. Esquemas congelados: `schemas/results-index.v1.schema.json` y `schemas/leaderboard.v1.schema.json`. Línea base certificada Wave 5.5: Stryker L08 **`MSI=84.28%`**, `32/32` Vitest (`99.26%` stmts / `95.67%` ramas), `11/11` BATS (`100%` kcov), `4/4` Playwright WCAG 2.1 AA (`0` violaciones), Graphify AST `634` nodos / `0` violaciones.

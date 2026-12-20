# `qa-11x-lab` — Banco de Pruebas Ground-Truth y E2E de 9 Etapas

- **Repositorio:** [`tecno-consultores/qa-11x-lab`](https://github.com/tecno-consultores/qa-11x-lab)
- **Versión:** **`v1.3.1`** · **Rol:** Banco de pruebas empírico local, arnés E2E inter-repositorio de 9 etapas, verificador de `16` contratos de imagen y ejecutor opt-in de benchmarks A/B · Licencia MIT

---

## Arquitectura y Aislamiento Zero-Footprint

`qa-11x-lab` valida `@sinfallas/mcp-qa-11x` y todo el ecosistema de 10 repositorios (+ `ops-11x`) empíricamente sin modificar ningún repositorio fuente:
- Aplica estrictamente **Regla Cero**: cero montajes de `/var/run/docker.sock`, `QA_MAX_CONCURRENT_CONTAINERS=1`, todos los repositorios hermanos y `scenarios/` montados `:ro`, sandboxes efímeros bajo `/tmp/qa-11x-sandbox` e imágenes pineadas con `@sha256:`.
- **23 Escenarios Ground-Truth (`scenarios/01`..`23`), `16` Contratos de Imagen y Mandato #5 (`QA-AI-TOKEN-ECON-01`):** Incluye 4 suites ejecutables en runtime (`01`, `04`, `07`, `23-ecosystem-e2e-golden`), 19 fixtures estáticos, **7 benchmarks dorados con cero falsos positivos**, `16` contratos offline de imágenes OCI (`15` `sinfallas/*` incl. `base-sast-opengrep:2.2.0` con `39` reglas OWASP, `base-ops-11x` y `squawk`/`cosign`/`zizmor` en `base-python-uv`, más Playwright), más `44` checks MCP totales y `17` checks CLI (incluyendo compuertas Wave 4–5 M45/M46 y Mandato #5 de economía de tokens / contrato `--json`).

## E2E Encadenado Inter-Repositorio (`harness/ecosystem/run-ecosystem.sh`)

| Suite | Cobertura | Perfil de Ejecución |
| :--- | :--- | :--- |
| **E2E-01 (9 Etapas)** | `stage1_core` -> `stage2_fleet_sync` -> `stage3_ci_adapters` -> `stage4_compliance_bundle` -> `stage5_hub_offline` -> `stage6_ui_stdio` -> `stage7_bench_leaderboard` -> `stage8_website_ssg` -> `stage9_ops_deploy_gate` | `< 90s`, `$0`, offline `:ro` sobre `10` repos funcionales (`10/10` Zero-Footprint) |
| **E2E-02 (Adversarial)** | Pruebas fail-closed de manipulación para `R1`–`R6`, `C-01..C-03` y redacción `SEC-06` en Python y Node | Aserciones fail-closed offline |
| **Opt-In `--with-live-hub`** | `live_hub_verify.py` contra Compose efímero de `qa-11x-hub` (`internal: true`, `QA_OFFLINE=1`) | PG17 RLS + WORM + KeyDB vivos |

## CLI del Harness y 17 Objetivos de `Makefile`

`./harness/run-lab.sh` soporta `-q/--quiet`, `--json` (`PASS <= 2 KB`, `FAIL <= 8 KB`), `--tail` y `--log-dir`, con códigos `0` (PASS), `1` (FAIL de verificación) o `2` (error CLI / digest sin pinear / Regla Cero):

```bash
make verify-local            # Los 23 escenarios ground-truth vía MCP
make verify-dual-consumer    # Paridad dual-consumer Python <-> TypeScript
make verify-ecosystem        # E2E-01 de 9 etapas + E2E-02 adversarial
make benchmark-selftest      # Auto-prueba A/B offline $0 (results.json 1.2.0)
make verify-all              # Suite completa ground-truth
```

### Benchmark Agéntico A/B Opt-In (`benchmarks/agentic/run.mjs`)
Emite `results.json` (`schema_version: "1.2.0"`, `arm_fingerprints` 64-hex, `claude|codex|custom`, `--suite core` `N=8` o `extended` `N=12`) consumido por [`qa-11x-bench`](qa-11x-bench.md).

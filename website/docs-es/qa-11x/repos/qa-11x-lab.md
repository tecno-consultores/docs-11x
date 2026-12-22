# `qa-11x-lab` — Banco de Pruebas Ground-Truth y E2E de 9 Etapas

- **Repositorio:** [`tecno-consultores/qa-11x-lab`](https://github.com/tecno-consultores/qa-11x-lab)
- **Versión:** **`1.3.2`** · **Rol:** Banco de pruebas empírico local, arnés E2E inter-repositorio de 9 etapas, verificador de `16` contratos de imagen y ejecutor opt-in de benchmarks A/B · Licencia MIT

---

## Arquitectura y Aislamiento Zero-Footprint

`qa-11x-lab` valida `@sinfallas/mcp-qa-11x` y todo el ecosistema de 10 repositorios (+ `ops-11x`) empíricamente sin modificar ningún repositorio fuente:
- Aplica estrictamente **Regla Cero**: cero montajes de `/var/run/docker.sock`, `QA_MAX_CONCURRENT_CONTAINERS=1`, todos los repositorios hermanos y `scenarios/` montados `:ro`, sandboxes efímeros bajo `/tmp/qa-11x-sandbox`, imágenes pineadas con `@sha256:`, entorno hijo con allowlist (`0o700`, tope de captura `8 MiB`) en `isolation.mjs` y máscara `/dev/null` para `.env` + `--read-only` + guardia `root:*` + validación de ancestros symlink en `--log-dir` dentro de `run-lab.sh`.
- **23 Escenarios Ground-Truth (`scenarios/01`..`23`) + Auto-Lab `QA-LAB-11X-STD` de 4 Escenarios (`1.3.2`):** Incluye 4 suites ejecutables en runtime (`01`, `04`, `07`, `23-ecosystem-e2e-golden`), 19 fixtures estáticos (con reloj determinista `QA11X_REFERENCE_DATE=2026-12-15` en el Escenario 22 aprobando 3/3 stacks), **7 benchmarks dorados con cero falsos positivos**, `16` contratos offline de imágenes OCI (`15` `sinfallas/*` incl. `base-sast-opengrep:2.2.0` con `39` reglas OWASP, `base-ops-11x` y `squawk`/`cosign`/`zizmor` en `base-python-uv`, más Playwright), `44` checks MCP totales, `17` checks CLI, suites de autoprueba (BATS + Node + Python), grafo AST raíz (`.graphifyignore`), `--skip-optional-siblings` en `run-ecosystem.sh` y un auto-laboratorio `QA-LAB-11X-STD` de `4` escenarios preservando `scenarios/01..23`.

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

## Laboratorios Ground-Truth Hermanos Canónicos (`v1.0.0`, `32` Escenarios)

Cinco laboratorios hermanos independientes replican con paridad 1:1 el patrón Regla Cero de `qa-11x-lab` (`QA_MAX_CONCURRENT_CONTAINERS=1`, UID no-root, `--network none --read-only --cap-drop=ALL`, montaje `:ro` del destino, `0` `/var/run/docker.sock`, Dual-UX `--json <= 2 KB`, `0` ANSI, CALM VALID / ShellCheck `0` / Trivy `0`, compuertas negativas `exit 2` ante argumentos inválidos o `CONCURRENT=2`) sobre el ecosistema Ops-11X y CLI:

| Repositorio de Laboratorio | Destino Hermano | Escenarios (`run-lab.sh --json all`) |
| :--- | :--- | :---: |
| [`tecno-consultores/mcp-proxmox-lab`](https://github.com/tecno-consultores/mcp-proxmox-lab) (`v1.0.0`) | `mcp-proxmox-rest` (`v1.2.1`) | **`6/6` PASS** |
| [`tecno-consultores/mcp-mikrotik-lab`](https://github.com/tecno-consultores/mcp-mikrotik-lab) (`v1.0.0`) | `mcp-mikrotik-rest` (`v2.0.1`) | **`7/7` PASS** |
| [`tecno-consultores/ops-11x-lab`](https://github.com/tecno-consultores/ops-11x-lab) (`v1.0.0`) | `ops-11x` (`v1.1.2`) | **`6/6` PASS** |
| [`tecno-consultores/hostgrid-lab`](https://github.com/tecno-consultores/hostgrid-lab) (`v1.0.0`) | `HostGrid` (`v0.3.1`) | **`7/7` PASS** |
| [`sinfallas/mygit-lab`](https://github.com/sinfallas/mygit-lab) (`v1.0.0`) | `mygit` (`v2.5.2`) | **`6/6` PASS** |

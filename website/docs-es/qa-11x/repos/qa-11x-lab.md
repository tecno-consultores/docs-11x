# `qa-11x-lab` — Banco de Pruebas Ground-Truth y E2E de 9 Etapas

- **Repositorio:** [`tecno-consultores/qa-11x-lab`](https://github.com/tecno-consultores/qa-11x-lab)
- **Rol:** Banco de pruebas empírico local, arnés E2E inter-repositorio de 9 etapas, verificador de `18` contratos de imagen y ejecutor opt-in de benchmarks A/B · Licencia MIT

---

## Arquitectura y Aislamiento Zero-Footprint

`qa-11x-lab` valida `@sinfallas/mcp-qa-11x` y todo el ecosistema de 10 repositorios (+ `ops-11x`) empíricamente sin modificar ningún repositorio fuente:
- Aplica estrictamente **Regla Cero**: cero montajes de `/var/run/docker.sock`, `QA_MAX_CONCURRENT_CONTAINERS=1`, todos los repositorios hermanos y `scenarios/` montados `:ro`, sandboxes efímeros bajo `/tmp/qa-11x-sandbox`, imágenes pineadas con `@sha256:`, entorno hijo con allowlist (`0o700`, tope de captura `8 MiB`) en `isolation.mjs` y máscara `/dev/null` para `.env` + `--read-only` + guardia `root:*` + validación de ancestros symlink en `--log-dir` dentro de `run-lab.sh`.
- **25 Escenarios Ground-Truth (`scenarios/01`..`25`) + Auto-Lab `QA-LAB-11X-STD` de 4 Escenarios:** Incluye 4 suites ejecutables en runtime (`01`, `04`, `07`, `23-ecosystem-e2e-golden`), 21 fixtures estáticos (con `scenarios/13-compliant-polyglot-stacks/iac-module/` aprobando `6/6` stacks políglotas conformes, `scenarios/12-polyglot-security-parity-and-debt/polyglot-sec-traps/iac/insecure.tf` HCL `SEC-03`, Escenarios `09`/`12` alineados con `QA-IGNORE-FORBIDDEN`, reloj determinista `QA11X_REFERENCE_DATE=2026-12-15` en el Escenario 22, negativo `24-v326-polyglot-frameworks-and-kotlin-parity` y positivo Gold-Standard `25-compliant-v326-polyglot-frameworks-and-kotlin`), **8 benchmarks dorados con cero falsos positivos**, `18` contratos offline de imágenes OCI (`17` `sinfallas/*` incl. `img:base-opentofu`, `img:base-terraform`, `img:base-sast-opengrep` con `42` reglas OWASP/ASVS incl. HCL, `base-ops-11x` y `squawk`/`cosign`/`zizmor` en `base-python-uv`, más Playwright), aserciones de `47` imágenes en `fleet.lock.json` en Etapas 2 y 5, `44` checks MCP totales, `17` checks CLI, suites de autoprueba (BATS + Node + Python), grafo AST raíz (`.graphifyignore`), `--skip-optional-siblings` en `run-ecosystem.sh` y un auto-laboratorio `QA-LAB-11X-STD` de `4` escenarios preservando `scenarios/01..25`.

## E2E Encadenado Inter-Repositorio (`harness/ecosystem/run-ecosystem.sh`)

| Suite | Cobertura | Perfil de Ejecución |
| :--- | :--- | :--- |
| **E2E-01 (9 Etapas)** | `stage1_core` -> `stage2_fleet_sync` -> `stage3_ci_adapters` -> `stage4_compliance_bundle` -> `stage5_hub_offline` -> `stage6_ui_stdio` -> `stage7_bench_leaderboard` -> `stage8_website_ssg` -> `stage9_ops_deploy_gate` | `< 90s`, `$0`, offline `:ro` sobre `10` repos funcionales (`10/10` Zero-Footprint) |
| **E2E-02 (Adversarial)** | Pruebas fail-closed de manipulación para `R1`–`R6`, `C-01..C-03` y redacción `SEC-06` en Python y Node | Aserciones fail-closed offline |
| **Opt-In `--with-live-hub`** | `live_hub_verify.py` contra Compose efímero de `qa-11x-hub` (`internal: true`, `QA_OFFLINE=1`) | PG17 RLS + WORM + KeyDB vivos |

## CLI del Harness y 17 Objetivos de `Makefile`

`./harness/run-lab.sh` soporta `-q/--quiet`, `--json` (`PASS <= 2 KB`, `FAIL <= 8 KB`), `--tail` y `--log-dir`, con códigos `0` (PASS), `1` (FAIL de verificación) o `2` (error CLI / digest sin pinear / Regla Cero):

```bash
make verify-local            # Los 25 escenarios ground-truth vía MCP
make verify-dual-consumer    # Paridad dual-consumer Python <-> TypeScript
make verify-ecosystem        # E2E-01 de 9 etapas + E2E-02 adversarial
make benchmark-selftest      # Auto-prueba A/B offline $0 (results.json 1.2.0)
make verify-all              # Suite completa ground-truth
```

### Benchmark Agéntico A/B Opt-In (`benchmarks/agentic/run.mjs`)
Emite `results.json` (`schema_version: "1.2.0"`, `arm_fingerprints` 64-hex, `claude|codex|gemini|custom`, `--suite core` `N=8` o `extended` `N=12`) consumido por [`qa-11x-bench`](qa-11x-bench.md):
- **Runner Nativo Headless `gemini`:** Aislamiento estricto de línea base (`GEMINI_CLI_HOME`, `.gemini/settings.json` exclusivamente en brazos no-baseline).
- **Estadísticas Extendidas y Exportación Inspect AI (`compare.mjs`):** Opt-in `--bootstrap-resamples 10000`, `PCG32` determinista de 64 bits (`--prng pcg32`), prueba exacta de McNemar bilateral + ajuste de p-valores Holm-Bonferroni (`--stats-extended`) y exportación JSONL saneada para Inspect AI (`--export-inspect-jsonl <ruta>`, `SEC-PATH-01`/`SEC-06`).

## Laboratorios Ground-Truth Hermanos Canónicos (`40` Escenarios + `myapt-lab`)

Siete laboratorios hermanos independientes replican con paridad 1:1 el patrón Regla Cero de `qa-11x-lab` (`QA_MAX_CONCURRENT_CONTAINERS=1`, UID no-root, `--network none --read-only --cap-drop=ALL`, montaje `:ro` del destino, `0` `/var/run/docker.sock`, Dual-UX `--json <= 2 KB`, `0` ANSI, CALM VALID / ShellCheck `0` / Trivy `0`, compuertas negativas `exit 2` ante argumentos inválidos o `CONCURRENT=2`) sobre el ecosistema Ops-11X y CLI:

| Repositorio de Laboratorio | Destino Hermano | Escenarios (`run-lab.sh --json all`) |
| :--- | :--- | :---: |
| [`tecno-consultores/mcp-proxmox-lab`](https://github.com/tecno-consultores/mcp-proxmox-lab) | `mcp-proxmox-rest` | **`7/7` PASS** |
| [`tecno-consultores/mcp-mikrotik-lab`](https://github.com/tecno-consultores/mcp-mikrotik-lab) | `mcp-mikrotik-rest` | **`7/7` PASS** |
| [`tecno-consultores/mcp-dockerhub-lab`](https://github.com/tecno-consultores/mcp-dockerhub-lab) | `mcp-dockerhub-rest` | **`6/6` PASS** |
| [`tecno-consultores/ops-11x-lab`](https://github.com/tecno-consultores/ops-11x-lab) | `ops-11x` | **`7/7` PASS** |
| [`tecno-consultores/hostgrid-lab`](https://github.com/tecno-consultores/hostgrid-lab) | `HostGrid` | **`7/7` PASS** |
| [`sinfallas/mygit-lab`](https://github.com/sinfallas/mygit-lab) | `mygit` | **`6/6` PASS** |
| [`tecno-consultores/myapt-lab`](https://github.com/tecno-consultores/myapt-lab) | `myapt` | **`QA-LAB-11X-STD` (Grupos `A–F`)** |

Todos los laboratorios hermanos exponen el mismo contrato CLI (`./harness/run-lab.sh --json all`, `./harness/run-lab.sh scenario <id> --json`, `./harness/run-lab.sh clean`) e imponen compuertas negativas fail-closed (`exit 2` ante flags inválidos o `QA_MAX_CONCURRENT_CONTAINERS=2`):

### Desglose Completo de los 32 Escenarios

- **`ops-11x-lab` (`6`):** `01-virgin-stateless-topology` (`GO` + `0` mutaciones vivas), `02-nominal-signed-stateful-deploy` (HMAC firmado + `--dr-receipt` vigente), `03-degraded-cosign-and-hmac-forgery` (`SEG-21`), `04-degraded-dr-self-attestation-trap` (`backup_verified=true` sin recibo / `>24h` falla cerrado), `05-synthetic-digest-and-iac-hardening-trap` (`OPS-IMG-SYNTHETIC-DIGEST`, `OPS-CNT-001`, `OPS-EXP-001`, `OPS-SOC-001`), `06-dockerfile-tofu-and-drift-ssrf-trap` (cero TOFU en Dockerfile, `.tftest.hcl`, SSRF en drift).
- **`hostgrid-lab` (`7`):** `01-virgin-bootstrap-and-rbac` (cabeceras OSHP, `401`, OpenAPI deshabilitado), `02-nominal-agent-enrollment-and-worm` (hoja CVE acíclica + cadena WORM HMAC-SHA256), `03-degraded-xff-proto-and-multiworker-trap` (salto XFF no confiable más a la derecha + fail-fast multi-worker), `04-degraded-worm-hmac-tamper-trap` (manipulación directa en BD + `NOSUPERUSER NOBYPASSRLS`), `05-degraded-ed25519-gzipbomb-and-ssrf-trap` (Ed25519 fail-closed, tope gzip-bomb, SSRF CGNAT/IMDS), `06-degraded-session-ttl-and-mcp-poisoning` (TTL absoluto `sat`, Tool-Poisoning Modo 1 `$0`, `0 docker.sock`), `07-socketless-chaos-proxy-and-ha-contracts` (chaos-proxy sin socket, `SyslogSiemSink` no bloqueante, paridad timeout `180s`).
- **`mcp-proxmox-lab` (`6`):** `01-virgin-inventory` (catálogo RO y aislamiento de mutaciones), `02-nominal-pve-pbs-semaphore` (pinning real HTTPS TLS 1.3 SHA-256 con `undici` `buildConnector`), `03-degraded-tls-pin-and-ssrf-trap` (rechazo MITM, SSRF IMDS/CGNAT/IPv4-mapped IPv6, `O_NOFOLLOW`, `415`/`413`), `04-oidc-jwks-and-rbac-trap` (OIDC JWKS en loopback, expiración y audiencia), `05-safe-mode-3phase-and-chaos-proxy` (chaos-proxy sin socket, circuit breaker, Safe Mode 3 fases), `06-mcp-tool-poisoning-and-promptfoo` (Tool-Poisoning Modo 1 `$0` + Modo 2 `promptfooconfig.yaml`).
- **`mcp-mikrotik-lab` (`7`):** `01-virgin-inventory` (descubrimiento RO y cero fuga de mutaciones), `02-nominal-routeros-v7-capture` (paridad de captura REST RouterOS v7 saneada `QA-MOCK-PARITY-01`), `03-degraded-host-header-and-jwt-trap` (`MCP_HTTP_PUBLIC_URL` `403`/`200` + coherencia rol↔scope JWT), `04-dns-pinning-and-ssrf-trap` (agente `undici` DNS-pinned + bloqueo IMDS/CGNAT/IPv4-mapped IPv6), `05-prompt-injection-unicode-trap` (neutralización `SEC-17` BiDi/zero-width/Tag/Variation Selector), `06-safe-mode-chaos-proxy` (chaos-proxy no-root sin socket), `07-mcp-tool-poisoning-and-promptfoo` (Tool-Poisoning Modo 1 `$0` + Modo 2 Promptfoo).
- **`mygit-lab` (`6`):** `01-virgin-repo-context` (`git init` real + `mygit context --json`), `02-nominal-multi-remote-and-worktree` (`seed_worktree_files`), `03-degraded-ssrf-pre-dns-trap` (SSRF Pre-DNS bloqueando IMDS, CGNAT, loopback, privadas e IPv4-mapped IPv6), `04-worktree-secret-and-symlink-trap` (escaneo `npm_` + rechazo de symlinks `O_NOFOLLOW`), `05-malicious-git-hooks-and-ssh-trap` (neutralización de `core.hooksPath` y `core.sshCommand` maliciosos en `.git/config`), `06-local-forge-http-and-chaos-proxy` (forja HTTP mock local con recuperación ante `503` transitorio).

Para la guía operativa completa (`LAB_UPSTREAM_DIR`, `SANDBOX_DIR`, flags de `./harness/run-lab.sh`, Socketless Chaos Proxy, laboratorios embebidos `QA-LAB-11X-STD` y laboratorios especializados/en vivo), consulta [Laboratorios Ground-Truth, Trimodales y en Vivo](../../development/laboratories.md).

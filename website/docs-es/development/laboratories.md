# Laboratorios Ground-Truth, Trimodales y en Vivo

Más allá de las pruebas unitarias y de integración, la Familia 11X verifica fronteras reales de seguridad, trampas fail-closed, recuperación ante fallos y contratos inter-repositorio mediante **tres capas diferenciadas de laboratorios** — todas bajo **Regla Cero** (Docker efímero no-root, `QA_MAX_CONCURRENT_CONTAINERS=1`, cero `/var/run/docker.sock` y cero mutación sobre repositorios fuente).

---

## 1. Taxonomía de Laboratorios en Tres Capas

| Capa | Propósito | Cobertura en el Ecosistema | Aislamiento y Modelo de Ejecución |
| :--- | :--- | :--- | :--- |
| **Capa 1 — Laboratorios Ground-Truth Independientes (`*-lab`)** | Verificación adversaria y de extremo a extremo independiente de un repositorio hermano sin contaminarlo | **`9` repos standalone** (`qa-11x-lab` + `8` labs Ops/CLI incl. `mcp-nginx-proxy-manager-lab`, `mcp-dockerhub-lab` y `myapt-lab`) | Repo destino montado `:ro`; sandbox desechable `/tmp/<lab>-sandbox`; `--network none --read-only --cap-drop=ALL`; Dual-UX `--json <= 2 KB`. |
| **Capa 2 — Laboratorios Trimodales Embebidos (`QA-LAB-11X-STD`)** | Auto-verificación estandarizada dentro del propio repo (`Virgin` / `Nominal` / `Degraded` / `Trap`) | **`10` repos** (`9` repos QA-11X `45` escenarios + `ops-11x-ecosystem` `4` escenarios) | `tests/lab/scenarios/NN-*/expected-findings.json` + `tests/lab/run-lab.{py,mjs}`; `forbid_silent_skip`, `zero_footprint_sha256`, `/tmp/graph.fixture.json`. |
| **Capa 3 — Laboratorios Especializados y en Vivo** | Sondas de contratos OCI, simulacros Compose en red interna, pruebas trimodales de portal y flotas reales de laboratorio | `ops-11x`, `docs-11x`, `qa-11x-hub`, `mcp-mikrotik-rest` (CHR en vivo `38` escenarios), `mcp-proxmox-lab` (Live opt-in `21` controles RO + mutaciones reversibles) | Redes Docker `--internal` offline o flotas aisladas opt-in (`.local-lab/routers.csv` `0600` o secretos `:ro` en `/run/live/*`) — nunca contra hosts de producción. |

---

## 2. Capa 1: Los 9 Laboratorios Ground-Truth Independientes

### Inventario y Licenciamiento

| Repositorio de Laboratorio | Destino Aguas Arriba Verificado | `TARGET_REL` por Defecto | Licencia (SPDX) | Escenarios / Alcance |
| :--- | :--- | :--- | :---: | :--- |
| [`tecno-consultores/qa-11x-lab`](https://github.com/tecno-consultores/qa-11x-lab) | `qa-11x` (`qa-testing-blueprints`) + `10` repos | `../qa-testing-blueprints` (`QA11X_UPSTREAM_DIR`) | `MIT` | **`28`** escenarios (`01..25` inmutables + `26..28`) + E2E endurecido `9` etapas (`N-1 -> N` + DR) + `18` contratos OCI + benchmark anti-cheat A/B (`16` tareas, `cheat_rate`) + `4` perfiles opt-in + auto-lab de `4` escenarios |
| [`tecno-consultores/ops-11x-lab`](https://github.com/tecno-consultores/ops-11x-lab) | `ops-11x` | `../ops-11x` | `MIT` | **`8`** escenarios (`01`..`08`, incl. Escenario `07` stack híbrido simplificado Ola 3 + `verify-deploy` + GitHub Actions CD y Escenario `08-v210-security-hardening-and-round1-contracts`; `flock` append-only, sandboxes `0700` por UID con `verify_lab_sentinel`, enmascarado recursivo `.env*` `07177`, `Makefile` `.NOTPARALLEL:`, `8/8` autopruebas BATS) |
| [`tecno-consultores/hostgrid-lab`](https://github.com/tecno-consultores/hostgrid-lab) | `HostGrid` | `../HostGrid` | **`GPL-3.0-only`** | **`7`** escenarios (`01`..`07`) |
| [`tecno-consultores/mcp-proxmox-lab`](https://github.com/tecno-consultores/mcp-proxmox-lab) | `mcp-proxmox-rest` | `../mcp-proxmox-rest` | `MIT` | **`9`** escenarios offline (`01`..`09`, incl. Escenario `05` Safe Mode v2 `PlanStore`, Escenario `07` `proxmox_provision_guest`, Escenario `08` federación PDM 1.0 GA y Escenario `09` blueprints de invitados y tombstones pre-borrado, `tests/lab-selftest.mjs`, `/sandbox/.upstream-overlay` compatible `:ro`, truncado UTF-8 O(1) RFC 3629 bajo `LC_ALL=C`, `chaos-proxy` `agent: false`) + **`./harness/run-lab.sh live` opt-in** (`21` controles RO por defecto + escrituras reversibles/clon efímero opcional + `tests/live-e2e-selftest.mjs`) |
| [`tecno-consultores/mcp-mikrotik-lab`](https://github.com/tecno-consultores/mcp-mikrotik-lab) | `mcp-mikrotik-rest` | `../mcp-mikrotik-rest` | `MIT` | **`8`** escenarios declarativos (`01`..`08`, verificados fail-closed por `harness/verify-lab.mjs` sobre `dist/` compilado, `chaos-proxy` TLS+HTTP sin socket, guarda centinela `.mcp-mikrotik-lab-sandbox`, `flock` por UID `LAB_LOCK_FILE`, `--json` seguro UTF-8 `<= 2 KB` PASS / `<= 8 KB` FAIL, autopruebras BATS + Node, FINOS CALM 1.2 `5/4/5`) |
| [`tecno-consultores/mcp-nginx-proxy-manager-lab`](https://github.com/tecno-consultores/mcp-nginx-proxy-manager-lab) | `mcp-nginx-proxy-manager` | `../mcp-nginx-proxy-manager` | `MIT` | **`6`** escenarios offline (`01`..`06`, `QA-LAB-11X-STD`, `--network none`, `--read-only`, `--cap-drop=ALL`, autopruebas BATS, FINOS CALM 1.2 `4/3/3`) |
| [`tecno-consultores/mcp-dockerhub-lab`](https://github.com/tecno-consultores/mcp-dockerhub-lab) | `mcp-dockerhub-rest` | `../mcp-dockerhub-rest` | `MIT` | **`7`** escenarios (`01`..`07`, `QA-LAB-11X-STD`, `--network none`, `--read-only`, `--cap-drop=ALL`, `flock` pre-sandbox, `--json <= 2 KB` PASS / `<= 8 KB` FAIL, Zero-Footprint SHA-256, autopruebras BATS + Node `test/harness.test.mjs`, FINOS CALM 1.2 `4/3/3`: virgin TTY/fileGuard, nominal `sre-ro`/OCI/SARIF, poda Safe Mode `D1`–`D8`, adversarial `D5`/`D6`/`D7`/SSRF/retired, rate-limit/circuit-breaker, Streamable HTTP RBAC/`SEC-17`, diff SBOM OCI 1.1 y SSRF multi-registry opt-in) |
| [`sinfallas/mygit-lab`](https://github.com/sinfallas/mygit-lab) | `mygit` | `../mygit` | **`GPL-2.0-only`** | **`6`** escenarios (`01`..`06`, proxy chaos en Python stdlib puro, `flock` compartido por UID, enmascarado recursivo `.env*`, cumplimiento estricto de `expected-findings.json`) |
| [`tecno-consultores/myapt-lab`](https://github.com/tecno-consultores/myapt-lab) | `myapt` | `../myapt` | `MIT` | Suite offline **`QA-LAB-11X-STD`** en Grupos `A–F` (Dual-UX, anti-SSRF, staging paralelo Range/SHA-256, OpenPGP v4 DEB822, guardrails HostGrid Día 2 y APT offline real) |

*(Los `8` laboratorios Ground-Truth Ops/CLI están activos en `ops-11x-ecosystem`, sumando **`85/85`** escenarios offline certificados en toda la familia Ops-11X.)*

### Topología de Carpetas y Variables de Entorno

Cada laboratorio espera su repositorio objetivo como carpeta hermana por defecto, o configurado explícitamente mediante variables de entorno:

```text
workspace/
├── ops-11x/                # Montado :ro por ops-11x-lab
├── ops-11x-lab/
├── HostGrid/               # Montado :ro por hostgrid-lab
├── hostgrid-lab/
├── mcp-proxmox-rest/       # Montado :ro por mcp-proxmox-lab
├── mcp-proxmox-lab/
├── mcp-mikrotik-rest/      # Montado :ro por mcp-mikrotik-lab
├── mcp-mikrotik-lab/
├── mygit/                  # Montado :ro por mygit-lab
├── mygit-lab/
├── myapt/                  # Montado :ro por myapt-lab
└── myapt-lab/
```

| Variable de Entorno | Aplica a | Valor por Defecto | Propósito |
| :--- | :--- | :--- | :--- |
| `LAB_UPSTREAM_DIR` | 5 labs Ops/CLI | `<lab-root>/<TARGET_REL>` | Ruta explícita al repositorio hermano bajo prueba (montado `:ro`). |
| `QA11X_UPSTREAM_DIR` | `qa-11x-lab` | `../qa-testing-blueprints` | Ruta al repo `qa-11x` local con `mcp-server/dist/index.js` compilado. |
| `SANDBOX_DIR` | Los 6 labs | `/tmp/<lab-name>-sandbox` | Espacio de trabajo mutable desechable fuera de la raíz del repo (verificado por `_sandbox-path-guard.sh`). |
| `QA_MAX_CONCURRENT_CONTAINERS` | Los 6 labs | `1` *(obligatorio)* | Cualquier valor distinto de `1` falla cerrado de inmediato con **código de salida `2`**. |
| `QA_NODE_IMAGE` / `QA_PYTHON_IMAGE` | Los 6 labs | Imagen pineada `@sha256:<DIGEST>` | Imagen de runtime del contenedor; tags sin digest fallan cerrado con **código de salida `2`**. |

### CLI Unificado del Arnés (`./harness/run-lab.sh` — 5 Labs Ops/CLI)

Los cinco laboratorios Ops/CLI exponen el mismo contrato de comandos y wrapper opcional en `Makefile` (`make all`, `make sandbox`, `make clean`, `make help`):

```bash
# Ejecutar todos los escenarios en secuencia con JSON compacto (<= 2 KB PASS, 0 ANSI)
./harness/run-lab.sh --json all

# Ejecutar un escenario puntual contra una ruta upstream personalizada
LAB_UPSTREAM_DIR=/ruta/a/mcp-proxmox-rest \
  ./harness/run-lab.sh scenario 03-degraded-tls-pin-and-ssrf-trap --json

# Copiar escenarios inmutables al sandbox desechable /tmp/<lab>-sandbox para depuración interactiva
./harness/run-lab.sh sandbox --scenario 01-virgin-inventory

# Purgar limpiamente el sandbox desechable
./harness/run-lab.sh clean
```

- **Opciones Globales (`QA-AI-TOKEN-ECON-01`):** `-q`/`--quiet` (Pass-Quiet / Fail-Verbose), `--json` (`PASS <= 2 KB`, `FAIL <= 8 KB`, `0` ANSI), `--tail <N>` (por defecto `40`), `--log-dir <dir>` (`0700`, fuera de la raíz del repo, con verificación anti-symlink de ancestros).
- **Códigos de Salida:** `0` = PASS · `1` = fallo de aserción de escenario o error `SEC-01` en upstream · `2` = error CLI, digest sin pinear o `QA_MAX_CONCURRENT_CONTAINERS != 1`.
- **Blindaje Automático `SEC-01` de Secretos Aguas Arriba:** Antes de arrancar el contenedor, `run-lab.sh` valida que cada archivo vivo `.env*` (excluyendo `*.example`/`*.sample`/`*.template`) del repositorio destino tenga permisos `0600` o `0400`, y monta `/dev/null:/upstream/<.env*>:ro` para que ninguna credencial viva sea legible dentro del contenedor del laboratorio.

### Referencia Completa de Subcomandos de `qa-11x-lab`

Antes de ejecutar `qa-11x-lab`, compila `mcp-server/dist/index.js` dentro de `${QA11X_UPSTREAM_DIR}` en Docker no-root pineado (`pnpm run build`). `make` en el host es opcional; `./harness/run-lab.sh` expone todas las suites directamente:

```bash
./harness/run-lab.sh all                        # Suite completa (< 90s: MCP 01..28 + CLI + grader + dual-consumer + smoke-runtime)
./harness/run-lab.sh sandbox                    # Copia scenarios/01..28 a /tmp/qa-11x-sandbox
./harness/run-lab.sh local                      # Los 28 escenarios en solo lectura (Zero-Footprint)
./harness/run-lab.sh scenario 23-ecosystem-e2e-golden
./harness/run-lab.sh ecosystem                  # E2E-01 endurecido de 9 etapas + E2E-02 adversarial (< 90s, $0, :ro, N-1 -> N)
./harness/run-lab.sh ecosystem --with-live-hub  # Opt-in Compose vivo de qa-11x-hub + simulacro DR (RTO < 30s, RPO = 0)
./harness/run-lab.sh resources                  # 13 recursos MCP (?lang=en|es), 16 stacks, --toolset, promptGuard
./harness/run-lab.sh mutations                  # Escenarios RO + herramientas MCP mutantes (bootstrap, reconcile, clean, RED->GREEN)
./harness/run-lab.sh cli                        # Suite CLI de extremo a extremo sobre los 14 subcomandos
./harness/run-lab.sh images                     # Sondas secuenciales offline sin socket sobre 18 imágenes OCI
./harness/run-lab.sh graphs                     # Construcción secuencial de grafos Graphify AST (:ro)
./harness/run-lab.sh reverse-specs-selftest     # Autoprueba del evaluador
./harness/run-lab.sh grade-reverse-specs --scenario 01-ecosystem-python-vue-ionic \
  --analysis-dir /tmp/qa-11x-sandbox/01-ecosystem-python-vue-ionic/analisis
./harness/run-lab.sh dual-consumer              # Paridad dual-consumer Python <-> TypeScript (incl. convergence/curia/--victim)
./harness/run-lab.sh smoke-runtime              # Verificaciones reales pytest + BATS sobre escenarios 01/04/07/23/27
./harness/run-lab.sh property-audit             # Opt-in PBT diferencial (TS <-> Py) e invariantes metamórficas
./harness/run-lab.sh frontend-e2e               # Opt-in Chromium real CDP E2E (WCAG 2.2, Reflow 320px, VRT, qps-ploc/RTL, DST, offline)
./harness/run-lab.sh runtime-stacks             # Opt-in verificaciones runtime políglota secuenciales sobre imágenes sinfallas/* en caché
./harness/run-lab.sh endurance                  # Opt-in soak loopback con Socketless Chaos Proxy (0 fugas RSS/FD)
./harness/run-lab.sh benchmark-selftest         # Autoprueba agéntica A/B anti-cheat offline $0 (16 tareas, results.json 1.2.0)
./harness/run-lab.sh clean                      # Purga /tmp/qa-11x-sandbox
```

- **Distribución de Escenarios (`01..25` inmutables + `26..28`):**
  - **Ejecutables en runtime (`5`):** `01/api-fastapi`, `04-python-cli-and-bash`, `07-compliant-enterprise-11x`, `23-ecosystem-e2e-golden` y `27-l14-pbt-order-evolution-and-traces` (suites reales `pytest`/`BATS` corridas en `--read-only --network none`).
  - **Benchmarks Positivos Gold-Standard (`8`, cero falsos positivos):** `07`, `13` (incl. `iac-module/` `6/6` stacks conformes), `16`, `18`, `20`, `22`, `23`, `25` (`25-compliant-v326-polyglot-frameworks-and-kotlin`).
  - **Fixtures Adversarios, Seguridad, L14 y Frontend (`20`):** Defectos sintéticos `FAKE_TEST_ONLY_...` sembrados intencionalmente sobre los `16` stacks (incl. `iac/insecure.tf` HCL `SEC-03`), frameworks Nivel-1 sin imagen nueva y Kotlin JVM (`24-v326-polyglot-frameworks-and-kotlin-parity`), trampas anti-spoofing SDD/Living Roadmap (`19`), `SEC-17` Unicode smuggling y zizmor (`21`), vibe-rescue (`06`), supply-chain MCP y P0 fail-closed (`26-v329-security-mcp-supplychain-and-failclosed`), Capa 14 PBT/orden/evolución/trazas OTel (`27-l14-pbt-order-evolution-and-traces`) y frontend VRT/WCAG 2.2/i18n/RTL/DST (`28-frontend-vrt-wcag22-i18n-rtl-dst`).

### Socketless Chaos Proxy y Red-Teaming MCP Dual-Mode

- **Socketless Chaos Proxy (`harness/chaos-proxy/server.mjs` y `.agents/scripts/socketless_chaos_proxy.py`):** Usado en `qa-11x` (`endurance` y blueprints L12) y los labs Ops/CLI (`0` `/var/run/docker.sock`, corre no-root en puerto efímero de `127.0.0.1`). Inyecta de forma programática latencia (`delayMs`), códigos HTTP de error (`status`, p. ej. `503` transitorio para validar reintentos y circuit breakers) y cierres TCP/TLS abruptos (`resetSocket`), devolviendo telemetría `{ requests, injectedFaults }`. En `mcp-mikrotik-lab`, `chaos-proxy/server.mjs` añade además modo HTTPS/TLS offline opt-in (certificado autofirmado efímero + pin SHA-256) para que `MikrotikRestClient`, el rollback Safe Mode y `RouterCircuitBreaker` reales atraviesen el mismo proxy sin socket.
- **Seguridad MCP Dual-Mode (`hostgrid-lab`, `mcp-proxmox-lab`, `mcp-mikrotik-lab`):**
  - **Modo 1 (`$0` Offline):** Barre esquemas y descripciones de herramientas MCP buscando inyecciones de prompt / tool-poisoning dentro de `--network none`.
  - **Modo 2 (Red Team Opt-In):** Valida suites OWASP LLM Top 10 en `ai-evals/promptfooconfig.yaml` sin acoplar gasto LLM al CI por defecto.

### Catálogo Completo de los 35 Escenarios (5 Labs Ops/CLI)

| Lab | Escenarios Verificados (`expected-findings.json`) |
| :--- | :--- |
| **`ops-11x-lab` (`8`)** | `01-virgin-stateless-topology` · `02-nominal-signed-stateful-deploy` · `03-degraded-cosign-and-hmac-forgery` · `04-degraded-dr-self-attestation-trap` · `05-synthetic-digest-and-iac-hardening-trap` · `06-dockerfile-tofu-and-drift-ssrf-trap` · `07-wave3-hybrid-stack-and-verify-deploy` · `08-v210-security-hardening-and-round1-contracts` |
| **`hostgrid-lab` (`7`)** | `01-virgin-bootstrap-and-rbac` · `02-nominal-agent-enrollment-and-worm` · `03-degraded-xff-proto-and-multiworker-trap` · `04-degraded-worm-hmac-tamper-trap` · `05-degraded-ed25519-gzipbomb-and-ssrf-trap` · `06-degraded-session-ttl-and-mcp-poisoning` · `07-socketless-chaos-proxy-and-ha-contracts` |
| **`mcp-proxmox-lab` (`9` + `live` opt-in)** | `01-virgin-inventory` · `02-nominal-pve-pbs-semaphore` · `03-degraded-tls-pin-and-ssrf-trap` · `04-oidc-jwks-and-rbac-trap` · `05-safe-mode-3phase-and-chaos-proxy` · `06-mcp-tool-poisoning-and-promptfoo` · `07-provision-guest` · `08-pdm-1-0-ga-federation` · `09-guest-blueprints-and-tombstones` *(más `./harness/run-lab.sh live` opt-in)* |
| **`mcp-mikrotik-lab` (`8`)** | `01-virgin-inventory` · `02-nominal-routeros-v7-capture` · `03-degraded-host-header-and-jwt-trap` · `04-dns-pinning-and-ssrf-trap` · `05-prompt-injection-unicode-trap` · `06-safe-mode-chaos-proxy` · `07-mcp-tool-poisoning-and-promptfoo` · `08-modern-v7-mtls-jwks-and-singletons` |
| **`mygit-lab` (`6`)** | `01-virgin-repo-context` · `02-nominal-multi-remote-and-worktree` · `03-degraded-ssrf-pre-dns-trap` · `04-worktree-secret-and-symlink-trap` · `05-malicious-git-hooks-and-ssh-trap` · `06-local-forge-http-and-chaos-proxy` |
| **`myapt-lab` (Grupos `A–F`)** | **Grupo A** (`CLI, Dual-UX, JSON y Límite de Bytes`: `--quiet-ok <= 512 B`, `context <= 4 KB`, `MYAPT_JSON=1`) · **Grupo B** (`Config O_NOFOLLOW, Entrada y Anti-SSRF`: bloqueo IMDS, RFC1918 solo descargador, redacción proxy) · **Grupo C** (`Descarga Paralela, Range 206, Staging Mismo-FS y Fallback`: aborto por alteración SHA-256, proxy `split=1`, `apt-native`) · **Grupo D** (`OpenPGP v4, Sonda Release y zstd`: paridad DEB822 HostGrid, `focal->jammy->noble`, CRC-24/Tag 6) · **Grupo E** (`Guardrails y HostGrid Día 2`: `MYAPT_READ_ONLY=1`, no-root, paquetes protegidos, `/etc/hostgrid/agent.json`) · **Grupo F** (`APT Offline Real, Logs 0640 y agent-init`) |

---

## 3. Capa 2: Laboratorios Trimodales Embebidos (`QA-LAB-11X-STD`)

Diez repositorios (`9` repositorios QA-11X sumando `45` escenarios + `ops-11x-ecosystem/tests/lab` con `4` escenarios) integran un laboratorio de auto-verificación offline conforme al estándar congelado **`QA-LAB-11X-STD` (`schema_version: "1.0.0"`)**:

- **Repositorios:** `qa-testing-blueprints` (`7`, incl. `07-polyglot-frameworks-and-kotlin-jvm`), `qa-11x-bench` (`5`), `qa-11x-ci-adapters` (`5`), `qa-11x-compliance-bundle` (`5`), `qa-11x-fleet-sync` (`5`), `qa-11x-hub` (`5`), `qa-11x-ui` (`5`), `qa-11x-ecosystem` (`4`), `qa-11x-lab` (`4` escenarios de auto-lab preservando `scenarios/01..25`) y `ops-11x-ecosystem` (`4`).
- **Estructura Estándar:**
  ```text
  tests/lab/
  ├── run-lab.py  (o run-lab.mjs)
  └── scenarios/
      ├── 01-virgin-.../expected-findings.json
      ├── 02-nominal-.../expected-findings.json
      ├── 03-degraded-.../expected-findings.json
      └── 04-trap-.../expected-findings.json
  ```
- **Ejecución y Garantías de Contrato:**
  - Ejecútalo con `make qa-lab` (o dentro de Docker no-root pineado con `--network none`: `run-lab.{py,mjs} --json` o `--scenario <id>`).
  - Exige `forbid_silent_skip: true`, `zero_footprint_sha256: true` (worktree idéntico byte a byte antes y después), `--json` compacto (`<= 2 KB` en PASS) y materialización de `graph.fixture.json` estrictamente en `/tmp` para evitar contaminar grafos AST o escaneos SAST de producción.

### Cómo Crear un Escenario Nuevo (`QA-LAB-11X-STD` o Ground-Truth)

1. Crea un directorio numerado (`NN-<virgin|nominal|degraded|trap>-<slug>/`) con `expected-findings.json` declarando códigos de salida exactos, IDs diagnósticos esperados y regresiones prohibidas.
2. Nunca guardes credenciales reales en fixtures; construye tokens sintéticos dinámicamente o márcalos explícitamente conforme a `SEC-06`.
3. Afirma tanto **detección positiva** (la trampa falla cerrado) como **cero falsos positivos** (el fixture limpio pasa), además de `zero_footprint_sha256`.

---

## 4. Capa 3: Laboratorios Especializados y de Hardware en Vivo

### A. Laboratorio Trimodal e Imagen Base de `ops-11x`

- **`./scripts/run-ops-lab.sh [--json]`:** Laboratorio trimodal offline orquestado desde el host ejecutando `8` escenarios (`virgin`, `nominal`, `nominal-proxmox-zot`, `nominal-observability-greenmask`, `nominal-k8s-ai-gateway`, `degraded` y `dogfood-qa-11x-hub`) sobre una red Docker `--internal` aislada (`QA_MAX_CONCURRENT_CONTAINERS=1`, no-root, `0 docker.sock`, `0` mutaciones vivas).
- **`./scripts/run-image-lab.sh [--image <ref>] [--dry-run] [--skip-trivy] [--json]`:** Verifica la imagen `sinfallas/base-ops-11x` offline (`--network none`), validando `Dockerfile` + `fleet-manifest-entry.json`, `UID != 0`, cero `/var/run/docker.sock`, Trivy `0 HIGH/CRITICAL`, `/opt/ops11x/bin.sha256sums` y los `13` binarios adelgazados embebidos (`tofu`, `tflint`, `sops`, `age`, `conftest`, `trivy`, `restic`, `zstd`, `cosign`, `squawk`, `gitleaks`, `greenmask`, `ops-11x`; cero Ansible).

### B. Laboratorio Trimodal de `docs-11x`

- **`./scripts/run-docs-lab.sh [--json]`:** Ejecuta `tests/lab/run_trimodal_lab.py` dentro de Docker Python `--network none --read-only` pineado sobre fixtures Virgin, Nominal y Degraded validando presupuestos `--json`, paridad EN/ES y guardas fail-closed de specs, secretos y despliegue.

### C. Laboratorio Live Compose de `qa-11x-hub`

- **`docker-compose.lab-live.yml` + `tests/lab/verify_lab_live.py`:** Levanta un stack efímero PostgreSQL 17 (`FORCE RLS` + WORM) + KeyDB + FastAPI en una red Docker `internal: true` (`QA_OFFLINE=1`), ejecutable en solitario o desde `qa-11x-lab/harness/run-lab.sh ecosystem --with-live-hub`.

### D. Suite Live CHR de MikroTik (`38` Escenarios — `mcp-mikrotik-rest`)

`scripts/live-chr-suite.mjs` valida `38` escenarios RouterOS v7 de extremo a extremo — incluyendo auto-rollback natural de 30s por reloj del router en Safe Mode, `/rest/console/inspect`, rollback de par de claves WireGuard, restauración idempotente `place-before` en firewall, syslog UDP, trazas OTLP, HTTP RBAC y detección de alteración en baselines Ed25519 — en dos modos:

1. **Autoprueba Hermética Offline (`--self-test-mock`):** Ejecuta los `38/38` escenarios offline dentro de `docker-compose.qa.yml` contra `MockRouterOsServer` más colectores locales efímeros UDP syslog y OTLP (`0` hardware requerido).
2. **Flota CHR Dedicada de Laboratorio (`--csv .local-lab/routers.csv`):**
   - Crea un directorio privado ignorado por Git (`mkdir -p -m 0700 .local-lab && chmod 600 .local-lab/routers.csv`).
   - Soporta formatos CSV de **6 columnas** (`router_id,role,host,port,ros_user,ros_password`) o **10 columnas** (`...,allow_writes,tags,tls_fingerprint_sha256`); pasa `--write-routers <ids>` para pruebas mutantes de Categoría C y `--offline-external` si el contenedor no tiene salida a Internet.

!!! warning "Solo CHRs Dedicados de Laboratorio"
    Nunca incluyas routers de producción en `.local-lab/routers.csv` ni en `--write-routers`. Los escenarios de mutación ejecutan deliberadamente rollbacks en vivo de firewall, DNS, rutas estáticas y WireGuard.

### E. Verificación en Vivo Opt-In de Proxmox (`mcp-proxmox-lab`)

`./harness/run-lab.sh live` (`harness/verify-live.mjs`) mantiene el aislamiento estricto `--network none` para todos los comandos offline (`all`, `scenario`, `lint`, `test`, `test-live-selftest`) mientras habilita la verificación opt-in contra un clúster Proxmox VE/PBS real de laboratorio:

- **Autodetección por Defecto y Contención `SEC-01`/`SEC-06`:** Autodetecta `$PROXMOX_INVENTORY_FILE`, `~/.config/mcp-proxmox-rest/proxmox.yaml`, `~/.config/mcp-proxmox-rest/.env` opcional y `$PROXMOX_ALLOWED_CIDRS` si se omiten flags; exige archivos regulares sin symlinks en modo `0600`/`0400` fuera del repo mediante `resolve_and_validate_live_secret_file`, montados `:ro` en `/run/live/*` (cero secretos en `argv` ni `docker inspect`) con escaneo global de cero fugas en salidas CLI, MCP y SARIF.
- **Solo Lectura por Defecto (`21` Controles, `0` Mutaciones):** Ejecuta `doctor --live`, prueba negativa de pin TLS SHA-256 en vivo, barrido MCP completo (`30` herramientas sobre `startMcpRuntime` + `InMemoryTransport`), grounding local de `apidoc.js`, exportación `0600` SARIF 2.1.0 + `.sha256` + bundle de remediación, `diff_config` contra baseline, datastores PBS opcionales y candados `WRITES_DISABLED`.
- **Mutaciones Reversibles Opt-In (`--allow-writes --test-vmid <id> [--ephemeral-clone-from <tpl>]`):** Preflight *fail-closed* rechaza tags protegidos (`prod`, `critical`, `iac-managed`, etc.); `--ephemeral-clone-from <tpl>` clona un template real (`template=1`) vía `proxmox_provision_guest` (`dry_run` → rechazo de código inválido → apply con `start: false`), valida `proxmox_manage_snapshot` (omitiendo limpiamente en almacenamiento sin snapshots) y Safe Mode en 3 fases sobre regla de firewall deshabilitada (`enable: 0`) con auto-rollback, destruyendo incondicionalmente el clon en `finally` (limpiando `protection: 1` heredado antes de `DELETE ...?purge=1&force=1`).
- **Prueba E2E Offline Hermética (`tests/live-e2e-selftest.mjs` / `make test-live-selftest`):** Valida los `4` modos (`RO`, rechazo de guest protegido, escrituras reversibles y clon efímero con herencia `protection: 1`) offline sobre TLS 1.3 loopback bajo `--network none`.

Relacionado: [Resumen del Repositorio `qa-11x-lab`](../qa-11x/repos/qa-11x-lab.md) · [Compuertas Pre-Release y Publicación Soberana](releases-and-publishing.md).

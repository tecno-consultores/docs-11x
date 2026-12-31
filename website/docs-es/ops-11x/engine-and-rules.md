# Motor Python Stdlib, Catálogo de Reglas y Esquemas Congelados

Publicado en **PyPI** como [`ops-11x`](https://pypi.org/project/ops-11x/) (`Python >= 3.12` stdlib puro, `dependencies = []`, CI verificado en Python `3.12` + `3.15` en Docker Regla Cero), `ops-11x/engine/` es la **fuente única de verdad** de toda la lógica de verificación de infraestructura (`38` reglas integradas, `CC <= 5`, `mypy --strict`, Radon Grado A, Bandit `0`, `>= 95%` cobertura de ramas, `>= 80%` mutmut MSI) con un parser endurecido fail-closed de subconjunto JSON/YAML-1.2 (`_yaml_lite.py` que rechaza tabs, claves duplicadas, anclas, alias y etiquetas personalizadas) y unificación de los `9` módulos CLI standalone con `engine/cli.py`.

### Un Solo Motor, Tres Formas de Consumo (Cero Reglas Duplicadas)
1. **CLI Directo para Humanos / CI:** Instalado con `uv tool install ops-11x` (o `pip install ops-11x`) exponiendo `inspect`, `audit`, `blast-radius`, `gate`, `runbook`, `bootstrap`, `dr-verify`, `drift`, **`verify-deploy`** y `version`.
2. **Servidor MCP para Agentes IA:** Consumido directamente por debajo desde el adaptador fino en TypeScript [`@sinfallas/mcp-ops-11x`](../mcp/ops-11x-tools.md) mediante `engineBridge.ts` asíncrono (`execFile` contra `9` módulos Python en lista blanca con allowlist mínima de entorno — cero reimplementación de reglas en Node, cero SSH embebido, cero `tofu apply` vivo).
3. **Caja Docker Offline:** Preinstalado dentro de la imagen adelgazada multi-arch [`sinfallas/base-ops-11x`](quickstart.md) (`linux/amd64` + `linux/arm64`, `UID 10001`, `--network none`, `22/22` pines SHA-256 no sintéticos incl. `GREENMASK_SHA256_ARM64`, `13` binarios verificados, cero Ansible) para ejecutar auditorías en CI air-gapped sin instalar nada en el host.

---

## 1. Módulos Públicos del Motor (`10` Entrypoints + Auxiliares)

- `engine/cli.py` (+ `_fs_safe.py`) — CLI unificado Dual-UX `ops-11x` (`9` comandos funcionales + `version` y presupuestos de tokens en `_token_econ.py`), aplicando rechazo de symlinks `SEC-PATH-01` previo a `.resolve()` en entrypoints CLI, parseo JSON estricto `SEC-12` y `engine/_fs_safe.py` en stdlib puro (`O_NOFOLLOW | O_NONBLOCK` + `os.fstat`/`os.fchmod`) cerrando carreras TOCTOU STIG `SEC-04`.
- `engine/inspect_topology.py` — Analiza y valida `client-topology.yaml` (`schema_version: "2.0"` híbrido estricto `ADR-0002` rechazando `semaphore_api` y rol `semaphore`, preservando compatibilidad de solo lectura para `"1.0"`, `_topology_schema.py`, `_topology_m3.py`, `_topology_m4.py`).
- `engine/audit_hardening.py` — Auditor estático SARIF 2.1.0 sobre `.yml/.yaml/.toml/.conf/.json/.j2/.sql/.sh/.tf/.tfvars` y `Dockerfile*` con `ops-11x audit --output` confinado al workspace (`_sarif_rules.py` con SOPS por valor, sin bypass `unix://`, patrones `pypi-`/`AGE-SECRET-KEY-1`/`glft-`, verificación `nginx:${TAG}`, **`OPS-IMG-DOCKERFILE`** imponiendo `FROM @sha256:`, detección **`OPS-IMG-SYNTHETIC-DIGEST`** de digests sintéticos/placeholder, `status: "underReview"` activo; `_gitlab_rules.py` + `_gitlab_gates.py` cerrando bypasses de listas/includes `extends:`, bloqueo `||`, `OPS11X_DEPLOY_SSH_KEY_FILE` y precedencia semántica de `rules[]`; reglas GitHub Actions **`OPS-GH-001..004`**; `_pii_guard.py`; `_obs_rules.py`; `_k8s_rules.py` con PSA y ArgoCD `spec.sources[]` fail-closed; `_ai_rules.py` con soporte del esquema oficial `maximhq/bifrost` `v2.x` y compatibilidad `v1.x`; `_external_scanners.py` manejando slices Go `null` + Trivy Vulns/Secrets con confinamiento de cadenas symlink).
- `engine/deploy_gate.py` — Evalúa `GO`/`NO_GO` fail-closed (verificación Cosign *fail-closed* si existe `.cosign.bundle` sin clave/identidad OIDC, **`OPS11X_REQUIRE_HMAC=true`** por defecto, **`--dr-receipt`** criptográfico obligatorio en topologías stateful rechazando la auto-atestación con `--backup-verified` aislado, `--hmac-key-file`/`--fleet-hmac-key-file` `0600`, lista blanca `OPS11X_COSIGN_BIN`/`OPS11X_PYTHON_BIN` y `--output` confinado con `O_NOFOLLOW` `0o600`) combinando topología, `pr_verdict_attestation.json`, `fleet.lock.json`, `.sha256`/`.hmac`/`.cosign.bundle`, recibo Restic/DR y digest `N-1` (`_deploy_crypto.py`, `_deploy_sidecars.py`).
- `engine/runbook_gen.py` — Generador determinista de runbooks de despliegue y rollback `< 15s` (bloquea en `NO_GO`).
- `engine/bootstrap_ops.py` — Generador local no destructivo de plantillas con soporte para `--forge github_actions|gitlab_ci` y `--ci-mode standalone|include`.
- `engine/analyze_plan.py` — Clasificador de blast radius (`LOW`/`MEDIUM`/`HIGH`/`DESTRUCTIVE`) para planes OpenTofu JSON de nube, Compose y **migraciones Squawk PG17**.
- `engine/dr_restore.py` — Verifica `dr_restore_report.json` (`1.0.0`).
- `engine/audit_drift.py` — Auditor SARIF de deriva offline / opt-in vivo Anti-SSRF (`_drift_ssrf.py`, `ssl.cert_time_to_seconds()` invariante al locale, validación de código HTTP y timeout DNS).
- `engine/verify_deploy.py` (+ `_verify_checks.py`) — Verificador post-deploy estrictamente de solo lectura (`ops-11x verify-deploy`): valida salud de contenedores, digest activo `@sha256:` + digest `N-1` retenido, HTTP/HTTPS `200` + TLS + cabeceras OSHP (reutilizando transporte Anti-SSRF fijado por IP con `--allow-live-ro`), cero puertos de bases de datos expuestos (`0.0.0.0`/`::`) y recibos PBS/Restic — devolviendo `--json` compacto y un resumen Markdown opcional de cierre (`--markdown-out`).

---

## 2. Catálogo Completo de Reglas (`38` Integradas + Adaptadores Externos)

| Familia | IDs de Reglas | Qué Imponen |
| :--- | :--- | :--- |
| **Endurecimiento Base (`9`)** | `OPS-SEC-001`, `OPS-IMG-001`, **`OPS-IMG-DOCKERFILE`**, **`OPS-IMG-SYNTHETIC-DIGEST`**, `OPS-EXP-001`, `OPS-CNT-001`, `OPS-CNT-002`, `OPS-SOC-001`, `OPS-CI-001` | Cero secretos/`.env`, pines `@sha256:` en Compose (`nginx:${TAG}`) y `Dockerfile*` (`FROM @sha256:`) + cero digests sintéticos/placeholder, cero `0.0.0.0`/`[::]`/shorthand en `5432/6379/3306/27017/9200/2375/2376`, sin `privileged`, `read_only`+`cap_drop: ALL`, cero `docker.sock`, cero ejecutor GitLab `shell`. |
| **GitHub Actions (`4`)** | **`OPS-GH-001`**, **`OPS-GH-002`**, **`OPS-GH-003`**, **`OPS-GH-004`** | Pines SHA-40 en actions, bloque `permissions:` explícito de mínimo privilegio, cero inyección `github.event.*`, `environment: production` obligatorio y rechazo de runners mutables `ubuntu-latest`. |
| **GitLab CI (`4`)** | `OPS-GL-001`, `OPS-GL-002`, `OPS-GL-003`, `OPS-GL-004` | Sin `shell`/tags prod, `include:` pineados de `ops-11x-templates` (resolución `extends:`, bloqueo `||`, `OPS11X_DEPLOY_SSH_KEY_FILE`), secretos solo en ramas protegidas y `when: manual` obligatorio en producción. |
| **Greenmask PII (`2`)** | `OPS-PII-001`, `OPS-PII-002` | Sin semillas/contraseñas en texto claro en `greenmask*.yml`; cero correos reales, SSNs o tarjetas válidas por Luhn en `.sql` (cero eco PII). |
| **Observabilidad (`3`)** | `OPS-OBS-001`, `OPS-OBS-002`, `OPS-OBS-003` | Cero `docker.sock`/`source: docker` en CrowdSec/obs; suma `mem_limit <= 1024 MiB`; sin exposición wildcard en `8428/9428/8000/8080/8090`. |
| **Kubernetes (`3`)** | `OPS-K8S-001`, `OPS-K8S-002`, `OPS-K8S-003` | Pod Security `restricted` (`runAsNonRoot`, `readOnlyRootFilesystem`, `drop: [ALL]`, `RuntimeDefault`); `@sha256:` + límites CPU/RAM; promoción manual ArgoCD/Flux. |
| **AI Gateway (`3`)** | `OPS-AI-001`, `OPS-AI-002`, `OPS-AI-003` | Prohibición permanente de `LiteLLM`; cero exposición wildcard en `11434/8085/4000`; claves vía SOPS + `budget_usd_monthly` finito y positivo. |
| **Drift (`10`)** | `OPS-DRIFT-TLS`, `HSTS`, `XCTO`, `XFO`, `REFERRER`, `PERMS`, `CSP`, `SERVER`, `TOFU`, `ANSIBLE` | TLS >= 1.2 y cert >= 14d, 6 cabeceras OSHP, cabecera `Server` suprimida y paridad IaC. |
| **Escáneres Externos** | `GITLEAKS-*`, `TRIVY-IAC`, `OPA-CONFTEST`, `OPS-EXT-001` | Normalizados a SARIF 2.1.0 redactado `SEC-06` (`Secret`/`Match` eliminados). |

### Integración Squawk PG17 (`engine/analyze_plan.py`)
Detecta automáticamente reportes JSON de Squawk (`source_format: "squawk_migrations"`), clasificando como `DESTRUCTIVE` (`blocked: true` salvo `--backup-override-verified`) ante DDL destructivo (`ban-drop-column`, `ban-drop-table`, `ban-drop-database`, `ban-truncate`, `ban-drop-not-null`) y operaciones con bloqueo de tabla (`adding-field-with-default`, `require-concurrent-index-creation`, `changing-column-type`, `adding-not-nullable-field`, `adding-foreign-key-constraint`).

---

## 3. Contratos Congelados y Esquemas JSON (`contracts/` y `schemas/`, Draft 2020-12)

- **Libro de Contratos Congelados:** `contracts/v2.1.0-freeze.json` (encadenado aditivamente a `contracts/v2.0.0-freeze.json`, `mcp_tools_ceiling: 9`, `openWorldHint` explícito y `OPS11X_REQUIRE_HMAC="1"` por defecto en `server.json`) convive junto con los históricos preservados byte-a-byte `contracts/v1.0.0-freeze.json`, `contracts/v1.1.0-freeze.json` y `contracts/v2.0.0-freeze.json`.
- **Esquemas JSON (`additionalProperties: false`):**
  1. `schemas/client-topology.schema.json` (`"2.0"` híbrido estricto `ADR-0002` rechazando `semaphore_api` y rol `semaphore`, con compatibilidad de solo lectura para `"1.0"`) — soporta `ghcr`, `ssh_forced_command`, `provisioner: "mcp-proxmox-rest"` vs `"opentofu"`, CI Dual-Forge (`github_actions` / `gitlab_ci`) y bloques opt-in `observability`, `anonymization`, `kubernetes` y `ai_gateway`.
  2. `schemas/ops-verify-deploy.schema.json` (`"1.0.0"`) — contrato de verificación post-deploy con `verified_at_utc` y soporte consciente de servicios sin estado.
  3. `schemas/ops-deploy-verdict.schema.json` (`"1.0.0"`) — `GO`/`NO_GO`, digests objetivo y rollback, attestation, `fleet_lock`, `checks[]`, `blockers[]`.
  4. `schemas/ops-blast-radius.schema.json` (`"1.0.0"`) — `source_format`, `risk_level`, `blocked`, `backup_override_verified`, `destructive_targets[]`.
  5. `schemas/ops-dr-report.schema.json` (`"1.0.0"`) — `engine` (`postgres17|mysql`), campos unificados `status` (`PASSED`/`FAILED`), `backup_sha256` y `snapshot_sha256`, paridad SHA-256 de datasets, conteo de filas, `container_destroyed` y `restore_duration_seconds` compartidos entre `scripts/run-dr-restore-drill.sh` y `ops-11x-restic-backup`.

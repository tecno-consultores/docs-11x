# Motor Python Stdlib, Catálogo de Reglas y Esquemas Congelados

Publicado en **PyPI** como [`ops-11x@1.1.0`](https://pypi.org/project/ops-11x/) (`Python >= 3.12` stdlib puro, `dependencies = []`, CI verificado en Python `3.12` + `3.15` en Docker Regla Cero), `ops-11x/engine/` es la **fuente única de verdad** de toda la lógica de verificación de infraestructura (`28` módulos, `32` reglas integradas, `CC <= 5`, `mypy --strict`, Radon Grado A, Bandit `0`, `pytest >= 95%` ramas, mutación escalonada `mutmut` `10/27` PR + `27/27` nightly) con un parser fail-closed de subconjunto JSON/YAML-1.2 (`_yaml_lite.py` que rechaza tabs, claves duplicadas, anclas, alias y etiquetas personalizadas).

### Un Solo Motor, Tres Formas de Consumo (Cero Reglas Duplicadas)
1. **CLI Directo para Humanos / CI:** Instalado con `uv tool install ops-11x` (o `pip install ops-11x`) exponiendo `inspect`, `audit`, `blast-radius`, `gate`, `runbook`, `bootstrap`, `dr-verify`, `drift` y `version`.
2. **Servidor MCP para Agentes IA:** Consumido directamente por debajo desde el adaptador fino en TypeScript [`@sinfallas/mcp-ops-11x@1.1.1`](../mcp/ops-11x-tools.md) mediante `engineBridge.ts` asíncrono (`execFile` contra 8 módulos Python en lista blanca con allowlist mínima de entorno — cero reimplementación de reglas en Node).
3. **Caja Docker Offline:** Preinstalado dentro de [`sinfallas/base-ops-11x:1.1.0`](quickstart.md) (`linux/amd64`, `UID 10001`, `--network none`, `15/15` herramientas verificadas, `0` CVEs Python, `0` secretos) para ejecutar auditorías en CI air-gapped sin instalar nada en el host.

---

## 1. Módulos Públicos del Motor (`9` Entrypoints + `18` Auxiliares + `__init__.py`)

- `engine/cli.py` — CLI unificado Dual-UX `ops-11x` (`8` comandos funcionales + `version` y presupuestos de tokens en `_token_econ.py`).
- `engine/inspect_topology.py` — Analiza y valida `client-topology.yaml` (`_topology_schema.py`, `_topology_m3.py`, `_topology_m4.py`).
- `engine/audit_hardening.py` — Auditor estático SARIF 2.1.0 sobre `.yml/.yaml/.toml/.conf/.json/.j2/.sql/.sh/.tf/.tfvars` y `Dockerfile*` (`_sarif_rules.py` con SOPS por valor, sin bypass `unix://`, patrones `pypi-`/`AGE-SECRET-KEY-1`/`glft-`, verificación `nginx:${TAG}`, `status: "underReview"` activo; `_gitlab_rules.py` con precedencia semántica de `rules[]`; `_pii_guard.py`; `_obs_rules.py`; `_k8s_rules.py` con PSA y ArgoCD `spec.sources[]` fail-closed; `_ai_rules.py`; `_external_scanners.py` con confinamiento de cadenas symlink).
- `engine/deploy_gate.py` — Evalúa `GO`/`NO_GO` fail-closed (`backup_verified=False` por defecto; `--hmac-key-file`/`--fleet-hmac-key-file` `0600` y `--backup-verified` sustituyendo flags CLI de secretos eliminados; `OPS11X_REQUIRE_HMAC=1`; `--output` confinado con `O_NOFOLLOW` `0o600`; delegación opcional a `cosign verify-blob` cuando hay clave/identidad en env) combinando topología, `pr_verdict_attestation.json`, `fleet.lock.json`, `.sha256`/`.hmac`/`.cosign.bundle`, Restic y digest `N-1` (`_deploy_crypto.py`, `_deploy_sidecars.py`).
- `engine/runbook_gen.py` — Generador determinista de runbooks de despliegue y rollback `< 15s` (bloquea en `NO_GO`).
- `engine/bootstrap_ops.py` — Generador local no destructivo de plantillas.
- `engine/analyze_plan.py` — Clasificador de blast radius (`LOW`/`MEDIUM`/`HIGH`/`DESTRUCTIVE`) para planes OpenTofu JSON, diffs Ansible, Compose y **migraciones Squawk PG17**.
- `engine/dr_restore.py` — Verifica `dr_restore_report.json` (`1.0.0`).
- `engine/audit_drift.py` — Auditor SARIF de deriva offline / opt-in vivo Anti-SSRF (`_drift_ssrf.py`).

---

## 2. Catálogo Completo de Reglas (`32` Integradas + Adaptadores Externos)

| Familia | IDs de Reglas | Qué Imponen |
| :--- | :--- | :--- |
| **Endurecimiento Base (`7`)** | `OPS-SEC-001`, `OPS-IMG-001`, `OPS-EXP-001`, `OPS-CNT-001`, `OPS-CNT-002`, `OPS-SOC-001`, `OPS-CI-001` | Cero secretos/`.env`, pines `@sha256:` (incl. `nginx:${TAG}`), cero `0.0.0.0`/`[::]`/shorthand en `5432/6379/3306/27017/9200/2375/2376`, sin `privileged`, `read_only`+`cap_drop: ALL`, cero `docker.sock`, cero ejecutor GitLab `shell`. |
| **GitLab CI (`4`)** | `OPS-GL-001`, `OPS-GL-002`, `OPS-GL-003`, `OPS-GL-004` | Sin `shell`/tags prod, `include:` pineados de `ops-11x-templates`, secretos solo en ramas protegidas y `when: manual` obligatorio en producción. |
| **Greenmask PII (`2`)** | `OPS-PII-001`, `OPS-PII-002` | Sin semillas/contraseñas en texto claro en `greenmask*.yml`; cero correos reales, SSNs o tarjetas válidas por Luhn en `.sql` (cero eco PII). |
| **Observabilidad (`3`)** | `OPS-OBS-001`, `OPS-OBS-002`, `OPS-OBS-003` | Cero `docker.sock`/`source: docker` en CrowdSec/obs; suma `mem_limit <= 1024 MiB`; sin exposición wildcard en `8428/9428/8000/8080/8090`. |
| **Kubernetes (`3`)** | `OPS-K8S-001`, `OPS-K8S-002`, `OPS-K8S-003` | Pod Security `restricted` (`runAsNonRoot`, `readOnlyRootFilesystem`, `drop: [ALL]`, `RuntimeDefault`); `@sha256:` + límites CPU/RAM; promoción manual ArgoCD/Flux. |
| **AI Gateway (`3`)** | `OPS-AI-001`, `OPS-AI-002`, `OPS-AI-003` | Prohibición permanente de `LiteLLM`; cero exposición wildcard en `11434/8085/4000`; claves vía SOPS + `budget_usd_monthly` finito y positivo. |
| **Drift (`10`)** | `OPS-DRIFT-TLS`, `HSTS`, `XCTO`, `XFO`, `REFERRER`, `PERMS`, `CSP`, `SERVER`, `TOFU`, `ANSIBLE` | TLS >= 1.2 y cert >= 14d, 6 cabeceras OSHP, cabecera `Server` suprimida y paridad IaC. |
| **Escáneres Externos** | `GITLEAKS-*`, `TRIVY-IAC`, `OPA-CONFTEST`, `ANSIBLE-LINT`, `OPS-EXT-001` | Normalizados a SARIF 2.1.0 redactado `SEC-06` (`Secret`/`Match` eliminados). |

### Integración Squawk PG17 (`engine/analyze_plan.py`)
Detecta automáticamente reportes JSON de Squawk (`source_format: "squawk_migrations"`), clasificando como `DESTRUCTIVE` (`blocked: true` salvo `--backup-override-verified`) ante DDL destructivo (`ban-drop-column`, `ban-drop-table`, `ban-drop-database`, `ban-truncate`, `ban-drop-not-null`) y operaciones con bloqueo de tabla (`adding-field-with-default`, `require-concurrent-index-creation`, `changing-column-type`, `adding-not-nullable-field`, `adding-foreign-key-constraint`).

---

## 3. Esquemas JSON Congelados (`schemas/`, Draft 2020-12, `additionalProperties: false`)

1. `schemas/client-topology.schema.json` (`"1.0"`) — 4 proveedores, 3 perfiles, 14 roles de nodo, bloques opt-in `observability`, `anonymization`, `kubernetes` y `ai_gateway`.
2. `schemas/ops-deploy-verdict.schema.json` (`"1.0.0"`) — `GO`/`NO_GO`, digests objetivo y rollback, attestation, `fleet_lock`, `checks[]`, `blockers[]`.
3. `schemas/ops-blast-radius.schema.json` (`"1.0.0"`) — `source_format`, `risk_level`, `blocked`, `backup_override_verified`, `destructive_targets[]`.
4. `schemas/ops-dr-report.schema.json` (`"1.0.0"`) — `engine` (`postgres17|mysql`), paridad SHA-256 de datasets, conteo de filas, `container_destroyed`, `restore_duration_seconds`.

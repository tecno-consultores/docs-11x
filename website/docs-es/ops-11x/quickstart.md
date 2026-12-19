# Inicio Rápido de Ops-11X, Imagen `base-ops-11x` y Laboratorios Offline

---

## 1. Imagen de Herramientas: `sinfallas/base-ops-11x:1.0.1`

`sinfallas/base-ops-11x@sha256:fbaad34a579ccaad932b2cbe191a2b5ab17050a9452ba09ee83cd226f8cd2770` (`USER 10001:10001`, `HOME=/tmp`, `QA_OFFLINE=1`, `0` Trivy HIGH/CRITICAL) integra **14 herramientas verificadas con SHA-256** (cero `curl | sh`, `uv sync --frozen`):
- **Binarios Estáticos (`12`):** `opentofu 1.13.11`, `tflint 0.66.0`, `sops 3.13.3`, `age 1.4.0`, `conftest 0.71.1`, `trivy 0.77.0`, `restic 0.20.0`, `zstd`, `cosign 3.1.6`, `squawk 2.75.0`, `gitleaks 8.30.1` (MIT) y `greenmask 0.3.2` (Apache-2.0).
- **Entorno Python (`2` + Colecciones):** `ansible-core 2.22.1`, `ansible-lint 26.11.1`, `community.general 14.1.0` y `community.docker 5.4.2`.

---

## 2. CLI Unificado (`ops-11x`), Servidor MCP en Vivo y Economía de Tokens (`OPS-AI-TOKEN-ECON-01`)

Instala el CLI en Python 3.15 stdlib puro o ejecuta el servidor MCP publicado (`v1.0.2`) directamente desde npmjs:

```bash
# Instalar el CLI ops-11x desde Git (cero dependencias runtime de terceros)
uv tool install git+https://github.com/tecno-consultores/ops-11x.git

# Lanzar el servidor MCP publicado (8 herramientas congeladas, transporte stdio)
npx -y @sinfallas/mcp-ops-11x --stdio
```

Los 9 subcomandos imponen `NO_COLOR=1`, cero códigos ANSI y JSON minificado (`PASS <= 2 KB`, `FAIL <= 8 KB` limitado a `--limit 15`, persistiendo SARIF completo `0600` en `.agents/.cache/sarif/`):

```bash
# Inspeccionar client-topology.yaml y validar contra esquema 1.0
ops-11x inspect --workspace /ruta/client-ops --json

# Auditoría offline de Compose, GitLab CI, Greenmask, Obs, K8s y AI Gateway
ops-11x audit --workspace /ruta/client-ops --summary --limit 15 --json

# Evaluar compuerta GO / NO_GO (attestation, fleet.lock, Restic y digest N-1)
ops-11x gate --topology client-topology.yaml --target-app api \
  --image-digest sha256:<64-hex> --rollback-digest sha256:<64-hex> \
  --attestation pr_verdict_attestation.json --fleet-lock fleet.lock.json --json

# Generar runbook determinista de liberación y rollback <15s (bloquea si NO_GO)
ops-11x runbook --topology client-topology.yaml --verdict verdict.json --json

# Inicializar plantillas locales sin sobreescribir (dry-run por defecto; --apply escribe)
ops-11x bootstrap --target ./client-ops --client acme --provider proxmox --profile zot --json

# Clasificar blast radius de OpenTofu / Ansible / Compose / Squawk
ops-11x blast-radius --plan tfplan.json --json

# Verificar reporte de simulacro DR PG17
ops-11x dr-verify --topology client-topology.yaml --report dr_restore_report.json --json

# Detectar deriva TLS/OSHP/IaC offline contra estado observado
ops-11x drift --topology client-topology.yaml --observed-state observed.json --json

# Mostrar versión del motor y contratos
ops-11x version --json
```

### Códigos de Salida Fijos

| Código | Estado | Prefijos Diagnósticos |
| :---: | :--- | :--- |
| `0` | **PASS** | `OPS-*-000` (`OPS-TOPO-000`, `OPS-AUDIT-000`, `OPS-GATE-000`, `OPS-LAB-000`, etc.) |
| `1` | **FAIL** | Bloqueos de política/hardening/gate/drift/lab (`OPS-SEC-*`, `OPS-GL-*`, `OPS-PII-*`, `OPS-OBS-*`, `OPS-K8S-*`, `OPS-AI-*`, `OPS-DEPLOY-GATE-01`) |
| `2` | **Error CLI / Entrada** | `OPS-CLI-001`, `OPS-GATE-002`, `OPS-BLAST-002`, `OPS-DRIFT-002`, `OPS-BOOT-001` |
| `20` | **NOT_APPLICABLE** | `OPS-IMG-NA-001` (imagen ausente offline), `OPS-DR-NA-001` (`--allow-stateless-na`), `OPS-QA11X-NA-001` |
| `126` | **SSH Rechazado** | Rechazo fail-closed en `ops-11x-deploy-gate` (`OPS-GATE-126`) |

---

## 3. Laboratorios Offline de Verificación (Regla Cero)

- **`./scripts/run-ops-lab.sh [--json]` (`make qa-lab`):** Ejecuta **8 escenarios** en red Docker `--internal` (`:ro`, 0 `docker.sock`): `virgin`, `nominal`, `degraded` (23 reglas + mutantes adversariales `C-01` de attestation/HMAC/Cosign), `dogfood-qa-11x-hub`, Proxmox+Zot/OpenTofu/Squawk/Drift/DR, Greenmask+`observability-lite`, `k8s-helm`+`ai-gateway` y presupuestos `OPS-AI-TOKEN-ECON-01`.
- **`./scripts/run-dr-restore-drill.sh [--dry-run] [--json]` (`make qa-dr`):** Simulacro serializado no-root (`999:999`) en PostgreSQL 17 desechable verificando paridad SHA-256 de tablas y filas, emitiendo `dr_restore_report.json` (`1.0.0`).
- **`./scripts/run-image-lab.sh [--image <ref>] [--json]` (`make qa-lab-image`):** Audita el Dockerfile de `base-ops-11x`, Trivy `config` (`0` HIGH/CRITICAL) y 16 probes de runtime (`UID != 0`, sin `docker.sock`, 14 binarios).

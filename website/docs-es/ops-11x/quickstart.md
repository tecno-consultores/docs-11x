# Inicio Rápido de Ops-11X, Imagen `base-ops-11x` y Laboratorios Offline

Instala únicamente la pieza de distribución que requiere tu máquina — consulta [Cómo Encajan las 4 Piezas de Distribución](index.md#como-encajan-las-4-piezas-de-distribucion-pypi-npmjs-docker-hub-launchpad-ppa) para ver la arquitectura completa.

---

## 1. CLI Unificado (`ops-11x@1.1.2` en PyPI) y Servidor MCP (`@sinfallas/mcp-ops-11x@1.1.2` en npmjs)

Instala primero el motor en Python `>= 3.12` stdlib puro (`0` dependencias externas, CI verificado en Python `3.12` + `3.15`) desde [PyPI](https://pypi.org/project/ops-11x/). Es tanto el CLI independiente como el **prerrequisito obligatorio en tiempo de ejecución** para el adaptador MCP fino en TypeScript [`@sinfallas/mcp-ops-11x@1.1.2`](https://www.npmjs.com/package/@sinfallas/mcp-ops-11x):

```bash
# 1. Instalar el motor central y CLI Python desde PyPI (recomendado)
uv tool install ops-11x
# Alternativa:
pip install ops-11x

# 2. Lanzar el servidor MCP fino publicado (Node >= 22; requiere ops-11x instalado arriba)
OPS11X_WORKSPACE_ROOTS="/ruta/a/client-ops" \
  npx -y @sinfallas/mcp-ops-11x --stdio
```

!!! note "Resolución Automática del Intérprete Python (`engineBridge.ts`)"
    `@sinfallas/mcp-ops-11x@1.1.2` detecta automáticamente entornos aislados de `uv tool` / `pipx` leyendo de forma segura hasta `1024 B` del shebang `#!` de `ops-11x` en `PATH` (con guardia `isAbsolute`+`X_OK` y allowlist mínima de entorno, o un override explícito con `OPS11X_PYTHON_BIN`). Consulta [Herramientas MCP Ops-11X (8)](../mcp/ops-11x-tools.md) para ver el orden de 4 pasos y el JSON de configuración para clientes MCP.

Los 9 subcomandos imponen `NO_COLOR=1`, cero códigos ANSI y JSON minificado (`PASS <= 2 KB`, `FAIL <= 8 KB` limitado a `--limit 15`, persistiendo SARIF completo `0600` en `.agents/.cache/sarif/`):

```bash
# Inspeccionar client-topology.yaml y validar contra esquema 1.0
ops-11x inspect --workspace /ruta/client-ops --json

# Auditoría offline de Compose, GitLab CI, Greenmask, Obs, K8s y AI Gateway
ops-11x audit --workspace /ruta/client-ops --summary --limit 15 --json

# Evaluar compuerta GO / NO_GO (OPS11X_REQUIRE_HMAC=true por defecto; topologías stateful exigen --dr-receipt verificable)
ops-11x gate --topology client-topology.yaml --target-app api \
  --image-digest sha256:<64-hex> --rollback-digest sha256:<64-hex> \
  --attestation pr_verdict_attestation.json --fleet-lock fleet.lock.json \
  --hmac-key-file /run/secrets/qa.hmac.key --dr-receipt dr_restore_report.json --json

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

## 2. Imagen Autocontenida: `sinfallas/base-ops-11x:1.1.2` (Docker Hub)

Ejecuta todas las auditorías IaC, de seguridad y de `ops-11x` sin instalar nada en el host mediante [`sinfallas/base-ops-11x:1.1.2`](https://hub.docker.com/r/sinfallas/base-ops-11x) (`linux/amd64`; `linux/arm64` pendiente de QEMU o builder nativo):

- **Digest Fijado:** `sinfallas/base-ops-11x@sha256:ff909ad94c7c6cab4ecc79324eec116913370c0cc1977744df4749ce5a10c192`
- **Endurecimiento y Cadena de Suministro (`v1.1.2`):** `USER 10001:10001`, `HOME=/tmp`, `QA_OFFLINE=1`, `--network none`, **11 pines SHA-256 fijos** de binarios en `docker/base-ops-11x/Dockerfile` (reemplazando descargas TOFU), `15/15` binarios verificados, `17/17` sondas en runtime PASS, `.dockerignore`, cero `curl | sh`, `uv sync --frozen`.
- **15 Herramientas Verificadas por SHA-256:**
  - **Binarios Estáticos (`12`):** `tofu` (`opentofu 1.13.11`), `tflint 0.66.0`, `sops 3.13.3`, `age 1.4.0`, `conftest 0.71.1`, `trivy 0.77.0`, `restic 0.20.0`, `zstd`, `cosign 3.1.6`, `squawk 2.75.0`, `gitleaks 8.30.1` (MIT) y `greenmask 0.3.2` (Apache-2.0).
  - **Entorno Python (`3` CLIs + Colecciones):** `ansible-core 2.22.1`, `ansible-lint 26.11.1`, CLI **`ops-11x==1.1.2` embebida**, `community.general 14.1.0` y `community.docker 5.4.2`.

Verifica el contenedor offline directamente (como la imagen define `ENTRYPOINT ["/bin/bash"]`, pasa `-c '...'` directamente):

```bash
docker run --rm --network none --cap-drop=ALL sinfallas/base-ops-11x:1.1.2 \
  -c 'tofu version && sops --version && gitleaks version && ops-11x version --json'
```

---

## 3. Solo Servidores Linux Remotos: PPA Oficial de Launchpad (`ppa:sinfallas/stuff`)

Los paquetes `.deb` firmados por rol de host para **Ubuntu 24.04 LTS (`noble`)** y **Ubuntu 26.04 LTS (`resolute`)** están publicados en [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) (con payloads Debian 12 en Git). Instálalos **únicamente en servidores Linux remotos** — nunca en estaciones de desarrollo ni ambos en el mismo servidor:

```bash
sudo add-apt-repository ppa:sinfallas/stuff
sudo apt update

# Solo servidores destino de producción (Conflicts: gitlab-runner, SSH ForceCommand ops-11x-deploy-gate)
sudo apt install ops-11x-target-host

# Solo servidores dedicados de runners GitLab CI (ejecutor Docker BuildKit+zstd aislado, cero docker.sock)
sudo apt install ops-11x-runner-host
```

Consulta [Empaquetado Launchpad `.deb`](packaging-launchpad.md) para ver el contenido de cada paquete, el fallback en servidor único y `make qa-payloads`.

---

## 4. Laboratorios Offline de Verificación (Regla Cero)

- **`./scripts/run-ops-lab.sh [--json]` (`make qa-lab`):** Ejecuta **8 escenarios** en red Docker `--internal` (`:ro`, 0 `docker.sock`): `virgin`, `nominal`, `degraded` (22 reglas de endurecimiento integradas + `GITLEAKS-*` = 23 aserciones + mutantes adversariales `C-01` de attestation/HMAC/Cosign), `dogfood-qa-11x-hub`, Proxmox+Zot/OpenTofu/Squawk/Drift/DR, Greenmask+`observability-lite`, `k8s-helm`+`ai-gateway` y presupuestos `OPS-AI-TOKEN-ECON-01`.
- **`./scripts/run-dr-restore-drill.sh [--dry-run] [--json]` (`make qa-dr`):** Simulacro serializado no-root (`999:999`) en PostgreSQL 17 desechable verificando paridad SHA-256 de tablas y filas, emitiendo `dr_restore_report.json` (`1.0.0`).
- **`./scripts/run-image-lab.sh [--image <ref>] [--dry-run] [--skip-trivy] [--json]` (`make qa-lab-image`):** Audita el Dockerfile de `base-ops-11x:1.1.2`, Trivy offline `config` e `image --input` (`trivy_status` veraz, `0` HIGH/CRITICAL) y sondas de runtime bajo `--read-only --tmpfs /tmp` (`UID != 0`, cero `docker.sock`, `sha256sum -c /opt/ops11x/bin.sha256sums`, `/opt/ops11x/tool-versions.json` y los **15/15 binarios embebidos** incluida `ops-11x==1.1.2`; `17/17` sondas en `fleet-manifest-entry.json`).
- **Laboratorio Ground-Truth Independiente ([`tecno-consultores/ops-11x-lab`](https://github.com/tecno-consultores/ops-11x-lab) `v1.0.0`):** Repositorio externo bajo Regla Cero que ejecuta **`6/6` escenarios** (`virgin`, despliegue stateful firmado, falsificación Cosign/HMAC, trampa de auto-atestación DR, regla `OPS-IMG-SYNTHETIC-DIGEST` y trampa Dockerfile/OpenTofu/SSRF) contra `../ops-11x` montado `:ro` con Compose QA `read_only: true` y cero `/var/run/docker.sock`.

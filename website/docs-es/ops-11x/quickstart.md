# Inicio Rápido de Ops-11X, Imagen `base-ops-11x` y Laboratorios Offline

Instala únicamente la pieza de distribución que requiere tu máquina — consulta [Cómo Encajan las 4 Piezas de Distribución](index.md#como-encajan-las-4-piezas-de-distribucion-pypi-npmjs-docker-hub-launchpad-ppa) para ver la arquitectura completa.

---

## 1. CLI Unificado (`ops-11x` en PyPI) y Servidor MCP (`@sinfallas/mcp-ops-11x` en npmjs)

Instala primero el motor en Python `>= 3.12` stdlib puro (`0` dependencias externas, CI verificado en Python `3.12` + `3.15`) desde [PyPI](https://pypi.org/project/ops-11x/). Es tanto el CLI independiente como el **prerrequisito obligatorio en tiempo de ejecución** para el adaptador MCP fino en TypeScript [`@sinfallas/mcp-ops-11x`](https://www.npmjs.com/package/@sinfallas/mcp-ops-11x):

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
    `@sinfallas/mcp-ops-11x` detecta automáticamente entornos aislados de `uv tool` / `pipx` leyendo de forma segura hasta `1024 B` del shebang `#!` de `ops-11x` en `PATH` (con guardia `isAbsolute`+`X_OK` y allowlist mínima de entorno, o un override explícito con `OPS11X_PYTHON_BIN`). Consulta [Herramientas MCP Ops-11X (9)](../mcp/ops-11x-tools.md) para ver el orden de 4 pasos y el JSON de configuración para clientes MCP.

Los 10 subcomandos imponen `NO_COLOR=1`, cero códigos ANSI y JSON minificado (`PASS <= 2 KB`, `FAIL <= 8 KB` limitado a `--limit 15`, persistiendo SARIF completo `0600` en `.agents/.cache/sarif/`):

```bash
# Inspeccionar client-topology.yaml y validar contra esquema 2.0 (o 1.0 preservado)
ops-11x inspect --workspace /ruta/client-ops --json

# Auditoría offline de Compose, GitLab CI, GitHub Actions, Greenmask, Obs, K8s y AI Gateway
ops-11x audit --workspace /ruta/client-ops --summary --limit 15 --json

# Evaluar compuerta GO / NO_GO (OPS11X_REQUIRE_HMAC=true por defecto; topologías stateful exigen --dr-receipt verificable)
ops-11x gate --topology client-topology.yaml --target-app api \
  --image-digest sha256:<64-hex> --rollback-digest sha256:<64-hex> \
  --attestation pr_verdict_attestation.json --fleet-lock fleet.lock.json \
  --hmac-key-file /run/secrets/qa.hmac.key --dr-receipt dr_restore_report.json --json

# Generar runbook determinista de liberación y rollback <15s (bloquea si NO_GO)
ops-11x runbook --topology client-topology.yaml --verdict verdict.json --json

# Inicializar plantillas locales sin sobreescribir (dry-run por defecto; --apply escribe)
# Soporta --forge gitlab_ci|github_actions y --ci-mode standalone|include
ops-11x bootstrap --target ./client-ops --client acme --provider proxmox \
  --profile ghcr --forge github_actions --ci-mode standalone --json

# Clasificar blast radius de OpenTofu (AWS/Azure) / Compose / Squawk
ops-11x blast-radius --plan tfplan.json --json

# Verificar reporte de simulacro DR PG17
ops-11x dr-verify --topology client-topology.yaml --report dr_restore_report.json --json

# Detectar deriva TLS/OSHP/IaC offline contra estado observado
ops-11x drift --topology client-topology.yaml --observed-state observed.json --json

# Verificar post-deploy: salud, digest activo @sha256: + N-1, TLS/OSHP, cero puertos expuestos y recibo PBS/Restic
ops-11x verify-deploy --topology client-topology.yaml --app api \
  --expected-digest sha256:<64-hex> --observed-file observed.json \
  --backup-evidence backup.json --markdown-out closure.md --json

# Mostrar versión del motor y contratos
ops-11x version --json
```

### Códigos de Salida Fijos

| Código | Estado | Prefijos Diagnósticos |
| :---: | :--- | :--- |
| `0` | **PASS** | `OPS-*-000` (`OPS-TOPO-000`, `OPS-AUDIT-000`, `OPS-GATE-000`, `OPS-VERIFY-000`, `OPS-LAB-000`, etc.) |
| `1` | **FAIL** | Bloqueos de política/hardening/gate/drift/verify/lab (`OPS-SEC-*`, `OPS-GL-*`, `OPS-PII-*`, `OPS-OBS-*`, `OPS-K8S-*`, `OPS-AI-*`, `OPS-DEPLOY-GATE-01`) |
| `2` | **Error CLI / Entrada** | `OPS-CLI-001`, `OPS-GATE-002`, `OPS-BLAST-002`, `OPS-DRIFT-002`, `OPS-BOOT-001` |
| `20` | **NOT_APPLICABLE** | `OPS-IMG-NA-001` (imagen ausente offline), `OPS-DR-NA-001` (`--allow-stateless-na`), `OPS-QA11X-NA-001` |
| `126` | **SSH Rechazado** | Rechazo fail-closed en `ops-11x-deploy-gate` (`OPS-GATE-126`) |

---

## 2. Imagen Autocontenida Multi-Arch: `sinfallas/base-ops-11x` (Docker Hub)

Ejecuta todas las auditorías IaC, de seguridad y de `ops-11x` sin instalar nada en el host mediante [`sinfallas/base-ops-11x`](https://hub.docker.com/r/sinfallas/base-ops-11x) multi-arch (índice OCI **`linux/amd64` + `linux/arm64`**):

- **Pin por Digest:** Resuelve el digest del índice OCI multi-arch vigente con `docker buildx imagetools inspect sinfallas/base-ops-11x:latest` y fija `sinfallas/base-ops-11x@sha256:<DIGEST>` en CI/producción (conservando el digest `N-1` de rollback).
- **Pipeline Reproducible BuildKit Multi-Arch (`scripts/build-base-ops-11x.sh` / `make build-base-image`):** Compila `linux/amd64` y `linux/arm64` mediante un builder efímero BuildKit `--driver docker-container --bootstrap` (`moby/buildkit` con `buildkit-qemu-aarch64` integrado, cero contenedores privilegiados `binfmt` en el host, Dual-UX `--json`/`--dry-run` y `--push` opt-in desactivado por defecto) con verificación smoke cross-arch en tiempo de compilación sobre los `13` binarios, `ssh`, `sha256sum -c /opt/ops11x/bin.sha256sums` y paridad `target_arch == platform.machine()` (`ARG TARGETARCH` inyectado de forma nativa por BuildKit).
- **Cadena de Suministro Adelgazada Ola 3 (Cero Ansible):** `USER 10001:10001`, `HOME=/tmp`, `QA_OFFLINE=1`, `--network none`, `22/22` pines SHA-256 no sintéticos en `docker/base-ops-11x/Dockerfile` (incl. `GREENMASK_SHA256_ARM64`), **`13` binarios verificados** (se eliminaron `ansible-core`, `ansible-lint` y colecciones Ansible para reducir bloat del venv y superficie CVE), Trivy `0` CVEs HIGH/CRITICAL corregibles en ambos layouts OCI (`amd64` y `arm64`), `.dockerignore`, cero `curl | sh`, `uv sync --frozen`.
- **13 Herramientas Verificadas por SHA-256:**
  - **Binarios Estáticos (`12`):** `tofu` (OpenTofu), `tflint`, `sops`, `age`, `conftest`, `trivy`, `restic`, `zstd`, `cosign`, `squawk`, `gitleaks` (MIT) y `greenmask` (Apache-2.0) — versiones exactas registradas en `/opt/ops11x/tool-versions.json`.
  - **Motor Python Embebido (`1`):** CLI **`ops-11x`** (`Python >= 3.12` stdlib).

Verifica el contenedor offline directamente (como la imagen define `ENTRYPOINT ["/bin/bash"]`, pasa `-c '...'` directamente):

```bash
docker run --rm --network none --cap-drop=ALL sinfallas/base-ops-11x:latest \
  -c 'tofu version && sops --version && gitleaks version && ops-11x version --json'
```

---

## 3. Solo Servidores Linux Remotos: Bootstrap Día 0 DEB822 Nativo (`ppa:sinfallas/stuff`)

Los paquetes `.deb` firmados para **Ubuntu 24.04 LTS (`noble`)** y **Ubuntu 26.04 LTS (`resolute`)** están publicados en [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) (con payloads Debian 12 en Git). La Ola 3 elimina `software-properties-common` (`add-apt-repository`) y Ansible en favor de DEB822 nativo + [`myapt`](../myapt/index.md) con la huella OpenPGP v4 fijada `6CBDF4AC1D98F36A67068B77AF4A89A7FBBEBFF2`. Instálalos **únicamente en servidores Linux remotos** — nunca en estaciones de desarrollo ni ambos paquetes de rol en el mismo servidor:

```bash
# Bootstrap Día 0 DEB822 (cero software-properties-common, cero gnupg)
sudo install -d -m 0755 /etc/apt/keyrings
curl -fsSL "https://keyserver.ubuntu.com/pks/lookup?op=get&search=0x6CBDF4AC1D98F36A67068B77AF4A89A7FBBEBFF2" \
  | sudo tee /etc/apt/keyrings/sinfallas-stuff.asc >/dev/null
printf 'Types: deb\nURIs: https://ppa.launchpadcontent.net/sinfallas/stuff/ubuntu\nSuites: %s\nComponents: main\nSigned-By: /etc/apt/keyrings/sinfallas-stuff.asc\n' \
  "$(. /etc/os-release && printf '%s' "${VERSION_CODENAME}")" \
  | sudo tee /etc/apt/sources.list.d/sinfallas-stuff.sources >/dev/null
sudo apt-get update && sudo apt-get install -y myapt

# Solo servidores destino de producción (CIS SSH/sysctl, Docker endurecido, init-app, ops-11x-deploy-gate; Conflicts: gitlab-runner)
sudo myapt install midocker ops-11x-target-host
sudo ops-11x-host-init init-app --app api --compose-root /srv/api

# Solo 1-LXC Dual-Forge LAN Runner Hub (GitLab Runner + GitHub Actions, HTTPS 443 saliente, cero docker.sock)
sudo myapt install midocker ops-11x-runner-host
```

Consulta [Empaquetado Launchpad `.deb`](packaging-launchpad.md) para ver el contenido de cada paquete, el fallback contenedorizado en host único y `make qa-payloads`.

---

## 4. Laboratorios Offline de Verificación (Regla Cero)

- **`./scripts/run-ops-lab.sh [--json]` (`make qa-lab`):** Ejecuta **9 escenarios** en red Docker `--internal` (`:ro`, 0 `docker.sock`): `virgin`, `nominal`, `degraded` (reglas de endurecimiento integradas + `GITLEAKS-*` + mutantes adversariales `C-01` de attestation/HMAC/Cosign), `dogfood-qa-11x-hub`, Proxmox+Zot/OpenTofu/Squawk/Drift/DR, Greenmask+`observability-lite`, `k8s-helm`+`ai-gateway`, presupuestos `OPS-AI-TOKEN-ECON-01` y el escenario de Ola 3 (stack híbrido simplificado + `verify-deploy`).
- **`./scripts/run-dr-restore-drill.sh [--dry-run] [--json]` (`make qa-dr`):** Simulacro serializado no-root (`999:999`) en PostgreSQL 17 desechable verificando paridad SHA-256 de tablas y filas, emitiendo `dr_restore_report.json` (`1.0.0`).
- **`./scripts/run-image-lab.sh [--image <ref>] [--dry-run] [--skip-trivy] [--json]` (`make qa-lab-image`):** Audita el Dockerfile de `base-ops-11x`, Trivy offline `config` e `image --input` (`trivy_status` veraz, `0` HIGH/CRITICAL) y sondas de runtime bajo `--read-only --tmpfs /tmp` (`UID != 0`, cero `docker.sock`, `sha256sum -c /opt/ops11x/bin.sha256sums`, `/opt/ops11x/tool-versions.json` y los **13 binarios adelgazados embebidos** incluida `ops-11x`, verificando cero Ansible).
- **Verificación Real en CI (`make qa-integration`, `make qa-helm`, `make qa-tofu`, `kcov` 9/9 `scripts/*.sh`):** Ejecuta cadenas reales sin stubs ciegos incluyendo sondas TLS loopback invariantes al locale, `cosign verify-blob` real, `docker compose config -q`, `helm lint --strict` + `helm unittest`, `tflint` y `actionlint`.
- **Laboratorio Ground-Truth Independiente ([`tecno-consultores/ops-11x-lab`](https://github.com/tecno-consultores/ops-11x-lab)):** Repositorio externo bajo Regla Cero que ejecuta **`8/8` escenarios** (`01` virgin, `02` despliegue stateful firmado, `03` falsificación Cosign/HMAC, `04` trampa de auto-atestación DR, `05` regla `OPS-IMG-SYNTHETIC-DIGEST`, `06` trampa Dockerfile/OpenTofu/SSRF, `07` stack híbrido simplificado + `verify-deploy` + GitHub Actions CD y **`08` endurecimiento de seguridad y contratos round-1** validando `contracts/v2.1.0-freeze.json`, `SEC-PATH-01`/`SEC-04`/`SEC-12`, `deploy-gate` `USE_SUDO_EXEC=auto`, sudoers Ubuntu 26.04 `visudo-rs`, `ops-11x.tmpfiles.conf` y paridad de compuertas QA dual-forge) contra `../ops-11x` montado `:ro` con Compose QA `read_only: true` y cero `/var/run/docker.sock`.

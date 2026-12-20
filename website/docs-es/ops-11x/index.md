# Visión General de Ops-11X y sus 5 Leyes Constitucionales

- **Repositorio:** [`tecno-consultores/ops-11x`](https://github.com/tecno-consultores/ops-11x) · **Portal de Producto:** [ops-11x.tecnoconsultores.net/es/](https://ops-11x.tecnoconsultores.net/es/)
- **Artefactos Publicados:** PyPI [`ops-11x@1.1.0`](https://pypi.org/project/ops-11x/) · npmjs [`@sinfallas/mcp-ops-11x@1.1.0`](https://www.npmjs.com/package/@sinfallas/mcp-ops-11x) · Docker Hub [`sinfallas/base-ops-11x:1.1.0`](https://hub.docker.com/r/sinfallas/base-ops-11x) (`linux/amd64`) · Launchpad [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) (`1.1.0-1`)
- **Contratos Congelados:** `contracts/v1.1.0-freeze.json` (`v1.0.0` histórico intacto) · **Nivel:** `enterprise` · **Licencia:** MIT

---

## Infraestructura Soberana y Entrega Segura

**Ops-11X** es el producto hermano independiente de **QA-11X**: mientras `qa-11x` gobierna **qué** se entrega (verificación offline sin credenciales de producción), `ops-11x` gobierna **dónde y cómo** se aprovisiona, endurece, despliega, respalda, observa y revierte la infraestructura en GitLab autoalojado, Ubuntu LTS / Debian Stable, Proxmox VE, AWS y Azure. Opera 100% independiente o conectado a `qa-11x` únicamente por contratos congelados JSON/SARIF (`0` acoplamiento de código).

---

## Cómo Encajan las 4 Piezas de Distribución (`PyPI` · `npmjs` · `Docker Hub` · `Launchpad PPA`)

`ops-11x` se distribuye en **4 capas complementarias** con separación estricta de responsabilidades y **cero duplicación de reglas**:

```text
  Agente IA / IDE                         Ingeniero Humano / Pipeline CI
        │ (stdio JSON-RPC)                             │ (CLI directo)
        ▼                                              ▼
┌─────────────────────────────────┐     ┌────────────────────────────────────────┐
│ @sinfallas/mcp-ops-11x@1.1.0    │────▶│ ops-11x@1.1.0 (PyPI · Python >= 3.12)  │
│ (npmjs · Node >= 22 · TS fino)  │ vía │ Motor central de reglas y CLI unificado│
│ 8/8 tools · Zod + guardia rutas │bridge│ 0 deps externas · fuente única verdad │
│ 0 reglas duplicadas             │     └──────────────────┬─────────────────────┘
└─────────────────────────────────┘                        │ emite
                                                           ▼
                                            JSON <= 8 KB + SARIF 2.1.0 redactado (offline)
                                                           ▲
                                                           │ consume tfplan / SARIF / Squawk / DR
                                        ┌──────────────────┴─────────────────────┐
                                        │ sinfallas/base-ops-11x:1.1.0 (Docker)  │
                                        │ UID 10001 · --network none · 15 tools  │
                                        │ tofu, tflint, sops, age, conftest,     │
                                        │ trivy, restic, zstd, cosign, squawk,   │
                                        │ gitleaks, greenmask, ansible + ops-11x │
                                        └────────────────────────────────────────┘

  Solo Servidores Linux Remotos ──▶ Launchpad PPA ppa:sinfallas/stuff (Ubuntu 24.04/26.04 LTS)
                                    • ops-11x-target-host (prod destino · Conflicts: gitlab-runner)
                                    • ops-11x-runner-host (ejecutor Docker CI aislado · 0 docker.sock)
```

| Pieza / Registro | Versión / Pin Publicado | Dónde Corre | Responsabilidad y Relación |
| :--- | :--- | :--- | :--- |
| **PyPI (`ops-11x`)** | [`ops-11x@1.1.0`](https://pypi.org/project/ops-11x/) (`Python >= 3.12` stdlib, CI `3.12` + `3.15`) | Equipo local o CI | **Fuente única de verdad** de toda la lógica, esquemas y CLI unificado (`inspect`, `audit`, `blast-radius`, `gate`, `runbook`, `bootstrap`, `dr-verify`, `drift`, `version`). Prerrequisito obligatorio del adaptador MCP en Node. |
| **npmjs (`@sinfallas/mcp-ops-11x`)** | [`@sinfallas/mcp-ops-11x@1.1.0`](https://www.npmjs.com/package/@sinfallas/mcp-ops-11x) (`Node >= 22`) | Host local del agente IA / IDE | Adaptador MCP ligero en TypeScript (`8/8` herramientas congeladas: `7` RO/plan/gate + `1` scaffold local opt-in). Valida esquemas Zod y `OPS11X_WORKSPACE_ROOTS`, y delega cada llamada a `ops-11x` de PyPI mediante `engineBridge.ts` asíncrono. |
| **Docker Hub (`sinfallas/base-ops-11x`)** | [`sinfallas/base-ops-11x:1.1.0`](https://hub.docker.com/r/sinfallas/base-ops-11x) (`linux/amd64`, `sha256:c3e14331...`) | Cualquier host con Docker (`--network none`) | Caja autocontenida no-root (`UID 10001`) bajo Regla Cero con **15/15 herramientas verificadas por SHA-256** (14 binarios IaC/seguridad + CLI `ops-11x==1.1.0`, `0` CVEs Python, `0` secretos) sin instalar nada en el host. |
| **Launchpad PPA (`ppa:sinfallas/stuff`)** | `ops-11x-target-host` y `ops-11x-runner-host` (`1.1.0-1`, `noble`, `resolute`) | **Solo servidores Linux remotos** | Paquetes `.deb` firmados por rol de host para Ubuntu 24.04/26.04 LTS (más payloads Debian 12 en Git): endurece servidores destino (`Conflicts: gitlab-runner`, SSH forced-command) y runners CI dedicados (`0` `docker.sock`). |

!!! info "No Hace Falta Instalar las 4 Piezas en la Misma Máquina"
    - **Estación de trabajo / Agente IA:** Instala `ops-11x` desde PyPI (`uv tool install ops-11x`) para usar el CLI directamente y como prerrequisito de `npx -y @sinfallas/mcp-ops-11x --stdio`.
    - **CI air-gapped o auditorías sin tocar el host:** Ejecuta directamente `sinfallas/base-ops-11x:1.1.0` con Docker (`--network none`) — las 15 herramientas incluida `ops-11x` ya vienen preinstaladas.
    - **Servidores Linux remotos de producción y CI:** Instala los paquetes `.deb` del PPA `ppa:sinfallas/stuff` (`ops-11x-target-host` en destino y `ops-11x-runner-host` en runners — nunca en portátiles ni ambos en el mismo servidor).

!!! warning "Transparencia de Seguridad (`base-ops-11x:1.1.0` -> Hoja de Ruta `v1.1.1`)"
    `sinfallas/base-ops-11x:1.1.0` (`linux/amd64`, `sha256:c3e143310386beddc7fc923368b740a9dca31f93c7fca9b65788fd432ff9a3e8`) supera `15/15` sondas de binarios con **`0` CVEs Python** y **`0` secretos**, pero arrastra de forma transparente **`148` CVEs de Debian `13.8`** (heredados de `sinfallas/base-python-uv`) y **`171` CVEs en binarios Go**, rastreados para remediación en `v1.1.1` (`ROADMAP.md`). La publicación `linux/arm64` sigue pendiente de QEMU o builder nativo.

---

## Las 5 Leyes Constitucionales (Vetos Duros)

Cada blueprint, regla del motor, herramienta MCP y runbook impone estas 5 invariantes innegociables:

| # | Ley | Garantía |
| :-: | :--- | :--- |
| 1 | **`OPS-RULE-ZERO`** | Auditorías, linters, verificación de payloads y laboratorios corren en Docker efímero no-root serializado (`QA_MAX_CONCURRENT_CONTAINERS=1`, `--rm --restart=no --cap-drop=ALL --network none`). **NUNCA montar `/var/run/docker.sock`** en agentes o contenedores de build CI. |
| 2 | **`OPS-DEPLOY-GATE-01`** | Agentes IA y `@sinfallas/mcp-ops-11x` (`8/8` herramientas congeladas: 7 RO/plan/gate + 1 scaffold local opt-in) **NUNCA** ejecutan SSH vivo, `ansible-playbook`, `tofu apply` ni `docker compose up` remoto. Emiten veredictos y runbooks deterministas para ejecución humana (o GitLab `when: manual` -> Semaphore API / SSH forced-command). |
| 3 | **`OPS-BACKUP-BEFORE-MUTATE-01`** | Todo despliegue stateful falla cerrado en `evaluate_deploy_gate` sin política cifrada **Restic** + volcado lógico consistente (`pg_dump`/`mysqldump`) y digest `N-1` `@sha256:` distinto retenido para rollback (`< 15s`). Los planes destructivos bloquean sin override de respaldo verificado. |
| 4 | **`OPS-ZERO-CLEARTEXT-SECRETS-01`** | Cero `.env`, tokens API o llaves privadas en Git o logs. Los secretos declarativos usan **SOPS + age** (`ENC[AES256_GCM,...]`); las llaves de ejecución residen únicamente en Semaphore Vault o SSH forced-command. SARIF 2.1.0 aplica redacción `SEC-06`. |
| 5 | **`OPS-ZERO-EXPOSURE-01`** | Bases de datos (`PostgreSQL 17`, `KeyDB`, MySQL), registros OCI (`Zot`), observabilidad y gateways IA **NUNCA escuchan en `0.0.0.0`**. Los datastores viven en redes Docker `internal: true` detrás de `Traefik` endurecido (socket-proxy RO `POST=0` o file provider) o `Nginx` opcional con TLS 1.2+/1.3 + 6 cabeceras OSHP y firewall deny-by-default. **`LiteLLM Proxy` está permanentemente prohibido (`OPS-AI-001`).** |

---

## Subsistemas del Monorepo

- **`engine/`:** Python `>= 3.12` stdlib puro publicado como [`ops-11x@1.1.0`](https://pypi.org/project/ops-11x/) en PyPI (`dependencies = []`, CI `3.12` + `3.15`, `28` módulos, `32` reglas integradas, `CC <= 5`, `mypy --strict`, `>= 95%` ramas, mutación escalonada `mutmut` `10/27` PR + `27/27` nightly).
- **`mcp-server/`:** Adaptador TypeScript fino [`@sinfallas/mcp-ops-11x@1.1.0`](https://www.npmjs.com/package/@sinfallas/mcp-ops-11x) en npmjs (`Node >= 22`, `8/8` herramientas congeladas, `tools/list <= 5 KB`, `OPS11X_WORKSPACE_ROOTS`, `confirm_local_write`, `--test-coverage-branches=95`), delegando el 100% de las reglas a `ops-11x` de PyPI vía `engineBridge.ts` asíncrono.
- **`docker/base-ops-11x/`:** Imagen endurecida no-root [`sinfallas/base-ops-11x:1.1.0`](https://hub.docker.com/r/sinfallas/base-ops-11x) (`linux/amd64`, `UID 10001`, `--network none`, `15/15` herramientas verificadas con SHA-256 incluida la CLI `ops-11x==1.1.0`, `0` CVEs Python, `0` secretos; CVEs OS/Go y `linux/arm64` en `v1.1.1`).
- **`blueprints/`:** Ansible/Semaphore (`11` roles), Compose prod endurecido, `observability-lite` (`928 MiB`), GitLab CD (`7` plantillas), OpenTofu (`5` módulos + `3` políticas OPA), K8s Helm Capa 2 (`restricted`) + ArgoCD/Flux y Sovereign AI Gateway (`Ollama` + `Bifrost`).
- **`packaging/deb-payloads/`:** Payloads `.deb` verificados y publicados en vivo en [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) (`ops-11x-target-host` y `ops-11x-runner-host` para Ubuntu `24.04`/`26.04` LTS, más payloads Debian 12 en Git).

Siguiente: [Inicio Rápido y CLI](quickstart.md) · [Motor, Reglas y Esquemas](engine-and-rules.md) · [Empaquetado Launchpad `.deb`](packaging-launchpad.md) · [Herramientas MCP Ops-11X (8)](../mcp/ops-11x-tools.md).

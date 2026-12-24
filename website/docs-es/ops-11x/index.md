# Visión General de Ops-11X y sus 5 Leyes Constitucionales

- **Repositorio:** [`tecno-consultores/ops-11x`](https://github.com/tecno-consultores/ops-11x) · **Portal de Producto:** [ops-11x.tecnoconsultores.net/es/](https://ops-11x.tecnoconsultores.net/es/)
- **Artefactos Publicados:** PyPI [`ops-11x`](https://pypi.org/project/ops-11x/) · npmjs [`@sinfallas/mcp-ops-11x`](https://www.npmjs.com/package/@sinfallas/mcp-ops-11x) (Official MCP Registry [`io.github.tecno-consultores/mcp-ops-11x`](https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.tecno-consultores/mcp-ops-11x)) · Docker Hub [`sinfallas/base-ops-11x`](https://hub.docker.com/r/sinfallas/base-ops-11x) (`linux/amd64`) · Launchpad [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff)
- **Contratos Congelados:** `contracts/v1.1.0-freeze.json` (`v1.0.0` histórico intacto) · **Nivel:** `enterprise` · **Licencia:** MIT

---

## Infraestructura Soberana y Entrega Segura

**Ops-11X** es el producto hermano independiente de **QA-11X**: mientras `qa-11x` gobierna **qué** se entrega (verificación offline sin credenciales de producción), `ops-11x` gobierna **dónde y cómo** se aprovisiona, endurece, despliega, respalda, observa y revierte la infraestructura en GitLab autoalojado, Ubuntu LTS / Debian Stable, Proxmox VE, AWS y Azure. Opera 100% independiente o conectado a `qa-11x` únicamente por contratos congelados JSON/SARIF (`0` acoplamiento de código). Dentro de la sección **Ops-11X** también residen sus planos de flota, servidores MCP y CLIs hermanos: **[HostGrid (`GPL-3.0-only`)](../hostgrid/index.md)** (postura Linux Día 2, CVEs/EOL conscientes de distro y parcheo canario gobernado), **[Proxmox MCP (`28` tools)](../proxmox-mcp/index.md)**, **[MikroTik MCP (`29` tools)](../mikrotik-mcp/index.md)**, **[Nginx Proxy Manager MCP (`39` tools)](../nginx-proxy-manager-mcp/index.md)**, **[`mygit` CLI](../mygit/index.md)** (Git multi-forja eficiente en tokens) y **[`myapt` CLI](../myapt/index.md)** (aprovisionamiento APT paralelo sin dependencias).

---

## Cómo Encajan las 4 Piezas de Distribución (`PyPI` · `npmjs` · `Docker Hub` · `Launchpad PPA`)

`ops-11x` se distribuye en **4 capas complementarias** con separación estricta de responsabilidades y **cero duplicación de reglas**:

```text
  Agente IA / IDE                         Ingeniero Humano / Pipeline CI
        │ (stdio JSON-RPC)                             │ (CLI directo)
        ▼                                              ▼
┌─────────────────────────────────┐     ┌────────────────────────────────────────┐
│ @sinfallas/mcp-ops-11x          │────▶│ ops-11x (PyPI · Python >= 3.12)      │
│ (npmjs · Node >= 22 · TS fino)  │ vía │ Motor central de reglas y CLI unificado│
│ 8/8 tools · Zod + guardia rutas │bridge│ 0 deps externas · fuente única verdad │
│ 0 reglas duplicadas             │     └──────────────────┬─────────────────────┘
└─────────────────────────────────┘                        │ emite
                                                           ▼
                                            JSON <= 8 KB + SARIF 2.1.0 redactado (offline)
                                                           ▲
                                                           │ consume tfplan / SARIF / Squawk / DR
                                        ┌──────────────────┴─────────────────────┐
                                        │ sinfallas/base-ops-11x (Docker)        │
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
| **PyPI (`ops-11x`)** | [`ops-11x`](https://pypi.org/project/ops-11x/) (`Python >= 3.12` stdlib, CI `3.12` + `3.15`) | Equipo local o CI | **Fuente única de verdad** de toda la lógica (`33` reglas integradas incl. `OPS-IMG-SYNTHETIC-DIGEST`), esquemas y CLI unificado (`inspect`, `audit`, `blast-radius`, `gate`, `runbook`, `bootstrap`, `dr-verify`, `drift`, `version`). Prerrequisito obligatorio del adaptador MCP en Node. |
| **npmjs (`@sinfallas/mcp-ops-11x`)** | [`@sinfallas/mcp-ops-11x`](https://www.npmjs.com/package/@sinfallas/mcp-ops-11x) (`Node >= 22`, Official MCP Registry `io.github.tecno-consultores/mcp-ops-11x`) | Host local del agente IA / IDE | Adaptador MCP ligero en TypeScript (`8/8` herramientas congeladas: `7` RO/plan/gate + `1` scaffold local opt-in). Valida esquemas Zod y `OPS11X_WORKSPACE_ROOTS`, y delega cada llamada a `ops-11x` de PyPI mediante `engineBridge.ts` asíncrono. |
| **Docker Hub (`sinfallas/base-ops-11x`)** | [`sinfallas/base-ops-11x`](https://hub.docker.com/r/sinfallas/base-ops-11x) (`linux/amd64`, pinea vía `imagetools inspect`) | Cualquier host con Docker (`--network none`) | Caja autocontenida no-root (`UID 10001`) bajo Regla Cero con **15/15 herramientas verificadas por SHA-256** (11 pines SHA-256 fijos de binarios + CLI `ops-11x`, `17/17` sondas PASS) sin instalar nada en el host. |
| **Launchpad PPA (`ppa:sinfallas/stuff`)** | `ops-11x-target-host` y `ops-11x-runner-host` (`noble`, `resolute`) | **Solo servidores Linux remotos** | Paquetes `.deb` firmados por rol de host para Ubuntu 24.04/26.04 LTS (más payloads Debian 12 en Git): endurece servidores destino (`Conflicts: gitlab-runner`, SSH forced-command) y runners CI dedicados (`0` `docker.sock`). |

!!! info "No Hace Falta Instalar las 4 Piezas en la Misma Máquina"
    - **Estación de trabajo / Agente IA:** Instala `ops-11x` desde PyPI (`uv tool install ops-11x`) para usar el CLI directamente y como prerrequisito de `npx -y @sinfallas/mcp-ops-11x --stdio`.
    - **CI air-gapped o auditorías sin tocar el host:** Ejecuta directamente `sinfallas/base-ops-11x` con Docker (`--network none`) — las 15 herramientas incluida `ops-11x` ya vienen preinstaladas.
    - **Servidores Linux remotos de producción y CI:** Instala los paquetes `.deb` del PPA `ppa:sinfallas/stuff` (`ops-11x-target-host` en destino y `ops-11x-runner-host` en runners — nunca en portátiles ni ambos en el mismo servidor).

!!! warning "Transparencia de Seguridad (`base-ops-11x` y Hoja de Ruta Multi-Arch)"
    `sinfallas/base-ops-11x` (`linux/amd64`, resuelve el digest vigente con `docker buildx imagetools inspect sinfallas/base-ops-11x:latest`) sustituye las descargas TOFU de sumas por **11 pines SHA-256 fijos** de binarios y supera `17/17` sondas en runtime (`15/15` herramientas incl. `ops-11x` embebida), mientras que la publicación `linux/arm64` permanece pendiente de QEMU o builder ARM64 nativo.

---

## Guía Sencilla: Qué Hace Cada Pieza y Quién la Controla

Si **QA-11X** es el *inspector de fábrica que revisa que tu software esté bien construido* (el código), **Ops-11X** es el **jefe de seguridad y logística de tus servidores**: gobierna *dónde y cómo* ese software se despliega, protege, respalda y revierte en servidores Linux reales.

1. **`ops-11x` (PyPI) — El "cerebro" inspector de infraestructura:** Lee tus archivos de Docker Compose, GitLab CI, OpenTofu/Terraform, Kubernetes, migraciones SQL y respaldos, avisa si dejaste bases de datos expuestas o faltan backups, emite un semáforo **GO / NO-GO** y redacta guías paso a paso (runbooks).
2. **`@sinfallas/mcp-ops-11x` (npmjs) — El "enchufe" para tu agente IA:** Puente ligero que permite a Antigravity, VS Code o Claude Code consultar el motor `ops-11x` con seguridad. **Nunca** abre SSH vivo ni toca servidores reales — solo analiza y prepara planes.
3. **`sinfallas/base-ops-11x` (Docker Hub) — La "caja de herramientas portátil":** Contenedor Docker cerrado y sin internet con **15 herramientas de seguridad/IaC verificadas + `ops-11x`**, para auditar infraestructura sin instalar 15 programas en tu portátil.
4. **Paquetes `.deb` en Ubuntu (`ppa:sinfallas/stuff`) — Los "candados" para servidores reales:** Dos paquetes por rol exclusivos para **servidores Linux remotos** (nunca portátiles ni ambos en el mismo servidor):
   - `ops-11x-target-host`: endurece el **servidor de producción** donde corre tu app y bloquea instalar runners de pruebas ahí mismo.
   - `ops-11x-runner-host`: aísla un **servidor dedicado de CI/pruebas** con cero acceso a `docker.sock` ni a producción.
5. **`ops-11x-website` — El escaparate público:** Web informativa pública ([ops-11x.tecnoconsultores.net/es/](https://ops-11x.tecnoconsultores.net/es/)) — nadie tiene que instalarla localmente.

!!! info "Regla de Oro de Propiedad y Control"
    Igual que en QA-11X, **no hay ningún servicio externo ni una IA autónoma gobernando tus servidores**. Siempre decide e instala un humano según su necesidad, y ni los agentes IA ni las comprobaciones automáticas pueden ejecutar SSH vivo ni desplegar en producción sin aprobación humana explícita (`OPS-DEPLOY-GATE-01`).

| Pieza | ¿Quién la instala? | ¿Dónde se instala / vive? | ¿Quién la controla? |
| :--- | :--- | :--- | :--- |
| **`ops-11x`** *(PyPI · cerebro CLI)* | **Tú** (dev/DevOps) con `uv tool install ops-11x`. | En **tu propia PC** o en tu servidor de CI. | **Tú**, ejecutando comandos explícitos (`audit`, `gate`, `runbook`, `dr-verify`, `drift`). |
| **`@sinfallas/mcp-ops-11x`** *(npmjs · puente IA)* | **Tú**, añadiendo una entrada MCP en tu editor/IA (requiere `ops-11x` de PyPI). | En **tu propia PC**, dentro de tu cliente IA. | **Tú** (la IA solo audita y propone planes; SSH vivo y despliegues están prohibidos). |
| **`sinfallas/base-ops-11x`** *(Docker Hub · caja 15 tools)* | **Sin instalación en host** — Docker la descarga al invocarla. | En **cualquier PC o runner CI con Docker** (`--network none`). | **Tú** o tu pipeline de verificación al lanzar una auditoría. |
| **`ops-11x-target-host`** *(PPA Ubuntu `.deb`)* | **Administrador del servidor** (`apt install ops-11x-target-host`). | **Solo servidores Linux remotos de producción** (donde corren las apps). | **Administrador de sistemas** (el despliegue final exige aprobación manual o Semaphore). |
| **`ops-11x-runner-host`** *(PPA Ubuntu `.deb`)* | **Administrador del servidor** (`apt install ops-11x-runner-host`). | **Solo servidores dedicados de runners CI** (separados de producción). | **Administrador de sistemas** y GitLab CI (aislado de producción y sin `docker.sock`). |
| **`ops-11x-website`** *(web pública)* | **Nadie** (web informativa pública). | En internet (`ops-11x.tecnoconsultores.net/es/`). | Los **mantenedores de Ops-11X** (Tecno Consultores). |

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

- **`engine/`:** Python `>= 3.12` stdlib puro publicado como [`ops-11x`](https://pypi.org/project/ops-11x/) en PyPI (`dependencies = []`, CI `3.12` + `3.15`, `28` módulos, `33` reglas integradas incl. `OPS-IMG-SYNTHETIC-DIGEST`, `CC <= 5`, `mypy --strict`, `>= 95%` cobertura de ramas, `>= 80%` mutmut MSI, CALM validado).
- **`mcp-server/`:** Adaptador TypeScript fino [`@sinfallas/mcp-ops-11x`](https://www.npmjs.com/package/@sinfallas/mcp-ops-11x) en npmjs y Official MCP Registry (`io.github.tecno-consultores/mcp-ops-11x`, `Node >= 22`, `8/8` herramientas congeladas, `tools/list <= 5 KB`, `OPS11X_WORKSPACE_ROOTS`, `confirm_local_write`, `dr_receipt_path`, `>= 95%` cobertura de ramas), delegando el 100% de las reglas a `ops-11x` de PyPI vía `engineBridge.ts` asíncrono.
- **`docker/base-ops-11x/`:** Imagen endurecida no-root [`sinfallas/base-ops-11x`](https://hub.docker.com/r/sinfallas/base-ops-11x) (`linux/amd64`, `UID 10001`, `--network none`, `11` pines SHA-256 fijos de binarios, `15/15` herramientas verificadas incluida `ops-11x`, `17/17` sondas PASS; `linux/arm64` pendiente de builder).
- **`blueprints/`:** Ansible/Semaphore (`11` roles, cero digests sintéticos `@sha256:`), Compose prod endurecido (`5` healthchecks reales), `observability-lite` (`928 MiB`), GitLab CD (`7` plantillas), OpenTofu (`5` módulos + `3` políticas OPA), K8s Helm Capa 2 (`restricted`) + ArgoCD/Flux y Sovereign AI Gateway (`Ollama` + `Bifrost`).
- **`packaging/deb-payloads/` y `ops-11x-lab`:** Payloads `.deb` manuales verificados en [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) (`ops-11x-target-host` y `ops-11x-runner-host` para Ubuntu `24.04`/`26.04` LTS, BATS + `>= 95%` kcov) y laboratorio Ground-Truth independiente [`tecno-consultores/ops-11x-lab`](https://github.com/tecno-consultores/ops-11x-lab) (`6` escenarios).
- **`ops-11x-website` (Portal de Producto Unificado):** Sitio Vue 3 SSG bilingüe desplegado en Cloudflare Pages ([ops-11x.tecnoconsultores.net/es/](https://ops-11x.tecnoconsultores.net/es/), MIT) que prerrenderiza **`48` rutas EN/ES** (12 OPS-11X + 12 MikroTik MCP + 12 Proxmox MCP + 12 HostGrid) más endpoints `llms.txt` por producto, selector persistente `SuiteStrip` (incluyendo Nginx Proxy Manager MCP hacia `docs-11x`), tokens semánticos `data-product` WCAG 2.1/2.2 AA, CSP SHA-256 (`0` `'unsafe-inline'`) y certificación Rule Zero Enterprise (`>= 95 %` V8 + LHCI).

Siguiente: [Inicio Rápido y CLI](quickstart.md) · [Motor, Reglas y Esquemas](engine-and-rules.md) · [Empaquetado Launchpad `.deb`](packaging-launchpad.md) · [Herramientas MCP Ops-11X (8)](../mcp/ops-11x-tools.md) · [HostGrid Flotas Linux Día 2](../hostgrid/index.md) · [Proxmox MCP (28)](../proxmox-mcp/index.md) · [MikroTik MCP (29)](../mikrotik-mcp/index.md) · [Nginx Proxy Manager MCP (39)](../nginx-proxy-manager-mcp/index.md) · [`mygit` CLI](../mygit/index.md) · [`myapt` CLI](../myapt/index.md) · [Plano de Control `ops-11x-ecosystem`](../development/index.md).

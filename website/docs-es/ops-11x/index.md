# Visión General de Ops-11X y sus 5 Leyes Constitucionales

- **Repositorio:** [`tecno-consultores/ops-11x`](https://github.com/tecno-consultores/ops-11x) · **Portal de Producto:** [ops-11x.tecnoconsultores.net/es/](https://ops-11x.tecnoconsultores.net/es/)
- **Artefactos Publicados:** PyPI [`ops-11x`](https://pypi.org/project/ops-11x/) · npmjs [`@sinfallas/mcp-ops-11x`](https://www.npmjs.com/package/@sinfallas/mcp-ops-11x) (Official MCP Registry [`io.github.tecno-consultores/mcp-ops-11x`](https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.tecno-consultores/mcp-ops-11x)) · Docker Hub [`sinfallas/base-ops-11x`](https://hub.docker.com/r/sinfallas/base-ops-11x) (`linux/amd64`) · Launchpad [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff)
- **Contratos Congelados:** `contracts/v2.1.0-freeze.json` (encadenado aditivamente a los históricos intactos byte-a-byte `contracts/v2.0.0-freeze.json`, `v1.1.0` y `v1.0.0`) · **Nivel:** `enterprise` · **Licencia:** MIT

---

## Infraestructura Soberana y Stack Híbrido Simplificado (Ola 3)

**Ops-11X** es el producto hermano independiente de **QA-11X**: mientras `qa-11x` gobierna **qué** se entrega (verificación offline sin credenciales de producción), `ops-11x` gobierna **dónde y cómo** se aprovisiona, endurece, despliega, respalda, verifica y revierte la infraestructura en **Proxmox VE**, **AWS**, **Azure**, **Ubuntu LTS / Debian Stable**, **GitLab CI** y **GitHub Actions**. Opera 100% independiente o conectado a `qa-11x` únicamente por contratos congelados JSON/SARIF (`0` acoplamiento de código).

Con la **Ola 3 (Stack Híbrido Simplificado)**, `ops-11x` elimina capas redundantes de gestión de configuración (**Ansible** y **Semaphore**) y proveedores IaC no oficiales (**`bpg/proxmox`**) para que tanto operadores humanos como agentes IA puedan ejecutar despliegues repetibles en infraestructura de clientes con el mínimo de piezas móviles:

| Etapa | Herramienta Canónica | Alcance y Compuerta |
| :--- | :--- | :--- |
| **1. Pre-flight del Repo** | [`mygit`](../mygit/index.md) + `qa-11x` + `ops-11x audit` | Verificación offline en Docker Regla Cero de Dockerfiles, Compose, secretos y puertos. |
| **2. Aprovisionamiento en Tierra** | [`@sinfallas/mcp-proxmox-rest`](../proxmox-mcp/index.md) (`29` tools) | API REST oficial `/api2/json` (`PVEAPIToken`, Safe Mode v2) con plantillas/imágenes oficiales Ubuntu 26.04; LXCs Docker nacen apagados (`start: false`) para activar `Nesting + keyctl`; verifica cobertura PBS. |
| **3. Aprovisionamiento en Nube** | **OpenTofu** *(solo providers oficiales)* | Infraestructura AWS y Azure + `cloud-init` DEB822 nativo (`myapt`, cero `software-properties-common`). |
| **4. Endurecimiento Linux** | [`myapt`](../myapt/index.md) + `midocker` + `ops-11x-{target,runner}-host` | Paquetes `.deb` firmados en `ppa:sinfallas/stuff` (hardening CIS SSH/sysctl, Docker endurecido, `ops-11x-deploy-gate`, `ops-11x-host-init` (`init-app`) idempotente). Reemplaza Ansible, Semaphore, `precicd` y `cicd`. |
| **5. CI/CD y Despliegue** | `ops-11x` GitLab CI (`standalone`/`include`) y **GitHub Actions** | Builds inmutables `@sha256:` + compuerta manual de producción → SSH `ForceCommand` (`ops-11x-deploy-gate`). Detrás de NAT: 1 LXC Runner Hub por LAN (HTTPS `443` saliente, cero puertos entrantes) o fallback contenedorizado en host único. |
| **6. Proxy, DNS y Red** | [`mcp-nginx-proxy-manager`](../nginx-proxy-manager-mcp/index.md) (`39`) + [`mcp-mikrotik-rest`](../mikrotik-mcp/index.md) (`29`) + Cloudflare | Proxy inverso, validación TLS Let's Encrypt, NAT/WireGuard Safe Mode 60s y DNS. |
| **7. Post-Deploy y Día 2** | `ops-11x verify-deploy` + PBS + **[`HostGrid`](../hostgrid/index.md)** (`GPL-3.0-only`) | Smoke-test automático de solo lectura y resumen Markdown de cierre; Día 2 (CVEs offline, drift y parcheo gobernado) operado por `HostGrid`. |

!!! note "Deprecación de paquetes legacy"
    `precicd` (`inicio -i instalar`) y `cicd` (`deploy`/`rundeploy`) quedan deprecados para despliegues nuevos y son reemplazados por `myapt` + `midocker` + `ops-11x-target-host` + `ops-11x-runner-host`.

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
│ 9/9 tools · Zod + guardia rutas │bridge│ 0 deps externas · fuente única verdad │
│ 0 reglas duplicadas · 0 SSH     │     └──────────────────┬─────────────────────┘
└─────────────────────────────────┘                        │ emite
                                                           ▼
                                            JSON <= 8 KB + SARIF 2.1.0 redactado (offline)
                                                           ▲
                                                           │ consume tfplan / SARIF / Squawk / DR
                                        ┌──────────────────┴─────────────────────┐
                                        │ sinfallas/base-ops-11x (Docker)        │
                                        │ UID 10001 · --network none · 13 tools  │
                                        │ tofu, tflint, sops, age, conftest,     │
                                        │ trivy, restic, zstd, cosign, squawk,   │
                                        │ gitleaks, greenmask + ops-11x (0 Ans.) │
                                        └────────────────────────────────────────┘

  Solo Servidores Linux Remotos ──▶ Launchpad PPA ppa:sinfallas/stuff (Ubuntu 24.04/26.04 LTS · DEB822)
                                    • myapt + midocker (Docker Engine + plugins oficiales)
                                    • ops-11x-target-host (prod destino · CIS + init-app · Conflicts: gitlab-runner)
                                    • ops-11x-runner-host (1-LXC Dual-Forge LAN Runner Hub · 0 docker.sock)
```

| Pieza / Registro | Versión / Pin Publicado | Dónde Corre | Responsabilidad y Relación |
| :--- | :--- | :--- | :--- |
| **PyPI (`ops-11x`)** | [`ops-11x`](https://pypi.org/project/ops-11x/) (`Python >= 3.12` stdlib, CI `3.12` + `3.15`) | Equipo local o CI | **Fuente única de verdad** de toda la lógica (`38` reglas integradas incl. `OPS-GH-001..004`, `OPS-IMG-DOCKERFILE` y `OPS-IMG-SYNTHETIC-DIGEST`), esquemas (`schema_version: "2.0"` estricto + `ops-verify-deploy.schema.json`) y CLI unificado (`inspect`, `audit`, `blast-radius`, `gate`, `runbook`, `bootstrap`, `dr-verify`, `drift`, `verify-deploy`, `version`). Prerrequisito obligatorio del adaptador MCP en Node. |
| **npmjs (`@sinfallas/mcp-ops-11x`)** | [`@sinfallas/mcp-ops-11x`](https://www.npmjs.com/package/@sinfallas/mcp-ops-11x) (`Node >= 22`, Official MCP Registry `io.github.tecno-consultores/mcp-ops-11x`) | Host local del agente IA / IDE | Adaptador MCP ligero en TypeScript (`9/9` herramientas congeladas: `8` RO/plan/gate/verify + `1` scaffold local opt-in). Valida esquemas Zod y `OPS11X_WORKSPACE_ROOTS`, y delega cada llamada a `ops-11x` de PyPI mediante `engineBridge.ts` asíncrono (cero SSH, cero `tofu apply` vivo). |
| **Docker Hub (`sinfallas/base-ops-11x`)** | [`sinfallas/base-ops-11x`](https://hub.docker.com/r/sinfallas/base-ops-11x) (`linux/amd64`, pinea vía `imagetools inspect`) | Cualquier host con Docker (`--network none`) | Caja adelgazada no-root (`UID 10001`) bajo Regla Cero con **13 herramientas verificadas** (12 binarios estáticos con SHA-256 fijo + CLI `ops-11x`; cero `ansible-core`/`ansible-lint`) sin instalar nada en el host. |
| **Launchpad PPA (`ppa:sinfallas/stuff`)** | `myapt`, `midocker`, `ops-11x-target-host` y `ops-11x-runner-host` (`noble`, `resolute`) | **Solo servidores Linux remotos** | Paquetes `.deb` firmados para Ubuntu 24.04/26.04 LTS (bootstrap DEB822 nativo, cero `software-properties-common`): endurece servidores destino (`Conflicts: gitlab-runner`, CIS SSH/sysctl, `init-app`, SSH `ForceCommand`, timer Restic opcional) y LAN Runner Hubs Dual-Forge (GitLab + GitHub Actions, `0` `docker.sock`). |

!!! info "No Hace Falta Instalar las 4 Piezas en la Misma Máquina"
    - **Estación de trabajo / Agente IA:** Instala `ops-11x` desde PyPI (`uv tool install ops-11x`) para usar el CLI directamente y como prerrequisito de `npx -y @sinfallas/mcp-ops-11x --stdio`.
    - **CI air-gapped o auditorías sin tocar el host:** Ejecuta directamente `sinfallas/base-ops-11x` con Docker (`--network none`) — las 13 herramientas adelgazadas incluida `ops-11x` ya vienen preinstaladas.
    - **Servidores Linux remotos de producción y CI:** Configura `ppa:sinfallas/stuff` vía DEB822 nativo + `myapt` e instala `midocker` + `ops-11x-target-host` en servidores destino o `midocker` + `ops-11x-runner-host` en el LAN Runner Hub (nunca en portátiles ni ambos paquetes de rol en el mismo servidor).

!!! warning "Transparencia de Seguridad (`base-ops-11x` y Hoja de Ruta Multi-Arch)"
    `sinfallas/base-ops-11x` (`linux/amd64`, resuelve el digest vigente con `docker buildx imagetools inspect sinfallas/base-ops-11x:latest`) sustituye las descargas TOFU de sumas por pines SHA-256 fijos de binarios y elimina el bloat del venv de Ansible (`13` binarios verificados, cero `ansible-core`/`ansible-lint`), mientras que la publicación `linux/arm64` permanece pendiente de QEMU o builder ARM64 nativo.

---

## Guía Sencilla: Qué Hace Cada Pieza y Quién la Controla

Si **QA-11X** es el *inspector de fábrica que revisa que tu software esté bien construido* (el código), **Ops-11X** es el **jefe de seguridad y logística de tus servidores**: gobierna *dónde y cómo* ese software se despliega, protege, respalda, verifica y revierte en servidores Linux reales.

1. **`ops-11x` (PyPI) — El "cerebro" inspector de infraestructura:** Lee tus archivos de Docker Compose, GitLab CI, GitHub Actions, OpenTofu (AWS/Azure), Kubernetes, migraciones SQL y respaldos, avisa si dejaste bases de datos expuestas o faltan backups, emite un semáforo **GO / NO-GO**, verifica el despliegue en vivo (`verify-deploy`) y redacta guías paso a paso (runbooks).
2. **`@sinfallas/mcp-ops-11x` (npmjs) — El "enchufe" para tu agente IA:** Puente ligero (`9` tools) que permite a Antigravity, VS Code o Claude Code consultar el motor `ops-11x` con seguridad. **Nunca** abre SSH vivo, ejecuta `tofu apply` ni muta servidores reales.
3. **`sinfallas/base-ops-11x` (Docker Hub) — La "caja de herramientas portátil":** Contenedor Docker cerrado y sin internet con **13 herramientas de seguridad/IaC verificadas + `ops-11x`** (sin Ansible), para auditar infraestructura sin instalar 13 programas en tu portátil.
4. **Paquetes `.deb` en Ubuntu (`ppa:sinfallas/stuff`) — Los "candados" para servidores reales:** Paquetes nativos firmados que reemplazan a Ansible/Semaphore en **servidores Linux remotos** (nunca portátiles ni ambos paquetes de rol en el mismo servidor):
   - `myapt` + `midocker`: bootstrap PPA DEB822 nativo y Docker Engine endurecido + plugins oficiales.
   - `ops-11x-target-host`: endurece el **servidor de producción** donde corre tu app (CIS SSH/sysctl, `ops-11x-deploy-gate`, `ops-11x-host-init`, timer Restic opcional) y bloquea instalar `gitlab-runner` en él.
   - `ops-11x-runner-host`: configura un **1-LXC Dual-Forge LAN Runner Hub** dedicado (GitLab Runner + GitHub Actions self-hosted runner, solo HTTPS `443` saliente, cero `docker.sock`).
5. **`ops-11x-website` — El escaparate público:** Web informativa pública ([ops-11x.tecnoconsultores.net/es/](https://ops-11x.tecnoconsultores.net/es/)) — nadie tiene que instalarla localmente.

!!! info "Regla de Oro de Propiedad y Control"
    Igual que en QA-11X, **no hay ningún servicio externo ni una IA autónoma gobernando tus servidores**. Siempre decide e instala un humano según su necesidad, y ni los agentes IA ni las comprobaciones automáticas pueden ejecutar SSH vivo ni desplegar en producción sin aprobación humana explícita (`OPS-DEPLOY-GATE-01`).

| Pieza | ¿Quién la instala? | ¿Dónde se instala / vive? | ¿Quién la controla? |
| :--- | :--- | :--- | :--- |
| **`ops-11x`** *(PyPI · cerebro CLI)* | **Tú** (dev/DevOps) con `uv tool install ops-11x`. | En **tu propia PC** o en tu servidor de CI. | **Tú**, ejecutando comandos explícitos (`audit`, `gate`, `runbook`, `dr-verify`, `drift`, `verify-deploy`). |
| **`@sinfallas/mcp-ops-11x`** *(npmjs · puente IA)* | **Tú**, añadiendo una entrada MCP en tu editor/IA (requiere `ops-11x` de PyPI). | En **tu propia PC**, dentro de tu cliente IA. | **Tú** (la IA solo audita, propone planes y verifica en solo lectura; SSH vivo y despliegues están prohibidos). |
| **`sinfallas/base-ops-11x`** *(Docker Hub · caja 13 tools)* | **Sin instalación en host** — Docker la descarga al invocarla. | En **cualquier PC o runner CI con Docker** (`--network none`). | **Tú** o tu pipeline de verificación al lanzar una auditoría. |
| **`ops-11x-target-host`** *(PPA Ubuntu `.deb`)* | **Administrador del servidor** (`sudo myapt install midocker ops-11x-target-host`). | **Solo servidores Linux remotos de producción** (donde corren las apps). | **Administrador de sistemas** (el despliegue final corre solo por compuertas CI manuales → `ops-11x-deploy-gate`). |
| **`ops-11x-runner-host`** *(PPA Ubuntu `.deb`)* | **Administrador del servidor** (`sudo myapt install midocker ops-11x-runner-host`). | **Solo 1-LXC LAN Runner Hub dedicado** (separado de producción). | **Administrador de sistemas** y GitLab/GitHub Actions (solo HTTPS `443` saliente, sin `docker.sock`). |
| **`ops-11x-website`** *(web pública)* | **Nadie** (web informativa pública). | En internet (`ops-11x.tecnoconsultores.net/es/`). | Los **mantenedores de Ops-11X** (Tecno Consultores). |

---

## Las 5 Leyes Constitucionales (Vetos Duros)

Cada blueprint, regla del motor, herramienta MCP y runbook impone estas 5 invariantes innegociables:

| # | Ley | Garantía |
| :-: | :--- | :--- |
| 1 | **`OPS-RULE-ZERO`** | Auditorías, linters, verificación de payloads y laboratorios corren en Docker efímero no-root serializado (`QA_MAX_CONCURRENT_CONTAINERS=1`, `--rm --restart=no --cap-drop=ALL --network none`). **NUNCA montar `/var/run/docker.sock`** en agentes o contenedores de build CI. |
| 2 | **`OPS-DEPLOY-GATE-01`** | Agentes IA y `@sinfallas/mcp-ops-11x` (`9/9` herramientas congeladas: 8 RO/plan/gate/verify + 1 scaffold local opt-in) **NUNCA** ejecutan SSH vivo, `tofu apply` ni `docker compose up` remoto. Emiten veredictos, verificaciones post-deploy y runbooks deterministas para ejecución humana (o GitLab `when: manual` / aprobación de Environment en GitHub Actions → SSH `ForceCommand` `ops-11x-deploy-gate`). |
| 3 | **`OPS-BACKUP-BEFORE-MUTATE-01`** | Todo despliegue stateful falla cerrado en `evaluate_deploy_gate` sin política cifrada **Restic** + volcado lógico consistente (`pg_dump`/`mysqldump`) o cobertura **PBS** y digest `N-1` `@sha256:` distinto retenido para rollback (`< 15s`). Los planes destructivos bloquean sin override de respaldo verificado. |
| 4 | **`OPS-ZERO-CLEARTEXT-SECRETS-01`** | Cero `.env`, tokens API o llaves privadas en Git o logs. Los secretos declarativos usan **SOPS + age** (`ENC[AES256_GCM,...]`); las llaves SSH de despliegue residen estrictamente en secretos CI/Environment protegidos apuntando a SSH `ForceCommand` (`ops-11x-deploy-gate`) y archivos env `0600` locales en el host. SARIF 2.1.0 aplica redacción `SEC-06`. |
| 5 | **`OPS-ZERO-EXPOSURE-01`** | Bases de datos (`PostgreSQL 17`, `KeyDB`, MySQL), registros OCI (`Zot`), observabilidad y gateways IA **NUNCA escuchan en `0.0.0.0`**. Los datastores viven en redes Docker `internal: true` (`ops11x_data_internal`) detrás de `Traefik` / `Nginx Proxy Manager` endurecidos con TLS 1.2+/1.3 + 6 cabeceras OSHP y firewall deny-by-default. **`LiteLLM Proxy` está permanentemente prohibido (`OPS-AI-001`).** |

---

## Subsistemas del Monorepo

- **`engine/`:** Python `>= 3.12` stdlib puro publicado como [`ops-11x`](https://pypi.org/project/ops-11x/) en PyPI (`dependencies = []`, CI `3.12` + `3.15`, `33` reglas integradas incl. `OPS-IMG-SYNTHETIC-DIGEST`, verificador post-deploy de solo lectura `verify-deploy`, `CC <= 5`, `mypy --strict`, `>= 95%` cobertura de ramas, `>= 80%` mutmut MSI, CALM validado).
- **`mcp-server/`:** Adaptador TypeScript fino [`@sinfallas/mcp-ops-11x`](https://www.npmjs.com/package/@sinfallas/mcp-ops-11x) en npmjs y Official MCP Registry (`io.github.tecno-consultores/mcp-ops-11x`, `Node >= 22`, `9/9` herramientas congeladas incl. `verify_live_deployment`, `tools/list <= 5 KB`, `OPS11X_WORKSPACE_ROOTS`, `confirm_local_write`, `dr_receipt_path`, `>= 95%` cobertura de ramas), delegando el 100% de las reglas a `ops-11x` de PyPI vía `engineBridge.ts` asíncrono.
- **`docker/base-ops-11x/`:** Imagen adelgazada no-root [`sinfallas/base-ops-11x`](https://hub.docker.com/r/sinfallas/base-ops-11x) (`linux/amd64`, `UID 10001`, `--network none`, pines SHA-256 fijos de binarios, `13` binarios verificados incluida `ops-11x`, cero Ansible; `linux/arm64` pendiente de builder).
- **`blueprints/`:** Compose prod endurecido (`5` healthchecks reales), `observability-lite` (`928 MiB`), GitLab CD (`--ci-mode standalone|include`), **GitHub Actions CD (`blueprints/github-cd-workflows/`)**, **OpenTofu** solo nube (AWS + Azure con `cloud-init` DEB822 `myapt` + `3` políticas OPA), K8s Helm Capa 2 (`restricted`) + ArgoCD/Flux y Sovereign AI Gateway (`Ollama` + `Bifrost`). *(Se eliminaron los legados `ansible-semaphore/` y `opentofu/modules/proxmox/` en Ola 3.)*
- **`packaging/deb-payloads/` y `ops-11x-lab`:** Payloads `.deb` manuales verificados en [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) (`ops-11x-target-host` y `ops-11x-runner-host` para Ubuntu `24.04`/`26.04` LTS, BATS + `>= 95%` kcov) y laboratorio Ground-Truth independiente [`tecno-consultores/ops-11x-lab`](https://github.com/tecno-consultores/ops-11x-lab) (`7` escenarios).
- **`ops-11x-website` (Portal de Producto Unificado):** Sitio Vue 3 SSG bilingüe desplegado en Cloudflare Pages ([ops-11x.tecnoconsultores.net/es/](https://ops-11x.tecnoconsultores.net/es/), MIT) que prerrenderiza **`48` rutas EN/ES** (12 OPS-11X + 12 MikroTik MCP + 12 Proxmox MCP + 12 HostGrid) más endpoints `llms.txt` por producto, selector persistente `SuiteStrip` (incluyendo Nginx Proxy Manager MCP hacia `docs-11x`), tokens semánticos `data-product` WCAG 2.1/2.2 AA, CSP SHA-256 (`0` `'unsafe-inline'`) y certificación Rule Zero Enterprise (`>= 95 %` V8 + LHCI).

Siguiente: [Inicio Rápido y CLI](quickstart.md) · [Motor, Reglas y Esquemas](engine-and-rules.md) · [Empaquetado Launchpad `.deb`](packaging-launchpad.md) · [Herramientas MCP Ops-11X (9)](../mcp/ops-11x-tools.md) · [HostGrid Flotas Linux Día 2](../hostgrid/index.md) · [Proxmox MCP (29)](../proxmox-mcp/index.md) · [MikroTik MCP (29)](../mikrotik-mcp/index.md) · [Nginx Proxy Manager MCP (39)](../nginx-proxy-manager-mcp/index.md) · [Docker Hub MCP (36)](../dockerhub-mcp/index.md) · [`mygit` CLI](../mygit/index.md) · [`myapt` CLI](../myapt/index.md) · [Plano de Control `ops-11x-ecosystem`](../development/index.md).

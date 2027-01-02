# Mapa del Ecosistema e Instalación Fácil (Humanos y Agentes IA)

Esta guía explica **cómo se interconectan los 5 pilares de la Familia 11X de Tecno Consultores**, **qué herramienta usar para cada tarea** y **cómo instalar únicamente lo que necesitas** en tu estación de trabajo, runner CI o servidor Linux remoto — tanto para ingenieros humanos como para agentes IA.

---

## 1. Mapa Completo de Interconexión del Ecosistema

Cada proyecto funciona **100% de forma independiente**, o se integra limpiamente mediante **contratos desacoplados** (artefactos JSON/SARIF congelados, APIs HTTPS REST solo lectura y CLIs con `--json` compacto), con **cero credenciales compartidas en runtime**, **cero SSH desde agentes IA** y **cero montajes de `docker.sock`**:

```text
                       ┌───────────────────────────────────────────────┐
                       │    Ingeniero Humano / Agente IA (IDE / CLI)   │
                       │  (Antigravity · Claude Code · Cursor · Codex) │
                       └───────┬──────────┬──────────┬──────────┬──────┘
                               │          │          │          │
       ┌───────────────────────┘          │          │          └──────────────────────────┐
       ▼                                  ▼          ▼                                     ▼
┌──────────────┐                  ┌──────────────┐ ┌───────────────────────────┐   ┌───────────────┐
│  mygit CLI   │                  │   QA-11X     │ │         Ops-11X           │   │  MCPs Flota   │
│  (PyPI/PPA)  │                  │  (Rule Zero) │ │      (5 Leyes Const.)     │   │  (0 SSH)      │
│              │                  │              │ │                           │   │               │
│ • Git/forjas │                  │ • 20 tools   │ │ • 9 tools MCP congeladas  │   │ • Proxmox MCP │
│ • Worktrees  │                  │   MCP        │ │   (@sinfallas/mcp-ops-11x)│   │   (30 tools)  │
│ • Releases   │                  │ • 15 skills  │ │ • CLI ops-11x (PyPI)      │   │ • MikroTik MCP│
│ • --json     │                  │ • 16 stacks  │ │ • Docker base-ops-11x     │   │   (30 tools)  │
└──────┬───────┘                  │ • 48 reglas  │ │ • Hosts Launchpad .deb    │   └───────┬───────┘
       │                          └──────┬───────┘ └─────────────┬─────────────┘           │
       │ Commit local /                  │                       │                         │
       │ push manual                     │ pr_verdict_           │ ops_deploy_verdict      │ SARIF 2.1.0 +
       ▼                                 │ attestation.json      │ + SARIF 2.1.0           │ Bundles de
  GitHub / GitLab /                      │ + fleet.lock.json     │                         │ Federación (0600)
  Forgejo / Launchpad                    │ (.sha256/.hmac/       │                         │
                                         │  .cosign.bundle)      │                         │
                                         ├───────────────────────┘                         │
                                         ▼                                                 ▼
                         ┌───────────────────────────────┐        ┌─────────────────────────────────┐
                         │   Gobernanza y Cumplimiento   │        │  Ejecutores Pesados / Planos    │
                         │ • qa-11x-hub (PG17 RLS+WORM)  │        │ • ops-11x-target/runner-host    │
                         │ • qa-11x-compliance-bundle    │        │   (myapt + midocker .deb)       │
                         │   (NIST OSCAL 1.1.3 / SLSA)   │        │ • HostGrid (flota Linux Día 2)  │
                         │ • qa-11x-ui (estudio SEP-1865)│        │ • RoSGrid (flota MikroTik)      │
                         └───────────────────────────────┘        └─────────────────────────────────┘
```

### Qué Fluye Entre Proyectos (y Qué Nunca Se Comparte)

| Puente de Integración | Contrato / Transporte Intercambiado | Frontera Dura de Seguridad |
| :--- | :--- | :--- |
| **`mygit` ↔ Forjas Git** | SSH (`BatchMode=yes`), HTTPS REST, `--json` compacto | `MYGIT_READ_ONLY=1` en subagentes de solo lectura; `mygit up`/`push` exige autorización humana explícita (`QA-GIT-GATE-01`). |
| **`myapt` ↔ `HostGrid`** | DEB822 `Signed-By: /etc/apt/keyrings/myapt-*.asc` + marcador `/etc/hostgrid/agent.json` | Cero código compartido (`MIT` ↔ `GPL-3.0-only`); `MYAPT_READ_ONLY=1`; `upgrade`/`remove`/`autoremove`/`fix`/`hold`/`unhold` bloqueados (`exit 6`) en nodos enrolados en HostGrid (`OPS-DEPLOY-GATE-01`). |
| **`QA-11X` → `Ops-11X`** | `pr_verdict_attestation.json` + `dist/fleet.lock.json` (`.sha256` / `.hmac` / `.cosign.bundle`) | Verificado offline por `ops-11x gate` (Cosign *fail-closed*, `OPS11X_REQUIRE_HMAC=true` por defecto, `--dr-receipt` criptográfico obligatorio); cero credenciales prod dentro de `QA-11X`. |
| **`Ops-11X` → `QA-11X`** | `*.sarif` (`2.1.0`) redactado (`SEC-06`) + `ops_deploy_verdict.json` | Ingerido por `qa-11x-hub`, `qa-11x-ui` y `qa-11x-compliance-bundle` sin subir código fuente. |
| **`Proxmox MCP` → `PVE` / `PBS` / `Hub`** | HTTPS REST (`/api2/json`, `proxmox_provision_guest` + chequeos PBS), SARIF local `0600` + Bundle [HostGrid](../hostgrid/index.md) | Cero SSH; solo lectura por defecto (`PROXMOX_ALLOW_WRITES=false`); Safe Mode v2 (`PlanStore`); reemplaza `bpg/proxmox` con plantillas/imágenes oficiales Ubuntu 26.04. |
| **`HostGrid` ↔ `Proxmox` / `Hub`** | Agentes pull TLS 1.3/mTLS, `hostgrid-mcp` (`10` tools, RBAC), SARIF 2.1.0 local + Bundle de Federación v1 | `GPL-3.0-only` independiente; agente solo lectura por defecto; `propose_patch_plan` nunca aplica sin Dry-Run + Maker-Checker + Step-Up MFA + `--allow-mutation`. |
| **`MikroTik MCP` → `RoSGrid` / `Hub`** | HTTPS REST (`/rest/*`, RouterOS `>= 7.13`), SARIF local `0600` + Bundle RoSGrid | Cero SSH; solo lectura por defecto (`--read-only`); Safe Mode 60s doble bloqueo (`1..10` ops con rollback LIFO); `24` menús destructivos bloqueados. |
| **`Nginx Proxy Manager MCP` → `Hub`** | HTTP/HTTPS REST (`/api`, NPM `v2.11–v2.17+`), SARIF 2.1.0 local `0600` + `.sha256` | Cero SSH; solo lectura por defecto (`sre-ro` `25`, `NPM_ALLOW_WRITES=false`); guardrails `S1`–`S8` (`S7` autocuenta inalterable); planes HMAC Safe Mode Híbrido (`TTL <= 300s`). |
| **`Docker Hub MCP` → `Ops-11X` / `Hub`** | HTTPS `:443` REST (Hub API v2 + OCI Registry v2/v1.1), `hub_verify_ops11x_digest` (`OPS-IMG-SYNTHETIC-DIGEST` + `OPS-BACKUP-BEFORE-MUTATE-01`), SARIF 2.1.0 local `0600` + `.sha256` | Cero `/var/run/docker.sock`, cero SSH; solo lectura por defecto (`sre-ro` `20`, `DOCKERHUB_ALLOW_WRITES=false`); guardrails `D1`–`D8` (`D7` auto-token no anulable); Safe Mode Híbrido HMAC-SHA256 (`TTL <= 300s`). |

---

## 2. Matriz de Decisión Rápida: ¿Qué Herramienta Usar?

Usa esta tabla de enrutamiento (tanto para ingenieros como para agentes IA):

| Si necesitas... | Usa este proyecto | Punto de Entrada Principal |
| :--- | :--- | :--- |
| Consultar estado/diffs/historial Git, gestionar worktrees paralelos, espejar forjas o crear releases SemVer | **[`mygit CLI`](../mygit/index.md)** | `mygit context --json` · `mygit diff-summary --json` · `mygit wt` · `mygit release` |
| Aprovisionar paquetes Debian/Ubuntu/Proxmox LXC y gestionar PPAs DEB822 y repos HTTPS firmados sin ruido de `dpkg` | **[`myapt CLI`](../myapt/index.md)** | `myapt context --json` · `myapt install --update --clean --quiet-ok --json` · `myapt ppa add` |
| Ejecutar lint, tipado, tests (`>= 95%`), SAST/STIG (`48` reglas), blast radius AST, CALM o certificar antes de commit | **[`QA-11X`](../qa-11x/index.md)** | `@sinfallas/mcp-qa-11x` (`20` tools, `15` skills) · `make qa-ci` |
| Auditar IaC (Compose/GitLab/GitHub Actions/OpenTofu solo nube/K8s/AI Gateway), evaluar deploy gate, blast radius Squawk DDL, simulacro DR, drift Anti-SSRF o post-deploy `verify-deploy` | **[`Ops-11X`](../ops-11x/index.md)** | CLI `ops-11x` (PyPI) · `@sinfallas/mcp-ops-11x` (`9` tools) · `sinfallas/base-ops-11x` |
| Aprovisionar huéspedes LXC/QEMU (`proxmox_provision_guest`), exportar blueprints (`proxmox_export_guest_blueprint`), diagnosticar flotas Proxmox VE 8/9, PBS 3/4 y PDM 1.0 GA RO (`:8443`), Ceph/ZFS, `30` reglas CIS, CVEs, migración VMware→Proxmox o consultar docs oficiales de la API PVE/PBS | **[`Proxmox MCP`](../proxmox-mcp/index.md)** | `@sinfallas/mcp-proxmox-rest` (`30` tools, `5` perfiles) |
| Diagnosticar flotas MikroTik RouterOS v7.13+, BGP/OSPF, upgrades L2/PoE y oleadas de mantenimiento, `group_by` guiado, `36` reglas CIS, CVEs NVD o aplicar cambios Safe Mode 60s | **[`MikroTik MCP`](../mikrotik-mcp/index.md)** | `@sinfallas/mcp-mikrotik-rest` (`30` tools, `5` perfiles) |
| Endurecer hosts destino Ubuntu 24.04/26.04 LTS o servidores dedicados de runners GitLab CI | **[`PPA Launchpad Ops-11X`](../ops-11x/packaging-launchpad.md)** | `ppa:sinfallas/stuff` (`ops-11x-target-host` / `ops-11x-runner-host`) |
| Auditar postura Día 2 en flotas Linux (offline/air-gapped/legacy), rastrear CVEs/EOL distro-aware o aplicar parcheo canario Maker-Checker | **[`HostGrid`](../hostgrid/index.md)** | `sinfallas/hostgrid-{server,web,relay}` (`GPL-3.0-only`) · `hostgrid-mcp` (`10` tools) |
| Auditar o gobernar flotas de proxy inverso Nginx Proxy Manager (`v2.11–v2.17+`), certificados TLS Let's Encrypt, `21` reglas `NPM-SEC`, auditoría batch de flota o drift firmado | **[`Nginx Proxy Manager MCP`](../nginx-proxy-manager-mcp/index.md)** | `@sinfallas/mcp-nginx-proxy-manager` (`40` tools, `4` perfiles, `sre-ro` por defecto) |
| Gobernar repositorios Docker Hub, manifiestos OCI multi-arch, diffs SBOM, digests `OPS-IMG-SYNTHETIC-DIGEST` + rollback `N-1`, poda segura de tags (`D1`–`D8`) o postura `HUB-SEC-001..016` | **[`Docker Hub MCP`](../dockerhub-mcp/index.md)** | `@sinfallas/mcp-dockerhub-rest` (`37` tools, `4` perfiles, `sre-ro` por defecto, `0` `docker.sock`) |
| Inspeccionar compuertas QA, grafo AST, forense de sesiones y SARIF visualmente en tu IDE (`SEP-1865`, RO) | **[`QA-11X UI`](../qa-11x/repos/qa-11x-ui.md)** | `@sinfallas/qa-11x-ui` (`1` tool modelo + `5` solo-app) |
| Consolidar postura QA/seguridad/cumplimiento multi-repo en un panel autoalojado | **[`QA-11X Hub`](../qa-11x/repos/qa-11x-hub.md)** | `docker compose -f docker-compose.prod.yml up -d` (`sinfallas/qa-11x-hub-{api,web}`) |

---

## 3. Recetas de Instalación Fácil por Perfil (Instala Solo lo que Necesitas)

**No** hace falta instalar todos los paquetes en la misma máquina. Elige el perfil correspondiente a tu estación o servidor:

### Resumen de Prerrequisitos

| Componente | Prerrequisito en Host | Dónde se Instala |
| :--- | :--- | :--- |
| `mygit` | Python `>= 3.11` + `git` (o `.deb` desde PPA Ubuntu) | Estación de desarrollo / agente IA |
| `myapt` | Debian/Ubuntu/Proxmox LXC con Python `>= 3.11` + `apt` (solo `.deb` en PPA `ppa:sinfallas/stuff`) | Servidores Debian/Ubuntu y contenedores Proxmox LXC |
| `@sinfallas/mcp-qa-11x` | Node.js `>= 24.0.0` + **Docker Engine** activo | Estación de desarrollo / agente IA |
| `@sinfallas/qa-11x-ui` | Node.js `>= 24.0.0` (no requiere Docker; solo lectura) | Estación de desarrollo / agente IA |
| `ops-11x` + `@sinfallas/mcp-ops-11x` | Python `>= 3.12` (PyPI) + Node.js `>= 22.0.0` | Estación de desarrollo / DevSecOps |
| `@sinfallas/mcp-proxmox-rest` | Node.js `>= 20.19.0` (o Docker Compose local) | Estación SRE / agente IA o host NOC |
| `@sinfallas/mcp-mikrotik-rest` | Node.js `>= 20.19.0` (o Dockerfile local) | Estación NOC / SecOps / agente IA |
| `ops-11x-target-host` / `runner-host` | Ubuntu 24.04 (`noble`) o 26.04 (`resolute`) | **Solo servidores Linux remotos** (nunca portátiles) |
| `HostGrid` (`GPL-3.0-only`) *(flota Linux Día 2 opcional)* | Docker Engine + Compose v2 (control plane) · binario Go `1.27` sin dependencias o POSIX `sh` (hosts Linux monitoreados) | Servidor de control plane + flota Linux remota |
| `@sinfallas/mcp-nginx-proxy-manager` (MIT) *(Flota Perimetral Nginx Proxy Manager opcional)* | Node.js `>= 20.19.0` (o Docker local / Streamable HTTP) | Estación SRE / agente IA o host NOC |
| `@sinfallas/mcp-dockerhub-rest` (MIT) *(Gobierno de Docker Hub y Registro OCI opcional)* | Node.js `>= 20.19.0` (sin Docker Engine ni `docker.sock`) | Estación SRE / DevSecOps / agente IA |

=== "Perfil A — Desarrollador + Agente IA"

    Ideal para desarrollo diario con Git eficiente en tokens y QA-11X bajo Regla Cero:

    ```bash
    # 1. Instalar CLI mygit (PyPI vía uv, o PPA DEB822 nativo ppa:sinfallas/stuff + sudo myapt install mygit)
    uv tool install mygit-cli

    # 2. Instalar servidor MCP QA-11X + 15 skills globales en los IDEs detectados (una sola vez por máquina)
    npx -y @sinfallas/mcp-qa-11x@latest mcp-config --client auto --install --toolset auto
    npx -y @sinfallas/mcp-qa-11x@latest install-skill

    # 3. Verificar estado
    mygit doctor --json
    npx -y @sinfallas/mcp-qa-11x@latest doctor
    ```

    Luego, dentro de cada repositorio de proyecto (onboarding Thin-Repo único):

    ```bash
    npx -y @sinfallas/mcp-qa-11x@latest quickstart
    ```

=== "Perfil B — DevSecOps (QA-11X + Ops-11X)"

    Añade auditorías de infraestructura soberana, deploy gates, verificación DR y generación de runbooks al Perfil A:

    ```bash
    # 1. Instalar motor Python stdlib Ops-11X (prerrequisito obligatorio del MCP de Ops)
    uv tool install ops-11x

    # 2. Verificar CLI y caja Docker offline adelgazada (13 herramientas IaC/seguridad verificadas por SHA-256, cero Ansible, sin instalar nada en el host)
    ops-11x version --json
    docker run --rm --network none --cap-drop=ALL sinfallas/base-ops-11x:latest \
      -c 'tofu version && sops --version && gitleaks version && ops-11x version --json'
    ```

    Añade `@sinfallas/mcp-ops-11x` al `mcp_config.json` de tu IDE (ver Sección 4).

=== "Perfil C — SRE / NOC (Proxmox + MikroTik)"

    Diagnóstico de flotas cero-SSH en modo solo lectura para Proxmox VE/PBS y MikroTik RouterOS v7:

    ```bash
    # 1. Crear inventarios de flota 0600 (credenciales separadas: los secretos viven solo en variables de entorno)
    mkdir -p -m 700 ~/.config/mcp-proxmox-rest ~/.config/mcp-mikrotik-rest
    npx -y @sinfallas/mcp-proxmox-rest init-inventory --output ~/.config/mcp-proxmox-rest/proxmox.yaml
    npx -y @sinfallas/mcp-mikrotik-rest init-inventory --output ~/.config/mcp-mikrotik-rest/routers.yaml

    # 2. Instalar skills SRE y NOC empaquetadas (< 20 KB)
    npx -y @sinfallas/mcp-proxmox-rest install-skill --dir ~/.gemini/skills/mcp-proxmox-rest
    npx -y @sinfallas/mcp-mikrotik-rest install-skill --target auto

    # 3. Verificar conectividad, huellas TLS TOFU y permisos antes de abrir el IDE
    npx -y @sinfallas/mcp-proxmox-rest doctor --live
    npx -y @sinfallas/mcp-mikrotik-rest doctor
    ```

=== "Perfil D — Servidores Linux Remotos (DEB822 + PPA)"

    Instalar **únicamente en servidores remotos Ubuntu 24.04/26.04 LTS** usando DEB822 nativo + `myapt` (cero `software-properties-common`, cero Ansible; nunca en portátiles ni ambos roles en el mismo servidor):

    ```bash
    # Bootstrap Día 0 DEB822 (huella OpenPGP v4 fijada)
    sudo install -d -m 0755 /etc/apt/keyrings
    curl -fsSL "https://keyserver.ubuntu.com/pks/lookup?op=get&search=0x6CBDF4AC1D98F36A67068B77AF4A89A7FBBEBFF2" \
      | sudo tee /etc/apt/keyrings/sinfallas-stuff.asc >/dev/null
    printf 'Types: deb\nURIs: https://ppa.launchpadcontent.net/sinfallas/stuff/ubuntu\nSuites: %s\nComponents: main\nSigned-By: /etc/apt/keyrings/sinfallas-stuff.asc\n' \
      "$(. /etc/os-release && printf '%s' "${VERSION_CODENAME}")" \
      | sudo tee /etc/apt/sources.list.d/sinfallas-stuff.sources >/dev/null
    sudo apt-get update && sudo apt-get install -y myapt

    # SOLO en servidores destino de producción (CIS + init-app + deploy-gate; Conflicts: gitlab-runner)
    sudo myapt install midocker ops-11x-target-host

    # SOLO en 1-LXC Dual-Forge LAN Runner Hub dedicado (GitLab + GitHub Actions, cero docker.sock)
    sudo myapt install midocker ops-11x-runner-host

    # CLIs de plataforma opcionales en nodos de operación/cumplimiento y LXCs
    sudo myapt install qa-11x-fleet-sync qa-11x-compliance-bundle mygit
    ```

---

## 4. `mcp_config.json` Unificado (Valores Seguros Solo Lectura)

Incluye únicamente los bloques que necesites en la configuración MCP de tu IDE (`~/.gemini/config/mcp_config.json`, `~/.cursor/mcp.json`, `~/.claude.json`, `.mcp.json`, `~/.codeium/windsurf/mcp_config.json`, o `.vscode/mcp.json` en VS Code usando la clave `"servers"`; para Codex TOML, Gemini CLI, OpenCode, Cline/Roo Code, Zed o instalaciones locales offline con `node` directo, consulta la página de cada servidor):

```json
{
  "mcpServers": {
    "qa-11x": {
      "command": "npx",
      "args": ["-y", "@sinfallas/mcp-qa-11x@latest", "--toolset", "auto"]
    },
    "ops-11x": {
      "command": "npx",
      "args": ["-y", "@sinfallas/mcp-ops-11x@latest", "--stdio"],
      "env": {
        "OPS11X_WORKSPACE_ROOTS": "/ruta/a/client-ops"
      }
    },
    "proxmox-rest": {
      "command": "npx",
      "args": ["-y", "@sinfallas/mcp-proxmox-rest@latest", "serve", "--stdio"],
      "env": {
        "PROXMOX_INVENTORY_FILE": "$HOME/.config/mcp-proxmox-rest/proxmox.yaml",
        "PROXMOX_TOOLSET_PROFILE": "sre-ro",
        "PROXMOX_ALLOW_WRITES": "false"
      }
    },
    "mikrotik-rest": {
      "command": "npx",
      "args": ["-y", "@sinfallas/mcp-mikrotik-rest@latest", "serve", "--read-only"],
      "env": {
        "MIKROTIK_INVENTORY_FILE": "~/.config/mcp-mikrotik-rest/routers.yaml",
        "MIKROTIK_TOOLSET_PROFILE": "noc-l1"
      }
    },
    "qa-11x-ui": {
      "command": "npx",
      "args": ["-y", "@sinfallas/qa-11x-ui@latest", "--stdio"],
      "env": {
        "QA11X_WORKSPACE_ROOTS": "/ruta/a/workspaces"
      }
    },
    "hostgrid-mcp": {
      "command": "docker",
      "args": [
        "compose",
        "-f",
        "/ruta/a/HostGrid/deploy/docker-compose.yml",
        "exec",
        "-i",
        "-T",
        "server",
        "python3",
        "-m",
        "app.mcp",
        "--stdio"
      ],
      "env": {
        "HOSTGRID_MCP_TOKEN": "<jwt-viewer-u-operator>"
      }
    },
    "nginx-proxy-manager": {
      "command": "npx",
      "args": ["-y", "@sinfallas/mcp-nginx-proxy-manager@latest", "serve", "--stdio"],
      "env": {
        "NPM_INVENTORY_FILE": "$HOME/.config/mcp-nginx-proxy-manager/npm-fleet.yaml",
        "NPM_TOOLSET_PROFILE": "sre-ro",
        "NPM_ALLOW_WRITES": "false"
      }
    },
    "dockerhub-rest": {
      "command": "npx",
      "args": ["-y", "@sinfallas/mcp-dockerhub-rest@latest", "serve", "--stdio"],
      "env": {
        "DOCKERHUB_INVENTORY_FILE": "$HOME/.config/mcp-dockerhub-rest/accounts.yaml",
        "DOCKERHUB_PROFILE": "sre-ro",
        "DOCKERHUB_ALLOW_WRITES": "false"
      }
    }
  }
}
```

!!! tip "Mantén el Contexto Ligero (`QA-AI-TOKEN-ECON-01`)"
    Usa `--toolset auto` en `qa-11x`, `sre-ro` en `proxmox-rest`, `nginx-proxy-manager` y `dockerhub-rest`, y `noc-l1` / `secops-audit` en `mikrotik-rest` para exponer solo las herramientas relevantes a tu tarea activa en lugar de cargar las `177` a la vez. Para `hostgrid-mcp` (`GPL-3.0-only`), prefiere un JWT `viewer` por defecto (o conéctate por HTTPS a `POST /api/v1/mcp`; consulta [Seguridad y MCP de HostGrid](../hostgrid/security-and-mcp.md)).

!!! info "Instalación Local Offline con `node` Directo y Plugins Nativos"
    Para arranque offline instantáneo (sin la sobrecarga de caché de `npx`), instala los paquetes en un prefijo aislado (ej. `npm --prefix "$HOME/.local/lib/qa-11x-ui" install --no-save @sinfallas/qa-11x-ui`) y apunta `"command": "node"` directamente a `dist/server/index.js`. Consulta [Instalación y Configuración Multi-Agente de `qa-11x-ui`](../qa-11x/repos/qa-11x-ui.md#metodos-de-instalacion-elige-uno) para ver ejemplos completos en Antigravity (plugin nativo), VS Code, Claude Code/Desktop, Cursor, Windsurf, Codex CLI, Gemini CLI, OpenCode, Cline/Roo Code y Zed.

---

## 5. Arranque de Sesión para Agentes IA (Protocolo sin Suposiciones)

Cuando un agente IA abra cualquier espacio de trabajo de este ecosistema, debe seguir esta secuencia exacta en 4 pasos:

1. **Descubrimiento Económico:** Leer primero `AGENTS.md` (`<= 8 KB`) y `llms.txt` (`<= 4 KB`). Para referencias entre proyectos, consultar [`https://docs-11x.tecnoconsultores.net/llms.txt`](https://docs-11x.tecnoconsultores.net/llms.txt) antes de abrir páginas completas.
2. **Detectar Herramientas Disponibles:**
   - Git: ejecutar `mygit context --recent 5 --with-diff-stat --json` (exportar `MYGIT_READ_ONLY=1` en subagentes de solo lectura).
   - QA de código: invocar `inspect_project_config` y anunciar `[QA-11X | Tier: <tier> | Path: <DOCS_ONLY|MICRO_CHANGE|FULL_11X>]`.
   - Infra / Flota: delegar exclusivamente al MCP dueño del dominio (`ops-11x`, `proxmox-rest`, `mikrotik-rest`, `nginx-proxy-manager` o `hostgrid-mcp`) — nunca abrir SSH ni ejecutar `docker run` en paralelo desde subagentes.
3. **Verificar Antes de Mutar:** Consultar `inspect_ast_blast_radius` antes de editar código; ejecutar `dry_run=true` / herramientas `plan_*` antes de cualquier cambio de infraestructura o flota.
4. **Respetar las Compuertas de Cierre Humano:**
   - **Código (`QA-GIT-GATE-01`):** Certificar en Docker Rule Zero serializado (`QA_MAX_CONCURRENT_CONTAINERS=1`), limpiar cachés L1, crear un Conventional Commit local y **detenerse** (nunca ejecutar `mygit up`/`push` ni despliegues sin autorización explícita).
   - **Infraestructura (`OPS-DEPLOY-GATE-01` y Safe Mode):** Emitir veredictos firmados, runbooks o propuestas Safe Mode de un solo uso; nunca eludir los doble/triple bloqueos.

---

## 6. Laboratorios Ground-Truth Hermanos Publicados (`85` Escenarios Offline en `8` Labs)

Junto a [`qa-11x-lab`](../qa-11x/repos/qa-11x-lab.md), el ecosistema publica **8 laboratorios Ground-Truth independientes bajo Regla Cero** (paridad 1:1 con `qa-11x-lab`: `--network none --read-only --cap-drop=ALL`, montaje `:ro` del repo auditado, cero `/var/run/docker.sock`, Dual-UX `--json <= 2 KB`, cero ANSI y Zero-Footprint):

| Repositorio de Laboratorio | Destino Upstream Verificado | Escenarios (`run-lab.sh --json all`) |
| :--- | :--- | :---: |
| [`tecno-consultores/mcp-proxmox-lab`](https://github.com/tecno-consultores/mcp-proxmox-lab) | `mcp-proxmox-rest` | **`9/9` PASS** |
| [`tecno-consultores/mcp-mikrotik-lab`](https://github.com/tecno-consultores/mcp-mikrotik-lab) | `mcp-mikrotik-rest` | **`8/8` PASS** |
| [`tecno-consultores/mcp-nginx-proxy-manager-lab`](https://github.com/tecno-consultores/mcp-nginx-proxy-manager-lab) | `mcp-nginx-proxy-manager` | **`6/6` PASS** |
| [`tecno-consultores/mcp-dockerhub-lab`](https://github.com/tecno-consultores/mcp-dockerhub-lab) | `mcp-dockerhub-rest` | **`7/7` PASS** |
| [`tecno-consultores/ops-11x-lab`](https://github.com/tecno-consultores/ops-11x-lab) | `ops-11x` | **`8/8` PASS** |
| [`tecno-consultores/hostgrid-lab`](https://github.com/tecno-consultores/hostgrid-lab) | `HostGrid` | **`7/7` PASS** |
| [`sinfallas/mygit-lab`](https://github.com/sinfallas/mygit-lab) | `mygit` | **`6/6` PASS** |
| [`tecno-consultores/myapt-lab`](https://github.com/tecno-consultores/myapt-lab) | `myapt` | **`QA-LAB-11X-STD` (Grupos `A–F`)** |

Siguiente: [9 Satélites QA-11X (Guía Sencilla y Quién los Controla)](../qa-11x/repos/qa-11x-ecosystem.md) · [Piezas de Ops-11X y Quién las Controla](../ops-11x/index.md) · [HostGrid Flotas Linux Día 2](../hostgrid/index.md) · [Docker Hub MCP (37)](../dockerhub-mcp/index.md) · [Nginx Proxy Manager MCP (40)](../nginx-proxy-manager-mcp/index.md) · [Arquitectura Desacoplada QA↔Ops](index.md) · [Contratos Congelados](contracts.md) · [Catálogo MCP (`177` Herramientas)](../mcp/index.md) · [Playbook para Agentes IA](../mcp/agent-playbook.md).

# Desarrollo, Planos de Control y Gobernanza Multi-Repo

Esta sección de **Desarrollo** está separada deliberadamente de la documentación de uso para usuarios finales (**QA-11X** y **Ops-11X**, incluyendo HostGrid, MCPs de Flota, `mygit` y `myapt`). Utiliza estas guías para contribuir código, ejecutar los laboratorios offline de verificación, coordinar olas multi-repositorio, publicar releases soberanos o mantener `docs-11x`.

!!! info "Documentación de Uso vs. Documentación de Desarrollo"
    - **¿Operas o integras una herramienta 11X?** Comienza en [Mapa del Ecosistema e Instalación Fácil](../integration/ecosystem-map-and-setup.md) o en la sección del producto correspondiente.
    - **¿Desarrollas, pruebas, auditas o publicas repositorios de la Familia 11X?** Quédate en esta sección de **Desarrollo**:
        1. [Planos de Control y Gobernanza Multi-Repo](index.md) *(esta página)*
        2. [Ciclo de Desarrollo, SDD/EARS y Soberanía Git](workflow-and-sdd.md)
        3. [Laboratorios Ground-Truth, Trimodales y en Vivo](laboratories.md)
        4. [Compuertas Pre-Release y Publicación Soberana](releases-and-publishing.md)
        5. [Mantenimiento de `docs-11x` y Política Evergreen](docs-11x-maintenance.md)

---

## 1. Dos Planos de Control Globales (Cero Código de Runtime)

La Familia 11X coordina la evolución multi-repositorio mediante **dos repositorios dedicados exclusivamente a gobernanza y documentación** — uno para la suite QA-11X y otro para la familia Ops-11X de infraestructura soberana y herramientas:

| Plano de Control | Alcance | Repositorios Gestionados | Guardias Permanentes | Artefactos Clave |
| :--- | :--- | :---: | :---: | :--- |
| **[`tecno-consultores/qa-11x-ecosystem`](https://github.com/tecno-consultores/qa-11x-ecosystem)** (`MIT`) | Motor de verificación QA-11X, satélites, benchmarks, cumplimiento y UI | **`10` repos** | `R1–R6` (`11` contratos compartidos) | `ROADMAP.{md,es.md}`, `CONTRACTS.{md,es.md}`, `CHANGELOG.{md,es.md}`, specs EARS cross-repo, `AGENTS.md`, `tests/lab/` |
| **[`tecno-consultores/ops-11x-ecosystem`](https://github.com/tecno-consultores/ops-11x-ecosystem)** (`MIT`) | Motor Ops-11X, HostGrid, MCPs standalone de flota, `mygit`, `myapt`, `8` labs Ground-Truth y portal | **`17` repos** (`15` `tecno-consultores/*` + `2` `sinfallas/*` gobernados) | `G1–G5` + `LIC-ISO` (`scripts/pre_release_guard.py`, `7` contratos compartidos) | `ROADMAP.{md,es.md}`, `CONTRACTS.{md,es.md}`, `CHANGELOG.{md,es.md}`, `architecture/ops-11x-ecosystem.calm.json` (`8/8/5`), E2E encadenado de federación offline, specs EARS cross-repo, `AGENTS.md`, `tests/lab/` |

### Vetos Estrictos Anti-Bloat de los Planos de Control

- **Cero código de producto en runtime:** Los motores, adaptadores MCP, interfaces y arneses viven exclusivamente en sus repositorios propietarios.
- **Cero manuales de usuario final ni páginas de marketing:** La documentación técnica profunda vive centralizada en `tecno-consultores/docs-11x`; los portales de producto viven en `qa-11x-website` y `ops-11x-website`.
- **Cero duplicación de listas de tareas por repositorio:** Los planos de control solo rastrean olas acíclicas, dependencias entre repositorios, contratos congelados e hitos de suite; los checklists granulares permanecen en el `ROADMAP.{md,es.md}` de cada repositorio.
- **Integración en Workspace Multi-Root:** Mantén `qa-11x-ecosystem` y/o `ops-11x-ecosystem` adjuntos en tu workspace multi-root del IDE para que cada sesión nueva de agente IA cargue automáticamente su `AGENTS.md`, `ROADMAP.md` y `CONTRACTS.md`.

---

## 2. Inventario Oficial de los 17 Repositorios de `ops-11x-ecosystem`

Complementando el [inventario de `10` repositorios de `qa-11x-ecosystem`](../qa-11x/repos/qa-11x-ecosystem.md), `ops-11x-ecosystem` gobierna los siguientes `17` repositorios activos en tres zonas de licencia SPDX aisladas:

| Rol | Repositorio | Licencia (SPDX) | Canal(es) de Distribución |
| :--- | :--- | :---: | :--- |
| **Plano de Control** | [`tecno-consultores/ops-11x-ecosystem`](https://github.com/tecno-consultores/ops-11x-ecosystem) | `MIT` | Git (gobernanza `DOCS_ONLY`, `scripts/pre_release_guard.py`, E2E encadenado de federación) |
| **Motor Núcleo** | [`tecno-consultores/ops-11x`](https://github.com/tecno-consultores/ops-11x) | `MIT` | PyPI (`ops-11x`), npmjs (`@sinfallas/mcp-ops-11x`) + MCP Registry, Docker Hub multi-arch (`sinfallas/base-ops-11x`), Launchpad PPA |
| **Control Plane Día 2** | [`tecno-consultores/HostGrid`](https://github.com/tecno-consultores/HostGrid) | **`GPL-3.0-only`** | GitHub Releases (binarios Go estáticos, SBOM CycloneDX 1.5, `SHA256SUMS`), Launchpad PPA `.deb` (`ppa:sinfallas/stuff`: `hostgrid-agent`, `hostgrid-relay`), Docker Hub multi-arch (`sinfallas/hostgrid-{server,web,relay}`) |
| **MCP Hipervisor** | [`tecno-consultores/mcp-proxmox-rest`](https://github.com/tecno-consultores/mcp-proxmox-rest) | `MIT` | npmjs (`@sinfallas/mcp-proxmox-rest`) + Official MCP Registry (`30` tools) |
| **MCP Red** | [`tecno-consultores/mcp-mikrotik-rest`](https://github.com/tecno-consultores/mcp-mikrotik-rest) | `MIT` | npmjs (`@sinfallas/mcp-mikrotik-rest`) + Official MCP Registry (`30` tools) |
| **MCP Proxy Perimetral** | [`tecno-consultores/mcp-nginx-proxy-manager`](https://github.com/tecno-consultores/mcp-nginx-proxy-manager) | `MIT` | npmjs (`@sinfallas/mcp-nginx-proxy-manager`) + Official MCP Registry (`40` tools) |
| **MCP Registro Contenedores** | [`tecno-consultores/mcp-dockerhub-rest`](https://github.com/tecno-consultores/mcp-dockerhub-rest) | `MIT` | npmjs (`@sinfallas/mcp-dockerhub-rest`) + Official MCP Registry (`37` tools) |
| **Par GitOps** | [`sinfallas/mygit`](https://github.com/sinfallas/mygit) | **`GPL-2.0-only`** | PyPI (`mygit-cli`), GitHub Releases, Launchpad PPA (`ppa:sinfallas/stuff`) |
| **CLI APT Paralela** | [`tecno-consultores/myapt`](https://github.com/tecno-consultores/myapt) | `MIT` | Solo `.deb` en Launchpad PPA (`ppa:sinfallas/stuff`, `Architecture: all`, Guardia `G5`) |
| **Laboratorio Ground-Truth** | [`tecno-consultores/ops-11x-lab`](https://github.com/tecno-consultores/ops-11x-lab) | `MIT` | Clon Git local + Docker Regla Cero (`8` escenarios) |
| **Laboratorio Ground-Truth** | [`tecno-consultores/hostgrid-lab`](https://github.com/tecno-consultores/hostgrid-lab) | **`GPL-3.0-only`** | Clon Git local + Docker Regla Cero (`7` escenarios) |
| **Laboratorio Ground-Truth** | [`tecno-consultores/mcp-proxmox-lab`](https://github.com/tecno-consultores/mcp-proxmox-lab) | `MIT` | Clon Git local + Docker Regla Cero (`9` escenarios offline + `live` opt-in) |
| **Laboratorio Ground-Truth** | [`tecno-consultores/mcp-mikrotik-lab`](https://github.com/tecno-consultores/mcp-mikrotik-lab) | `MIT` | Clon Git local + Docker Regla Cero (`8` escenarios) |
| **Laboratorio Ground-Truth** | [`tecno-consultores/mcp-nginx-proxy-manager-lab`](https://github.com/tecno-consultores/mcp-nginx-proxy-manager-lab) | `MIT` | Clon Git local + Docker Regla Cero (`6` escenarios, `QA-LAB-11X-STD`) |
| **Laboratorio Ground-Truth** | [`tecno-consultores/mcp-dockerhub-lab`](https://github.com/tecno-consultores/mcp-dockerhub-lab) | `MIT` | Clon Git local + Docker Regla Cero (`7` escenarios, `QA-LAB-11X-STD`) |
| **Laboratorio Ground-Truth** | [`sinfallas/mygit-lab`](https://github.com/sinfallas/mygit-lab) | **`GPL-2.0-only`** | Clon Git local + Docker Regla Cero (`6` escenarios) |
| **Laboratorio Ground-Truth** | [`tecno-consultores/myapt-lab`](https://github.com/tecno-consultores/myapt-lab) | `MIT` | Clon Git local + Docker Regla Cero (`QA-LAB-11X-STD`, Grupos `A–F`) |
| **Portal Público** | [`tecno-consultores/ops-11x-website`](https://github.com/tecno-consultores/ops-11x-website) | `MIT` | Cloudflare Pages (`https://ops-11x.tecnoconsultores.net/`) |

*(Los `8/8` laboratorios Ground-Truth Ops/CLI pasan offline a lo largo de `85/85` escenarios verificados.)*

---

## 3. Aislamiento de Licencias y Ejecución Acíclica por Olas

### Aislamiento Estricto de Licencias SPDX (`MIT` ↔ `GPL-3.0-only` ↔ `GPL-2.0-only`)

- **Zona `MIT`:** Los `10` repositorios `QA-11X`, `docs-11x`, `ops-11x-ecosystem`, `ops-11x`, `ops-11x-lab`, `ops-11x-website`, `mcp-dockerhub-rest`, `mcp-dockerhub-lab`, `mcp-proxmox-rest`, `mcp-proxmox-lab`, `mcp-mikrotik-rest`, `mcp-mikrotik-lab`, `mcp-nginx-proxy-manager`, `mcp-nginx-proxy-manager-lab`, `myapt` y `myapt-lab`.
- **Zona `GPL-3.0-only`:** `HostGrid` y `hostgrid-lab`. Intercambia datos con repositorios `MIT` estrictamente mediante artefactos locales `0600` JSON/SARIF (Proxmox Federation Bundle v1 y SARIF 2.1.0 redactado `SEC-06`) — **cero librerías compartidas o código copiado**.
- **Zona `GPL-2.0-only`:** `mygit` y `mygit-lab`. Se invoca estrictamente como binario CLI externo (`mygit --json`) — **cero importaciones de código Python entre zonas de licencia**.

### Disciplina de Olas Acíclicas

Nunca inicies un hito consumidor aguas abajo antes de que el contrato de su productor aguas arriba supere su compuerta de salida y pase a estado **Congelado (`Frozen`)** en el `CONTRACTS.md` del plano de control propietario:

```text
Productor Wave N (contrato + pruebas offline + Ground-Truth Lab PASS)
  -> Congelar esquema/contrato en CONTRACTS.md
  -> Consumidor(es) Wave N+1 implementan contra contrato congelado
  -> Verificación E2E inter-repositorio (cero credenciales vivas, cero acoplamiento runtime)
  -> Graduar la ola completada desde ROADMAP.md hacia CHANGELOG.md
```

---

## 4. Vetos de Ingeniería No Negociables

Cada repositorio de ambos ecosistemas aplica seis invariantes de forma fail-closed:

1. **Regla Cero y Cero `docker.sock`:** Cada build, linter, suite de pruebas y laboratorio corre dentro de contenedores Docker efímeros no-root pineados por `@sha256:<DIGEST>` y serializados `1` contenedor a la vez (`QA_MAX_CONCURRENT_CONTAINERS=1`, `--rm --restart=no --cap-drop=ALL --network none` offline).
2. **Soberanía Local (`QA-GIT-GATE-01`):** Agentes IA y scripts se detienen siempre en un `git commit` local certificado; GitHub Actions es solo verificación (`permissions: contents: read`); los pushes, publicaciones en registros, subidas `.deb` a Launchpad y despliegues en Cloudflare requieren ejecución humana explícita.
3. **Cero Mutación Viva Autónoma (`OPS-DEPLOY-GATE-01`):** Ni los agentes de código ni los servidores MCP ejecutan despliegues SSH en vivo, `tofu apply`, parcheos no aprobados ni escrituras remotas destructivas sin compuertas humanas Safe Mode / Maker-Checker.
4. **Cero Secretos en Texto Claro (`SEC-06` / `SEC-10`):** Cero secretos en Git, logs, exportaciones SARIF o docs públicos; los archivos locales `.env*` exigen `chmod 0600` y se enmascaran con `/dev/null` dentro de contenedores.
5. **Dual-UX y Economía de Tokens IA (`QA-CLI-DUAL-UX-01` / `QA-AI-TOKEN-ECON-01`):** Todo CLI y arnés de laboratorio expone `--help` + `--json` minificado sin ANSI (`PASS <= 2 KB`, `FAIL <= 8 KB`), `llms.txt <= 4 KB` en raíz y `AGENTS.md <= 8 KB`.
6. **Paridad Bilingüe 1:1 y Documentación de Escritor Único:** La documentación humana de los repositorios mantiene paridad EN (`*.md`) + ES (`*.es.md`); las actualizaciones al portal central ingresan a `docs-11x` estrictamente mediante su flujo de escritor único ([Mantenimiento de `docs-11x`](docs-11x-maintenance.md)).

Siguiente: [Ciclo de Desarrollo, SDD/EARS y Soberanía Git](workflow-and-sdd.md) · [Laboratorios Ground-Truth, Trimodales y en Vivo](laboratories.md).

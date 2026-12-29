# `qa-11x-ecosystem` — Plano de Control Global

- **Repositorio:** [`tecno-consultores/qa-11x-ecosystem`](https://github.com/tecno-consultores/qa-11x-ecosystem)
- **Nivel y Política:** `enterprise` · Plano de control del ecosistema · Living Roadmap · Licencia MIT

---

## Propósito y Arquitectura

`qa-11x-ecosystem` es el plano global de coordinación sin código para el **ecosistema QA-11X de 10 repositorios** más su puente desacoplado hacia [`ops-11x`](../../ops-11x/index.md). Aloja la gobernanza global (`ROADMAP.{md,es.md}`, `CONTRACTS.{md,es.md}`, `CHANGELOG.{md,es.md}`), planes EARS transversales, `AGENTS.md` (`<= 8 KB`) y `llms.txt` (`<= 4 KB`), sin duplicar código ni listas de tareas locales.

## Inventario de 10 Repositorios

| # | Repositorio | Rol | Distribución |
| :-: | :--- | :--- | :--- |
| 1 | `qa-11x-ecosystem` | Plano de control global y registro de contratos | Git (plano de control + lab 4 escenarios) |
| 2 | [`qa-11x`](qa-11x.md) *(local: `qa-testing-blueprints`)* | Motor central (`@sinfallas/mcp-qa-11x`, `14` capas, `16` stacks, `347` artefactos, `15` skills, `48` reglas estáticas) | npmjs + MCP Registry |
| 3 | [`qa-11x-website`](qa-11x-website.md) | Portal de producto y observatorio (`ADR-002`) | Cloudflare Pages |
| 4 | [`qa-11x-lab`](qa-11x-lab.md) | Banco de pruebas Ground-Truth (28 escenarios), benchmark anti-cheat A/B y E2E 9 etapas | Git (laboratorio offline) |
| 5 | [`qa-11x-fleet-sync`](qa-11x-fleet-sync.md) | Verificador OCI, certificador y rotador (`47` imágenes) | Git + Launchpad `.deb` |
| 6 | [`qa-11x-ci-adapters`](qa-11x-ci-adapters.md) | Plantillas CI multi-forja solo verificación | Git SHA-40 |
| 7 | [`qa-11x-compliance-bundle`](qa-11x-compliance-bundle.md) | Empaquetador determinista OSCAL `1.1.3` y SLSA | Git + Launchpad `.deb` |
| 8 | [`qa-11x-hub`](qa-11x-hub.md) | Portal de gobernanza multi-tenant PG17 RLS + WORM | Docker Hub (`amd64`/`arm64`) |
| 9 | [`qa-11x-ui`](qa-11x-ui.md) | Estudio visual MCP App solo lectura `SEP-1865` | npmjs + MCP Registry |
| 10 | [`qa-11x-bench`](qa-11x-bench.md) | Validador estadístico `$0` offline y leaderboard | Git (clon local, alimenta `qa-11x-website`) |

---

## Guía Sencilla: Qué Hacen los 9 Elementos Satélite

Piensa en **QA-11X** como una fábrica de control de calidad de software donde [`qa-11x`](qa-11x.md) (`@sinfallas/mcp-qa-11x`) es el **inspector jefe**. Los otros **9 elementos satélite** son las pantallas, ayudantes automáticos y laboratorios que rodean a ese inspector, agrupados en 3 bloques fáciles de recordar:

### 1. Para Ver y Presentar Resultados (Pantallas y Portales)
- **[`qa-11x-website`](qa-11x-website.md) — El escaparate público:** Página web promocional (`qa-11x.tecnoconsultores.net/es/`) para conocer el proyecto y ver benchmarks públicos, mientras los manuales técnicos viven aquí en `docs-11x`.
- **[`qa-11x-ui`](qa-11x-ui.md) — El visor visual dentro de tu editor/IA:** Convierte los reportes JSON/SARIF en gráficos y tablas interactivas **estrictamente de solo lectura** dentro de Antigravity o VS Code, sin riesgo de tocar tu código.
- **[`qa-11x-hub`](qa-11x-hub.md) — El panel de control para empresas:** Cuando una organización gestiona decenas de repositorios, consolida su estado de salud, tendencias de seguridad y auditoría inalterable en un solo tablero autoalojado sin subir nunca código fuente.

### 2. Para Automatizar y Certificar a Escala (Ayudantes y Notario)
- **[`qa-11x-ci-adapters`](qa-11x-ci-adapters.md) — Moldes CI listos para copiar y pegar:** Plantillas YAML/Groovy para GitLab CI, Azure DevOps, Bitbucket Pipelines, Forgejo/Gitea, Jenkins, CircleCI y Buildkite para que cada cambio se verifique automáticamente sin permisos de escritura ni despliegue.
- **[`qa-11x-fleet-sync`](qa-11x-fleet-sync.md) — El encargado de mantenimiento de flotas:** Comprueba las firmas (`@sha256:`) de las imágenes Docker, valida contratos offline y actualiza pines en múltiples repositorios sin hacerlo uno por uno.
- **[`qa-11x-compliance-bundle`](qa-11x-compliance-bundle.md) — El "notario" de auditorías:** Reúne los reportes locales, la trazabilidad de requisitos y las firmas criptográficas en una carpeta determinista y sin código fuente lista para entregar a auditores formales (ISO 27001, SOC 2, EU CRA, DORA, NIST OSCAL).

### 3. Para Probar y Coordinar al Propio QA-11X (Laboratorios y Planos)
- **[`qa-11x-lab`](qa-11x-lab.md) — La pista de pruebas (crash-test):** Contiene `28` proyectos de muestra (`01..25` inmutables + `26..28` seguridad/L14/frontend) con fallos intencionados (más benchmarks Gold-Standard) para comprobar empíricamente que QA-11X realmente los detecta (más una prueba E2E offline endurecida de 9 etapas y benchmark anti-cheat de 16 tareas).
- **[`qa-11x-bench`](qa-11x-bench.md) — El cronómetro y la tabla de puntuación:** Mide estadísticamente la precisión y consistencia del sistema (`$0` offline) y genera el leaderboard verificado que muestra `qa-11x-website`.
- **`qa-11x-ecosystem` — El cuaderno maestro de planos:** Repositorio solo de documentación (sin código) que registra los contratos JSON compartidos y la hoja de ruta para que los 10 repositorios se entiendan sin romperse.

---

## Quién Instala, Dónde Vive y Quién Controla Cada Elemento

!!! info "Regla de Oro de Propiedad y Control"
    **No existe ningún servicio en la nube ni una IA autónoma controlando tus proyectos.** Cada elemento es independiente, de código abierto, **lo instala una persona solo si lo necesita**, y corre en **tu propia PC, tu plataforma Git o tu servidor privado**. Ni los agentes IA ni los pipelines CI pueden ejecutar `git push` ni desplegar a producción sin autorización humana explícita (`QA-GIT-GATE-01`).

| Elemento | ¿Quién lo instala? | ¿Dónde se instala / vive? | ¿Quién lo controla? |
| :--- | :--- | :--- | :--- |
| **[`qa-11x-ui`](qa-11x-ui.md)** | **Tú** (desarrollador), mediante instalación local aislada con `node` (recomendada) o `npx @sinfallas/qa-11x-ui@latest`. | En **tu propia PC**, dentro de tu editor o cliente IA. | **Tú** (la IA solo abre vistas de solo lectura cuando se lo pides; cero escrituras). |
| **[`qa-11x-ci-adapters`](qa-11x-ci-adapters.md)** | **El dueño del repositorio**, copiando o referenciando una plantilla YAML. | **No se instala en tu PC**: vive dentro de tu repo en GitLab / Azure / Bitbucket / Forgejo. | **Tu plataforma CI/CD** lo ejecuta en cada push/PR (solo verificación; cero push/despliegue). |
| **[`qa-11x-hub`](qa-11x-hub.md)** | **Administrador de sistemas / DevOps** con Docker Compose. | En un **servidor privado autoalojado de la empresa** (API + Web + PG17 + KeyDB). | El **`OWNER`** gestiona cuentas/tokens; **`AUDITOR`** solo consulta; CI **`INGESTOR`** solo envía reportes. |
| **[`qa-11x-fleet-sync`](qa-11x-fleet-sync.md)** | **Administrador multi-repo** (`apt install` vía `ppa:sinfallas/stuff` o clonando Git). | En la **PC o servidor de administración** con Docker. | **El operador humano** lanzando comandos explícitos (`check`, `verify-contracts`, `rotate`). |
| **[`qa-11x-compliance-bundle`](qa-11x-compliance-bundle.md)** | **Responsable de calidad/seguridad o dev** (`apt install` vía `ppa:sinfallas/stuff` o Git). | En la **PC local o máquina de CI** donde están los reportes (Docker offline). | **El operador humano** ejecutando `build` y `verify` al preparar evidencia para auditoría. |
| **[`qa-11x-website`](qa-11x-website.md)** | **Nadie** (web pública; no requiere instalación local). | En internet (**Cloudflare Pages**: `qa-11x.tecnoconsultores.net/es/`). | Los **mantenedores de QA-11X** (Tecno Consultores). |
| **[`qa-11x-lab`](qa-11x-lab.md)** y **[`qa-11x-bench`](qa-11x-bench.md)** | **Mantenedores de QA-11X** (o quien desee auditar al propio QA-11X). | En una **PC de pruebas con Docker** (clon Git local). | **El mantenedor** ejecutando `make verify-*` o `./scripts/bench.sh`. |
| **`qa-11x-ecosystem`** | **No se instala** (repositorio solo de documentación). | En **GitHub** (y reflejado en `docs-11x`). | Los **mantenedores de QA-11X** mediante commits revisados. |

### ¿Cuáles Necesitas Realmente Según tu Caso?

- **Desarrollador individual:** Con el núcleo [`qa-11x`](qa-11x.md), opcionalmente [`qa-11x-ui`](qa-11x-ui.md) para ver resultados con gráficos en tu IDE, y [`qa-11x-ci-adapters`](qa-11x-ci-adapters.md) si hospedas código fuera de GitHub es más que suficiente. El resto puedes ignorarlo.
- **Empresa / equipo con muchos repositorios:** Añade [`qa-11x-hub`](qa-11x-hub.md) en un servidor privado para tableros centralizados, [`qa-11x-fleet-sync`](qa-11x-fleet-sync.md) para vigilar tus imágenes Docker y [`qa-11x-compliance-bundle`](qa-11x-compliance-bundle.md) cuando un auditor te pida pruebas formales.
- **Mantenedores del ecosistema:** Usan [`qa-11x-lab`](qa-11x-lab.md), [`qa-11x-bench`](qa-11x-bench.md), [`qa-11x-website`](qa-11x-website.md) y `qa-11x-ecosystem` para probar, medir, documentar y evolucionar el propio estándar QA-11X.

---

## Olas de Evolución (`23 / 24` Pasos Completados)

- **Olas 1–2:** Congelación de esquemas JSON centrales, cierre de contratos productores `R1`–`R6` y elevación de satélites a `tier: "enterprise"` con laboratorios offline embebidos.
- **Ola 3:** Portal unificado (`ADR-001`), E2E encadenado offline de 8 etapas (`scenarios/23-ecosystem-e2e-golden`) y congelación inicial de contratos.
- **Ola 4 (3/4 completado):** Completados M45 Línea Base SARIF Día 1, M46 mutación incremental Graphify AST y OSCAL Multi-Marco (`iso27001`, `soc2`, `eu-cra`, `dora`); el Paso 13 de estudio A/B público vivo (`N=12`, `runs=5`) permanece opt-in.
- **Ola 5:** Integración de `squawk`, `cosign v3`, `zizmor`, `sinfallas/base-sast-opengrep` (`42` reglas OWASP/ASVS incl. HCL), stack doble motor `iac/` (`sinfallas/base-opentofu:1.13` + `sinfallas/base-terraform:1.17`, `47` imágenes en flota: `23` `qa-11x` + `16` `third-party` + `8` `ops-11x`), sidecars `.cosign.bundle` offline (`I1`), tendencias SVG en Hub y compuertas ampliadas en `ci-adapters`/`ui`.
- **Ola 5.5:** Cierre de los `23` bloques de endurecimiento (`C-01..C-03`, `H-01..H-09`, `M-01..M-09`, `L-01..L-02`), Pure Thin-Repo en 10/10 repos, verificación directa de Cosign en Hub, puente Etapa 9 con `ops-11x` y `QA-AI-TOKEN-ECON-01`.
- **Endurecimiento de Auditoría y `QA-LAB-11X-STD`:** Congelación del contrato aditivo **`QA-LAB-11X-STD`** (`"1.0.0"`, `45` escenarios offline en `9/9` repos, `347` artefactos en `manifest.json` central) en `CONTRACTS.{md,es.md}`, incorporación de `Makefile` Rule Zero, `docker-compose.qa.yml`, `lefthook.yml`, `tests/test_control_plane.unit.py` y laboratorio offline de 4 escenarios, junto al endurecimiento de seguridad en toda la suite (`SEC-10`, TLSv1.3 intra-red en Hub, CSP SHA-256 estricto en UI, veredictos PR aislados en CI Adapters y autenticación acotada por host en Fleet Sync).

## Verificación y Monitor Offline de Estado del Ecosistema (`make qa-status`)

`qa-11x-ecosystem` incorpora `Makefile` Rule Zero, `docker-compose.qa.yml`, `lefthook.yml`, `tests/test_control_plane.unit.py` y un laboratorio offline `QA-LAB-11X-STD` de 4 escenarios junto a `.github/workflows/ci.yml`, comprobando `.qa-11x.json` v3 (`architecture/calm.json: "declined"`), `AGENTS.md <= 8 KB`, `llms.txt <= 4 KB`, 8 pares bilingües EN/ES y reglas de graduación de hoja de ruta viva.

- **Monitor de Estado Offline (`scripts/ecosystem-status.py` / `make qa-status`):** Script en Python 3.15 stdlib puro (`100755`) ejecutado en el servicio Compose de solo lectura `qa-status` (`--network none`, `:ro`) que verifica los `9` repositorios hermanos de QA-11X (`.qa-11x.json` v3 / `manifest.json` central, `ROADMAP.md` viva, `llms.txt <= 4 KB`, `AGENTS.md <= 8 KB`, runner `QA-LAB-11X-STD`) emitiendo JSON compacto sin ANSI (`<= 2 KB` en PASS) o salida tabular.

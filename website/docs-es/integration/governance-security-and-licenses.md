# Gobernanza, Política de Seguridad, Licencias y ADRs del Ecosistema

Esta referencia consolida la gobernanza transversal de toda la **Familia 11X**: fronteras de licenciamiento (**MIT** vs. **GPL**), divulgación responsable de vulnerabilidades (`SECURITY.md`), convención `.example` en 3 categorías (`CONTRIBUTING.md`), los **21 Registros de Decisiones de Arquitectura (ADRs)** en 7 repositorios, la instantánea de la hoja de ruta viva y los catálogos comunitarios externos.

---

## 1. Matriz Unificada de Licencias del Ecosistema

No todos los repositorios de la Familia 11X comparten la misma licencia libre. Verifica el licenciamiento antes de embeber o redistribuir componentes:

| Licencia (SPDX) | Repositorios | Alcance y Obligaciones |
| :--- | :--- | :--- |
| **`MIT`** *(Permisiva)* | Los **10 repositorios `QA-11X`** (`qa-11x` / `qa-testing-blueprints`, `qa-11x-ecosystem`, `qa-11x-lab`, `qa-11x-website`, `qa-11x-fleet-sync`, `qa-11x-ci-adapters`, `qa-11x-compliance-bundle`, `qa-11x-hub`, `qa-11x-ui`, `qa-11x-bench`), **`ops-11x-ecosystem`**, **`ops-11x`**, **`ops-11x-lab`**, **`ops-11x-website`**, **`docs-11x`**, **`mcp-dockerhub-rest`**, **`mcp-dockerhub-lab`**, **`mcp-nginx-proxy-manager`**, **`mcp-proxmox-rest`**, **`mcp-proxmox-lab`**, **`mcp-mikrotik-rest`**, **`mcp-mikrotik-lab`**, **[`myapt`](../myapt/index.md)**, **`myapt-lab`** | Uso comercial e interno permisivo; conservar aviso de copyright y texto MIT. |
| **`GPL-3.0-only`** *(Copyleft Fuerte)* | **[`HostGrid`](../hostgrid/index.md)** (`tecno-consultores/HostGrid`) y **`hostgrid-lab`** (`tecno-consultores/hostgrid-lab`) | Plano de control Día 2 para flotas Linux, agente Go y laboratorio Ground-Truth; las obras derivadas distribuidas externamente deben licenciarse bajo `GPL-3.0-only`. Se integra con `ops-11x` y los MCPs estrictamente por contratos JSON/SARIF desacoplados (`0` acoplamiento de código). |
| **`GPL-2.0-only`** *(Copyleft)* | **[`mygit`](../mygit/index.md)** (`sinfallas/mygit`), **`mygit-lab`** (`sinfallas/mygit-lab`) y **`midocker`** (`ppa:sinfallas/stuff`) | CLI Git multi-remoto soberano (`mygit-cli`), laboratorio Ground-Truth independiente y metapaquete `.deb` de Docker Engine (`midocker`, DEP-5 `GPL-2`); las distribuciones derivadas deben preservar `GPL-2.0-only`. *(Los paquetes legados `precicd` y `cicd` quedan deprecados en Ola 3.)* |

*(Para procesos de desarrollo multi-repositorio, laboratorios y runbooks de publicación soberana separados de la documentación de uso, consulta la sección dedicada de [Desarrollo](../development/index.md).)*

---

## 2. Política de Seguridad Unificada y Divulgación Responsable (`SECURITY.md`)

### Reporte de Vulnerabilidades

1. **NO abras Issues públicos en GitHub** para vulnerabilidades de seguridad sin parchear.
2. Envía un reporte privado a **`soporte@tecnoconsultores.net`** con prefijo de asunto **`[SECURITY-BLUEPRINT]`** (o `[SECURITY-OPS-11X]` / `[SECURITY-HOSTGRID]` / `[SECURITY-MCP]` para paquetes de la familia Ops-11X; en `mygit`, contacta en privado a `@sinfallas` según `sinfallas/mygit/SECURITY.md`).
3. **SLA de Respuesta:** Los mantenedores acusan recibo en un plazo de **48 horas hábiles** y coordinan la mitigación antes de la divulgación pública.

### Matriz de Versiones Soportadas

| Línea de Producto | Versión Activa Soportada | Mantenimiento / Notas |
| :--- | :--- | :--- |
| **Núcleo QA-11X y `@sinfallas/mcp-qa-11x`** | Línea **`3.x`** activa (`main`, Docker 26+, PG17, KeyDB) | Última GA en [npmjs](https://www.npmjs.com/package/@sinfallas/mcp-qa-11x) y [GitHub Releases](https://github.com/tecno-consultores/qa-11x/releases/latest); las líneas menores previas de `3.x` solo reciben correcciones de seguridad (se recomienda actualizar). |
| **Suite Satélite QA-11X** (`lab`, `hub`, `ui`, `ci-adapters`, `fleet-sync`, `compliance-bundle`, `bench`) | Últimas versiones minor/patch activas | Certificada continuamente offline vía E2E de 9 etapas en `qa-11x-lab`. |
| **Ops-11X** (`ops-11x` + `@sinfallas/mcp-ops-11x` + `base-ops-11x`) | Última versión activa (`PyPI`, `npmjs`, `Docker Hub`, Ola 3) | Contratos congelados (`contracts/v2.1.0-freeze.json` + preservados `v2.0.0`/`v1.1.0`/`v1.0.0`) intactos; cero Ansible/Semaphore/`bpg/proxmox`. |
| **Plano de Control del Ecosistema Ops-11X** (`ops-11x-ecosystem`) | Línea base activa de gobernanza (`MIT`, Ola 3 graduada) | Gobierna la familia Ops-11X; FINOS CALM (`8/8/5`) + laboratorio offline `QA-LAB-11X-STD` de `4` escenarios. |
| **HostGrid** | Última versión activa (`GPL-3.0-only`) | Certificado con `hostgrid-lab` (`7/7`). |
| **MCPs Standalone de Flota** | `mcp-dockerhub-rest` · `mcp-nginx-proxy-manager` · `mcp-proxmox-rest` · `mcp-mikrotik-rest` (última GA) | Verificados con laboratorios Ground-Truth independientes (`6/6` Docker Hub, `7/7` Proxmox y MikroTik). |
| **`mygit` CLI** | Línea `2.x` activa (`PyPI` / `Launchpad PPA`) | `1.4.x` archivada; consulta [GitHub Releases](https://github.com/sinfallas/mygit/releases/latest). |
| **`myapt` CLI** | Lanzamiento activo solo `.deb` (`Launchpad PPA`) | `MIT`; Guardia `G5` Ubuntu `24.04`/`26.04` (`ppa:sinfallas/stuff`); verificado con `myapt-lab` (`QA-LAB-11X-STD`). |

---

## 3. Contribución y Convención `.example` en 3 Categorías (`CONTRIBUTING.md`)

Los 16 directorios de stacks políglotas dentro de `qa-testing-blueprints` siguen una estricta **Convención de 3 Categorías** que separa la infraestructura QA ejecutable directamente de las plantillas hidratables para proyectos consumidores (`sync_governance.py` / `manifest.json`):

1. **Categoría 1 — Infraestructura QA Raíz (Sin `.example`):** `docker-compose.qa.yml` (`copy_if_missing_or_update_qa`) y `limpieza.sh` (`overwrite_executable`) en los 16 stacks. Se ejecutan directamente bajo Regla Cero y se sincronizan de forma limpia en repositorios destino.
2. **Categoría 2 — Suites Regla Cero y Activos Ejecutables Directos (Sin `.example`):** `tests/**`, `test/*.feature`, `test/*.bats`, `e2e/*.ts`, `mobile-appium/wdio.conf.ts`, `vibe-rescue/audit_vibe_prototype.py`, `vibe-rescue/templates/rls_hardening.sql`, `ai-evals/**/*.py` y `ai-evals/promptfooconfig.yaml`. Ejecutables de inmediato sin renombrar.
3. **Categoría 3 — Configuraciones Raíz y Plantillas Hidratables (Con `.example`):** `Makefile.example`, `package.json.example`, `pyproject.toml.example`, `tsconfig.json.example`, `vite.config.ts.example`, `vitest.config.ts.example`, `playwright.config.ts.example`, `gitignore.example` (hidrata a `.gitignore`), `php.ini.example`, `nginx/default.conf.example`, `fastapi/initdb/01-init-rls-role.sql.example`, `java/detekt.yml.example`, `iac/.tflint.hcl.example` y `iac/policy/iac.rego.example`. Se elimina el sufijo `.example` al hidratarse mediante `surgical_merge`, `append_missing_lines` o `copy_if_missing`.

### Evolución Continua de Agentes (`propose_skill_evolution_pr` y `reconcile-agents`)

- Los proyectos consumidores mantienen sus reglas propias aisladas en `.agents/rules/domain_<proyecto>_rules.md` (sin mutar localmente skills globales de QA-11X).
- Cuando se descubre un modo de fallo universal en producción o en un repositorio consumidor, el agente redacta una propuesta upstream Zero-Trust vía MCP **`propose_skill_evolution_pr`**.
- Una vez promovida upstream, ejecuta `npx -y @sinfallas/mcp-qa-11x@latest reconcile-agents --apply` para retirar duplicados locales sin tocar reglas de dominio.

---

## 4. Índice Consolidado de Decisiones de Arquitectura (21 ADRs / 7 Repositorios)

| Repositorio | ID ADR | Título y Decisión Aceptada |
| :--- | :---: | :--- |
| **`docs-11x`** | `ADR-0001` | **Arquitectura de Portal Bilingüe Centralizado Zensical (`docs-11x`)** — Portal EN/ES autocontenido, `llms.txt` determinista (`<= 4,096 B`), CI solo verificación y despliegue local en Cloudflare Pages. |
| **`qa-11x-website`** | `ADR-001` | **Arquitectura de Información del Portal Unificado y Reestructuración UX Anti-Saturación** — Arquitectura de presentación anti-saturación para la suite QA-11X. |
| **`qa-11x-website`** | `ADR-002` | **Simplificación del Portal de Producto y Traspaso de Documentación Técnica a `docs-11x`** — Enmienda `ADR-001`; delega los manuales técnicos profundos de forma centralizada a `docs-11x`. |
| **`ops-11x`** | `ADR-0001` | **Arquitectura de Monorepo Soberano, Leyes Constitucionales y Puente de Contratos con QA-11X** — 5 Leyes Constitucionales, motor Python stdlib único + adaptador MCP TS fino, cero acoplamiento de código con `qa-11x`. |
| **`ops-11x`** | `ADR-0002` | **Stack Híbrido Simplificado — Retirada de Ansible/Semaphore y OpenTofu Solo Nube** — Reemplaza Ansible/Semaphore y `bpg/proxmox` por `mcp-proxmox-rest`, `.deb` nativos + `myapt` + `midocker`, OpenTofu solo nube (AWS/Azure), GitHub Actions + GitLab CD y `verify-deploy`. |
| **`HostGrid`** | `ADR-0001` | **Registrar Decisiones de Arquitectura y Gobernanza QA-11X** — Gobernanza QA-11X Enterprise y disciplina de registros arquitectónicos. |
| **`HostGrid`** | `ADR-0002` | **Agente Estático Offline-First, Cadena WORM y Gobernanza Maker-Checker** — Agente estático Go pull-only (`0` puertos entrantes), cadena WORM HMAC-SHA256 y aprobaciones canarias Maker-Checker. |
| **`mcp-nginx-proxy-manager`** | `ADR-0001` | **Registrar Decisiones de Arquitectura** — Gobernanza base QA-11X Enterprise para el servidor MCP standalone de NPM. |
| **`mcp-nginx-proxy-manager`** | `ADR-0002` | **TypeScript Clean-Room, API REST NPM Adaptativa, Safe Mode Híbrido y Docs Grounding Oficial** — Cliente `/api` sin SSH, guardrails `S1`–`S8`, Safe Mode Híbrido y grounding oficial de NPM. |
| **`mcp-proxmox-rest`** | `ADR-0001` | **Registrar Decisiones de Arquitectura y Gobernanza QA-11X Enterprise** — Gobernanza QA-11X Enterprise y disciplina EARS. |
| **`mcp-proxmox-rest`** | `ADR-0002` | **Núcleo HTTPS REST Nativo (Cero SSH), Toolset SRE Compacto y Conector Semaphore Opt-In** — Núcleo solo REST PVE `:8006` / PBS `:8007` / PDM `:8443` + playbooks Semaphore REST opt-in. |
| **`mcp-proxmox-rest`** | `ADR-0003` | **Autenticación OIDC JWKS Multi-Tenant con Pinning DNS y Frontera Offline Fail-Closed** — Singleton `OidcJwksVerifier`, prevalidación JWT previa a red, fetch `undici` fijado por DNS (tope `256 KiB`), cooldown `30s` / `stale-if-error` `15m` y techos `ROLE_MAX_SCOPES`. |
| **`mcp-proxmox-rest`** | `ADR-0004` | **Colectores Vivos PVE/PBS Reales, Paridad de Capturas Saneadas y Replay Estricto** — `46` endpoints centralizados en `collectorEndpoints.ts` y verificados por contrato contra esquemas oficiales `apidoc.js` de PVE/PBS. |
| **`mcp-proxmox-rest`** | `ADR-0005` | **Lista Blanca de Egreso Externo para Docs Oficiales de Proxmox y NVD** — Lista blanca estricta HTTPS `:443` de origen/ruta (`safeExternalFetch`), parser sin `eval` y `PROXMOX_NVD_ENABLED=false` por defecto (cero egreso a Internet no solicitado). |
| **`mcp-proxmox-rest`** | `ADR-0006` | **Publicación Docker Non-Root 100% Local (Sustituye Workflows CI de Release)** — `scripts/publicar-mcp.sh` local con archivos secretos `0600` montados (sin `source .env`), sustituyendo `.github/workflows/release.yml` mientras CI permanece solo lectura. |
| **`mcp-proxmox-rest`** | `ADR-0007` | **Safe Mode v2: `PlanStore` en Servidor, Aprobación Fuera de Banda y Elicitación MCP Real** — `PlanStore` acotado en servidor (solo `plan_id`), código Base32 de 128 bits en `stderr` o `elicitInput` del SDK MCP, `guest` firmado, triple bloqueo stdio (`PROXMOX_STDIO_SCOPES`) y `UPID_TIMEOUT` no destructivo. |
| **`mcp-proxmox-rest`** | `ADR-0008` | **Alcance Stryker de 3 Shards en Módulos Críticos, Pirámide Real de 4 Capas y Proxy Chaos TCP** — Alcance de **`30` módulos** en 3 shards (`security`, `proxmox`, `mcp-runtime`) con `MSI >= 80%` por archivo (`vitest.stryker.config.ts` `singleThread` + `scripts/verificar-stryker-por-archivo.mjs` + caché incremental CI), E2E con `docker-compose.yml` de producción sin modificar + replay multi-protocolo TLS 1.3 + BDD (`./scripts/qa.sh e2e`), proxy real de inyección de fallos TCP y CI Docker paralelo de 4 jobs (`qa`/`e2e`/`mutation` particionado). |
| **`mcp-proxmox-rest`** | `ADR-0009` | **Aprovisionamiento Curado de LXC/VM y Clonado de Plantillas LXC sobre la API REST Oficial de Proxmox** — Añade `proxmox_provision_guest` (`PVEAPIToken`, Safe Mode v2 + `PlanStore`, plantillas/imágenes oficiales Ubuntu 26.04 o clonado curado LXC por `template_vmid` heredando `nesting=1,keyctl=1` y llaves SSH, resize `rootfs` grow-only opcional, parámetros firmados `swap_mb`/`nameserver`/`onboot`/`description` y chequeo PBS post-creación) reemplazando `bpg/proxmox`. |
| **`mcp-mikrotik-rest`** | `ADR-0001` | **Arquitectura RouterOS v7 Solo REST y Cero SSH** — Cliente nativo `/rest/*` HTTPS con pinning TLS TOFU y cero SSH/Telnet. |
| **`mcp-mikrotik-rest`** | `ADR-0002` | **Safe Mode 60s Determinista vía Rollback de Scheduler por Reloj del Router** — Rollback LIFO automático en `/system/scheduler` anclado a `/rest/system/clock`. |
| **`mcp-mikrotik-rest`** | `ADR-0003` | **Diff de Configuración Dual-Mode (Snapshot REST Solo Lectura + Archivo Export Protegido)** — Drift por snapshot REST sin escritura por defecto con diff de exportación opt-in explícito. |

---

## 5. Instantánea de la Hoja de Ruta Viva del Ecosistema

| Repositorio / Línea | Estado Actual | Próximos Hitos Planificados |
| :--- | :--- | :--- |
| **`qa-11x-ecosystem`** | **`23 / 24` pasos completados** (`Waves 1–3`, `Wave 5`, `Wave 5.5` graduadas; `Wave 4` `3/4` pasos offline completos) | **Wave 4 Paso 13 (`4.1`):** Estudio público A/B agéntico vivo opt-in (`16` tareas anti-cheat = `8` core + `8` extended, `runs=5`) en `qa-11x-lab` → `qa-11x-bench` → `qa-11x-website`. |
| **`qa-11x-lab`** | **`28` escenarios ground-truth** (`01..25` inmutables + `26..28`) + `18` contratos OCI + E2E endurecido de `9` etapas (`N-1 -> N` + DR) + `4` perfiles opt-in + auto-lab de `4` escenarios + benchmark anti-cheat (`16` tareas, `cheat_rate`, runner nativo `gemini`, `B=10000`, `PCG32`, McNemar/Holm-Bonferroni, Inspect AI JSONL) | **Activo:** Listo para estudios A/B multi-modelo opt-in (`claude`, `codex`, `gemini`, `custom`). |
| **`ops-11x-ecosystem`** | **Olas 0–4 graduadas** (`17` repos activos, `scripts/pre_release_guard.py` `G1–G5` + `LIC-ISO`, E2E encadenado de federación offline, `8/8` labs Ops/CLI `85/85` escenarios offline, FINOS CALM `8/8/5`, lab de `4` escenarios) | **Activo:** Mantener la compuerta de release inter-familia y contratos sin acoplamiento en los `17` repositorios activos. |
| **`ops-11x`** | **GA** (multi-arch `linux/amd64` + `linux/arm64` `sinfallas/base-ops-11x`, `13` binarios, `9` tools MCP, `contracts/v2.1.0-freeze.json`, `ops-11x-lab` `8/8`, PPA Launchpad Olas 3–4 endurecido) | **Backlog:** Futuras ampliaciones de contrato exigen una nueva especificación EARS aprobada. |
| **`mcp-mikrotik-rest`** | **GA** (`30` tools, `9` dominios `modern_v7`, paridad CIS IPv6, `mTLS` nativo RouterOS REST, OIDC/JWKS, `mikrotik_plan_maintenance_waves`, `group_by` guiado + `summary_only`, `38` escenarios CHR, `mcp-mikrotik-lab` `8/8`) | **Backlog:** Olas de mantenimiento, mTLS nativo y agrupación guiada completados; futuras ampliaciones exigen una nueva especificación EARS aprobada. |
| **`mcp-proxmox-rest`** | **GA** (`30` tools incl. `proxmox_provision_guest` y `proxmox_export_guest_blueprint`, federación RO PDM 1.0 GA, `PlanStore` v3, ADRs `0001..0009`, pirámide real de 4 capas + Stryker 3 shards `30` módulos, FINOS CALM `13/12/3`, `mcp-proxmox-lab` `9/9` + `live` opt-in) | **Backlog:** Federación PDM 1.0 GA y blueprints/tombstones deterministas completados; futuras ampliaciones exigen una nueva especificación EARS aprobada. |
| **`mcp-nginx-proxy-manager`** | **GA** (`40` tools incl. `npm_batch_fleet_audit`, OIDC/JWKS anti-SSRF, Safe Mode Híbrido, `mcp-nginx-proxy-manager-lab` `6/6`) | **Backlog:** Laboratorio standalone y auditoría batch completados; futuras ampliaciones exigen una nueva especificación EARS aprobada. |
| **`mcp-dockerhub-rest`** | **GA** (`37` tools incl. `hub_diff_sbom_attestations` y multi-registro OCI v1.1 opt-in, `mcp-dockerhub-lab` `7/7`) | **Backlog:** Comparativa SBOM y multi-registro opt-in completados; futuras ampliaciones exigen una nueva especificación EARS aprobada. |

---

## 6. Catálogos Externos de Distribución y Recursos Comunitarios (`RESOURCES.md`)

Además de npmjs, PyPI, Docker Hub, Launchpad PPA y el Official MCP Registry (`registry.modelcontextprotocol.io`), QA-11X publica descriptores canónicos para ecosistemas externos de agentes IA:

- **QASkills.sh:** `catalogs/qaskills-pack.json`
- **SkillsLLM.com:** `catalogs/skillsllm-manifest.json`
- **AgenticSkills.io:** `catalogs/agenticskills-submission.md`
- **Manifiestos Nativos de Plugins y Extensiones IDE (`6`):** `.claude-plugin/`, `.antigravity-plugin/`, `.cursor-plugin/`, `.codex-plugin/`, `.devin-plugin/`, `.hermes-plugin/`, además de `gemini-extension.json` para Google Gemini CLI.

---

Guías relacionadas: [Mapa del Ecosistema e Instalación Fácil](ecosystem-map-and-setup.md) · [Soberanía Local](local-sovereignty.md) · [Seguridad y STIG QA-11X](../qa-11x/security.md) · [Playbook para Agentes IA](../mcp/agent-playbook.md).

# Índice de Skills Modulares (`18` Total: `15` QA-11X + `3` Skills Acompañantes)

QA-11X instala **15 skills modulares de carga progresiva** globalmente en tu IDE (`npx -y @sinfallas/mcp-qa-11x@latest install-skill`), manteniendo cero copias duplicadas en repositorios consumidores (**Pure Thin-Repo**). Tres skills acompañantes se distribuyen dentro de sus repositorios standalone: **`ops-11x-architect`** (`ops-11x`), **Proxmox MCP** (`assets/SKILL.md`) y **MikroTik MCP** (`mikrotik://skill/noc-operator`).

---

## Las 15 Skills Modulares de QA-11X

| # | Slug de Skill | Rol Principal | Dominio de Activación |
| :-: | :--- | :--- | :--- |
| 1 | [`qa-11x-architect`](qa-11x-architect.md) | Orquestador Maestro QA-11X (`19` refs) | Inicializar/auditar repos, enrutamiento 3 rutas, certificación pre-commit |
| 2 | [`qa-11x-docker-certifier`](qa-11x-docker-certifier.md) | Certificador Docker Efímero Rule Zero | Linters, pruebas, mutación, E2E, `kcov` sin privilegios y limpieza |
| 3 | [`docker-trivy-keydb-hardening`](docker-trivy-keydb-hardening.md) | Endurecimiento Docker, Trivy y KeyDB | Dockerfiles, Compose, Trivy IaC/CVE, ACLs KeyDB, OpenVEX |
| 4 | [`graphify-ast-navigator`](graphify-ast-navigator.md) | Navegador de Grafo AST Graphify | Code Q&A, llamadores/llamados, blast radius, fronteras de capas |
| 5 | [`refactoring-ui`](refactoring-ui.md) | Diseño Frontend y WCAG 2.1/2.2 AA | Jerarquía visual, tokens espaciado/color, anti-footer fijo, modo oscuro |
| 6 | [`qa-11x-devsecops-hardener`](qa-11x-devsecops-hardener.md) | Endurecedor Security-by-Design | PG17 RLS, auth/MFA, bóvedas AES-256-GCM, logs WORM, SARIF |
| 7 | [`qa-11x-systematic-debugging`](qa-11x-systematic-debugging.md) | Depurador de Causa Raíz (4 Fases) | Corrección de bugs, tests inestables, CrashLoop Docker, `BREAKER-42` |
| 8 | [`qa-11x-screenplay-builder`](qa-11x-screenplay-builder.md) | Arquitecto E2E y Aceptación Screenplay | Playwright, WebdriverIO/Appium, E2E multi-rol RBAC y multi-tenant |
| 9 | [`qa-11x-llm-evaluator`](qa-11x-llm-evaluator.md) | Evaluador IA, RAG y Trayectorias | Prompts, citas RAG, agentes MCP, DeepEval y red-team Promptfoo |
| 10 | [`qa-11x-vibe-rescue`](qa-11x-vibe-rescue.md) | Rescate de Prototipos en 5 Etapas | Llevar a producción prototipos Bolt.new, Lovable, v0, Replit |
| 11 | [`tactical-patterns-11x`](tactical-patterns-11x.md) | Patrones Tácticos de Refactorización | `CC <= 5`, `max-params`, puertos offline, outbox, idempotencia atómica |
| 12 | [`qa-11x-reverse-specs`](qa-11x-reverse-specs.md) | Especificaciones Inversas Multi-Repo | Documentar repos hermanos API/web/móvil solo lectura sin auditoría vuln |
| 13 | [`qa-11x-spec-driven`](qa-11x-spec-driven.md) | Ciclo SDD / EARS (`author`/`verify`/`backfill`) | Specs `REQ-NNN` aprobadas, auditoría de conformidad, borradores JIT |
| 14 | [`qa-11x-convergence-loop`](qa-11x-convergence-loop.md) | Bucle Secuencial de Convergencia y Anti-Ping-Pong | Auditorías forenses 8 ejes al 100 % repo, tríada Fase 0, detector 4 capas (`rc=42`) |
| 15 | [`qa-11x-curia`](qa-11x-curia.md) | Panel Asesor Multiperspectiva y Desempate IRV | Subagentes reales aislados 3/5 asientos, expedientes ciegos, `curia-arbiter`, specs `DRAFT`-only |

---

## Skills Acompañantes (`3` Skills Standalone del Ecosistema)

- **`ops-11x-architect` ([`tecno-consultores/ops-11x`](../../ops-11x/index.md), `skills/ops-11x-architect/SKILL.md`):** Enruta las **5 Leyes Constitucionales**, las **9/9 herramientas MCP congeladas** (`@sinfallas/mcp-ops-11x`), payloads Launchpad `.deb`, frontera GitLab/GitHub Actions CD en 3 capas, Greenmask, `observability-lite`, K8s Helm (`restricted`), Ollama+Bifrost AI Gateway y el puente de contratos con `qa-11x`.
- **Skill SRE de Proxmox MCP ([`@sinfallas/mcp-proxmox-rest`](../../proxmox-mcp/index.md), `assets/SKILL.md`, `< 20 KB`):** Instalada con `mcp-proxmox-rest install-skill`; guía diagnósticos cero-SSH PVE 8/9 + PBS 3/4 + PDM 1.0 GA solo lectura (`:8443`, `30` herramientas incl. `proxmox_export_guest_blueprint`), auditorías CIS de `30` directivas, mutaciones Safe Mode con triple bloqueo, migración VMware→Proxmox y orquestación Semaphore REST *dry-run* previo.
- **Skill NOC de MikroTik MCP ([`@sinfallas/mcp-mikrotik-rest`](../../mikrotik-mcp/index.md), `mikrotik://skill/noc-operator`, `< 20 KB`):** Instalada con `mcp-mikrotik-rest install-skill`; guía triaje cero-SSH en flotas RouterOS v7.13+ (`30` herramientas, `5` perfiles, `group_by` guiado + `summary_only`, mTLS + OIDC/JWKS), auditorías CIS de `36` directivas, Safe Mode 60s multipaso (`9` blueprints tipados) y exportaciones locales SARIF 2.1.0 / RoSGrid Bundle.

<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (C) 2026 Tecno Consultores -->

# 📚 `docs-11x` — Portal Unificado de Documentación Técnica Bilingüe 11X

> 🌐 **Idioma:** [🇬🇧 Read in English](README.md) · **Español (Espejo)**  
> 🌍 **Portal Publicado:** [`https://docs-11x.tecnoconsultores.net/es/`](https://docs-11x.tecnoconsultores.net/es/) (EN `/` · ES `/es/`)  
> 🤖 **Endpoints IA:** [`/llms.txt`](https://docs-11x.tecnoconsultores.net/llms.txt) (`<= 4 KB`) · [`/llms-full.txt`](https://docs-11x.tecnoconsultores.net/llms-full.txt)

Manual técnico centralizado y autocontenido en **Zensical** para toda la **Familia 11X de Tecno Consultores**:
- **QA-11X:** Regla Cero, 10 leyes ejecutivas, pirámide de 13 capas, 15 stacks políglotas, 22 controles DISA STIG V6R5 / OWASP ASVS 5.0 (45 reglas estáticas), capacidades Wave 4–5 y los **10 repositorios QA-11X**.
- **Ops-11X:** 5 Leyes Constitucionales, blueprints soberanos (Ansible/Semaphore, Zot, Greenmask, CrowdSec, Beszel, GitLab CD, OpenTofu), Kubernetes Helm (`restricted`) + Ollama/Bifrost AI Gateway, DR/rollback `< 15s`, motor Python stdlib y empaquetado Launchpad `.deb`.
- **Integración QA↔Ops:** Contratos JSON/SARIF congelados (`pr_verdict_attestation.json`, `fleet.lock.json`, `SARIF 2.1.0`, FINOS CALM), flujo firmado de extremo a extremo y soberanía local (`QA-GIT-GATE-01`).
- **MCP y Agentes IA:** Referencia completa de las **20 herramientas MCP de QA-11X**, **13 skills modulares**, **8 herramientas MCP de Ops-11X**, **26 herramientas Proxmox MCP (`@sinfallas/mcp-proxmox-rest`)**, economía de tokens y playbooks para agentes.
- **mygit CLI:** Documentación bilingüe consolidada de `mygit-cli` (`v2.4.0`) — automatización Git sin dependencias, espejado multi-forja, releases SemVer, worktrees paralelos y `--json` compacto para agentes IA.

---

## ⚡ Comandos Rápidos (Docker Efímero Rule Zero)

Todas las compilaciones, linters, pruebas y vistas previas corren dentro de contenedores Docker no-root pineados y serializados (`QA_MAX_CONCURRENT_CONTAINERS=1`, `--network none` offline):

```bash
# Compilar sitios estáticos EN (/) + ES (/es/) offline y regenerar llms*.txt
make docs-build

# Verificar vigencia de llms.txt, paridad EN<->ES, enlaces, cero filtración de specs y dry-run Cloudflare
make docs-check

# Vista previa local en loopback (127.0.0.1:8000)
make docs-serve        # Inglés
make docs-serve-es     # Español

# Verificación empresarial completa QA-11X (Python >=95%, Bash BATS/kcov >=95%, Lab, CALM)
make qa-ci
```

## 🚀 Despliegue Local en Cloudflare Pages (`QA-GIT-GATE-01`)

GitHub Actions (`.github/workflows/ci.yml`) es **estrictamente verificación solo lectura** (`permissions: contents: read`, cero jobs de despliegue). Todo despliegue se ejecuta localmente por un operador humano:

```bash
cp .env.example .env.cloudflare && chmod 600 .env.cloudflare
# Completar CLOUDFLARE_API_TOKEN y CLOUDFLARE_ACCOUNT_ID en .env.cloudflare
./scripts/deploy-cloudflare.sh --dry-run
./scripts/deploy-cloudflare.sh --preview --build
./scripts/deploy-cloudflare.sh --production --build
```

## 📄 Gobernanza y Documentación

- [Guía de Pruebas](TESTING.es.md) · [Historial de Cambios](CHANGELOG.es.md) · [Hoja de Ruta Viva](ROADMAP.es.md)
- [Política de Seguridad](SECURITY.es.md) · [Contribuir](CONTRIBUTING.es.md) · [Código de Conducta](CODE_OF_CONDUCT.es.md)
- [ADR 0001: Arquitectura del Portal](docs/adr/0001-record-architecture-decisions.es.md) · [Gobernanza de Agentes IA](AGENTS.md)
- Licencia: **MIT** ([LICENSE](LICENSE)) — © 2026 Tecno Consultores.

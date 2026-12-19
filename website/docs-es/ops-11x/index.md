# Visión General de Ops-11X y sus 5 Leyes Constitucionales

- **Repositorio:** [`tecno-consultores/ops-11x`](https://github.com/tecno-consultores/ops-11x) · **Portal de Producto:** [ops-11x.tecnoconsultores.net](https://ops-11x.tecnoconsultores.net/)
- **Versión:** `v1.0.2` (`contracts/v1.0.0-freeze.json` congelado) · **Nivel:** `enterprise` · **Licencia:** MIT

---

## Infraestructura Soberana y Entrega Segura

**Ops-11X** es el producto hermano independiente de **QA-11X**: mientras `qa-11x` gobierna **qué** se entrega (verificación offline sin credenciales de producción), `ops-11x` gobierna **dónde y cómo** se aprovisiona, endurece, despliega, respalda, observa y revierte la infraestructura en GitLab autoalojado, Ubuntu LTS / Debian Stable, Proxmox VE, AWS y Azure. Opera 100% independiente o conectado a `qa-11x` únicamente por contratos congelados JSON/SARIF (`0` acoplamiento de código).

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

- **`engine/`:** Python 3.15 stdlib puro (`dependencies = []`, `28` módulos, `32` reglas integradas, `CC <= 5`, `mypy --strict`, `>= 95%` ramas, `mutmut MSI >= 80%`).
- **`mcp-server/`:** [`@sinfallas/mcp-ops-11x`](https://www.npmjs.com/package/@sinfallas/mcp-ops-11x) `v1.0.2` en vivo en npmjs (`npx -y @sinfallas/mcp-ops-11x --stdio`, `8/8` herramientas congeladas, `tools/list <= 5 KB`, `OPS11X_WORKSPACE_ROOTS`, `confirm_local_write`).
- **`blueprints/`:** Ansible/Semaphore (`11` roles), Compose prod endurecido, `observability-lite` (`928 MiB`), GitLab CD (`7` plantillas), OpenTofu (`5` módulos + `3` políticas OPA), K8s Helm Capa 2 (`restricted`) + ArgoCD/Flux y Sovereign AI Gateway (`Ollama` + `Bifrost`).
- **`packaging/deb-payloads/`:** Payloads `.deb` verificados y publicados en vivo en [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) (`ops-11x-target-host` y `ops-11x-runner-host` para Ubuntu `24.04`/`26.04` LTS).

Siguiente: [Inicio Rápido y CLI](quickstart.md) · [Blueprints Soberanos](blueprints.md) · [Herramientas MCP Ops-11X (8)](../mcp/ops-11x-tools.md).

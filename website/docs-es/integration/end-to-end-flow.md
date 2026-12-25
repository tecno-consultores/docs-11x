# Flujo Firmado de Extremo a Extremo (Stack Híbrido Simplificado Ola 3)

Este recorrido traza un lanzamiento desde la verificación local QA-11X y el aprovisionamiento de huéspedes, pasando por la compuerta criptográfica, hasta el despliegue productivo aprobado por humanos, la verificación post-deploy y la retroalimentación de auditoría — con **cero Ansible/Semaphore**, **cero `bpg/proxmox`**, **cero exposición de `docker.sock`** y **cero mutaciones autónomas en vivo**.

---

## Pipeline Paso a Paso (Flujo de Entrega Humano + Agente IA)

1. **Pre-flight del Repo y Certificación Local QA-11X (`mygit` + `qa-11x` + `ops-11x audit`):**
   - El desarrollador o agente inspecciona el estado Git con `mygit context --json` y ejecuta verificaciones offline Regla Cero (`make qa-ci`, `certify`, `ops-11x audit`).
   - `.agents/scripts/generate_pr_verdict.py` (`make pr-verdict`) emite `.agents/artifacts/pr_verdict_attestation.json` (`verdict: "APTO PARA MERGE"`, `worktree_clean: true`, `attestation_sha256`), más `.hmac` opcional y sidecar `.cosign.bundle` offline Wave 5 (`I1`), junto a `*.sarif` redactado bajo `SEC-06`.
2. **Aprovisionamiento de Infraestructura y Endurecimiento Linux vía `.deb` Nativos:**
   - **Proxmox On-Premise:** [`@sinfallas/mcp-proxmox-rest`](../proxmox-mcp/index.md) (`proxmox_provision_guest`, Safe Mode v2 + `PlanStore`, `100%` `PVEAPIToken`) crea LXCs sin privilegios desde plantillas oficiales Ubuntu 26.04 (apagados con `manual_next_step` para `Nesting + keyctl` cuando requieren Docker), clona plantillas LXC curadas vía `template_vmid` (arrancando directamente cuando `nesting=1,keyctl=1` ya están configurados), o aprovisiona VMs QEMU Cloud-Init y verifica cobertura viva en **PBS**.
   - **Nube Pública (AWS / Azure):** **OpenTofu** (solo providers oficiales) aprovisiona instancias con `cloud-init` DEB822 nativo (`myapt`, huella OpenPGP v4 `6CBDF4AC1D98F36A67068B77AF4A89A7FBBEBFF2` de `ppa:sinfallas/stuff`).
   - **Hosts Linux:** Se instala `midocker` + `ops-11x-target-host` (CIS SSH/sysctl, `ops-11x-deploy-gate`, `ops-11x-host-init` (`init-app`) idempotente, timer Restic opcional; reemplaza Ansible/Semaphore/`precicd`/`cicd`) en destinos de producción, y `midocker` + `ops-11x-runner-host` en un **1-LXC Dual-Forge LAN Runner Hub** dedicado (solo HTTPS `443` saliente, cero puertos entrantes en NAT).
3. **Certificación de Flota (`qa-11x-fleet-sync`):**
   - El operador de plataforma valida contratos de runtime y exporta `dist/fleet.lock.json` (`certified: true`, `.sha256`, `.hmac`, `.cosign.bundle`).
4. **Compilación Aislada Dual-Forge (`ops-11x-runner-host` — GitLab CI o GitHub Actions):**
   - El repositorio de app usa GitLab CI (`--ci-mode standalone|include`) o **GitHub Actions** (`blueprints/github-cd-workflows/`).
   - Un contenedor BuildKit aislado (cero ejecutor `shell`, cero `docker.sock`) compila un digest inmutable `sha256:<64-hex>` bajo `gitlab_registry`, `ghcr`, `zot` air-gapped o `zero_registry_zstd`.
5. **Compuerta Criptográfica (`ops-11x gate` / `engine/deploy_gate.py`):**
   - Rechaza symlinks y claves JSON duplicadas (`strict_json_loads`).
   - Verifica `pr_verdict_attestation.json` (`schema_version === 1`, `verdict === "APTO PARA MERGE"`, `worktree_clean === true`, `attestation_sha256` en tiempo constante), `.sha256`, `.hmac` (`0600`, `OPS11X_REQUIRE_HMAC=true` por defecto), `.cosign.bundle` (fail-closed si existe), `--dr-receipt` criptográfico obligatorio en topologías stateful, `fleet.lock.json` (`certified === true`) y digest `N-1` distinto retenido.
   - Emite `ops_deploy_verdict.json` (`GO` o `NO_GO`). `runbook_gen.py` bloquea la generación si es `NO_GO`.
6. **Liberación Manual Protegida (`when: manual` / GitHub Environment → `ops-11x-deploy-gate`):**
   - Un operador humano dispara la liberación en rama protegida (`when: manual` en GitLab o aprobación de GitHub Actions Environment).
   - El secreto CI protegido invoca SSH `ForceCommand` **`ops-11x-deploy-gate`** (`deploy <app> sha256:<64-hex>`) por la LAN privada (o `host-gateway` en el fallback contenedorizado de host único), ejecutando el cambio inmutable con rollback `< 15s` vía `rollback <app> <n-1-digest>`.
7. **Proxy, Verificación Post-Deploy y Operaciones Día 2:**
   - Proxy inverso, TLS, DNS y NAT/WireGuard se gestionan mediante [`mcp-nginx-proxy-manager`](../nginx-proxy-manager-mcp/index.md), [`mcp-mikrotik-rest`](../mikrotik-mcp/index.md) y Cloudflare.
   - **`ops-11x verify-deploy`** (o MCP `verify_live_deployment`, solo lectura) valida salud de contenedores, digest activo `@sha256:` + `N-1`, HTTP/HTTPS `200` + TLS + cabeceras OSHP, cero puertos de datastores expuestos y recibos PBS/Restic — devolviendo `--json` compacto y un resumen Markdown de cierre listo para ticket.
   - Los reportes SARIF 2.1.0 redactados (`SEC-06`), `ops_deploy_verdict.json` y `pr_verdict_attestation.json` alimentan [`qa-11x-hub`](../qa-11x/repos/qa-11x-hub.md) y [`qa-11x-compliance-bundle`](../qa-11x/repos/qa-11x-compliance-bundle.md) (NIST OSCAL 1.1.3 + SLSA), mientras el Día 2 (CVEs offline, drift y parcheo) corre en [`HostGrid`](../hostgrid/index.md). Certificado offline en [`qa-11x-lab`](../qa-11x/repos/qa-11x-lab.md) **E2E-01 Etapa 9** y **E2E-02**.

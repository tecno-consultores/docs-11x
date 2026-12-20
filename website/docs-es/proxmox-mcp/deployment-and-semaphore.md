# Despliegue, Semaphore REST y SARIF 2.1.0

`@sinfallas/mcp-proxmox-rest` incluye artefactos de contenedor endurecidos para producción, autenticación HTTP multimodo, orquestación REST opt-in con Semaphore, exportaciones de cumplimiento `0600` y una CLI de `9` subcomandos.

---

## 1. Despliegue Endurecido Docker y Compose Non-Root

El [`Dockerfile`](https://github.com/tecno-consultores/mcp-proxmox-rest/blob/main/Dockerfile) y el [`docker-compose.yml`](https://github.com/tecno-consultores/mcp-proxmox-rest/blob/main/docker-compose.yml) de producción aplican endurecimiento estricto (Trivy `0` HIGH/CRITICAL):

- Construcción multi-etapa fijada por digest inmutable `@sha256`, ejecutando estrictamente como **non-root UID `10001:10001`**.
- `read_only: true`, `cap_drop: [ALL]`, `no-new-privileges:true`, `/tmp` montado `noexec,nosuid` (`64m`), `mem_limit: 256m`, `pids_limit: 128`.
- Puerto enlazado solo a loopback `127.0.0.1:8787:8787` y montaje `:ro` para `/config/proxmox.yaml` (`0600`).
- Valores seguros por defecto: `PROXMOX_ALLOW_WRITES=false`, `PROXMOX_TOOLSET_PROFILE=sre-ro`, `PROXMOX_APPROVAL_MODE=code-only`.

---

## 2. Streamable HTTP Stateless y Autenticación (`serve --http`)

Arrancar `mcp-proxmox-rest serve --http` **falla en cerrado (exit code `6`)** si no hay al menos un mecanismo de autenticación configurado:

| Variable de Entorno | Mecanismo | Invariante de Seguridad |
| :--- | :--- | :--- |
| `PROXMOX_HTTP_TOKEN` | Token bearer estático | Mínimo `32` caracteres, comparación en tiempo constante (`timingSafeEqual`). |
| `PROXMOX_RBAC_TOKENS_FILE` | YAML RBAC `0600` | `role` por principal (`viewer`, `secops`, `operator`, `admin`), `scopes` y `toolset_profile`. |
| `PROXMOX_JWT_PUBLIC_KEY_FILE` | PEM local `ES256`/`RS256` | Verificación offline con tolerancia de reloj `<= 30s`; sin llamadas JWKS externas. |

Endpoints HTTP expuestos:
- `POST /mcp` — Endpoint JSON-RPC Streamable HTTP autenticado (`401` con cabecera `WWW-Authenticate` RFC 9728; `403` ante `Host` o CIDR no permitido; `413` en payloads `> 1 MiB`).
- `GET /healthz` — Sonda ligera de disponibilidad JSON.
- `GET /.well-known/oauth-protected-resource` — Metadatos de recurso protegido OAuth RFC 9728.

---

## 3. Conector HTTPS REST Opt-In hacia Semaphore UI

En lugar de almacenar llaves privadas SSH o embeber `ansible-core` dentro del servidor MCP, `@sinfallas/mcp-proxmox-rest` delega la remediación de sistema operativo en [`ansible-semaphore-compose`](https://github.com/tecno-consultores/ansible-semaphore-compose) sobre HTTPS REST:

```bash
SEMAPHORE_URL=https://semaphore.corp.local
SEMAPHORE_API_TOKEN=...
SEMAPHORE_PROJECT_ID=1
SEMAPHORE_ALLOWED_TEMPLATE_IDS=10,12
```

- `proxmox_semaphore_list_templates` devuelve **únicamente** los templates presentes en `SEMAPHORE_ALLOWED_TEMPLATE_IDS`.
- `proxmox_semaphore_run_template` rechaza cualquier template fuera de la lista blanca y **exige un recibo previo `--check` (`dry_run: true`, `dry_run_task_id`)** antes de disparar un `apply` real.

---

## 4. Exportación Local `0600` SARIF 2.1.0 y Federación Ops/HostGrid

`proxmox_export_compliance_sarif` y el comando CLI `mcp-proxmox-rest export-compliance --output-dir <dir>` generan:

- `<target>.sarif` (`0600`) + `<target>.sarif.sha256` (`0600`): **SARIF 2.1.0** con `partialFingerprints.primaryLocationLineHash`, 4 severidades (`CRITICAL`..`LOW`) y redacción recursiva `SEC-06` — listo para ingerirse en [`qa-11x-hub`](../qa-11x/repos/qa-11x-hub.md) y [`ops-11x`](../ops-11x/index.md).
- `<target>.federation.json` (`0600`) + `.sha256` (`0600`): Bundle de Federación Ops/HostGrid v1 correlacionando FQDNs de hipervisores PVE con los agentes de parcheo Linux de HostGrid.

---

## 5. Ciclo de Vida CLI (`9` Subcomandos, `QA-CLI-TTY-01`)

La invocación interactiva sin argumentos muestra ayuda concisa y sale con `0` en `< 50 ms`; los flags con secretos en texto plano (`--token-secret`, `--password`, `--api-token`, `--secret`) se bloquean con exit code `6`.

| Subcomando | Propósito |
| :--- | :--- |
| `serve [--stdio \| --http] [--host H] [--port P] [--check]` | Inicia el servidor MCP en vivo o valida la configuración (`--check`). |
| `doctor` | Imprime estado JSON del runtime (`zero_ssh: true`, `zero_external_db: true`, versión de Node). |
| `init-inventory [--output ruta]` | Muestra o crea plantilla `0600` `proxmox.yaml` con credenciales separadas. |
| `install-skill [--dir ruta]` | Instala el skill empaquetado `< 20 KB` `assets/SKILL.md` para agentes IA. |
| `mcp-config` (`print-config`) | Emite fragmento JSON `mcpServers` listo para copiar. |
| `export-compliance --output-dir <dir> [--target id]` | Escribe SARIF 2.1.0 `0600` + Bundle de Federación v1 con `.sha256`. |
| `completion [bash\|zsh\|fish]` | Emite script de autocompletado para shell. |
| `upgrade` / `uninstall` | Muestra instrucciones deterministas de ciclo de vida con `pnpm`. |

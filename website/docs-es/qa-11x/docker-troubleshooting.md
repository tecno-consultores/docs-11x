# Solución de Problemas Docker (Regla Cero)

Bajo **Regla Cero**, cada linter, compilador, suite de pruebas, escáner DAST y generador SBOM en **QA-11X** y **Ops-11X** se ejecuta dentro de contenedores Docker efímeros, sin privilegios root y serializados (`QA_MAX_CONCURRENT_CONTAINERS=1`, `--rm --restart=no --cap-drop=ALL --network none`). Esta guía reúne los **16 modos de fallo y patrones de delegación verificados** y sus soluciones deterministas sin sacrificar el aislamiento no-root ni contaminar el host.

---

## Verificación Rápida Previa

Antes de depurar un contenedor individual, ejecuta el diagnóstico integrado:

```bash
# Audita el demonio Docker, redes br-* huérfanas, CrashLoops activos,
# temperatura pasiva del host (< 85°C), RAM libre (>= 12%) y reglas NetworkManager
npx -y @sinfallas/mcp-qa-11x@latest doctor
```

---

## 1. Disco Lleno y Redes Agotadas

- **Síntoma:** `no space left on device` o `could not find an available, non-overlapping IPv4 address pool among the defaults`.
- **Causa raíz:** Contenedores detenidos, redes puente `br-*` huérfanas o cachés de compilación acumulados.
- **Solución (Saneamiento en 3 Niveles — Cero `sudo`):**
  - **Nivel 1 (Diario / pre-commit):** Ejecuta `./scripts/limpieza.sh` (o la herramienta MCP `clean_workspace_11x(dry_run=false)`). Purga cachés técnicos (`.pytest_cache`, `.mypy_cache`, `.ruff_cache`, `site/`) conservando reportes humanos y volúmenes nombrados de caché para `QA_OFFLINE=1`.
  - **Nivel 2 (Reinicio de Compose):** `docker compose -f docker-compose.qa.yml down --remove-orphans` (añade `-v` solo cuando quieras vaciar explícitamente volúmenes de caché).
  - **Nivel 3 (Poda profunda del host):** `docker network prune -f && docker builder prune -f` cuando se agote el disco o las subredes puente.

## 2. Permiso Denegado en Archivos Generados (`UID 10001`)

- **Síntoma:** Linux devuelve `Permission denied` al inspeccionar, modificar o borrar reportes de cobertura/HTML creados por un contenedor QA.
- **Causa raíz:** Las imágenes endurecidas `sinfallas/*` ejecutan como usuario no-root `UID 10001` (`appuser`), distinto al `UID 1000` local de la estación de trabajo.
- **Solución:** Ejecuta `./scripts/limpieza.sh` o `clean_workspace_11x`, que levanta un contenedor Alpine efímero (`--network none`) para purgar cachés Nivel 1 y normalizar permisos sin requerir nunca `sudo`.

## 3. Conflicto de Puerto con Prometheus (`:9090`)

- **Síntoma:** `Bind for 0.0.0.0:9090 failed: port is already allocated` al lanzar el perfil de observabilidad o caos. *(El análisis AST de Graphify corre puramente en memoria sobre grafos JSON sin abrir puertos de red.)*
- **Solución:** Detén el contenedor en conflicto y desmonta la red Compose limpiamente:

```bash
docker ps --filter publish=9090
docker compose -f docker-compose.qa.yml down --remove-orphans
```

## 4. Salida Abrupta: `Exit Code 137` (OOM Killer)

- **Síntoma:** El contenedor termina abruptamente con estado `137`, habitualmente en **Playwright** (`mcr.microsoft.com/playwright`, Noble Chromium), **Karate Labs** (`sinfallas/karatelabs`) o pruebas de mutación (`Stryker` / `mutmut`).
- **Causa raíz:** Workers paralelos de navegador, JVM o mutación superaron el `mem_limit` del contenedor o la memoria del Docker Engine.
- **Solución:** Reduce la concurrencia de workers (`--workers=1` en Playwright/Pytest, `concurrency: 1` en Stryker) o amplía el tope de memoria del motor Docker manteniendo `QA_MAX_CONCURRENT_CONTAINERS=1`.

## 5. Errores de Permiso en Profilers Heredados (`SYS_PTRACE`)

- **Síntoma:** Profilers externos heredados como `py-spy` (Python) o `Clinic.js` (Node.js) fallan con `Operation not permitted` / `ptrace` bajo `cap_drop: [ALL]`.
- **Causa raíz:** Los contenedores QA-11X estándar eliminan todas las capacidades de Linux por defecto (`cap_drop: [ALL]`).
- **Solución:** Usa los **profilers in-process no-root** predeterminados de QA-11X — `cProfile`/`pstats` + `memray` (Python/FastAPI) y `node --cpu-prof --heap-prof` nativo de V8 (Node.js) — que requieren **cero `SYS_PTRACE`** y corren limpiamente bajo `cap_drop: [ALL]`. *(Nota: la cobertura Bash con `kcov` + `BATS` usa `BashEngine` `PS4`/`BASH_XTRACEFD` y también corre 100% sin root bajo `cap_drop: [ALL]` sin `SYS_PTRACE`.)*

## 6. OWASP ZAP (DAST) Falla al Escribir `zap-report.html`

- **Síntoma:** ZAP finaliza el escaneo de la API correctamente pero lanza `Permission Denied` al guardar `zap-report.html`.
- **Causa raíz:** Configurar `user: root` está prohibido por Trivy `DS002` y DISA STIG; ZAP corre como `UID 1000` sin privilegios y no puede escribir en una carpeta solo lectura o `0755` propiedad del host.
- **Solución:** Mantén ZAP sin privilegios (`UID 1000`), prepara previamente una carpeta escribible o genera el reporte en `/tmp/zap-report.html` antes de copiarlo.

## 7. Herramientas Heredadas de Caos Fallan con `Cannot connect to the Docker daemon`

- **Síntoma:** Un servicio heredado de `gaiaadm/pumba` falla de inmediato porque requiere `/var/run/docker.sock`, prohibido bajo Regla Cero.
- **Causa raíz:** Montar `/var/run/docker.sock` equivale a privilegios de root en el host y está vetado en los stacks QA-11X y laboratorios Zero-Footprint.
- **Solución:** Usa **`.agents/scripts/socketless_chaos_proxy.py`** no-root stdlib de QA-11X (`chaos-proxy`, `0` `/var/run/docker.sock`, opcionalmente `Toxiproxy` externo) en `{fastapi,node-backend,php}`, `qa-11x-lab` (`endurance`) y los laboratorios Ground-Truth hermanos.

## 8. Compilación Nativa Bloqueada en Node.js / Vue / React (`SEC-09` Zero-Trust)

- **Síntoma:** `esbuild`, `prisma`, `bcrypt` o módulos nativos fallan al compilar porque `.npmrc` (`ignore-scripts=true`) bloquea los scripts de ciclo de vida.
- **Causa raíz:** `SEC-09` bloquea por defecto los scripts `postinstall` arbitrarios para neutralizar ataques a la cadena de suministro npm.
- **Solución:** Declara únicamente el paquete nativo auditado en `pnpm-workspace.yaml` mediante un **mapa booleano `allowBuilds`** conforme a `SEC-09` (declarar `"pnpm"` / `pnpm.onlyBuiltDependencies` dentro de `package.json` está prohibido por `SEC-09`).

## 9. Fallos de Integración por PostgreSQL 17 No Listo

- **Síntoma:** `psycopg2.OperationalError: could not connect to server: Connection refused` al lanzar migraciones Alembic o pruebas de integración justo tras arrancar `postgres:17-alpine`.
- **Solución:** Espera disponibilidad activa mediante `depends_on: condition: service_healthy` o un bucle explícito con `pg_isready`:

```bash
docker compose -f docker-compose.qa.yml exec -T postgres \
  sh -c 'until pg_isready -U "${POSTGRES_USER:-qa_user}"; do sleep 1; done'
```

## 10. Fragmentación de Memoria o Errores ACL en KeyDB Multihilo

- **Síntoma:** `WARNING: Memory fragmentation ratio is high`, `OOM command not allowed` o errores `WRONGPASS` / `NOAUTH`.
- **Solución:** Declara límites explícitos `maxmemory` y `maxmemory-policy` en `docker-compose.qa.yml` y, con ACL activo, monta el archivo ACL renderizado en `tmpfs` (`user default off` + usuario explícito `user <svc> on ><EXAMPLE_REDACTED> ~* +@all -@dangerous`) con `FLUSHALL`/`FLUSHDB`/`CONFIG`/`DEBUG` deshabilitados.

## 11. Trivy Bloqueado por Caché o Permisos de Volúmenes Legados

- **Síntoma:** `./scripts/auditar-infra.sh` falla con `permission denied` sobre `/root/.cache/trivy/db` o `mkdir /tmp/trivy-cache/db`.
- **Causa raíz:** Volúmenes Docker legados propiedad de `root` o contenedores `read_only` sin directorio de caché propiedad del usuario.
- **Solución:** `./scripts/auditar-infra.sh` y `./scripts/generar-sbom-cyclonedx.sh` montan un directorio de caché propiedad del usuario (`${XDG_CACHE_HOME:-${HOME}/.cache}/qa-11x-trivy`, configurable vía `QA11X_TRIVY_CACHE_DIR` con respaldo automático en `${TMPDIR:-/tmp}/qa-11x-trivy-cache`). Asegúrate de que ese directorio pertenezca a tu usuario y tenga permiso de escritura.

## 12. Fallos Silenciosos de Geometría Visual en JSDOM vs. Playwright Real

- **Síntoma:** Las pruebas unitarias Vitest + `jsdom` aprueban al 100 %, pero botones o pies de página se solapan y quedan inaccesibles en Chromium real (`mcr.microsoft.com/playwright`, Noble Chromium).
- **Causa raíz:** `jsdom` no calcula layout CSS, cajas flex/grid, `position: fixed` ni geometría real `getBoundingClientRect()`.
- **Solución:** Diseña pies de página en flujo normal dentro de un *app shell* flex-column (`<footer>` fuera de `<main>` para preservar el landmark `contentinfo` y evitar solapamientos) y verifica geometría real + `@axe-core/playwright` en viewports `375px`, `768px` y `1440px`.

## 13. `ERR_PNPM_PACKAGE_MANAGER_CREATE_SLOT_DIR` (`Permission denied`, `UID 10001`)

- **Síntoma:** En GitHub Actions (`uid=1001`) o estaciones de trabajo (`uid=1000` / `501`) sin `node_modules` previo, `pnpm install` falla con `os error 13` dentro de contenedores Node/Frontend/Mobile `UID 10001`.
- **Solución:**
  1. Declara el microservicio `pnpm-store-init` (`chmod -R a+rwX /pnpm`) con `depends_on: condition: service_completed_successfully`, además de `HOME: /tmp` y `pnpm_config_store_dir: /pnpm/store`.
  2. Invoca `pnpm install --frozen-lockfile` usando el binario `pnpm` preempaquetado en la imagen (`COREPACK_ENABLE_STRICT=0`, sin descargas de Corepack en tiempo de ejecución).

## 14. `APPIUM_HOME`, `ADB_SERVER_SOCKET` y Drivers Non-Root (`mobile-appium`)

- **Síntoma:** `sinfallas/base-mobile-appium:26` reporta `No drivers installed`, no encuentra `adb` o falla al intentar escribir en `/root`.
- **Solución:** Conserva las variables no-root canónicas en `mobile-appium/docker-compose.qa.yml`:
  - `HOME: /tmp`
  - `APPIUM_HOME: /opt/appium-home`
  - `ANDROID_HOME: /opt/android-sdk` y `ANDROID_SDK_ROOT: /opt/android-sdk`
  - `NODE_PATH: /opt/qa11x/node_modules`
  - Para dispositivos o emuladores del host, reenvía explícitamente `ADB_SERVER_SOCKET` en lugar de elevar el contenedor a `privileged` o `root`.

## 15. Apagados Térmicos, Agotamiento de RAM y Tormentas `veth*` / `NetworkManager` (`QA-DOCKER-LOOP-01`, `exit_code=75`)

- **Síntoma:** La CPU del host se clava al 100 %, la RAM llega al 95–100 %, `NetworkManager` registra miles de eventos `new Veth device`, `tailscaled` ejecuta repetidamente `LinkChange: major, rebinding` o `run_ephemeral_qa` aborta con **`exit_code=75` (`EXIT_TEMPFAIL`)**.
- **Causa raíz:**
  1. Subagentes IA paralelos lanzando contenedores `docker run` concurrentes sin `cpus`, `mem_limit`, `pids_limit` ni `--network none`.
  2. Contenedores con `restart: always` / `unless-stopped` entrando en CrashLoop, o `NetworkManager` intentando gestionar interfaces virtuales Docker `veth*` / `br-*`.
- **Solución:**
  1. Enruta toda ejecución QA a través de `run_ephemeral_qa` serializado (candado FIFO `QA_MAX_CONCURRENT_CONTAINERS=1`, guardias térmicas `< 85°C` y RAM libre `>= 12%` devolviendo `exit_code=75` antes de saturar el hardware, y limpieza garantizada de Compose ante timeout o cancelación).
  2. Nunca uses `restart: always` en Compose QA; declara siempre `restart: "no"`, `cpus`, `mem_limit`, `pids_limit` y `network_mode: none` / `--network none` en trabajos offline.
  3. En hosts Linux con `NetworkManager` + `tailscaled`, configura una sola vez `NetworkManager` para ignorar interfaces virtuales de Docker:

```ini
# /etc/NetworkManager/conf.d/99-unmanaged-docker.conf
[keyfile]
unmanaged-devices=interface-name:veth*;interface-name:docker0;interface-name:br-*
```

## 16. Delegación desde Clientes Ligeros sin Docker Local (Remote SSH Workspace Runner)

- **Síntoma:** Ejecutar QA-11X desde un nodo LXC puente de bajo consumo, portátil ligero o estación sin demonio Docker local falla el pre-flight de Regla Cero.
- **Solución:** Delega `run_ephemeral_qa` a cualquier host estándar con OpenSSH + Docker (estación LAN, VPS, homelab o Codespaces vía `ProxyCommand` en `~/.ssh/config`) con **cero** SDKs de proveedor y **cero** `DOCKER_HOST=ssh://`, mediante variables exclusivas del operador `QA_REMOTE_RUNNER_*` (máxima precedencia) o `.qa-11x.json#remoteRunner` (`mode: "off" | "ssh" | "auto"`, `syncMethod: "tar" | "rsync"`, `strictHostKeyChecking: "yes" | "accept-new"`):

```bash
# Delegar etapas Docker efímeras de QA-11X a un alias OpenSSH definido en ~/.ssh/config
export QA_REMOTE_RUNNER_MODE=ssh
export QA_REMOTE_RUNNER_HOST=qa-runner-host
npx -y @sinfallas/mcp-qa-11x@latest doctor --json
```

- **Garantías de Seguridad y Limpieza (`SECURITY.es.md` §4.42):** `RunEphemeralQaInputSchema` **no expone ningún parámetro `remote_host`** (bloqueando la exfiltración por *prompt injection*), rechaza claves de credenciales/RCE (`password`, `privateKey`, `identityFile`, `preCommand`, `postCommand`, `sshOptions`, `proxyCommand`), aplica exclusiones salientes `SEC-06`/`SEC-PATH-01` y serialización remota `slot-0.lock` por UID, desmonta Compose y borra el directorio remoto en `finally`, y recolecta evidencias permitidas mediante verificación previa `tar -tvzf` anti-zip-slip (`<= 10 MiB`/archivo, `<= 25 MiB` totales). Cuando `mode: "ssh"` está sano, `qa-11x doctor` reporta `remote_runner` listo y satisface Regla Cero sin Docker local.

---

Guías relacionadas: [Catálogo de Imágenes Docker](docker-images.md) · [Inicio Rápido QA-11X](quickstart.md) · [Desarrollo Seguro y Buenas Prácticas](secure-coding-and-best-practices.md) · [Skill Docker Certifier](../mcp/skills/qa-11x-docker-certifier.md) · [Skill Docker, Trivy y KeyDB Hardening](../mcp/skills/docker-trivy-keydb-hardening.md).

# Soberanía Local, Operación Air-Gapped y Cero `docker.sock`

Cada repositorio de la Familia 11X — QA-11X, Ops-11X y `docs-11x` — impone la **Soberanía Local (`QA-GIT-GATE-01`)** como invariante arquitectónica.

---

## 1. `QA-GIT-GATE-01` (Cero Push o Publicación Autónoma)

- **Agentes IA y Scripts:** Siempre se detienen en un **`git commit` local** certificado y limpio. Nunca ejecutan `git push`, `npm publish`, `wrangler deploy` ni cargas APT de forma autónoma sin orden humana explícita.
- **GitHub Actions (`.github/workflows/ci.yml`):** Estrictamente **solo verificación** (`permissions: contents: read`, `persist-credentials: false`, Actions pineadas por SHA-40). El CI remoto jamás almacena tokens de Cloudflare, npm, Docker Hub ni llaves GPG.
- **Despliegue Local en Cloudflare Pages (`docs-11x`, `qa-11x-website`, `ops-11x-website`):** Las credenciales viven únicamente en un archivo local `.env.cloudflare` (`chmod 600`, excluido en `.gitignore`), ejecutado localmente por el operador en un contenedor Wrangler pineado `read_only: true` montando `site/:ro`.

---

## 2. Cero Exposición de `/var/run/docker.sock`

- **Contenedores QA (`docker-compose.qa.yml`), Runners (`ops-11x-runner-host`), Simulacros DR, CrowdSec, Beszel y Agentes IA:** Prohibido montar `/var/run/docker.sock`.
- **Orquestación desde el Host:** Los laboratorios serializados (`qa-11x-lab`, `run-ops-lab.sh`, `run-dr-restore-drill.sh`, `fleet-sync.sh verify-contracts`) lanzan contenedores desechables desde el host (`QA_MAX_CONCURRENT_CONTAINERS=1`), nunca mediante socket Docker-in-Docker.
- **Excepción de Ingreso Productivo:** Traefik emplea `file_provider` por app (cero socket) o un `docker-socket-proxy` solo lectura aislado (`CONTAINERS=1`, `POST=0`, `EXEC=0`, `AUTH=0`, `SECRETS=0`, `BUILD=0`) en una red `internal: true`.

---

## 3. Empaquetado Manual en Launchpad.net y Operación Air-Gapped

- **Payloads `.deb` y PPA Oficial en Vivo (`ppa:sinfallas/stuff`):** `ops-11x`, `qa-11x-fleet-sync` y `qa-11x-compliance-bundle` mantienen payloads `MANIFEST.json` verificados con BATS + `kcov >= 95%`. La firma GPG y la subida son estrictamente manuales hacia [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff), donde ya están publicados los paquetes firmados (`ops-11x-target-host`, `ops-11x-runner-host`, `qa-11x-fleet-sync` y `qa-11x-compliance-bundle`) para Ubuntu 24.04 LTS (`noble`) y 26.04 LTS (`resolute`).
- **100% Listo para Air-Gapped:**
  - `QA_OFFLINE=1` y `--network none` por defecto en todos los contenedores de verificación.
  - Cachés CLI precargadas (patrón de repo consumidor `scripts/run-qa11x-cli.sh --prefetch-dir`, o `qa-11x-ci-adapters/core/qa-11x-ci-runner.sh` en CI multi-forja) y meta-esquemas FINOS CALM `1.2` offline.
  - OpenGrep SAST air-gapped (`sinfallas/base-sast-opengrep`), Cosign v3 offline (`--tlog-upload=false`), registro OCI Zot (Perfil B) o paquetes `zstd` (Perfil C) y AI Gateway local Ollama + Bifrost.

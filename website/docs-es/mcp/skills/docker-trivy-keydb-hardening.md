# Skill: `docker-trivy-keydb-hardening`

- **Slug:** `docker-trivy-keydb-hardening` · **Rol:** Seguridad de contenedores, endurecimiento Trivy IaC/CVE (`0` hallazgos) y configuración KeyDB multihilo.

## Disparador de Activación
Cargar al redactar o auditar Dockerfiles, manifiestos `docker-compose*.yml`, escaneos Trivy IaC/CVE, montajes bind no-root, supresiones OpenVEX o configuraciones KeyDB/Redis.

## Invariantes Clave Impuestas
- **No-Root y Determinismo por Lockfile (`QA-DOCKER-LOCK-01`):** Impone UID `10001` (`appuser`), instalaciones desde lockfiles congelados (`uv sync --frozen --no-dev`, `pnpm install --frozen-lockfile`, `npm ci`), `read_only: true`, `cap_drop: [ALL]`, `no-new-privileges:true`, `tmpfs` (`noexec,nosuid,nodev`) y pruebas smoke offline post-build (`id -u != 0`).
- **Trivy, SBOM CycloneDX y OpenVEX:** Objetivo de `0` hallazgos HIGH/CRITICAL en `scripts/auditar-infra.sh` (`aquasec/trivy:0.76.2`), prefiriendo `.openvex.json` (`not_affected` justificado) sobre reglas amplias en `.trivyignore`.
- **KeyDB Endurecido (`eqalpha/keydb@sha256:6537505c...`, `v6.3.4`):** Limita `--maxmemory` al `75–80%` del `mem_limit`, deshabilita `FLUSHALL`/`FLUSHDB`/`CONFIG`/`DEBUG` en producción (en QA efímero `docker-compose.qa.yml` conserva `EVAL`/`EVALSHA`/`FLUSHDB` para aislamiento de pruebas) y exige ACL `user default off` (hashes `#<sha256>` o `envsubst` en tmpfs `0400`, nunca `${ENV}` literal en archivos ACL montados).

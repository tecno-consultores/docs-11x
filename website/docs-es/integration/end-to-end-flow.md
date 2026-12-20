# Flujo Firmado de Extremo a Extremo

Este recorrido traza un lanzamiento desde la verificación local QA-11X y la compuerta criptográfica hasta el despliegue productivo aprobado por humanos y la retroalimentación de auditoría — con **cero exposición de `docker.sock`** y **cero mutaciones autónomas en vivo**.

---

## Pipeline Paso a Paso

1. **Certificación Local QA-11X (`qa-11x`):**
   - El desarrollador ejecuta verificaciones offline Rule Zero (`make qa-ci` + `certify`).
   - `certify` valida la compuerta de `13+1` chequeos y `.agents/scripts/generate_pr_verdict.py` (`make pr-verdict`) emite `.agents/artifacts/pr_verdict_attestation.json` (`verdict: "APTO PARA MERGE"`, `worktree_clean: true`, `attestation_sha256`), más `.hmac` opcional y sidecar `.cosign.bundle` offline Wave 5 (`I1`), junto a `*.sarif` redactado bajo `SEC-06`.
2. **Certificación de Flota (`qa-11x-fleet-sync`):**
   - El operador de plataforma valida contratos de runtime y exporta `dist/fleet.lock.json` (`certified: true`, `.sha256`, `.hmac`, `.cosign.bundle`).
3. **Compilación Aislada en `ops-11x-runner-host` (Frontera GitLab de 3 Capas):**
   - El repositorio de app incluye `ops-11x-templates` pineado (`ref: "v1.1.0"`, delegando la compuerta directamente al CLI `ops-11x`).
   - El ejecutor Docker aislado (`moby/buildkit`, cero ejecutor `shell`, cero `docker.sock`) compila un digest inmutable `sha256:<64-hex>` bajo Perfil A (GitLab Registry), Perfil B (Zot air-gapped) o Perfil C (`.tar.zst` sin registro).
4. **Compuerta Criptográfica (`ops-11x gate` / `engine/deploy_gate.py`):**
   - Rechaza symlinks y claves JSON duplicadas (`strict_json_loads`).
   - Verifica `pr_verdict_attestation.json` (`schema_version === 1`, `verdict === "APTO PARA MERGE"`, `worktree_clean === true`, `blocking_reasons` vacío y comparación en tiempo constante `hmac.compare_digest` de `attestation_sha256`).
   - Verifica `.sha256`, `.hmac` mediante ficheros de clave `0600` (`--hmac-key-file` / `--fleet-hmac-key-file`, `OPS11X_REQUIRE_HMAC=1`) y `.cosign.bundle` (estructural + SHA-256 offline, más delegación opcional a `cosign verify-blob` con clave/identidad en env).
   - Impone `backup_verified=False` fail-closed por defecto (exige `--backup-verified`), `fleet.lock.json` (`certified === true`), política Restic cifrada y digest `N-1` distinto retenido.
   - Emite `ops_deploy_verdict.json` (`GO` o `NO_GO`). `runbook_gen.py` bloquea la generación si es `NO_GO`.
5. **Liberación Manual Protegida (`when: manual` -> Semaphore API u `ops-11x-deploy-gate`):**
   - Un operador humano dispara el job en rama protegida (`$CI_COMMIT_REF_PROTECTED == "true"`).
   - Semaphore descarga playbooks Ansible auditados + secretos SOPS+age desde `<cliente>-ops` (llaves SSH dentro de Semaphore Vault), o SSH invoca el forced-command `ops-11x-deploy-gate` (`deploy <app> sha256:<64-hex>`).
   - El respaldo pre-despliegue Restic + `pg_dump` concluye antes del cambio inmutable (rollback `< 15s` con `rollback <app> <n-1-digest>`).
6. **Retroalimentación de Auditoría y Cumplimiento (`qa-11x-hub` y `qa-11x-compliance-bundle`):**
   - Los reportes SARIF 2.1.0 redactados (`SEC-06`), `ops_deploy_verdict.json` y `pr_verdict_attestation.json` alimentan [`qa-11x-hub`](../qa-11x/repos/qa-11x-hub.md) y [`qa-11x-compliance-bundle`](../qa-11x/repos/qa-11x-compliance-bundle.md) (NIST OSCAL 1.1.3 + SLSA).
   - Certificado offline de extremo a extremo en [`qa-11x-lab`](../qa-11x/repos/qa-11x-lab.md) **E2E-01 Etapa 9** y **E2E-02**.

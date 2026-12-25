# Capacidades Empresariales Wave 4–5

Las Olas 4 y 5 amplían el ecosistema `v1.0.0` congelado mediante contratos aditivos sin rupturas: **seguridad de migraciones PostgreSQL 17**, **SAST air-gapped con OpenGrep**, **línea base SARIF para brownfield Día 1**, **mutación incremental por grafo AST Graphify**, **sidecars Cosign v3 offline** y cumplimiento **OpenVEX + OSCAL Multi-Marco** (`ISO 27001`, `SOC 2`, `EU CRA`, `DORA`).

---

## 1. Seguridad de Migraciones PostgreSQL 17 con Squawk (M47 / Gate 7)

- **Binario:** `squawk` preinstalado en `sinfallas/base-python-uv:3.15@sha256:<DIGEST>` (cero imágenes nuevas).
- **Ejecución:** Encadenado automáticamente en Gate 7 mediante `.agents/scripts/verify_pg_migration_safety.py`.
- **Salida:** Emite `.agents/.cache/sarif/squawk-migrations.sarif` (`SARIF 2.1.0`, saneado bajo `I4`/`SEC-06` sin fragmentos SQL).
- **Códigos de salida:** `0` PASS, `1` bloqueo de tabla o DDL destructivo, `2` error CLI, `20` cuando existen `0` migraciones SQL (`N/A`).

---

## 2. SAST Air-Gapped con OpenGrep (M48)

- **Imagen:** `sinfallas/base-sast-opengrep@sha256:<DIGEST>` (`LGPL-2.1`, cero telemetría, `--network none`).
- **Paquete de Reglas:** `42` reglas limpias `GPL-2.0-only` OWASP/ASVS en `11` paquetes / `12` lenguajes embebidas en `/opt/opengrep-rules` (incluyendo reglas HCL Terraform/OpenTofu: `unrestricted-ingress-cidr`, `public-s3-acl`, `unencrypted-storage`).
- **Invocación:** `./scripts/auditar-sast.sh`, `make qa-sast` o MCP `run_ephemeral_qa(stage="sast")`.
- **Salida:** `.agents/.cache/sarif/opengrep.sarif` saneado e ingerido automáticamente por `certify_11x_gate`, `qa-11x-ci-adapters`, `qa-11x-hub`, `qa-11x-ui` y `qa-11x-compliance-bundle`.

---

## 3. Línea Base SARIF Brownfield Día 1 (M45)

- **Contrato:** `.agents/sarif-baseline.json` validado contra `.agents/schemas/sarif-baseline.schema.json` (`"1.0"`).
- **Paridad Dual-Consumer:** Lógica idéntica en `sarif_baseline.py` (Python) y `sarifBaseline.ts` (MCP TypeScript).
- **Guardias Fail-Closed:**
  - TTL máximo de supresión `<= 90` días (las entradas expiradas bloquean la certificación).
  - Trinquete `--prune` que elimina hallazgos resueltos para reducir la deuda progresivamente.
  - **Nunca silenciables:** hallazgos `CRITICAL` y reglas de secretos/inyección (`SEC-03`, `SEC-04`, `SEC-06`, `SEC-10`, `OPS-SEC-001`, `gitleaks*`, `trufflehog*`) fallan cerrados aunque aparezcan en la línea base.

---

## 4. Mutación Incremental Guiada por Grafo AST Graphify (M46)

- **Contrato:** `.agents/.cache/mutation_summary.json` (`mutation-summary.v1.schema.json`, `"1.0"`, invariante `I8`).
- **Mecanismo:** `select_tests_by_blast_radius.py --emit-mutation-targets --write-summary` acota las corridas de mutación Capa 8 (`mutmut`, `Stryker`, etc.) a los símbolos afectados por el diff activo.
- **Escalamiento Automático `--full` (Fail-Closed):** Escala incondicionalmente a mutación completa cuando el cambio toca `>= 5` llamadores, módulos de seguridad/auth/RLS, ramas `main`/`release/*` o si falta `graphify-out/graph.json`.

---

## 5. Sidecars Desacoplados Cosign v3 Offline (M49)

- **Binario:** `cosign v3` embebido en `sinfallas/base-python-uv:3.15` (`--tlog-upload=false`, cero dependencia de red Fulcio/Rekor).
- **Invariante de Inmutabilidad (`I1`):** Los artefactos raíz (`pr_verdict_attestation.json`, `fleet.lock.json`, `bundle-manifest.json`, `provenance.intoto.jsonl`) permanecen **idénticos byte a byte**; las firmas viven exclusivamente en sidecars `<artefacto>.cosign.bundle`.
- **Higiene de Claves:** Tanto `cosign_sidecar.py` (`exit 2`) como `qa-11x-fleet-sync` / `qa-11x-compliance-bundle` (`exit 1`) rechazan claves privadas ubicadas dentro de cualquier worktree Git o symlink (`QA-COSIGN-KEY-IN-REPO`).
- **Verificación Directa en Hub:** [`qa-11x-hub`](repos/qa-11x-hub.md) verifica cabeceras `.cosign.bundle` ECDSA/Ed25519 (`X-QA11X-Cosign-Bundle`) offline en Python puro (`domain/cosign.py`) sin subprocesos.

---

## 6. OpenVEX y OSCAL Multi-Marco (EU CRA / ISO 27001 / SOC 2 / DORA)

- **OpenVEX (`v0.2.0`):** Registra justificaciones `not_affected` en `.openvex.json` en lugar de líneas amplias en `.trivyignore`. `scripts/auditar-infra.sh` incluye `.openvex.json` en su clave SHA-256 de caché y pasa `--vex .openvex.json` a Trivy.
- **OSCAL Multi-Marco (`qa-11x-compliance-bundle`):**
  - El valor predeterminado `--frameworks stig,asvs` se mantiene idéntico bit a bit al contrato base `v1.0.0`.
  - La opción `--frameworks iso27001,soc2,eu-cra,dora` (o `--frameworks all`) enriquece los resultados NIST OSCAL `1.1.3` y enlaza documentos OpenVEX `v0.2.0` directamente con controles **EU Cyber Resilience Act (EU-CRA)** e **ISO/IEC 27001:2022 A.8.8**.
  - La verificación de archivos impone un límite de extracción en streaming de `64 KiB` (anti-gzip-bomb) y aplica escaneo de secretos `SEC-06` sobre `bundle-manifest.json` y los sidecars `.cosign.bundle`.

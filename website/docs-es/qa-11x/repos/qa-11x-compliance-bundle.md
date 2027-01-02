# `qa-11x-compliance-bundle` — Empaquetador Determinista OSCAL, SLSA y OpenVEX

- **Repositorio:** [`tecno-consultores/qa-11x-compliance-bundle`](https://github.com/tecno-consultores/qa-11x-compliance-bundle)
- **Distribución:** [GitHub Releases](https://github.com/tecno-consultores/qa-11x-compliance-bundle/releases/latest) · PPA Ubuntu en vivo [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) (`noble`, `resolute`) · **Stack:** Python 3.15 stdlib puro (`dependencies = []`) + wrapper Bash (`scripts/compliance-bundle.sh`) · Licencia MIT

---

## Propósito y Determinismo Sin Código Fuente

`qa-11x-compliance-bundle` compila artefactos QA-11X locales en modo solo lectura en **paquetes de evidencia bit-a-bit deterministas y sin código fuente** dentro de Docker `--network none --read-only` (`sinfallas/base-python-uv:3.15`):
- **Salidas Deterministas:** UUIDv5 determinista desde `NAMESPACE_QA11X`, `.tar.gz` reproducible (`PAX_FORMAT`, `mtime=0`, `uid=0`, `gid=0`, `mode=0644`, `compresslevel=9`) y rechazo estricto de claves JSON duplicadas.
- **Cero Código Fuente y Endurecimiento (`SEC-06`):** Verifica ausencia de fragmentos de código, redacta secretos y rutas `<LOCAL_HOME>`, escanea `bundle-manifest.json` y sidecars `.cosign.bundle` contra fugas `SEC-06`, impone un tope de extracción en streaming de `64 KiB` (anti-gzip-bomb), usa `pwd -P` físico + rechazo de `:` en rutas y guardas anti-symlink en `--cosign-key`/`--cosign-pub`/`--bundle`, endurece `_cosign.py` (`QA11X_COSIGN_BIN`, `timeout=60`, redacción de `COSIGN_PASSWORD` y separador `--`), aplica verificación Cosign fail-closed en `verify_lab.py`, neutraliza inyección de fórmulas CSV (`=`, `+`, `-`, `@`, `\t`, `\r`) e incluye `.agents/boundaries.json` junto a un laboratorio offline `QA-LAB-11X-STD` de `5` escenarios.
- **Entradas Recolectadas (`:ro`):** `pr_verdict_attestation.json`, `*.sarif`, `ci_gate_result.json`, specs EARS `*.spec.md`, FINOS CALM `*.calm.json`, SBOM CycloneDX (`*.cdx.json`), OpenVEX `.openvex.json` (`v0.2.0`), `fleet.lock.json`, `mutation_summary.json` y `sarif-baseline.json`.

## Artefactos de Evidencia Generados (5 Centrales + Sidecars Cosign)

1. **`oscal-assessment-results.json`:** **NIST OSCAL v1.1.3** mapeando `51` reglas `SEC-*`/`QA-*`/`UI-*` a DISA ASD STIG V6R5, OWASP ASVS 5.0 y `--frameworks iso27001,soc2,eu-cra,dora` (o `all`).
2. **`traceability-matrix.json` y `.csv`:** Matriz de requisitos EARS `REQ-NNN` enlazados a implementación y pruebas (`schema_version: 1`).
3. **`provenance.intoto.jsonl`:** JSONL **in-toto v1** de 2 líneas combinando `slsa.dev/provenance/v1` y `slsa.dev/verification_summary/v1` (`slsaVersion: "1.1"`, `verifiedLevels: ["QA_11X_VERIFIED"]`).
4. **`EXECUTIVE_AUDIT_REPORT.md`:** Reporte ejecutivo en `--lang en|es`.
5. **`bundle-manifest.json`:** Manifiesto SHA-256 (`schema_version: 1`, `hmac_sha256` opcional firmado/verificado estrictamente mediante **`COMPLIANCE_SIGNING_KEY`** en `provenance.py`, mientras **`QA11X_ATTESTATION_KEY`** en `collectors.py` verifica exclusivamente el `pr_verdict_attestation.json` de entrada, más sidecars desacoplados `bundle-manifest.json.cosign.bundle` y `provenance.intoto.jsonl.cosign.bundle` bajo `I1`).

## Comandos CLI y Códigos de Salida

```bash
# Opcional: instalar a nivel de sistema en Ubuntu 24.04 LTS (noble) / 26.04 LTS (resolute) vía Launchpad PPA DEB822 + myapt
sudo myapt install qa-11x-compliance-bundle

# Generar paquete determinista multi-marco + archivo + sidecars Cosign v3 offline (--timestamp ISO-8601 opcional)
./scripts/compliance-bundle.sh build \
  --repo /ruta/repo --output ./dist/bundle \
  --frameworks all --lang es --archive --timestamp 2026-12-20T00:00:00Z \
  --cosign-key /externo/cosign.key --json

# Verificar integridad del paquete/tar.gz, higiene sin código, HMAC y Cosign offline (soporta --limit N / --full)
./scripts/compliance-bundle.sh verify \
  --bundle ./dist/bundle --require-signature \
  --cosign-pub /externo/cosign.pub --require-cosign --json --limit 20

# Inspeccionar resumen del paquete
./scripts/compliance-bundle.sh inspect --bundle ./dist/bundle --json
```

Códigos de salida: `0` PASS, `1` error de manipulación/verificación/evidencia faltante/`QA-COSIGN-KEY-IN-REPO`, `2` error CLI.

<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (C) 2026 Tecno Consultores -->

# 🔐 Política de Seguridad — `docs-11x`

> 🌐 **Idioma:** [🇬🇧 Read in English](SECURITY.md) · **Español (Espejo)**

## 1. Invariantes de Seguridad

1. **Cero Secretos en Texto Claro (`SEC-06`):** `.env.cloudflare` y llaves privadas están excluidos en `.gitignore`, auditados por `scripts/verificar-secretos.sh` y verificados por `scripts/validate-docs.py`. `scripts/deploy-cloudflare.sh` aborta con exit `2` si `.env.cloudflare` tiene permisos más abiertos que `0600`.
2. **Cero Filtración de Especificaciones Internas:** `docs/specs/` permanece aislado fuera de `docs_dir`; `validate-docs.py`, `generate-llms-txt.py`, `make docs-check` y `tests/lab/` fallan cerrados ante cualquier referencia o artefacto `*spec*`.
3. **Cabeceras Edge Endurecidas (OWASP OSHP):** `website/docs/_headers` aplica `Content-Security-Policy`, `Strict-Transport-Security`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy`, `COOP` y `CORP`, sin fuentes web externas (`font = false`).
4. **Contenedores Efímeros Rule Zero:** Compilaciones, pruebas, escaneos y despliegues corren en contenedores no-root pineados `read_only: true` (`cap_drop: [ALL]`, `no-new-privileges:true`, `--network none` offline, montaje `:ro` de `site/` en despliegue).
5. **CI Solo Lectura y Soberanía Local (`QA-GIT-GATE-01`):** `.github/workflows/ci.yml` opera exclusivamente con `permissions: contents: read`, `persist-credentials: false` y Actions pineadas por SHA-40. Ningún workflow remoto posee tokens de despliegue ni ejecuta `git push`.

## 2. Versiones Soportadas

| Versión | Soporte de Seguridad |
| :--- | :---: |
| `v1.0.x` (`main`) | Activo |

## 3. Reportar una Vulnerabilidad

**NO** abras issues públicos en GitHub para posibles vulnerabilidades. Repórtalas de forma privada a **Seguridad de Tecno Consultores**:
- **Correo:** `soporte@tecnoconsultores.net` (asunto: `[SECURITY][docs-11x] <resumen conciso>`)
- **Acuse inicial:** en menos de `48 horas`.

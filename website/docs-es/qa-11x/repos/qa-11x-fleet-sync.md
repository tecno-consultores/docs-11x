# `qa-11x-fleet-sync` — Flota OCI Multi-Arch y Rotador Fail-Closed

- **Repositorio:** [`tecno-consultores/qa-11x-fleet-sync`](https://github.com/tecno-consultores/qa-11x-fleet-sync)
- **Distribución:** [GitHub Releases](https://github.com/tecno-consultores/qa-11x-fleet-sync/releases/latest) · PPA Ubuntu en vivo [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) (`noble`, `resolute`) · **Stack:** Python stdlib puro (`dependencies = []`) + wrapper Bash (`scripts/fleet-sync.sh`) · Licencia MIT

---

## Propósito e Inventario de Flota

`qa-11x-fleet-sync` verifica digests OCI multi-arquitectura en vivo, ejecuta pruebas serializadas de contrato en runtime y compuertas Trivy (`max_high: 0`, `max_critical: 0`), rota pines `@sha256:` atómicamente en múltiples repositorios y exporta `dist/fleet.lock.json` (`schema_version: "1.0"`) sellado criptográficamente.

`fleet-manifest.json` rastrea **47 imágenes OCI** en 3 grupos: `23` `qa-11x` (incluyendo `opentofu-1.13`, `terraform-1.17` y `sast-opengrep` multi-arch), `16` `third-party` y `8` `ops-11x`.

## Comandos CLI y Códigos de Salida

```bash
# Opcional: instalar a nivel de sistema en Ubuntu 24.04 LTS (noble) / 26.04 LTS (resolute) vía PPA DEB822 + myapt
sudo myapt install qa-11x-fleet-sync

# Comprobar digests en registro vivo contra fleet-manifest.json (Anti-SSRF endurecido; soporta --limit N / --full)
./scripts/fleet-sync.sh check --group qa-11x --json
./scripts/fleet-sync.sh check --group ops-11x --json --limit 20

# Auditoría de solo lectura sobre fuentes Docker QA aguas arriba (confinada por SEC-PATH-01)
./scripts/fleet-sync.sh audit-sources --docker-qa-dir /ruta/docker-qa --include-matrix --json

# Ejecutar probes de contrato serializados y certificación Trivy (en línea o air-gap con BD offline y tarball)
./scripts/fleet-sync.sh verify-contracts --group qa-11x --all
./scripts/fleet-sync.sh verify-contracts --group qa-11x --trivy-cache-dir /var/cache/trivy \
  --offline-trivy-db --image-tarball /ruta/imagen.tar

# Simular (--strict sale con código 10 si hay drift), emitir reporte Markdown SEC-06 o aplicar rotación @sha256:
./scripts/fleet-sync.sh rotate --dry-run --strict --repo ../qa-testing-blueprints \
  --report-md rotation-report.md --json
./scripts/fleet-sync.sh rotate --apply --repo ../qa-testing-blueprints

# Exportar fleet.lock.json determinista (+ .sha256, .hmac opcional y .cosign.bundle offline)
./scripts/fleet-sync.sh export-lock --output dist/fleet.lock.json --cosign-key /ruta/externa/key.pem --json

# Verificar integridad del lockfile y sidecar Cosign v3 offline (--network none)
./scripts/fleet-sync.sh verify-lock --lockfile dist/fleet.lock.json --cosign-pub /ruta/pub.pem --require-cosign --json

# Verificar firmas Cosign de imágenes OCI por grupo de manifiesto (qa-11x | third-party | ops-11x)
./scripts/fleet-sync.sh verify-cosign --pub /etc/qa11x/cosign.pub --group qa-11x --json
```

| Código | Significado |
| :---: | :--- |
| `0` | PASS / OK |
| `1` | Error CLI, caché no certificada, fallo de integridad o rotación bloqueada |
| `10` | `DRIFT_STALE` detectado por `check` o deriva detectada por `rotate --strict` |
| `20` | `BROKEN_404`, `ARCH_MISMATCH` o error de transporte en `check` |

## Guardias de Seguridad Fail-Closed

- **Anti-SSRF y Aislamiento de Registro (`SEC-SSRF-01`):** Solo HTTPS, bloquea credenciales en URL, localhost, IPs de metadatos, RFC1918, CGNAT `100.64.0.0/10` e IPv4 embebido en IPv6; fija la conexión TCP a la IP validada con SNI TLS, limita redirecciones (`<= 5`), reintenta errores HTTP OCI transitorios (`429`/`502`/`503`/`504`), restringe Basic Auth de Docker Hub estrictamente a hosts de Docker Hub, indexa la caché de tokens por `target_host`, elimina `Authorization` cross-origin, valida por regex el `config.digest` OCI, impone guardia `root:*`, guardas anti-symlink y manifiesto solo-lectura más trap seguro en `fleet-sync.sh` y limita respuestas (`<= 8 MiB`).
- **Rotación Fail-Closed (`R2`) y Laboratorio Offline:** Las escrituras atómicas usan `0o644` por defecto preservando `0o600` en la caché de certificación (directorio `0700` / archivo `0600`, TTL 24h, verificada con pruebas de TTL 3 fases y concurrencia atómica) y artefactos HMAC, enlazando `manifest_sha256` y firma HMAC opcional (`FLEET_SIGNING_KEY`). `rotate --apply` omite archivos históricos (`CHANGELOG*.md`, `manifest.json`, `graphify-out/**`), ejecuta `git ls-files` con `timeout=30` y reancla `manifest_sha256` atómicamente. Incluye `.agents/boundaries.json` y un laboratorio offline `QA-LAB-11X-STD` de `5` escenarios (incl. trampa SSRF 0-byte a `127.0.0.1`).
- **Trivy Air-Gap, Auditoría de Fuentes y Reportes de Rotación:** `verify-contracts` soporta `--trivy-cache-dir`, `--offline-trivy-db` y `--image-tarball` (`tarball_mode=1`) para certificación Trivy totalmente air-gapped; `audit-sources` (`src/fleet_sync/source_audit.py`, `SEC-PATH-01`) audita en solo lectura árboles fuente Docker QA aguas arriba; `rotate --strict` sale con código `10` ante deriva en dry-run y `--report-md <ruta>` (`src/fleet_sync/reporting.py`, seguro `SEC-06`) emite resúmenes Markdown de rotación (ambos módulos registrados en `packaging/deb-payloads/qa-11x-fleet-sync/MANIFEST.json`).
- **Cosign Offline (`I1`):** Impone guarda `QA11X_COSIGN_BIN`, `timeout=60`, redacción de `COSIGN_PASSWORD` y terminador `--`; rechaza llaves privadas dentro de árboles Git o symlinks (`QA-COSIGN-KEY-IN-REPO`, `exit 1`) y escribe sidecars `.cosign.bundle` sin mutar `fleet.lock.json`. `check` soporta `--workers`/`--timeout`/`--output`/`--limit`/`--full` y todos los comandos `fleet_sync.cli` soportan `--limit <N>` (por defecto `20`) y `--full` (`QA-AI-TOKEN-ECON-01`).

# `qa-11x-fleet-sync` — Flota OCI Multi-Arch y Rotador Fail-Closed

- **Repositorio:** [`tecno-consultores/qa-11x-fleet-sync`](https://github.com/tecno-consultores/qa-11x-fleet-sync)
- **Distribución:** [GitHub Releases](https://github.com/tecno-consultores/qa-11x-fleet-sync/releases/latest) · PPA Ubuntu en vivo [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) (`noble`, `resolute`) · **Stack:** Python stdlib puro (`dependencies = []`) + wrapper Bash (`scripts/fleet-sync.sh`) · Licencia MIT

---

## Propósito e Inventario de Flota

`qa-11x-fleet-sync` verifica digests OCI multi-arquitectura en vivo, ejecuta pruebas serializadas de contrato en runtime y compuertas Trivy (`max_high: 0`, `max_critical: 0`), rota pines `@sha256:` atómicamente en múltiples repositorios y exporta `dist/fleet.lock.json` (`schema_version: "1.0"`) sellado criptográficamente.

`fleet-manifest.json` rastrea **45 imágenes OCI** en 3 grupos: `21` `qa-11x`, `16` `third-party` y `8` `ops-11x`.

## Comandos CLI y Códigos de Salida

```bash
# Opcional: instalar a nivel de sistema en Ubuntu 24.04 LTS (noble) / 26.04 LTS (resolute) vía Launchpad PPA
sudo add-apt-repository ppa:sinfallas/stuff
sudo apt update && sudo apt install qa-11x-fleet-sync

# Comprobar digests en registro vivo contra fleet-manifest.json (Anti-SSRF endurecido; soporta --limit N / --full)
./scripts/fleet-sync.sh check --group qa-11x --json
./scripts/fleet-sync.sh check --group ops-11x --json --limit 20

# Ejecutar probes de contrato serializados y certificación Trivy (QA_MAX_CONCURRENT_CONTAINERS=1)
./scripts/fleet-sync.sh verify-contracts --group qa-11x --all

# Simular o aplicar rotación fail-closed de @sha256: (requiere caché certificada <=24h)
./scripts/fleet-sync.sh rotate --dry-run --repo ../qa-testing-blueprints --json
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
| `10` | `DRIFT_STALE` detectado por `check` |
| `20` | `BROKEN_404`, `ARCH_MISMATCH` o error de transporte en `check` |

## Guardias de Seguridad Fail-Closed

- **Anti-SSRF y Aislamiento de Registro (`SEC-SSRF-01`):** Solo HTTPS, bloquea credenciales en URL, localhost, IPs de metadatos, RFC1918, CGNAT `100.64.0.0/10` e IPv4 embebido en IPv6; fija la conexión TCP a la IP validada con SNI TLS, limita redirecciones (`<= 5`), restringe Basic Auth de Docker Hub estrictamente a hosts de Docker Hub, indexa la caché de tokens por `target_host`, elimina `Authorization` cross-origin, valida por regex el `config.digest` OCI, impone guardia `root:*` y trap seguro en `fleet-sync.sh` y limita respuestas (`<= 8 MiB`).
- **Rotación Fail-Closed (`R2`) y Laboratorio Offline:** La caché de certificación (directorio `0700` / archivo `0600`, TTL 24h, verificada con pruebas de TTL 3 fases y concurrencia atómica) enlaza `manifest_sha256` y firma HMAC opcional (`FLEET_SIGNING_KEY`). `rotate --apply` omite archivos históricos (`CHANGELOG*.md`, `manifest.json`, `graphify-out/**`) y reancla `manifest_sha256` atómicamente. Incluye `.agents/boundaries.json` y un laboratorio offline `QA-LAB-11X-STD` de `5` escenarios (incl. trampa SSRF 0-byte a `127.0.0.1`).
- **Cosign Offline (`I1`):** Rechaza llaves privadas dentro de árboles Git o symlinks (`QA-COSIGN-KEY-IN-REPO`, `exit 1`) y escribe sidecars `.cosign.bundle` sin mutar `fleet.lock.json`. Todos los comandos `fleet_sync.cli` soportan `--limit <N>` (por defecto `20`) y `--full` (`QA-AI-TOKEN-ECON-01`).

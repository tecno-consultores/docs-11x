# Catálogo de Imágenes Docker (Uso Independiente y QA-11X)

Tecno Consultores publica una familia de **imágenes de contenedores endurecidas y multi-arquitectura** bajo [`hub.docker.com/u/sinfallas`](https://hub.docker.com/u/sinfallas). Aunque estas imágenes impulsan la capa de ejecución Regla Cero de **QA-11X** y **Ops-11X**, **todas las imágenes utilitarias y `base-*` funcionan 100% de forma independiente** en cualquier proyecto local, archivo Docker Compose o pipeline CI/CD — **sin instalar toolchains en tu host** y **sin necesidad de adoptar QA-11X**.

!!! tip "Independientes Primero, Endurecidas por Defecto"
    - Empieza con un comando sencillo `docker run --rm -u "$(id -u):$(id -g)" -v "$(pwd):/workspace" ...` en tu equipo local.
    - Añade `--network none --read-only --cap-drop=ALL --security-opt=no-new-privileges:true --tmpfs /tmp:rw,exec,nosuid,nodev` cuando quieras ejecución estrictamente aislada sin red en CI.
    - En pipelines de CI/CD de producción, resuelve y fija siempre digests inmutables (`@sha256:<DIGEST>`) mediante `docker buildx imagetools inspect` o [`qa-11x-fleet-sync`](repos/qa-11x-fleet-sync.md).

---

## 1. Imágenes Independientes por Lenguaje y Pruebas

| Imagen (Docker Hub) | Runtime / Stack | Herramientas Clave Preinstaladas | Tags de Rama | Arquitecturas | Código Fuente |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [`sinfallas/base-python-uv`](https://hub.docker.com/r/sinfallas/base-python-uv) | Python (`slim-trixie`) | `uv`, `ruff`, `pytest`, `mypy`, `pyrefly`, `bandit`, `radon`, `mutmut`, `pip-audit`, `cyclonedx-py`, `squawk`, `cosign`, `zizmor`, `deepeval`, `pact-python`, `tesseract-ocr` | `latest`, `3.15`–`3.11` | `amd64`, `arm64` | [`base-pyhton-uv`](https://github.com/tecno-consultores/base-pyhton-uv) |
| [`sinfallas/base-node-ionic`](https://hub.docker.com/r/sinfallas/base-node-ionic) | Node.js + `pnpm` + Ionic (`slim`) | `pnpm`, `@ionic/cli`, `tsc`, `vue-tsc`, `eslint`, `prettier`, `markdownlint-cli2`, `cyclonedx-npm`, `promptfoo`, `calm`, `pact` *(se elimina `npm` integrado; `npm-shield.sh` exige `pnpm`)* | `latest`, `26`, `24`, `22` | `amd64`, `arm64` | [`base-node-ionic`](https://github.com/tecno-consultores/base-node-ionic) |
| [`sinfallas/base-go`](https://hub.docker.com/r/sinfallas/base-go) | Go (`trixie`) | `go vet`, `golangci-lint` (v2), `govulncheck`, `gocov`, `gocov-xml`, `gcov2lcov`, `gremlins`, `sqlc`, `goose`, `migrate`, `cyclonedx-gomod` | `latest`, `1.27`, `1.26` | `amd64`, `arm64` | [`base-go`](https://github.com/tecno-consultores/base-go) |
| [`sinfallas/base-rust`](https://hub.docker.com/r/sinfallas/base-rust) | Rust `stable` (`slim-trixie`) | `rustfmt`, `clippy`, `llvm-tools-preview`, `cargo-llvm-cov`, `cargo-mutants`, `cargo-deny`, `cargo-cyclonedx`, `sqlx-cli` (`rustls`), `sccache` | `latest`, `stable` | `amd64`, `arm64` | [`base-rust`](https://github.com/tecno-consultores/base-rust) |
| [`sinfallas/base-java`](https://hub.docker.com/r/sinfallas/base-java) | Eclipse Temurin JDK LTS (`noble`) | Apache Maven, Gradle, CLIs independientes `Checkstyle`, `PMD`, `SpotBugs` + `FindSecBugs` (`/opt/qa11x-java`) | `latest`, `25`, `21` | `amd64`, `arm64` | [`base-java`](https://github.com/tecno-consultores/base-java) |
| [`sinfallas/base-dotnet`](https://hub.docker.com/r/sinfallas/base-dotnet) | .NET SDK (`11` STS / `10` LTS) | `dotnet format`, analizadores Roslyn del SDK, `dotnet-ef`, `dotnet-stryker` (`Stryker.NET`), `dotnet-CycloneDX` | `latest`, `11`, `10` | `amd64`, `arm64` | [`base-dotnet`](https://github.com/sinfallas/base-dotnet) |
| [`sinfallas/basephpcomposer`](https://hub.docker.com/r/sinfallas/basephpcomposer) | PHP-FPM + Composer (`trixie-slim` + Sury) | `php-fpm` (`:9000`), `composer` v2, `phpstan`, `phpunit`, `pcov`, `pdo_pgsql`, `pdo_sqlite`, `redis`, `gd`, `intl`, `Zend OPcache` | `latest`, `8.5`–`8.2` | `amd64`, `arm64` | [`basephpcomposer`](https://github.com/tecno-consultores/basephpcomposer) |
| [`sinfallas/base-bash-qa`](https://hub.docker.com/r/sinfallas/base-bash-qa) | QA para Bash (`ubuntu:26.04`) | `bats-core` + 4 librerías auxiliares (`/opt/bats-libs`), `shellcheck`, `shfmt`, `kcov`, `yamllint`, `actionlint`, `docker-compose` independiente, `jq` | `latest` | `amd64`, `arm64`, `arm/v7` | [`base-bash-qa`](https://github.com/sinfallas/base-bash-qa) |

!!! note "Alternativa Poetry para Python"
    Los proyectos estandarizados con Poetry también pueden usar [`sinfallas/base-python-poetry`](https://hub.docker.com/r/sinfallas/base-python-poetry) (`amd64`, `arm64`; rama `3.15`). Para proyectos nuevos, [`sinfallas/base-python-uv`](https://hub.docker.com/r/sinfallas/base-python-uv) es la opción recomendada por defecto.

---

## 2. Imágenes de Seguridad, API BDD, Grafo AST y Móvil

| Imagen (Docker Hub) | Propósito | Herramientas Clave Preinstaladas | Tags de Rama | Arquitecturas | Código Fuente |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [`sinfallas/base-sast-opengrep`](https://hub.docker.com/r/sinfallas/base-sast-opengrep) | SAST semántico offline (SARIF 2.1.0) | Binario ELF nativo `opengrep` (LGPL-2.1, sin telemetría) + 42 reglas curadas offline OWASP Top 10 / ASVS 5.0 / CWE para 12 lenguajes (`/opt/opengrep-rules`) | `latest` *(ver tag de motor en Hub)* | `amd64`, `arm64` | [`base-sast-opengrep`](https://github.com/tecno-consultores/base-sast-opengrep) |
| [`sinfallas/karatelabs`](https://hub.docker.com/r/sinfallas/karatelabs) | Runner BDD API Karate Labs offline | OpenJDK, Apache Maven, plantilla Karate con caché Maven precalentada (`/opt/m2/repository`) | `latest` *(ver tag de release en Hub)* | `amd64`, `arm64` | [`karate-labs-docker`](https://github.com/tecno-consultores/karate-labs-docker) |
| [`sinfallas/remote-graphify`](https://hub.docker.com/r/sinfallas/remote-graphify) | Grafo de Conocimiento AST y Servidor MCP | `graphify`, `graphifyy`, servidor `graphify-mcp` HTTP/SSE (`:8080/mcp`) con 28 extras preinstalados sobre `python:3.15-slim-trixie` | `latest` | `amd64`, `arm64` | [`remote-graphify`](https://github.com/tecno-consultores/remote-graphify) |
| [`sinfallas/base-mobile-appium`](https://hub.docker.com/r/sinfallas/base-mobile-appium) | Runner Móvil W3C y Puente Appium | Node.js `26`, `pnpm`, `tsc`, OpenJDK `21`, Android SDK `36` (`adb`, `aapt2`, `apksigner`, `zipalign`), Appium (`uiautomator2`, `xcuitest`), WebdriverIO | `latest`, `26` | `amd64`, `arm64` | [`base-mobile-appium`](https://github.com/tecno-consultores/base-mobile-appium) |
| [`sinfallas/base-flutter`](https://hub.docker.com/r/sinfallas/base-flutter) | Runner QA Flutter/Dart sin interfaz gráfica | Flutter SDK, `dart format`, `dart analyze`, `flutter test`, `lcov`, `libsqlite3-dev`, `mutation_test` | `latest`, `stable`, `3.50` | `amd64`, `arm64` | [`flutter-builder`](https://github.com/tecno-consultores/flutter-builder) |
| [`sinfallas/flutter-debug`](https://hub.docker.com/r/sinfallas/flutter-debug) | Depuración USB Android interactiva no-root | Hereda `base-flutter` + OpenJDK `21`, Android SDK `36`, NDK, CMake, `usbutils` para `flutter run` + Hot Reload sin `--privileged` | `latest`, `stable`, `3.50` | `amd64` | [`flutter-builder`](https://github.com/tecno-consultores/flutter-builder) |
| [`sinfallas/flutter-builder`](https://hub.docker.com/r/sinfallas/flutter-builder) | Compilador APK / AAB y Publicación Play | Flutter SDK, OpenJDK `21`, Gradle, Android SDK `36` / NDK, Ruby + `fastlane`, `awscli` | `latest` | `amd64` | [`flutter-builder`](https://github.com/tecno-consultores/flutter-builder) |

---

## 3. Imágenes de Infraestructura como Código (IaC) y Operaciones

| Imagen (Docker Hub) | Rol | Herramientas Clave Preinstaladas | Tags de Rama | Arquitecturas | Código Fuente |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [`sinfallas/base-opentofu`](https://hub.docker.com/r/sinfallas/base-opentofu) | Runner QA OpenTofu mínimo no-root | `tofu`, `tflint`, `conftest` OPA/Rego (sin credenciales cloud ni demonios) | `latest`, `stable`, `1.13` | `amd64`, `arm64` | [`opentofu-all-in-one`](https://github.com/tecno-consultores/opentofu-all-in-one) |
| [`sinfallas/base-terraform`](https://hub.docker.com/r/sinfallas/base-terraform) | Runner QA Terraform mínimo no-root | `terraform` (`BUSL-1.1`), `tflint`, `conftest` OPA/Rego (sin credenciales cloud ni demonios) | `latest`, `stable`, `1.17` | `amd64`, `arm64` | [`terraform-all-in-one`](https://github.com/tecno-consultores/terraform-all-in-one) |
| [`sinfallas/opentofu-all-in-one`](https://hub.docker.com/r/sinfallas/opentofu-all-in-one) | Servidor OpenTofu + SemaphoreUI todo-en-uno | `tofu`, `awscli` v2, `google-cloud-cli`, `ansible`, `semaphoreui` (`:3000`), `configuraraws` | `latest` | `amd64`, `arm64` | [`opentofu-all-in-one`](https://github.com/tecno-consultores/opentofu-all-in-one) |
| [`sinfallas/terraform-all-in-one`](https://hub.docker.com/r/sinfallas/terraform-all-in-one) | Servidor Terraform + SemaphoreUI todo-en-uno | `terraform` (+ proveedor AWS pre-cacheado), `awscli` v2, `google-cloud-cli`, `ansible`, `semaphoreui` (`:3000`), `configuraraws` | `latest` | `amd64`, `arm64` | [`terraform-all-in-one`](https://github.com/tecno-consultores/terraform-all-in-one) |
| [`sinfallas/base-ops-11x`](https://hub.docker.com/r/sinfallas/base-ops-11x) | Runner soberano de verificación Ops-11X | `tofu`, `tflint`, `sops`, `age`, `conftest`, `trivy`, `restic`, `zstd`, `cosign`, `squawk`, `gitleaks`, `greenmask`, CLI `ops-11x` | `latest` | `amd64` *(`arm64` multi-arch pendiente)* | [`ops-11x`](https://github.com/tecno-consultores/ops-11x) |

!!! info "Imágenes de Aplicación vs. Imágenes Utilitarias Independientes"
    Las imágenes de servicios/UI de producto como `sinfallas/qa-11x-hub-{api,web}` y `sinfallas/hostgrid-{server,web,relay}` están diseñadas para desplegarse mediante sus stacks oficiales de Docker Compose endurecidos, no de forma aislada con `docker run`. Consulta [`qa-11x-hub`](repos/qa-11x-hub.md) y [Despliegue de HostGrid](../hostgrid/quickstart-and-deployment.md).

---

## 4. Patrones de Uso Independiente

### Nivel 1 — Uso Local Cotidiano (Sin Instalar Nada en el Host)

Mapea tu UID/GID local (`-u "$(id -u):$(id -g)"`) y define `HOME=/tmp` para que cualquier reporte o caché generado pertenezca siempre a tu usuario:

```bash
# Lint + pruebas de Python
docker run --rm -u "$(id -u):$(id -g)" -e HOME=/tmp \
  -v "$(pwd):/app" -w /app \
  sinfallas/base-python-uv:3.15 \
  bash -euo pipefail -c "ruff check . && pytest"

# Escaneo SAST offline multi-lenguaje (OpenGrep)
docker run --rm -u "$(id -u):$(id -g)" \
  -v "$(pwd):/src:ro" -w /src \
  sinfallas/base-sast-opengrep:latest \
  opengrep scan --config /opt/opengrep-rules /src
```

### Nivel 2 — Precalentado de Caché + Modo Aislado sin Red (`--network none --read-only`)

En ecosistemas compilados o con cachés de dependencias (Go, Rust, Java, .NET, Flutter, OpenTofu/Terraform), descarga dependencias una vez con red hacia un directorio local y luego móntalo **en solo lectura (`:ro`)** con `--network none --read-only`:

| Ecosistema | Variable de Caché | Montaje Recomendado (Paso Offline) |
| :--- | :--- | :--- |
| **Go (`base-go`)** | `GOMODCACHE=/go/pkg/mod`, `GOCACHE=/tmp/go-build` | `-v "${HOME}/.cache/gomod:/go/pkg/mod:ro"` |
| **Rust (`base-rust`)** | `CARGO_HOME=/cargo`, `CARGO_TARGET_DIR=/tmp/target` | `-v "${HOME}/.cache/cargo:/cargo:ro"` |
| **Java Maven (`base-java`)** | `MAVEN_OPTS="-Duser.home=/tmp -Dmaven.repo.local=/m2/repository"` | `-v "${HOME}/.m2/repository:/m2/repository:ro"` |
| **.NET (`base-dotnet`)** | `NUGET_PACKAGES=/nuget/packages`, `DOTNET_CLI_HOME=/tmp` | `-v "${HOME}/.cache/nuget:/nuget/packages:ro"` |
| **Flutter (`base-flutter`)** | `PUB_CACHE=/pub-cache` | `-v "${HOME}/.cache/pub-cache:/pub-cache:ro"` |
| **OpenTofu / Terraform** | `TF_PLUGIN_CACHE_DIR=/tofu/plugin-cache` *(o `/terraform/plugin-cache`)* | `-v "${HOME}/.cache/tofu-plugins:/tofu/plugin-cache:ro"` |

```bash
# Ejemplo: lint y pruebas Go con -race 100% offline y en solo lectura
docker run --rm --restart=no --network none --read-only \
  --cap-drop=ALL --security-opt=no-new-privileges:true \
  --tmpfs /tmp:rw,exec,nosuid,nodev \
  -u "$(id -u):$(id -g)" \
  -e HOME=/tmp \
  -e GOMODCACHE=/go/pkg/mod \
  -e GOCACHE=/tmp/go-build \
  -e GOLANGCI_LINT_CACHE=/tmp/golangci-cache \
  -v "$(pwd):/workspace" \
  -v "${HOME}/.cache/gomod:/go/pkg/mod:ro" \
  -w /workspace \
  sinfallas/base-go:1.27 \
  bash -euo pipefail -c "go vet -mod=readonly ./... && golangci-lint run --modules-download-mode=readonly ./... && go test -mod=readonly -race ./..."
```

### Nivel 3 — Flujos Especializados Independientes

- **Depuración USB Android Interactiva (`sinfallas/flutter-debug`):** Inicia `adb start-server` en tu host Linux y ejecuta el contenedor con `--network host --cap-drop=ALL --security-opt=no-new-privileges:true` (sin `--privileged`), o utiliza passthrough USB directo (`--device-cgroup-rule='c 189:* rmw'` + grupo `plugdev`). Consulta `README-debug.md` en [`tecno-consultores/flutter-builder`](https://github.com/tecno-consultores/flutter-builder).
- **Caja de Herramientas CLI puntual (`sinfallas/opentofu-all-in-one` / `sinfallas/terraform-all-in-one`):** Por defecto estas imágenes arrancan SemaphoreUI en el puerto `3000`. Sobrescribe el entrypoint con `--entrypoint /bin/bash` para ejecutar `tofu`, `terraform`, `aws`, `gcloud` o `ansible` directamente contra `-v "$(pwd):/recursos"`.
- **Servidor MCP de Grafo AST (`sinfallas/remote-graphify`):** Extrae primero offline (`graphify extract . --code-only --allow-dedup-shrink && graphify cluster-only .`) y luego sirve `./graphify-out` en solo lectura en `127.0.0.1:8080/mcp`.

---

## 5. CI/CD y Fijación por Digest

Los tags mutables (`:latest`, `:3.15`, `:stable`) son cómodos para pruebas locales. En pipelines de CI/CD automatizados (GitHub Actions, GitLab CI, Bitbucket Pipelines), resuelve y fija siempre digests inmutables:

```bash
# Resolver el digest multi-arquitectura actual antes de fijarlo
docker buildx imagetools inspect sinfallas/base-python-uv:3.15 --format '{{json .Manifest.Digest}}'
```

```yaml
# Ejemplo en GitLab CI / paso genérico con fijación por digest
python-qa:
  image: sinfallas/base-python-uv:3.15@sha256:<DIGEST>
  script:
    - ruff check src tests
    - mypy --strict --cache-dir=/tmp/mypy src
    - pytest --cov=src --cov-branch --cov-fail-under=95 tests
```

Para automatizar la rotación de digests en múltiples repositorios con lockfiles firmados, consulta [`qa-11x-fleet-sync`](repos/qa-11x-fleet-sync.md) y [`qa-11x-ci-adapters`](repos/qa-11x-ci-adapters.md).

---

## Guías Relacionadas

- [Blueprints Políglotas (16 Stacks)](blueprints.md) — toolchains QA-11X por stack e imágenes verificadas de la flota.
- [Solución de Problemas Docker Regla Cero](docker-troubleshooting.md) — permisos UID `10001`, salidas OOM (`137`), builds pnpm `SEC-09` y limpieza de cachés.
- [Inicio Rápido QA-11X](quickstart.md) — flujo completo opcional de 13 capas usando estas imágenes.
- [Docker Hub MCP](../dockerhub-mcp/index.md) — inspección de solo lectura del registro, auditoría de tags y verificación de digests.

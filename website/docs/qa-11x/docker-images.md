# Docker Images Catalog (Standalone & QA-11X)

Tecno Consultores publishes a family of **hardened, multi-architecture container images** under [`hub.docker.com/u/sinfallas`](https://hub.docker.com/u/sinfallas). Although these images power the **QA-11X** and **Ops-11X** Rule Zero execution layer, **every utility and `base-*` image works 100% standalone** in any local project, Docker Compose file, or CI/CD pipeline — with **zero host toolchain installs** and **no QA-11X setup required**.

!!! tip "Standalone First, Hardened by Default"
    - Start with a simple `docker run --rm -u "$(id -u):$(id -g)" -v "$(pwd):/workspace" ...` command on your workstation.
    - Add `--network none --read-only --cap-drop=ALL --security-opt=no-new-privileges:true --tmpfs /tmp:rw,exec,nosuid,nodev` whenever you want strict air-gapped CI execution.
    - For production CI/CD pipelines, always resolve and pin immutable digests (`@sha256:<DIGEST>`) using `docker buildx imagetools inspect` or [`qa-11x-fleet-sync`](repos/qa-11x-fleet-sync.md).

---

## 1. Standalone Language & Testing Images

| Image (Docker Hub) | Runtime / Stack | Preloaded Key Tools | Track Tags | Architectures | Source |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [`sinfallas/base-python-uv`](https://hub.docker.com/r/sinfallas/base-python-uv) | Python (`slim-trixie`) | `uv`, `ruff`, `pytest`, `mypy`, `pyrefly`, `bandit`, `radon`, `mutmut`, `pip-audit`, `cyclonedx-py`, `squawk`, `cosign`, `zizmor`, `deepeval`, `pact-python`, `tesseract-ocr` | `latest`, `3.15`–`3.11` | `amd64`, `arm64` | [`base-pyhton-uv`](https://github.com/tecno-consultores/base-pyhton-uv) |
| [`sinfallas/base-node-ionic`](https://hub.docker.com/r/sinfallas/base-node-ionic) | Node.js + `pnpm` + Ionic (`slim`) | `pnpm`, `@ionic/cli`, `tsc`, `vue-tsc`, `eslint`, `prettier`, `markdownlint-cli2`, `cyclonedx-npm`, `promptfoo`, `calm`, `pact` *(bundled `npm` removed; `npm-shield.sh` enforces `pnpm`)* | `latest`, `26`, `24`, `22` | `amd64`, `arm64` | [`base-node-ionic`](https://github.com/tecno-consultores/base-node-ionic) |
| [`sinfallas/base-go`](https://hub.docker.com/r/sinfallas/base-go) | Go (`trixie`) | `go vet`, `golangci-lint` (v2), `govulncheck`, `gocov`, `gocov-xml`, `gcov2lcov`, `gremlins`, `sqlc`, `goose`, `migrate`, `cyclonedx-gomod` | `latest`, `1.27`, `1.26` | `amd64`, `arm64` | [`base-go`](https://github.com/tecno-consultores/base-go) |
| [`sinfallas/base-rust`](https://hub.docker.com/r/sinfallas/base-rust) | Rust `stable` (`slim-trixie`) | `rustfmt`, `clippy`, `llvm-tools-preview`, `cargo-llvm-cov`, `cargo-mutants`, `cargo-deny`, `cargo-cyclonedx`, `sqlx-cli` (`rustls`), `sccache` | `latest`, `stable` | `amd64`, `arm64` | [`base-rust`](https://github.com/tecno-consultores/base-rust) |
| [`sinfallas/base-java`](https://hub.docker.com/r/sinfallas/base-java) | Eclipse Temurin JDK LTS (`noble`) | Apache Maven, Gradle, standalone `Checkstyle`, `PMD`, `SpotBugs` + `FindSecBugs` (`/opt/qa11x-java`) | `latest`, `25`, `21` | `amd64`, `arm64` | [`base-java`](https://github.com/tecno-consultores/base-java) |
| [`sinfallas/base-dotnet`](https://hub.docker.com/r/sinfallas/base-dotnet) | .NET SDK (`11` STS / `10` LTS) | `dotnet format`, SDK Roslyn analyzers, `dotnet-ef`, `dotnet-stryker` (`Stryker.NET`), `dotnet-CycloneDX` | `latest`, `11`, `10` | `amd64`, `arm64` | [`base-dotnet`](https://github.com/sinfallas/base-dotnet) |
| [`sinfallas/basephpcomposer`](https://hub.docker.com/r/sinfallas/basephpcomposer) | PHP-FPM + Composer (`trixie-slim` + Sury) | `php-fpm` (`:9000`), `composer` v2, `phpstan`, `phpunit`, `pcov`, `pdo_pgsql`, `pdo_sqlite`, `redis`, `gd`, `intl`, `Zend OPcache` | `latest`, `8.5`–`8.2` | `amd64`, `arm64` | [`basephpcomposer`](https://github.com/tecno-consultores/basephpcomposer) |
| [`sinfallas/base-bash-qa`](https://hub.docker.com/r/sinfallas/base-bash-qa) | Bash QA (`ubuntu:26.04`) | `bats-core` + 4 helper libs (`/opt/bats-libs`), `shellcheck`, `shfmt`, `kcov`, `yamllint`, `actionlint`, standalone `docker-compose`, `jq` | `latest` | `amd64`, `arm64`, `arm/v7` | [`base-bash-qa`](https://github.com/sinfallas/base-bash-qa) |

!!! note "Poetry Alternative for Python"
    Projects standardized on Poetry can also pull [`sinfallas/base-python-poetry`](https://hub.docker.com/r/sinfallas/base-python-poetry) (`amd64`, `arm64`; `3.15` track). For new projects, [`sinfallas/base-python-uv`](https://hub.docker.com/r/sinfallas/base-python-uv) is the recommended default.

---

## 2. Security, API BDD, AST Graph & Mobile Images

| Image (Docker Hub) | Purpose | Preloaded Key Tools | Track Tags | Architectures | Source |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [`sinfallas/base-sast-opengrep`](https://hub.docker.com/r/sinfallas/base-sast-opengrep) | Air-gapped Semantic SAST (SARIF 2.1.0) | Native `opengrep` ELF binary (LGPL-2.1, zero telemetry) + 42 curated offline OWASP Top 10 / ASVS 5.0 / CWE rules across 12 languages (`/opt/opengrep-rules`) | `latest` *(check Hub for engine tag)* | `amd64`, `arm64` | [`base-sast-opengrep`](https://github.com/tecno-consultores/base-sast-opengrep) |
| [`sinfallas/karatelabs`](https://hub.docker.com/r/sinfallas/karatelabs) | Offline Karate Labs BDD API Runner | OpenJDK, Apache Maven, Karate template with pre-warmed offline Maven repository (`/opt/m2/repository`) | `latest` *(check Hub for release tag)* | `amd64`, `arm64` | [`karate-labs-docker`](https://github.com/tecno-consultores/karate-labs-docker) |
| [`sinfallas/remote-graphify`](https://hub.docker.com/r/sinfallas/remote-graphify) | Polyglot AST Knowledge Graph & MCP Server | `graphify`, `graphifyy`, `graphify-mcp` HTTP/SSE server (`:8080/mcp`) with 28 preinstalled extras on `python:3.15-slim-trixie` | `latest` | `amd64`, `arm64` | [`remote-graphify`](https://github.com/tecno-consultores/remote-graphify) |
| [`sinfallas/base-mobile-appium`](https://hub.docker.com/r/sinfallas/base-mobile-appium) | Mobile W3C Runner & Appium Driver Bridge | Node.js `26`, `pnpm`, `tsc`, OpenJDK `21`, Android SDK `36` (`adb`, `aapt2`, `apksigner`, `zipalign`), Appium (`uiautomator2`, `xcuitest`), WebdriverIO | `latest`, `26` | `amd64`, `arm64` | [`base-mobile-appium`](https://github.com/tecno-consultores/base-mobile-appium) |
| [`sinfallas/base-flutter`](https://hub.docker.com/r/sinfallas/base-flutter) | Headless Flutter/Dart QA Runner | Flutter SDK, `dart format`, `dart analyze`, `flutter test`, `lcov`, `libsqlite3-dev`, `mutation_test` | `latest`, `stable`, `3.50` | `amd64`, `arm64` | [`flutter-builder`](https://github.com/tecno-consultores/flutter-builder) |
| [`sinfallas/flutter-debug`](https://hub.docker.com/r/sinfallas/flutter-debug) | Non-Root Interactive Android USB Debugging | Inherits `base-flutter` + OpenJDK `21`, Android SDK `36`, NDK, CMake, `usbutils` for `flutter run` + Hot Reload without `--privileged` | `latest`, `stable`, `3.50` | `amd64` | [`flutter-builder`](https://github.com/tecno-consultores/flutter-builder) |
| [`sinfallas/flutter-builder`](https://hub.docker.com/r/sinfallas/flutter-builder) | Android APK / AAB Release & Play Publisher | Flutter SDK, OpenJDK `21`, Gradle, Android SDK `36` / NDK, Ruby + `fastlane`, `awscli` | `latest` | `amd64` | [`flutter-builder`](https://github.com/tecno-consultores/flutter-builder) |

---

## 3. Infrastructure-as-Code (IaC) & Operations Images

| Image (Docker Hub) | Role | Preloaded Key Tools | Track Tags | Architectures | Source |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [`sinfallas/base-opentofu`](https://hub.docker.com/r/sinfallas/base-opentofu) | Minimal Non-Root OpenTofu QA Runner | `tofu`, `tflint`, OPA/Rego `conftest` (zero cloud credentials, zero daemons) | `latest`, `stable`, `1.13` | `amd64`, `arm64` | [`opentofu-all-in-one`](https://github.com/tecno-consultores/opentofu-all-in-one) |
| [`sinfallas/base-terraform`](https://hub.docker.com/r/sinfallas/base-terraform) | Minimal Non-Root Terraform QA Runner | `terraform` (`BUSL-1.1`), `tflint`, OPA/Rego `conftest` (zero cloud credentials, zero daemons) | `latest`, `stable`, `1.17` | `amd64`, `arm64` | [`terraform-all-in-one`](https://github.com/tecno-consultores/terraform-all-in-one) |
| [`sinfallas/opentofu-all-in-one`](https://hub.docker.com/r/sinfallas/opentofu-all-in-one) | All-in-One OpenTofu + SemaphoreUI Server | `tofu`, `awscli` v2, `google-cloud-cli`, `ansible`, `semaphoreui` (`:3000`), `configuraraws` | `latest` | `amd64`, `arm64` | [`opentofu-all-in-one`](https://github.com/tecno-consultores/opentofu-all-in-one) |
| [`sinfallas/terraform-all-in-one`](https://hub.docker.com/r/sinfallas/terraform-all-in-one) | All-in-One Terraform + SemaphoreUI Server | `terraform` (+ cached AWS provider), `awscli` v2, `google-cloud-cli`, `ansible`, `semaphoreui` (`:3000`), `configuraraws` | `latest` | `amd64`, `arm64` | [`terraform-all-in-one`](https://github.com/tecno-consultores/terraform-all-in-one) |
| [`sinfallas/base-ops-11x`](https://hub.docker.com/r/sinfallas/base-ops-11x) | Sovereign Ops-11X Verification Runner | `tofu`, `tflint`, `sops`, `age`, `conftest`, `trivy`, `restic`, `zstd`, `cosign`, `squawk`, `gitleaks`, `greenmask`, `ops-11x` CLI | `latest` | `amd64` *(multi-arch `arm64` pending)* | [`ops-11x`](https://github.com/tecno-consultores/ops-11x) |

!!! info "Application Stack Images vs. Standalone Utility Images"
    Product server/UI images such as `sinfallas/qa-11x-hub-{api,web}` and `sinfallas/hostgrid-{server,web,relay}` are deployed via their official hardened Docker Compose stacks rather than standalone `docker run` invocations. See [`qa-11x-hub`](repos/qa-11x-hub.md) and [HostGrid Quickstart](../hostgrid/quickstart-and-deployment.md).

---

## 4. Standalone Usage Patterns

### Level 1 — Everyday Local Command (Zero Host Installs)

Map your host UID/GID (`-u "$(id -u):$(id -g)"`) and set `HOME=/tmp` so generated reports or caches are always owned by your user:

```bash
# Python lint + tests
docker run --rm -u "$(id -u):$(id -g)" -e HOME=/tmp \
  -v "$(pwd):/app" -w /app \
  sinfallas/base-python-uv:3.15 \
  bash -euo pipefail -c "ruff check . && pytest"

# Multi-language offline SAST scan (OpenGrep)
docker run --rm -u "$(id -u):$(id -g)" \
  -v "$(pwd):/src:ro" -w /src \
  sinfallas/base-sast-opengrep:latest \
  opengrep scan --config /opt/opengrep-rules /src
```

### Level 2 — Warm-Up Cache + Strict Air-Gapped Mode (`--network none --read-only`)

For compiled or dependency-heavy ecosystems (Go, Rust, Java, .NET, Flutter, OpenTofu/Terraform), populate a local host cache directory once online, then mount that cache **read-only (`:ro`)** with `--network none --read-only`:

| Ecosystem | Cache Env Variable | Recommended Mount (Offline Step) |
| :--- | :--- | :--- |
| **Go (`base-go`)** | `GOMODCACHE=/go/pkg/mod`, `GOCACHE=/tmp/go-build` | `-v "${HOME}/.cache/gomod:/go/pkg/mod:ro"` |
| **Rust (`base-rust`)** | `CARGO_HOME=/cargo`, `CARGO_TARGET_DIR=/tmp/target` | `-v "${HOME}/.cache/cargo:/cargo:ro"` |
| **Java Maven (`base-java`)** | `MAVEN_OPTS="-Duser.home=/tmp -Dmaven.repo.local=/m2/repository"` | `-v "${HOME}/.m2/repository:/m2/repository:ro"` |
| **.NET (`base-dotnet`)** | `NUGET_PACKAGES=/nuget/packages`, `DOTNET_CLI_HOME=/tmp` | `-v "${HOME}/.cache/nuget:/nuget/packages:ro"` |
| **Flutter (`base-flutter`)** | `PUB_CACHE=/pub-cache` | `-v "${HOME}/.cache/pub-cache:/pub-cache:ro"` |
| **OpenTofu / Terraform** | `TF_PLUGIN_CACHE_DIR=/tofu/plugin-cache` *(or `/terraform/plugin-cache`)* | `-v "${HOME}/.cache/tofu-plugins:/tofu/plugin-cache:ro"` |

```bash
# Example: 100% air-gapped, read-only Go lint & race-checked test run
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

### Level 3 — Specialized Standalone Workflows

- **Interactive Android USB Debugging (`sinfallas/flutter-debug`):** Start `adb start-server` on your Linux host and run the container with `--network host --cap-drop=ALL --security-opt=no-new-privileges:true` (zero `--privileged`), or use direct USB passthrough (`--device-cgroup-rule='c 189:* rmw'` + `plugdev` group). See `README-debug.md` in [`tecno-consultores/flutter-builder`](https://github.com/tecno-consultores/flutter-builder).
- **One-Off CLI Toolbox (`sinfallas/opentofu-all-in-one` / `sinfallas/terraform-all-in-one`):** By default these images launch SemaphoreUI on port `3000`. Override the entrypoint with `--entrypoint /bin/bash` to run `tofu`, `terraform`, `aws`, `gcloud`, or `ansible` directly against `-v "$(pwd):/recursos"`.
- **Standalone AST Knowledge Graph MCP (`sinfallas/remote-graphify`):** First extract offline (`graphify extract . --code-only --allow-dedup-shrink && graphify cluster-only .`), then serve `./graphify-out` read-only on `127.0.0.1:8080/mcp`.

---

## 5. CI/CD & Digest Pinning

Mutable tags (`:latest`, `:3.15`, `:stable`) are convenient for local exploration. In automated CI/CD pipelines (GitHub Actions, GitLab CI, Bitbucket Pipelines), always resolve and pin immutable digests:

```bash
# Resolve the current multi-arch manifest digest before pinning
docker buildx imagetools inspect sinfallas/base-python-uv:3.15 --format '{{json .Manifest.Digest}}'
```

```yaml
# Example GitLab CI / generic container step using digest pinning
python-qa:
  image: sinfallas/base-python-uv:3.15@sha256:<DIGEST>
  script:
    - ruff check src tests
    - mypy --strict --cache-dir=/tmp/mypy src
    - pytest --cov=src --cov-branch --cov-fail-under=95 tests
```

To automate digest rotation across multiple repositories with signed lockfiles, see [`qa-11x-fleet-sync`](repos/qa-11x-fleet-sync.md) and [`qa-11x-ci-adapters`](repos/qa-11x-ci-adapters.md).

---

## Related Guides

- [Polyglot Blueprints (16 Stacks)](blueprints.md) — stack-by-stack QA-11X toolchains and verified fleet images.
- [Docker Rule Zero Troubleshooting](docker-troubleshooting.md) — fixing UID `10001` file permissions, OOM exits (`137`), `SEC-09` pnpm builds, and cache cleanup.
- [QA-11X Quick Start](quickstart.md) — optional full 13-layer verification workflow using these images.
- [Docker Hub MCP](../dockerhub-mcp/index.md) — read-only registry inspection, tag auditing, and digest verification.

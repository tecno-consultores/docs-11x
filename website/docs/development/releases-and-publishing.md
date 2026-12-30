# Pre-Release Guards & Sovereign Multi-Channel Publishing

Under **Local Sovereignty (`QA-GIT-GATE-01`)**, GitHub Actions workflows across the 11X Family remain strictly read-only verification (`permissions: contents: read`). Cutting releases, signing artifacts, and publishing to external registries execute **locally under explicit human control** after passing all anti-regression guards.

---

## 1. Permanent CI & Release Anti-Regression Guards (`G1–G5`)

Tracked in `ops-11x-ecosystem/CONTRACTS.md` and enforced across all product repositories before cutting any release tag:

| Guard | Regression Prevented | Mandatory Pre-Release Invariant |
| :---: | :--- | :--- |
| **`G1`** | `certify_11x_gate` failing on clean checkouts right after a release cut | Always keep an active `## [Unreleased]` heading **above** the new `## [X.Y.Z]` entry in both `CHANGELOG.md` and `CHANGELOG.es.md`. |
| **`G2`** | Node/Playwright E2E or `qa-pack` CI breakage after a `sinfallas/base-node-ionic:26` digest rotation | Pin `playwright-core` and `@axe-core/playwright` in `devDependencies` (`pnpm-lock.yaml`) aligned with the pinned Playwright image digest, and pack tarballs via `pnpm pack` under `npm-shield.sh`. |
| **`G3`** | Full-stack Docker E2E or release Compose failures on ephemeral temp paths or missing fail-closed secrets | Explicitly bind-mount `-v "$TMP_DIR:$TMP_DIR"` whenever E2E helpers write outside `$ROOT_DIR`, and wire all required production env vars (e.g., `HOSTGRID_AUDIT_HMAC_KEY`) into integration Compose files and `validate-compose`. |
| **`G4`** | Clean-checkout secret scanner false positives or coverage threshold failure on targeted integration tests | Construct synthetic test secret strings dynamically (or annotate `# qa-secret-fixture-ok`) so `./scripts/verificar-secretos.sh` passes on `git ls-files`, and pass `--no-cov` on single-test integration targets when global `--cov-fail-under=95` runs in `qa-unit`. |
| **`G5`** | Launchpad PPA version drift or Ubuntu 24.04 (`noble`) `setuptools` build breakage | Sync dedicated Launchpad Git mirrors (`bzr/*`) on every runtime release while preserving Ubuntu `24.04` `setuptools>=61.0` compatibility and `PYBUILD_DISABLE=test` packaging rules. |

---

## 2. Mandatory Pre-Release Checklist

Execute this exact sequence before tagging or publishing any repository:

1. **Manifest & Version Parity:** Confirm matching SemVer across `package.json` / `pyproject.toml`, `server.json` (`description <= 100` chars for Official MCP Registry), IDE plugin manifests (`.claude-plugin/`, `.antigravity-plugin/`, `.cursor-plugin/`, `.codex-plugin/`, `.devin-plugin/`, `.hermes-plugin/`, `gemini-extension.json`), and `architecture/*.calm.json`.
2. **Keep `## [Unreleased]` (`G1`):** Move released notes under `## [X.Y.Z] - YYYY-MM-DD` while keeping an empty `## [Unreleased]` header at the top of both `CHANGELOG.md` and `CHANGELOG.es.md`.
3. **Full Tracked Secret Scan (`G4`):** Run `./scripts/verificar-secretos.sh` over all `git ls-files` (`0` findings).
4. **Full Offline QA & Ground-Truth Lab:** Pass `make qa-lint`, `make qa-unit` (`>= 95%` line+branch), mutation (`MSI >= 80%`), Trivy (`0 HIGH/CRITICAL`), FINOS CALM, `certify_11x_gate`, and the repository's standalone Ground-Truth Lab (`./harness/run-lab.sh --json all`).
5. **Plan & Tag Locally with `mygit`:**
   ```bash
   mygit release plan --quiet-ok --json
   mygit release notes --quiet-ok --json
   mygit release tag --quiet-ok --json
   ```
6. **Human Push & Publish Gate:** Only after explicit operator approval, push tags/commits (`git push` / `mygit up`) and execute the channel-specific publishing runbooks below.

---

## 3. Authoritative 6-Channel Distribution Matrix

| Repository | PyPI | npmjs + MCP Registry | Docker Hub | GitHub Releases | Launchpad PPA | Cloudflare Pages |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`qa-11x` (`qa-testing-blueprints`)** | — | `@sinfallas/mcp-qa-11x` | `sinfallas/base-*` | Tag + notes | — | — |
| **`qa-11x-ui`** | — | `@sinfallas/qa-11x-ui` | — | Tag + notes | — | — |
| **`qa-11x-hub`** | — | — | `sinfallas/qa-11x-hub-{api,web}` | Tag + notes | — | — |
| **`qa-11x-fleet-sync` & `compliance-bundle`** | — | — | — | Tag + notes | `ppa:sinfallas/stuff` | — |
| **`ops-11x`** | `ops-11x` | `@sinfallas/mcp-ops-11x` | `sinfallas/base-ops-11x` | Tag + notes | `ops-11x-{target,runner}-host` | — |
| **`HostGrid`** (`GPL-3.0-only`) | — | — *(embedded MCP)* | `sinfallas/hostgrid-{server,web,relay}` (`amd64`/`arm64`) | Static Go binaries, SBOM, `SHA256SUMS` | `hostgrid-{agent,relay}` (`ppa:sinfallas/stuff`) | — |
| **`mcp-proxmox-rest`** | — | `@sinfallas/mcp-proxmox-rest` | — *(`npmjs`-only)* | Tag + notes | — | — |
| **`mcp-mikrotik-rest`** | — | `@sinfallas/mcp-mikrotik-rest` | — *(`npmjs`-only)* | Tag + notes | — | — |
| **`mcp-nginx-proxy-manager`** | — | `@sinfallas/mcp-nginx-proxy-manager` | — *(`npmjs`-only)* | Tag + notes | — | — |
| **`mygit`** (`GPL-2.0-only`) | `mygit-cli` | — | — | Tag + notes | `mygit` (`noble`/`resolute`) | — |
| **`docs-11x`, `qa-11x-website`, `ops-11x-website`** | — | — | — | Tag + notes | — | Local Wrangler deploy |

---

## 4. Sovereign Channel Publishing Runbooks

### Channel 1: npmjs & Official MCP Registry

1. Build and pack inside pinned non-root Docker (`pnpm run build && pnpm pack`) and inspect the tarball contents (`0` `.env`, `0` test fixtures, `0` internal specs).
2. Publish to npmjs under operator 2FA/granular token, then run a clean-room install smoke test (e.g., `scripts/smoke-npmjs-install.sh`) with zero local workspace files mounted.
3. Publish `server.json` to the Official MCP Registry (`registry.modelcontextprotocol.io`) after verifying exact SemVer parity with npmjs (`npmjs`-only policy for standalone Fleet MCPs).

### Channel 2: PyPI (`ops-11x`, `mygit-cli`)

1. Build sdist + wheel deterministically inside pinned `sinfallas/base-python-uv:3.15@sha256:<DIGEST>` (`uv build`) and verify metadata + `LICENSE` / SPDX expression.
2. Upload locally with `uv publish` (never store PyPI tokens in CI secrets) and verify installation in a clean disposable venv (`uv tool install <pkg>`).

### Channel 3: Docker Hub Multi-Arch (`linux/amd64`, `linux/arm64`)

1. Build immutable multi-arch images via `docker buildx build --platform linux/amd64,linux/arm64` from `@sha256:<DIGEST>`-pinned base images (`apk upgrade --no-cache` / locked deps, non-root `UID 10001`).
2. Scan built images locally with Trivy (`0 HIGH/CRITICAL` findings; verify `base-ops-11x` via `./scripts/run-image-lab.sh`).
3. Push tagged + `:latest` manifests, inspect the live manifest digest with `docker buildx imagetools inspect <image>`, and align fleet pins cleanly via [`qa-11x-fleet-sync`](../qa-11x/repos/qa-11x-fleet-sync.md).

### Channel 4: GitHub Releases

1. Attach verified release artifacts (for example HostGrid static Go binaries, `.deb`/`.rpm` packages, Ed25519-signed CycloneDX 1.5 SBOM, and `SHA256SUMS`).
2. Generate changelog notes from commits/CHANGELOG (`mygit release notes`) and publish under the signed/verified SemVer tag.

### Channel 5: Launchpad PPA (`ppa:sinfallas/stuff` — Manual `.deb` Policy)

- **Zero `.deb` GitHub Actions & Zero Self-Hosted APT Repos:** Repositories deliver verified clean payloads (`MANIFEST.json`, octal permissions `0755`/`0644`, `Depends`/`Recommends`/`Conflicts`, BATS + `>= 95%` kcov).
- **Mirror Sync (`G5`):** Sync release payloads into dedicated Launchpad Git mirror repos (`bzr/*`), verify Ubuntu `24.04` (`noble`) `setuptools>=61.0` & `26.04` (`resolute`) build recipes, and upload GPG-signed source packages manually to Launchpad.net. See [Launchpad `.deb` Packaging](../ops-11x/packaging-launchpad.md).

### Channel 6: Cloudflare Pages Local Deploy & Edge Cache Purge

- Build static output offline inside pinned Docker (including PDF/ePUB exports for `docs-11x`), verify with `--dry-run`, deploy locally via the hardened read-only Wrangler container using `0600` `.env.cloudflare`, and purge the Cloudflare zone cache when updating shared static assets, `llms.txt`, or `/downloads/` artifacts.

---

## 5. Post-Release Closure

1. Update the owning Control Plane (`qa-11x-ecosystem` or `ops-11x-ecosystem`) if a wave milestone or frozen contract changed.
2. **Do NOT open a `docs-11x` proposal for version bumps, OCI digest rotations, or CI run fixes** — public documentation is 100% evergreen and links directly to `/releases/latest` and live registries ([Maintaining `docs-11x`](docs-11x-maintenance.md)).

Next: [Maintaining `docs-11x` & Evergreen Policy](docs-11x-maintenance.md) · [Local Sovereignty](../integration/local-sovereignty.md).

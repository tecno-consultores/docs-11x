# `qa-11x-fleet-sync` — Multi-Arch OCI Fleet & Fail-Closed Rotator

- **Repository:** [`tecno-consultores/qa-11x-fleet-sync`](https://github.com/tecno-consultores/qa-11x-fleet-sync)
- **Distribution:** [GitHub Releases](https://github.com/tecno-consultores/qa-11x-fleet-sync/releases/latest) · Live Ubuntu PPA [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) (`noble`, `resolute`) · **Stack:** Pure Python stdlib (`dependencies = []`) + Bash wrapper (`scripts/fleet-sync.sh`) · MIT License

---

## Purpose & Fleet Inventory

`qa-11x-fleet-sync` verifies live multi-architecture OCI digests, executes serialized runtime contract probes & Trivy gates (`max_high: 0`, `max_critical: 0`), rotates `@sha256:` pins atomically across repositories, and exports cryptographically sealed `dist/fleet.lock.json` (`schema_version: "1.0"`).

`fleet-manifest.json` tracks **47 OCI images** across 3 groups: `23` `qa-11x` (including multi-arch `opentofu-1.13`, `terraform-1.17`, and `sast-opengrep`), `16` `third-party`, and `8` `ops-11x`.

## CLI Commands & Exit Codes

```bash
# Optional: install system-wide on Ubuntu 24.04 LTS (noble) / 26.04 LTS (resolute) via DEB822 Launchpad PPA + myapt
sudo myapt install qa-11x-fleet-sync

# Check live registry digests against fleet-manifest.json (Anti-SSRF hardened; supports --limit N / --full)
./scripts/fleet-sync.sh check --group qa-11x --json
./scripts/fleet-sync.sh check --group ops-11x --json --limit 20

# Read-only audit of upstream Docker QA sources (SEC-PATH-01 confined)
./scripts/fleet-sync.sh audit-sources --docker-qa-dir /path/to/docker-qa --include-matrix --json

# Run serialized host runtime probes + Trivy certification (online or air-gapped offline DB/tarball)
./scripts/fleet-sync.sh verify-contracts --group qa-11x --all
./scripts/fleet-sync.sh verify-contracts --group qa-11x --trivy-cache-dir /var/cache/trivy \
  --offline-trivy-db --image-tarball /path/to/image.tar

# Dry-run (--strict exits 10 on drift), generate SEC-06 Markdown report, or apply fail-closed @sha256: rotation
./scripts/fleet-sync.sh rotate --dry-run --strict --repo ../qa-testing-blueprints \
  --report-md rotation-report.md --json
./scripts/fleet-sync.sh rotate --apply --repo ../qa-testing-blueprints

# Export deterministic fleet.lock.json (+ .sha256, optional .hmac & offline .cosign.bundle)
./scripts/fleet-sync.sh export-lock --output dist/fleet.lock.json --cosign-key /path/outside/repo.key --json

# Verify lockfile integrity and detached Cosign v3 sidecar offline (--network none)
./scripts/fleet-sync.sh verify-lock --lockfile dist/fleet.lock.json --cosign-pub /path/to/pub.pem --require-cosign --json

# Verify Cosign OCI image signatures by manifest group (qa-11x | third-party | ops-11x)
./scripts/fleet-sync.sh verify-cosign --pub /etc/qa11x/cosign.pub --group qa-11x --json
```

| Exit Code | Meaning |
| :---: | :--- |
| `0` | PASS / OK |
| `1` | CLI error, uncertified cache, tamper failure, or rotation blocked |
| `10` | `DRIFT_STALE` detected by `check` or drift detected by `rotate --strict` |
| `20` | `BROKEN_404`, `ARCH_MISMATCH`, or transport error in `check` |

## Security & Fail-Closed Guardrails

- **Anti-SSRF & Registry Scoping (`SEC-SSRF-01`):** HTTPS-only, blocks credentials in URL, localhost, metadata IPs, RFC1918, CGNAT `100.64.0.0/10`, and IPv6-mapped IPv4; pins TCP connections to validated IP with TLS SNI, caps redirects (`<= 5`), retries transient OCI HTTP errors (`429`/`502`/`503`/`504`), binds Docker Hub Basic Auth strictly to Docker Hub target hosts, keys bearer token caches by `target_host`, strips cross-origin `Authorization`, regex-validates OCI `config.digest`, enforces `root:*` user guard, symlink & read-only manifest guards & safe trap in `fleet-sync.sh`, and caps responses (`<= 8 MiB`).
- **Fail-Closed Rotation (`R2`) & Offline Lab:** Atomic writes default to `0o644` while preserving `0o600` on certification cache (`0700` dir / `0600` file, 24h TTL, verified by 3-phase TTL & atomic concurrency tests) and HMAC artifacts, binding `manifest_sha256` and optional `FLEET_SIGNING_KEY` HMAC. `rotate --apply` skips historical paths (`CHANGELOG*.md`, `manifest.json`, `graphify-out/**`), runs `git ls-files` with `timeout=30`, and re-anchors `manifest_sha256` atomically. Ships `.agents/boundaries.json` and a `5`-scenario `QA-LAB-11X-STD` offline lab (including a `127.0.0.1` loopback 0-byte SSRF trap).
- **Air-Gap Trivy, Source Audit & Rotation Reports:** `verify-contracts` supports `--trivy-cache-dir`, `--offline-trivy-db`, and `--image-tarball` (`tarball_mode=1`) for completely air-gapped Trivy certification; `audit-sources` (`src/fleet_sync/source_audit.py`, `SEC-PATH-01`) audits upstream Docker QA source trees read-only; `rotate --strict` exits `10` on dry-run drift and `--report-md <path>` (`src/fleet_sync/reporting.py`, `SEC-06` safe) emits Markdown rotation summaries (both modules registered in `packaging/deb-payloads/qa-11x-fleet-sync/MANIFEST.json`).
- **Offline Cosign (`I1`):** Enforces `QA11X_COSIGN_BIN` guard, `timeout=60`, `COSIGN_PASSWORD` redaction, and `--` option terminator; rejects private keys inside Git worktrees or symlinks (`QA-COSIGN-KEY-IN-REPO`, `exit 1`) and writes detached `.cosign.bundle` sidecars without mutating `fleet.lock.json`. `check` supports `--workers`/`--timeout`/`--output`/`--limit`/`--full` and all `fleet_sync.cli` commands support `--limit <N>` (default `20`) and `--full` (`QA-AI-TOKEN-ECON-01`).

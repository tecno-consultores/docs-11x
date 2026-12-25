# Wave 4–5 Enterprise Features

Waves 4 and 5 extend the frozen `v1.0.0` ecosystem with zero-breaking additive contracts covering **PostgreSQL 17 zero-downtime migration checks**, **air-gapped OpenGrep SAST**, **Day-1 brownfield SARIF baselines**, **Graphify AST-scoped incremental mutation**, **offline Cosign v3 detached bundles**, and **OpenVEX + Multi-Framework OSCAL** compliance (`ISO 27001`, `SOC 2`, `EU CRA`, `DORA`).

---

## 1. Squawk PostgreSQL 17 Migration Safety (M47 / Gate 7)

- **Binary:** `squawk` pre-installed inside `sinfallas/base-python-uv:3.15@sha256:<DIGEST>` (zero new container images).
- **Execution:** Chained automatically in certification Gate 7 via `.agents/scripts/verify_pg_migration_safety.py`.
- **Output:** Emits `I4`/`SEC-06` sanitized `.agents/.cache/sarif/squawk-migrations.sarif` (`SARIF 2.1.0`, zero SQL source snippets).
- **Exit Codes:** `0` PASS, `1` blocking table-lock/destructive violation, `2` CLI error, `20` when `0` SQL migrations exist (`N/A`).

---

## 2. Air-Gapped OpenGrep SAST (M48)

- **Image:** `sinfallas/base-sast-opengrep@sha256:<DIGEST>` (`LGPL-2.1`, zero telemetry, `--network none`).
- **Rule Pack:** `42` clean-room `GPL-2.0-only` OWASP/ASVS security rules across `11` packs / `12` languages baked in `/opt/opengrep-rules` (including Terraform/OpenTofu HCL rules: `unrestricted-ingress-cidr`, `public-s3-acl`, `unencrypted-storage`).
- **Invocation:** `./scripts/auditar-sast.sh`, `make qa-sast`, or MCP `run_ephemeral_qa(stage="sast")`.
- **Output:** Sanitized `.agents/.cache/sarif/opengrep.sarif` automatically ingested by `certify_11x_gate`, `qa-11x-ci-adapters`, `qa-11x-hub`, `qa-11x-ui`, and `qa-11x-compliance-bundle`.

---

## 3. Day-1 Brownfield SARIF Baseline (M45)

- **Contract:** `.agents/sarif-baseline.json` validated against `.agents/schemas/sarif-baseline.schema.json` (`"1.0"`).
- **Dual-Consumer Parity:** Identical logic implemented in `sarif_baseline.py` (Python) and `sarifBaseline.ts` (TypeScript MCP).
- **Fail-Closed Guardrails:**
  - Maximum suppression TTL `<= 90` days (expired entries automatically fail certification).
  - `--prune` ratchet removes resolved legacy findings so baseline debt strictly shrinks.
  - **Never baselinable:** `CRITICAL` severity findings and secret/injection rules (`SEC-03`, `SEC-04`, `SEC-06`, `SEC-10`, `OPS-SEC-001`, `gitleaks*`, `trufflehog*`) fail closed even if listed in the baseline file.

---

## 4. Graphify AST-Scoped Incremental Mutation (M46)

- **Contract:** `.agents/.cache/mutation_summary.json` (`mutation-summary.v1.schema.json`, `"1.0"`, invariant `I8`).
- **Mechanism:** `select_tests_by_blast_radius.py --emit-mutation-targets --write-summary` scopes Layer 8 mutation runs (`mutmut`, `Stryker`, etc.) to symbols impacted by the active diff.
- **Automatic `--full` Escalation (Fail-Closed):** Escalates unconditionally to full mutation when a change touches `>= 5` callers, security/auth/RLS modules, `main`/`release/*` branches, or when `graphify-out/graph.json` is absent.

---

## 5. Offline Cosign v3 Detached Sidecars (M49)

- **Binary:** `cosign v3` embedded in `sinfallas/base-python-uv:3.15` (`--tlog-upload=false`, zero Fulcio/Rekor network dependency).
- **Immutability Invariant (`I1`):** Root contract artifacts (`pr_verdict_attestation.json`, `fleet.lock.json`, `bundle-manifest.json`, `provenance.intoto.jsonl`) remain **byte-identical**; signatures live exclusively in detached `<artifact>.cosign.bundle` sidecars.
- **Key Hygiene:** Both `cosign_sidecar.py` (`exit 2`) and `qa-11x-fleet-sync` / `qa-11x-compliance-bundle` (`exit 1`) reject private keys located inside any Git worktree or symlink (`QA-COSIGN-KEY-IN-REPO`).
- **Direct Hub Verification:** [`qa-11x-hub`](repos/qa-11x-hub.md) verifies ECDSA/Ed25519 `.cosign.bundle` headers (`X-QA11X-Cosign-Bundle`) offline in pure Python (`domain/cosign.py`) with zero subprocess calls.

---

## 6. OpenVEX & Multi-Framework OSCAL (EU CRA / ISO 27001 / SOC 2 / DORA)

- **OpenVEX (`v0.2.0`):** Store justified `not_affected` statements in `.openvex.json` instead of broad `.trivyignore` lines. `scripts/auditar-infra.sh` hashes `.openvex.json` into its SHA-256 cache key and passes `--vex .openvex.json` to Trivy.
- **Multi-Framework OSCAL (`qa-11x-compliance-bundle`):**
  - Default `--frameworks stig,asvs` remains bit-for-bit identical to the `v1.0.0` baseline contract.
  - Opt-in `--frameworks iso27001,soc2,eu-cra,dora` (or `--frameworks all`) enriches NIST OSCAL `1.1.3` assessment results and links OpenVEX `v0.2.0` documents directly to **EU Cyber Resilience Act (EU-CRA)** and **ISO/IEC 27001:2022 A.8.8** controls.
  - Archive verification enforces a streaming `64 KiB` anti-gzip-bomb extraction cap and `SEC-06` secret scanning over `bundle-manifest.json` and `.cosign.bundle` sidecars.

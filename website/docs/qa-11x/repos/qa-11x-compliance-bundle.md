# `qa-11x-compliance-bundle` — Deterministic OSCAL, SLSA & OpenVEX Bundler

- **Repository:** [`tecno-consultores/qa-11x-compliance-bundle`](https://github.com/tecno-consultores/qa-11x-compliance-bundle)
- **Distribution:** [GitHub Releases](https://github.com/tecno-consultores/qa-11x-compliance-bundle/releases/latest) · Live Ubuntu PPA [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) (`noble`, `resolute`) · **Stack:** Pure Python 3.15 stdlib (`dependencies = []`) + Bash wrapper (`scripts/compliance-bundle.sh`) · MIT License

---

## Purpose & Zero-Source Determinism

`qa-11x-compliance-bundle` compiles local read-only QA-11X artifacts into **bit-for-bit deterministic, zero-source-code audit evidence bundles** inside `--network none --read-only` Docker (`sinfallas/base-python-uv:3.15`):
- **Deterministic Outputs:** UUIDv5 seeded from `NAMESPACE_QA11X`, deterministic `.tar.gz` (`PAX_FORMAT`, `mtime=0`, `uid=0`, `gid=0`, `mode=0644`, `compresslevel=9`), and strict duplicate JSON key rejection.
- **Zero Source Code & Hardening (`SEC-06`):** Verifies zero embedded code snippets, redacts secrets and `<LOCAL_HOME>` paths, scans `bundle-manifest.json` and `.cosign.bundle` sidecars for `SEC-06` leaks, enforces a streaming `64 KiB` archive extraction cap (anti-gzip-bomb), uses physical `pwd -P` + colon-in-path rejection and symlink guards on `--cosign-key`/`--cosign-pub`/`--bundle`, hardens `_cosign.py` (`QA11X_COSIGN_BIN`, `timeout=60`, `COSIGN_PASSWORD` redaction, `--` separator), runs fail-closed Cosign verification in `verify_lab.py`, neutralizes CSV formula injection (`=`, `+`, `-`, `@`, `\t`, `\r`), and ships `.agents/boundaries.json` plus a `5`-scenario `QA-LAB-11X-STD` offline lab.
- **Inputs Collected (`:ro`):** `pr_verdict_attestation.json`, `*.sarif`, `ci_gate_result.json`, EARS `*.spec.md`, FINOS CALM `*.calm.json`, CycloneDX SBOM (`*.cdx.json`), OpenVEX `.openvex.json` (`v0.2.0`), `fleet.lock.json`, `mutation_summary.json`, and `sarif-baseline.json`.

## Generated Evidence Artifacts (5 Core + Detached Cosign Sidecars)

1. **`oscal-assessment-results.json`:** **NIST OSCAL v1.1.3** mapping `51` explicit `SEC-*`/`QA-*`/`UI-*` rules across DISA ASD STIG V6R5, OWASP ASVS 5.0, and opt-in `--frameworks iso27001,soc2,eu-cra,dora` (or `all`).
2. **`traceability-matrix.json` & `.csv`:** EARS `REQ-NNN` requirements linked to implementation and test pointers (`schema_version: 1`).
3. **`provenance.intoto.jsonl`:** Two-line **in-toto v1** JSONL combining `slsa.dev/provenance/v1` and `slsa.dev/verification_summary/v1` (`slsaVersion: "1.1"`, `verifiedLevels: ["QA_11X_VERIFIED"]`).
4. **`EXECUTIVE_AUDIT_REPORT.md`:** Executive summary rendered in `--lang en|es`.
5. **`bundle-manifest.json`:** SHA-256 integrity manifest (`schema_version: 1`, optional `hmac_sha256` signed/verified strictly via **`COMPLIANCE_SIGNING_KEY`** in `provenance.py`, while **`QA11X_ATTESTATION_KEY`** in `collectors.py` verifies exclusively the input `pr_verdict_attestation.json`, plus optional detached `bundle-manifest.json.cosign.bundle` & `provenance.intoto.jsonl.cosign.bundle` under `I1`).

## CLI Commands & Exit Codes

```bash
# Optional: install system-wide on Ubuntu 24.04 LTS (noble) / 26.04 LTS (resolute) via DEB822 Launchpad PPA + myapt
sudo myapt install qa-11x-compliance-bundle

# Build deterministic multi-framework bundle + archive + offline Cosign v3 sidecars (optional --timestamp ISO-8601)
./scripts/compliance-bundle.sh build \
  --repo /path/to/repo --output ./dist/bundle \
  --frameworks all --lang en --archive --timestamp 2026-12-20T00:00:00Z \
  --cosign-key /outside/cosign.key --json

# Verify archive/directory integrity, zero-source hygiene, HMAC & Cosign offline (supports --limit N / --full)
./scripts/compliance-bundle.sh verify \
  --bundle ./dist/bundle --require-signature \
  --cosign-pub /outside/cosign.pub --require-cosign --json --limit 20

# Inspect bundle summary counts
./scripts/compliance-bundle.sh inspect --bundle ./dist/bundle --json
```

Exit codes: `0` PASS, `1` tamper / verification / missing evidence / `QA-COSIGN-KEY-IN-REPO` error, `2` CLI usage error.

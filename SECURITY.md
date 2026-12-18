<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (C) 2026 Tecno Consultores -->

# 🔐 Security Policy — `docs-11x`

> 🌐 **Language:** **English (Canonical)** · [🇪🇸 Leer en Español](SECURITY.es.md)

## 1. Security Invariants

1. **Zero Cleartext Secrets (`SEC-06`):** `.env.cloudflare` and private keys are strictly excluded via `.gitignore`, verified by `scripts/verificar-secretos.sh`, and checked by `scripts/validate-docs.py`. `scripts/deploy-cloudflare.sh` aborts with exit code `2` if `.env.cloudflare` has permissions looser than `0600`.
2. **Zero Internal Spec Leakage:** `docs/specs/` is structurally isolated outside Zensical `docs_dir`; `validate-docs.py`, `generate-llms-txt.py`, `make docs-check`, and `tests/lab/` fail closed on any `*spec*` artifact or reference.
3. **Hardened Edge Headers (OWASP OSHP):** `website/docs/_headers` enforces strict `Content-Security-Policy`, `Strict-Transport-Security`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy`, `COOP`, and `CORP`, plus zero external font CDN calls (`font = false`).
4. **Rule Zero Ephemeral Containers:** All builds, tests, scans, and Cloudflare deployments execute in pinned non-root `read_only: true` containers (`cap_drop: [ALL]`, `no-new-privileges:true`, `--network none` for offline checks, `:ro` `site/` mount for deploy).
5. **Read-Only CI & Local Sovereignty (`QA-GIT-GATE-01`):** `.github/workflows/ci.yml` runs strictly with `permissions: contents: read`, `persist-credentials: false`, and SHA-40 pinned actions. No remote CI workflow holds deployment tokens or pushes commits.

## 2. Supported Versions

| Version | Security Support |
| :--- | :---: |
| `v1.0.x` (`main`) | Active |

## 3. Reporting a Vulnerability

Do **NOT** open public GitHub issues for suspected security vulnerabilities. Report privately to **Tecno Consultores Security**:
- **Email:** `soporte@tecnoconsultores.net` (subject: `[SECURITY][docs-11x] <concise summary>`)
- **Initial acknowledgement:** within `48 hours`.

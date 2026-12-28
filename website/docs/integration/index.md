# Decoupled QA↔Ops Architecture

**QA-11X** and **Ops-11X** are designed as strictly decoupled sibling families that share **zero source code, zero runtime credentials, and zero mutual build dependencies**. They interoperate solely through **frozen, cryptographically verifiable JSON and SARIF contracts**.

---

## Trust Boundary Separation

| Boundary | QA-11X (`10` Repositories) | Ops-11X (`tecno-consultores/ops-11x`) |
| :--- | :--- | :--- |
| **Core Responsibility** | Certifies **what** is built (code quality, tests, SAST, STIG/ASVS, CALM, OSCAL). | Governs **where & how** it runs (IaC, hardening, backups, deploy gates, drift, `<15s` rollback). |
| **Production Credentials** | **Zero.** Air-gapped offline execution only. | SOPS+age in `<client>-ops` + protected CI secrets & `0600` runtime env / SSH forced-command (`0` in app repos). |
| **Live Infrastructure Mutation** | **None.** Read-only audits + local `git commit` only. | **Manual human trigger only** (`OPS-DEPLOY-GATE-01`, `when: manual`, `ops-11x-deploy-gate`). |
| **Standalone Mode** | 100% usable without Ops-11X. | 100% usable without QA-11X (`require_qa11x_verdict` is opt-in). |

---

## Bidirectional Contract Bridge

1. **QA-11X -> Ops-11X:** Signed `pr_verdict_attestation.json` (`schema_version: 1`) + certified `dist/fleet.lock.json` (`schema_version: "1.0"`) with `.sha256`, `.hmac`, and detached Wave 5 `.cosign.bundle` sidecars verified offline by `ops-11x gate` (`engine/deploy_gate.py`, `contracts/v2.1.0-freeze.json` + preserved `v2.0.0`/`v1.1.0`).
2. **Ops-11X & Fleet MCPs -> QA-11X:** `SEC-06` redacted `*.sarif` (`2.1.0`) hardening, CIS, CVE, and drift findings from `ops-11x`, [Proxmox MCP](../proxmox-mcp/index.md) ([HostGrid](../hostgrid/index.md) federation), [HostGrid](../hostgrid/index.md) (`export_host_report`), [Nginx Proxy Manager MCP](../nginx-proxy-manager-mcp/index.md) (`npm_export_compliance_sarif`, `0600`), and [MikroTik MCP](../mikrotik-mcp/index.md) (`RoSGrid` federation) plus `ops_deploy_verdict.json` (`"1.0.0"`) ingested natively by [`qa-11x-hub`](../qa-11x/repos/qa-11x-hub.md), [`qa-11x-ui`](../qa-11x/repos/qa-11x-ui.md), and [`qa-11x-compliance-bundle`](../qa-11x/repos/qa-11x-compliance-bundle.md).
3. **Shared Architecture Language:** FINOS CALM `1.2` (`architecture/*.calm.json`) verified offline with `--network none`.

Continue to [Ecosystem Map & Easy Install](ecosystem-map-and-setup.md) · [Frozen Contracts](contracts.md) · [End-to-End Flow](end-to-end-flow.md) · [Local Sovereignty](local-sovereignty.md) · [Governance, Security & Licenses](governance-security-and-licenses.md).

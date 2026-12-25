# End-to-End Signed Delivery Flow (Wave 3 Simplified Hybrid Stack)

This walkthrough traces a release from local QA-11X verification and guest provisioning through cryptographic gate validation to human-approved production deployment, post-deploy smoke testing, and audit feedback — with **zero Ansible/Semaphore**, **zero `bpg/proxmox`**, **zero `docker.sock` exposure**, and **zero autonomous live mutations**.

---

## Step-by-Step Pipeline (Human + AI Agent Delivery Flow)

1. **Repo Pre-Flight & Local QA-11X Certification (`mygit` + `qa-11x` + `ops-11x audit`):**
   - Developer or agent inspects Git state with `mygit context --json` and runs Rule Zero offline checks (`make qa-ci`, `certify`, `ops-11x audit`).
   - `.agents/scripts/generate_pr_verdict.py` (`make pr-verdict`) emits `.agents/artifacts/pr_verdict_attestation.json` (`verdict: "APTO PARA MERGE"`, `worktree_clean: true`, `attestation_sha256`) plus optional `.hmac` and offline Wave 5 `.cosign.bundle` (`I1`), alongside `SEC-06` redacted `*.sarif`.
2. **Infrastructure Provisioning & Native `.deb` Host Hardening:**
   - **On-Premise Proxmox:** [`@sinfallas/mcp-proxmox-rest`](../proxmox-mcp/index.md) (`proxmox_provision_guest`, Safe Mode v2 + `PlanStore`, `100%` `PVEAPIToken`) creates unprivileged LXCs from official Ubuntu 26.04 templates (stopped with `manual_next_step` for `Nesting + keyctl` when Docker is required), clones curated LXC templates via `template_vmid` (starting directly when `nesting=1,keyctl=1` are already configured), or provisions QEMU Cloud-Init VMs and verifies live **PBS** backup coverage.
   - **Public Cloud (AWS / Azure):** **OpenTofu** (official providers only) provisions instances with native DEB822 `cloud-init` (`myapt`, pinned `ppa:sinfallas/stuff` OpenPGP v4 fingerprint `6CBDF4AC1D98F36A67068B77AF4A89A7FBBEBFF2`).
   - **Linux Hosts:** Install `midocker` + `ops-11x-target-host` (CIS SSH/sysctl, `ops-11x-deploy-gate`, idempotent `ops-11x-host-init` (`init-app`), optional Restic timer; replaces Ansible/Semaphore/`precicd`/`cicd`) on production targets, and `midocker` + `ops-11x-runner-host` on a dedicated **1-LXC Dual-Forge LAN Runner Hub** (outbound HTTPS `443` only, zero inbound NAT ports).
3. **Fleet Digest Certification (`qa-11x-fleet-sync`):**
   - Platform operator verifies runtime contracts and exports `dist/fleet.lock.json` (`certified: true`, `.sha256`, `.hmac`, `.cosign.bundle`).
4. **Isolated Dual-Forge Build (`ops-11x-runner-host` — GitLab CI or GitHub Actions):**
   - App repository uses GitLab CI (`--ci-mode standalone|include`) or **GitHub Actions** (`blueprints/github-cd-workflows/`).
   - Isolated BuildKit container (`zero shell executor`, `zero docker.sock`) builds an immutable image digest `sha256:<64-hex>` under `gitlab_registry`, `ghcr`, air-gapped `zot`, or `zero_registry_zstd`.
5. **Cryptographic Deploy Gate (`ops-11x gate` / `engine/deploy_gate.py`):**
   - Rejects symlinks and duplicate JSON keys fail-closed (`strict_json_loads`).
   - Verifies `pr_verdict_attestation.json` (`schema_version === 1`, `verdict === "APTO PARA MERGE"`, `worktree_clean === true`, constant-time `attestation_sha256`), `.sha256`, `.hmac` (`0600` key files, `OPS11X_REQUIRE_HMAC=true` default), `.cosign.bundle` (fail-closed when present), mandatory verifiable `--dr-receipt` on stateful topologies, `fleet.lock.json` (`certified === true`), and a distinct retained `N-1` rollback digest.
   - Emits `ops_deploy_verdict.json` (`GO` or `NO_GO`). `runbook_gen.py` refuses to render commands on `NO_GO`.
6. **Protected Manual Release (`when: manual` / GitHub Environment → `ops-11x-deploy-gate`):**
   - Human operator triggers the protected branch release job (GitLab `when: manual` or GitHub Actions Environment approval).
   - Protected CI secret invokes restricted SSH `ForceCommand` **`ops-11x-deploy-gate`** (`deploy <app> sha256:<64-hex>`) over the private LAN (or `host-gateway` for single-host containerized fallback), switching to the immutable digest with `< 15s` rollback via `rollback <app> <n-1-digest>`.
7. **Edge, Post-Deploy Verification & Day-2 Operations:**
   - Edge reverse proxy, TLS, DNS, and NAT/WireGuard are managed via [`mcp-nginx-proxy-manager`](../nginx-proxy-manager-mcp/index.md), [`mcp-mikrotik-rest`](../mikrotik-mcp/index.md), and Cloudflare.
   - **`ops-11x verify-deploy`** (or MCP `verify_live_deployment`, strictly read-only) verifies container health, active `@sha256:` + `N-1` digest, HTTP/HTTPS `200` + TLS + OSHP headers, zero exposed datastore ports, and PBS/Restic backup receipts — emitting compact `--json` and a ready-to-paste Markdown closure summary.
   - `SEC-06` redacted SARIF 2.1.0 reports, `ops_deploy_verdict.json`, and `pr_verdict_attestation.json` feed [`qa-11x-hub`](../qa-11x/repos/qa-11x-hub.md) and [`qa-11x-compliance-bundle`](../qa-11x/repos/qa-11x-compliance-bundle.md) (NIST OSCAL 1.1.3 + SLSA), while Day-2 offline CVE/drift/patching runs under [`HostGrid`](../hostgrid/index.md). Verified end-to-end offline in [`qa-11x-lab`](../qa-11x/repos/qa-11x-lab.md) **E2E-01 Stage 9** and **E2E-02**.

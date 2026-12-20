# End-to-End Signed Delivery Flow

This walkthrough traces a release from local QA-11X verification through cryptographic gate validation to human-approved production deployment and audit feedback — with **zero `docker.sock` exposure** and **zero autonomous live mutations**.

---

## Step-by-Step Pipeline

1. **Local QA-11X Certification (`qa-11x`):**
   - Developer runs Rule Zero offline checks (`make qa-ci` + `certify`).
   - `certify` validates the `13+1`-check gate and `.agents/scripts/generate_pr_verdict.py` (`make pr-verdict`) emits `.agents/artifacts/pr_verdict_attestation.json` (`verdict: "APTO PARA MERGE"`, `worktree_clean: true`, `attestation_sha256`) plus optional `.hmac` and offline Wave 5 `.cosign.bundle` (`I1`), alongside `SEC-06` redacted `*.sarif`.
2. **Fleet Digest Certification (`qa-11x-fleet-sync`):**
   - Platform operator verifies runtime contracts and exports `dist/fleet.lock.json` (`certified: true`, `.sha256`, `.hmac`, `.cosign.bundle`).
3. **Isolated Build on `ops-11x-runner-host` (GitLab 3-Layer Trust Boundary):**
   - App repository includes pinned `ops-11x-templates` (`ref: "v1.1.0"`, delegating gate checks directly to the `ops-11x` CLI).
   - Isolated Docker executor (`moby/buildkit`, zero `shell` executor, zero `docker.sock`) builds an immutable image digest `sha256:<64-hex>` under Profile A (GitLab Registry), Profile B (air-gapped Zot), or Profile C (zero-registry `.tar.zst`).
4. **Cryptographic Deploy Gate (`ops-11x gate` / `engine/deploy_gate.py`):**
   - Rejects symlinks and duplicate JSON keys fail-closed (`strict_json_loads`).
   - Verifies `pr_verdict_attestation.json` (`schema_version === 1`, `verdict === "APTO PARA MERGE"`, `worktree_clean === true`, empty `blocking_reasons`, constant-time `hmac.compare_digest` on `attestation_sha256`).
   - Verifies `.sha256`, `.hmac` via `0600` key files (`--hmac-key-file` / `--fleet-hmac-key-file`, `OPS11X_REQUIRE_HMAC=1`), and `.cosign.bundle` (structural + SHA-256 offline, plus optional `cosign verify-blob` delegation when verifier key/identity env vars are set).
   - Enforces `backup_verified=False` fail-closed default (`--backup-verified` required), `fleet.lock.json` (`certified === true`), encrypted Restic backup policy, and distinct retained `N-1` rollback digest.
   - Emits `ops_deploy_verdict.json` (`GO` or `NO_GO`). `runbook_gen.py` refuses to render commands on `NO_GO`.
5. **Protected Manual Release (`when: manual` -> Semaphore API or `ops-11x-deploy-gate`):**
   - Human operator triggers protected branch job (`$CI_COMMIT_REF_PROTECTED == "true"`).
   - Semaphore pulls audited Ansible playbooks + SOPS+age secrets from Ops-only `<client>-ops` (SSH keys remain inside Semaphore Vault), OR SSH invokes forced-command `ops-11x-deploy-gate` (`deploy <app> sha256:<64-hex>`).
   - Pre-deploy Restic + `pg_dump` completes before immutable switchover (`< 15s` rollback via `rollback <app> <n-1-digest>`).
6. **Audit & Compliance Feedback (`qa-11x-hub` & `qa-11x-compliance-bundle`):**
   - `SEC-06` redacted Ops SARIF 2.1.0 reports, `ops_deploy_verdict.json`, and `pr_verdict_attestation.json` feed [`qa-11x-hub`](../qa-11x/repos/qa-11x-hub.md) and [`qa-11x-compliance-bundle`](../qa-11x/repos/qa-11x-compliance-bundle.md) (NIST OSCAL 1.1.3 + SLSA).
   - Verified end-to-end offline in [`qa-11x-lab`](../qa-11x/repos/qa-11x-lab.md) **E2E-01 Stage 9** and **E2E-02**.

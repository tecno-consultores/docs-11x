# Multi-Forge Mirroring & Automation

`[[mirrors]]` pipelines in `mygit` are completely **direction-agnostic**: mirror from self-hosted GitLab to GitHub, GitHub to Codeberg/Forgejo, Bitbucket to a local NAS bare backup, or fan out from one source to multiple targets in parallel.

## Safe Mirroring Lifecycle

1. **Audit drift without writing anything:**

   ```bash
   mygit mirror status
   mygit mirror status selfhosted-to-github --repo mygit
   ```

   Statuses reported per target: `IN_SYNC`, `OUT_OF_DATE`, `MISSING_IN_TARGET`, `EMPTY_SOURCE`, or `ERROR` (including private-to-public `visibility_mismatch` violations reported fail-closed as `ERROR`).

2. **Preview changes safely:**

   ```bash
   mygit mirror sync --dry-run
   ```

   When `create_missing = true`, missing target repositories are reported as `WOULD_CREATE` without making API writes.

3. **Execute fast-forward safe sync:**

   ```bash
   mygit mirror sync
   mygit mirror sync selfhosted-to-github --workers 4 --quiet-ok
   ```

## Built-In Safety Invariants

- **Clean refspecs (no PR/MR noise):** Pushes explicit `refs/heads/*:refs/heads/*` and `refs/tags/*:refs/tags/*`, excluding forge-internal `refs/pull/*` and `refs/merge-requests/*`.
- **Non-forced by default:** Divergent target branches are never overwritten automatically; they are classified as `DIVERGED` (exit code `5`) so you can investigate first.
- **Protected-branch guard:** Even when `--force` or `force_push = true` is active, overwriting or `--prune` deleting branches listed in `[safety].protected_branches` is blocked with exit code `6` unless `--allow-protected` is explicitly passed.
- **Lock-free parallel runs:** Each run uses isolated per-run temporary bare directories by default. Pass `--cache-dir` (or `[defaults].cache_dir`) when you want a persistent bare mirror cache.
- **Transient API resilience:** Automatically retries HTTP `429`, `502`, `503`, and `504` up to 3 attempts with bounded exponential backoff honoring `Retry-After` (`<= 10s`).
- **Explicit renames & multi-forge parity:** Supports `rename = { "Legacy.Repo" = "legacy-repo" }`, deterministic GitLab and Bitbucket (`.strip("-.")`, optional `project_key`) slug normalization, self-hosted RFC1918/LAN mirroring via explicit `allow_private_network = true` (cloud metadata endpoints remain unconditionally blocked), GitHub and Forgejo organization discovery (`/orgs/{org}/repos`), and Forgejo RFC 5988 `Link` (`rel="next"`) / `X-Total-Count` pagination.

## Cold Local / NAS Backups & Generic SSH

- **Local bare backup (`type = "local"`):** Initializes missing `<path>/<repo>.git` bare repositories when `create_missing = true` and mirrors directly over the local filesystem (`0` HTTP calls).
- **Single-repo `generic-ssh`:** Pass `--repo <name>` when mirroring from a plain SSH host that has no REST API catalog.

## Multi-Remote Pushes & Bulk Workspace Cloning

```bash
# Align local SSH remotes with config.toml (preserves conflicts unless --force)
mygit remotes sync --dry-run
mygit remotes sync

# Push current branch (-u if absent) across all configured remotes
mygit push --all-remotes --quiet-ok

# Retry only remotes that failed in the previous push
mygit push --retry-failed

# Bulk-clone missing repositories from any API provider concurrently (pass --no-private to exclude private repos)
mygit workspace clone github --dir ~/src/github --workers 4 --no-private --exclude "archive-*"
```

Remote pushes (`remotes.py`) isolate timeouts per remote and handle spaced remote paths in `list_remotes`, while multi-repository status and daily refresh views (`status_views.py`, `daily_refresh.py`) isolate `is_git_repo` and status timeouts per repository using the configured `timeout_sec`.

## Periodic Mirroring Without a Daemon (`systemd --user`)

Schedule unattended mirror runs on Linux using non-root `systemd --user` timers (zero resident daemon RAM; `timer.py` escapes `$`/`;` systemd metacharacters and preserves `MYGIT_CONFIG` resolution):

```bash
# Install hourly timer for all pipelines (or pass --pipeline NAME; requires an absolute mygit binary path in ExecStart=)
mygit timer install --on-calendar hourly

# Check timer and service state
mygit timer status

# Remove timer units (idempotent: returns exit 0 with status="absent" when units are not installed; exit 5 if systemctl fails on installed units)
mygit timer remove
```

Combine with `[notifications]` in [Configuration (`config.toml`)](configuration.md) (`heartbeat_url`, `failure_url`, `webhook_url`, `ntfy_url` human-readable `text/plain`, `on_failure_only`, `timeout_sec`, `allow_insecure_http`, `allow_private_network`, `verify_tls`, `token_env`) for bounded post-sync alerts (default `10s` timeout).

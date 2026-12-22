# AI Coding Agent Playbook (11X Protocol)

This playbook defines the operational protocol for AI coding agents (Antigravity, Claude Code, Codex, Cursor, Windsurf, Copilot, etc.) operating on any 11X repository.

---

## 1. Multi-Repo Discovery & `llms.txt` First

1. Read `AGENTS.md` (`<= 8 KB`) and `llms.txt` (`<= 4 KB`) in the workspace root first.
2. On the first mutating task, call `inspect_project_config` and announce `[QA-11X | Tier: <tier> | Path: <DOCS_ONLY|MICRO_CHANGE|FULL_11X>]`.
3. Consume machine-indexed portal docs at [`https://docs-11x.tecnoconsultores.net/llms.txt`](https://docs-11x.tecnoconsultores.net/llms.txt) or fetch the complete English Markdown corpus at [`/llms-full.txt`](https://docs-11x.tecnoconsultores.net/llms-full.txt), and see [Ecosystem Map & Easy Install](../integration/ecosystem-map-and-setup.md) for cross-project routing and unified `mcp_config.json` setup.

---

## 2. 3-Path Proportional Execution

| Path | Criteria | Workflow |
| :--- | :--- | :--- |
| **`DOCS_ONLY`** | Human `*.md` / `docs/**` (excluding `.agents/{skills,rules,schemas}/`) | `0` Docker QA/AST -> sync `CHANGELOG.md` -> `certify_11x_gate` -> local commit. |
| **`MICRO_CHANGE`** | `<= 3` files, `< 5` AST callers, `0` routes/ORM changes | 3-line plan -> `inspect_ast_blast_radius` -> `QA-TEST-SYNC-01` + `run_ephemeral_qa` -> AST refresh -> `certify_11x_gate` -> `clean_workspace_11x(dry_run=false)` -> local commit. |
| **`FULL_11X`** | `> 3` files, new API/UI/ORM/security, `MED`/`HIGH` blast | `/plan` -> approved EARS `REQ-NNN` spec -> `session_flight_recorder` (`spec_path`) -> full pyramid + `QA-TEST-SYNC-01` -> `verify_spec_conformance.py` -> AST refresh -> `certify_11x_gate` -> cleanup -> local commit. |

---

## 3. Graphify AST-First & Token Discipline

- **3-Layer Context Search:** `inspect_ast_blast_radius` -> targeted `grep` -> `40–80L` reads (never dump full files blindly).
- **Zero Parallel Subagent `docker run`:** Parallel subagents may read or edit disjoint files concurrently, but **only the coordinator (or serialized `run_ephemeral_qa`) executes Docker QA** (`QA_MAX_CONCURRENT_CONTAINERS=1`).
- **Dual-UX `--json` Consumption:** Always pass `--json` to 11X CLIs (`PASS <= 2 KB`, `FAIL <= 8 KB`) and `mygit` (`mygit context --recent 5 --with-diff-stat --json`, `mygit diff-summary --json`) to avoid noisy terminal logs.
- **Standalone Fleet MCP Discipline:** For network, virtualization, edge reverse-proxy, or Day-2 Linux fleet operations, use read-only defaults in [MikroTik MCP](../mikrotik-mcp/index.md) (`29` tools, double-lock Safe Mode 60s), [Proxmox MCP](../proxmox-mcp/index.md) (`28` tools, triple-lock Safe Mode), [Nginx Proxy Manager MCP](../nginx-proxy-manager-mcp/index.md) (`39` tools, `sre-ro` default `24`, `S1`–`S8` guardrails + Hybrid Safe Mode), and [HostGrid MCP](../hostgrid/security-and-mcp.md) (`10` tools, `9` RO + RBAC-gated `propose_patch_plan`) — never SSH directly from coding agents.
- **Objective Technical Critique:** Skip sycophantic praise; verify premises against AST, files, and budgets; cite defects or simpler designs directly.
- **Closure Gate (`QA-GIT-GATE-01`):** Always verify fresh Docker output after the last edit, purge L1 caches (`clean_workspace_11x`), create clean local `git commit`(s), and **STOP** (never auto-`git push` or auto-deploy).

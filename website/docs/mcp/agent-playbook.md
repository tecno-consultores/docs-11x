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
- **Standalone Fleet MCP & Wave 3 Delivery Discipline:** For network, virtualization, container registry, edge reverse-proxy, or Day-2 Linux fleet operations, operate under read-only defaults with [MikroTik MCP](../mikrotik-mcp/index.md) (`30` tools, `9` `modern_v7` domains, guided `group_by` + `summary_only`, mTLS + OIDC/JWKS, Safe Mode 60s), [Proxmox MCP](../proxmox-mcp/index.md) (`30` tools, PDM 1.0 GA RO federation, Safe Mode v2 + `PlanStore` incl. `proxmox_provision_guest` & `proxmox_export_guest_blueprint`), [Nginx Proxy Manager MCP](../nginx-proxy-manager-mcp/index.md) (`40` tools, `sre-ro` default `25`, `npm_batch_fleet_audit`, OIDC/JWKS, `S1`–`S8` guardrails + Hybrid Safe Mode), [Docker Hub MCP](../dockerhub-mcp/index.md) (`37` tools, `sre-ro` default `20`, `hub_diff_sbom_attestations` & opt-in OCI v1.1 multi-registry, `D1`–`D8` guardrails + HMAC-SHA256 Hybrid Safe Mode, `0` `docker.sock`), [Ops-11X MCP](ops-11x-tools.md) (`9` tools incl. read-only `verify_live_deployment`, zero embedded SSH/live `tofu apply`), and [HostGrid MCP](../hostgrid/security-and-mcp.md) (`10` tools, `9` RO + RBAC-gated `propose_patch_plan`). For Wave 3 client delivery readiness, pair active MCPs with local CLIs (`mygit`, `gh`, `glab`, and cloud-only `tofu`), stopping strictly at `QA-GIT-GATE-01` and Safe Mode v2 human approval checkpoints.
- **Objective Technical Critique:** Skip sycophantic praise; verify premises against AST, files, and budgets; cite defects or simpler designs directly.
- **Closure Gate (`QA-GIT-GATE-01`):** Always verify fresh Docker output after the last edit, purge L1 caches (`clean_workspace_11x`), create clean local `git commit`(s), and **STOP** (never auto-`git push` or auto-deploy).

---

## 4. 28 Supported AI Coding Agents & 6 Native Plugins (`--agents`)

`npx -y @sinfallas/mcp-qa-11x@latest quickstart --agents auto` detects workspace markers and generates minimal Thin-Repo bridges across **28 AI coding agents** (`21` native MCP clients, **`6` native marketplace plugins**: `.claude-plugin/`, `.antigravity-plugin/`, `.cursor-plugin/`, `.codex-plugin/`, `.devin-plugin/`, `.hermes-plugin/`, plus `SessionStart` / `SubagentStart` hooks in `hooks/qa-11x-hooks.json` & `hooks/hooks-cursor.json`):

| Agent ID (`--agents`) | Assistant / Environment | Category | Generated Bridge File | Integration Scope |
| :--- | :--- | :--- | :--- | :--- |
| `antigravity` | Google Antigravity IDE | IDE | `AGENTS.md` | Full (Skills + `$HOME` + MCP + `.antigravity-plugin/`) |
| `claude-code` | Claude Code CLI | CLI | `CLAUDE.md` | Full (Skills + `$HOME` + MCP + `.claude-plugin/` + `SessionStart`/`SubagentStart` hooks) |
| `claude-desktop` | Claude Desktop | Desktop | `AGENTS.md` | Bridge + multi-OS JSON MCP |
| `cursor` | Cursor IDE | IDE | `.cursor/rules/qa-11x.mdc` | Full (Skills + MCP + `.cursor-plugin/` + `sessionStart` hook) |
| `windsurf` | Windsurf (Codeium) | IDE | `.windsurfrules` | Full (Skills + `$HOME` `global_rules.md` + MCP) |
| `copilot` | GitHub Copilot (VS Code) | IDE | `.github/copilot-instructions.md` | Bridge + `~/.copilot/skills` + VS Code MCP |
| `codex` | OpenAI Codex CLI | CLI | `AGENTS.md` | Full (Skills + `$HOME` + TOML MCP + `.codex-plugin/`) |
| `gemini-cli` | Google Gemini CLI | CLI | `GEMINI.md` | Full (Skills + `$HOME` + `gemini-extension.json` + MCP) |
| `gemini-code-assist` | Gemini Code Assist | IDE | `.gemini/styleguide.md` | Bridge + shared `.gemini/` skills & IDE MCP |
| `cline` | Cline (VS Code / CLI) | IDE | `.clinerules` | Bridge + `cline_mcp_settings.json` MCP |
| `roo-code` | Roo Code | IDE | `.roo/rules/qa-11x.md` | Bridge + `rooveterinaryinc.roo-cline` MCP |
| `aider` | Aider CLI | CLI | `.aider.conf.yml` (`read: AGENTS.md`) | Declarative YAML Bridge *(no native stdio MCP registry)* |
| `continue` | Continue.dev | IDE | `.continue/rules/qa-11x.md` | Bridge + `.continue/mcpServers/qa-11x.yaml` |
| `zed` | Zed Editor AI | IDE | `.rules` | Full (Bridge + `~/.config/zed/AGENTS.md` + `context_servers` MCP) |
| `devin` | Devin Autonomous Agent | Autonomous | `AGENTS.md` | Bridge + `.devin-plugin/` + `mcp_config.json` |
| `cody` | Sourcegraph Cody | IDE | `.sourcegraph/qa-11x.rule.md` | Declarative Bridge *(enterprise/IDE settings)* |
| `amazon-q` | Amazon Q Developer | IDE | `.amazonq/rules/qa-11x.md` | Bridge + `~/.aws/amazonq/mcp.json` |
| `jetbrains-ai` | JetBrains AI / Junie | IDE | `.junie/guidelines.md` | Bridge + `~/.junie/mcp/mcp.json` |
| `augment` | Augment Code | IDE | `.augment/rules/qa-11x.md` | Bridge + `~/.augment/settings.json` |
| `trae` | Trae IDE | IDE | `.trae/rules/qa-11x.md` | Bridge + `.trae/mcp.json` |
| `hermes` | Hermes Agent | Autonomous | `AGENTS.md` | Bridge + `~/.hermes/skills` + `.hermes-plugin/plugin.yaml` + MCP |
| `opencode` | OpenCode CLI | CLI | `AGENTS.md` | Full (Skills + `$HOME` + `mcp.qa-11x`) |
| `goose` | Block Goose | CLI | `.goosehints` | Bridge + YAML `config.yaml` `extensions:` |
| `kilo-code` | Kilo Code | IDE | `.kilocode/rules/qa-11x.md` | Bridge + `kilocode.kilo-code` & `kilo.jsonc` |
| `bolt` | Bolt.new | Vibe-Coding | `.bolt/prompt` | Declarative Bridge *(cloud remote HTTP/SSE connectors)* |
| `lovable` | Lovable.dev | Vibe-Coding | `.lovable/rules.md` | Declarative Bridge *(Custom Knowledge / cloud remote MCP)* |
| `v0` | Vercel v0 | Vibe-Coding | `.v0/rules.md` | Declarative Bridge *(project brief / cloud remote MCP)* |
| `replit` | Replit Agent | Vibe-Coding | `replit.md` | Bridge + workspace `.agents/skills/` (`install-skill --target workspace`) |

---

## 5. Mandatory Closure Protocol, A2A Card, Zero-LLM Compactor & Local LLMs

### 11-Step Closure Protocol (`FULL_11X`)
Before closing any `FULL_11X` task, agents complete: (1) mandatory `>= 95%` unit + BDD tests (`QA-TEST-SYNC-01`), (2) fresh serialized Rule Zero Docker run, (3) bilingual docs/CHANGELOG/ROADMAP/TESTING sync + `session_flight_recorder` (`CERTIFIED_CLEAN`; `action="clear"` emits `SEC-06`-redacted `memory_handoff_hint` `<= 500` chars for optional `engram` persistent memory using the lean 8-tool profile `engram mcp --tools=core,mem_session_summary,mem_session_start`), (4) full `certify_11x_gate` covering secrets, Trivy, JSON key uniqueness, zero orphan UI/API, AST boundaries & FINOS CALM, ORM/migration parity, `verify_spec_conformance.py`, `QA-GITIGNORE-TEST-01`, differential coverage, and L1 cleanup (`clean_workspace_11x`) before stopping at local `git commit`. For iterative full-repository convergence audits or explicit multi-perspective advisory panels, load [`qa-11x-convergence-loop`](skills/qa-11x-convergence-loop.md) (`convergence_loop_ctl.py`) and [`qa-11x-curia`](skills/qa-11x-curia.md) (`curia_tally.py`, isolated read-only subagents, `0` Docker per advisor, `DRAFT`-only spec invariant).

### A2A Agent Card (`agentCard.ts`) & `TaskStateGuard`
- **`/.well-known/agent-card.json`:** Deterministic Agent2Agent (`0.2.1`) manifest written atomically (anti-path-traversal + anti-symlink) advertising skills, `promptGuard`, Rule Zero Docker, and `QA-GIT-GATE-01`.
- **`task-capacity` Extension (`1..32`):** Enforced via canonical URI `urn:qa-11x:extensions:task-capacity:v1` (and compatibility URI `urn:quaia:extensions:task-capacity:v1`) backed by `TaskStateGuard` (`AVAILABLE` / `BUSY` `409` / `BROKEN` states, `DEFAULT_TELEMETRY_TIMEOUT_MS = 8,000 ms`, `DEFAULT_HEAVY_TRANSFER_TIMEOUT_MS = 180,000 ms`).

### Zero-LLM 2-Tier Context Compactor (`compact_context_11x.py`)
Summarizing long transcripts via a secondary LLM introduces **Indirect Prompt Injection** (OWASP LLM01). Instead, `compact_context_11x.py` estimates tokens deterministically (`ceil(len / 4)`, triggers above `90%` of `--context-window`, default `200,000`) and compacts without calling any LLM:
- **Tier 1 (Mask Old Tool Outputs):** Keeps the 6 most recent tool results intact (`--keep-recent-tools 6`) and replaces older results with `"[tool result cleared]"` while preserving `assistant.tool_calls`.
- **Tier 2 (Atomic Pruning):** Drops oldest atomic `assistant(tool_calls) + tool_result` groups (never splitting call/result pairs, always preserving the initial `system` block and root `user` prompt) until under threshold and within `--keep-last-messages 20`.

### Local LLM Inference Profiles (`Ollama` & `vLLM >= 0.29.0`)
- **Single System Message:** Merge all governance directives and tool schemas into a single `role: "system"` message at index `0` (multiple/mid-conversation system messages break strict Jinja templates on local open models).
- **Guided Decoding (`vLLM`):** Set `tool_choice: "required"` on mandatory verification steps and mark all output tool JSON schema fields in `required`.
- **Dual Sampling Profiles & GPU Timeouts:** Use **`thinking: none`** (`temperature: 0.7`, `top_p: 0.8`, `presence_penalty: 0.0`) for fast routing/JSON extraction and **`thinking: low | medium`** (`temperature: 1.0`, `top_p: 0.95`, `presence_penalty: 0.5`; **never `presence_penalty >= 1.5`**, which breaks tool-calling loops) for AST/debugging. Set `--max-model-len` aligned with `90%` compaction threshold and client read timeouts `>= 180s` (`heavy_transfer`) on single-GPU hosts.

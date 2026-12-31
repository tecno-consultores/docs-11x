# QA-11X MCP Tools (20), Resources (13) & CLI (14)

- **Package:** [`@sinfallas/mcp-qa-11x`](https://www.npmjs.com/package/@sinfallas/mcp-qa-11x) (`bin: mcp-qa-11x`, Node `>= 24.0.0`, MCP Registry: `io.github.tecno-consultores/mcp-qa-11x`)

---

## 1. All 20 Canonical MCP Tools (`--toolset=core|auto|full`)

| # | Tool Name | Set | Purpose |
| :-: | :--- | :---: | :--- |
| 1 | `inspect_project_config` | `core` | Detect 16 stacks (incl. dual-engine `iac/`), Level-1 polyglot frameworks & Kotlin JVM, linter flags, missing pillars, `6` Companion MCP categories (incl. `persistent_memory` / `engram`), tier readiness, and update status |
| 2 | `inspect_ast_blast_radius` | `core` | Query `graphify-out/graph.json` (incl. `*.astro`, `*.razor`, `*.cshtml`) for code Q&A, hotspots, and pre-edit blast radius |
| 3 | `audit_test_pyramid_gaps` | `core` | Audit L01–L14 coverage gaps (incl. enterprise-only `L14_PROPERTY_STATEFUL_METAMORPHIC`), orphan files/APIs (incl. Astro, Remix/RRv7, TanStack Start, Litestar, Blazor/bUnit, Quarkus/Micronaut/Ktor, Kotlin JVM), and spec coverage |
| 4 | `fetch_blueprint_bundle` | `core` | Fetch SHA-256 verified stack blueprints & scripts (`include_content: false` index mode) |
| 5 | `bootstrap_or_merge_11x` | `core` | Surgically merge `.example` templates without altering app code (`dry_run` default) |
| 6 | `init_or_append_agents_md` | `core` | Create/update `AGENTS.md` Thin-Repo connector, `.qa-11x.json`, and governance docs |
| 7 | `reconcile_agents_governance` | `core` | Back up, prune duplicated local `.agents/` rules, and patch `.gitignore` |
| 8 | `propose_skill_evolution_pr` | `core` | Generate Dual-Consumer skill evolution proposal & GitHub URL (never emails directly) |
| 9 | `session_flight_recorder` | `core` | Atomic `save`/`recover`/`clear` of `0600` `session_checkpoint.json` & `ACTIVE_TASK.md`; `clear` emits additive `SEC-06`-redacted `memory_handoff_hint` (`<= 500` chars) preserving pre-clear `spec_path` context |
| 10 | `run_ephemeral_qa` | `core` | Run serialized Rule Zero Docker QA stages (`lint`, `unit`, `sast`, `all`, etc.), `expect_red`, auto-clean L1; supports opt-in provider-agnostic **OpenSSH Remote Workspace Runner** (`QA_REMOTE_RUNNER_*` > `.qa-11x.json#remoteRunner`, `mode: "off" \| "ssh" \| "auto"`, zero `remote_host` param preserving frozen `RunEphemeralQaInputSchema`, `tar` default / `rsync` opt-in, remote Rule Zero pre-flight + per-UID `slot-0.lock` + `finally` teardown + anti-zip-slip evidence harvest); on hosts without GNU `make` (`ENOENT`), resolves `Makefile` recipes for `docker compose`, `docker run`, `$(MAKE) -C`, and verified `./scripts/qa.sh <stage>` wrappers (`<= 512 KiB` regular non-symlink `+x` file inside workspace, `shell: false`, active `--rm` + `--cap-drop=ALL` + `docker compose`/`docker run`, zero `--privileged`, pre-spawn TOCTOU check) while recording `.agents/.qa-evidence.json` and harvesting coverage |
| 11 | `clean_workspace_11x` | `core` | 3-level cleanup (L1 caches incl. `.astro`, `.react-router`, `.tanstack`, stopped containers, orphan nets; preserves reports, Docker images & `PROTECTED_BREAKER_REL_PATHS` incl. `.agents/.cache/convergence_state.json`) |
| 12 | `audit_security_stig_owasp` | `core` | 22 STIG V6R5 / ASVS 5.0 controls + 48 static rules (`+QA-UI-I18N-01`, `+SEC-FAIL-CLOSED-HTTP`, `+SEC-03` HCL & Kotlin SQL templates, expanded `SEC-17`, `SEC-10` `.env` perm guard, `<= 90d` `QA-IGNORE-EXPIRED`, `FORBIDDEN_BASELINE_RULES`, `QA11X_REFERENCE_DATE`, `ENTERPRISE_HOLLOW_GATE`), SARIF 2.1.0, baseline |
| 13 | `certify_11x_gate` | `core` | `13+1`-check pre-commit certification gate (incl. Gate 7 Drizzle/TypeORM/Exposed parity, opt-in cryptographic `RED -> GREEN`, and non-blocking `[CHANGELOG-DETAIL-01]` advisory warning in parity with `certify_task_completion.sh` Gate 10 when `>= 4` code/config files change without structured `## [Unreleased]` entries — `rc=0` even under `--strict`, exempt in `starter` without `CHANGELOG.md`) |
| 14 | `analyze_ecosystem_specs` | `ext` | Zero-footprint multi-repo `:ro` reverse-specs (incl. Level-1 polyglot routes & Kotlin DTOs), OpenAPI 3.1, HTML explorer |
| 15 | `audit_vibe_prototype` | `ext` | Diagnose/harden AI prototypes (`VIBE-SEC-001`..`QA-005`) + PG17 RLS SQL |
| 16 | `evaluate_agent_trajectory` | `ext` | Offline/Docker evaluation of agent trajectories & RAG (`rawTrace`, AST order) |
| 17 | `run_llm_red_team` | `ext` | Audit Promptfoo configs vs OWASP LLM Top 10 & run offline/Docker probes |
| 18 | `validate_calm_architecture` | `ext` | Validate FINOS CALM `1.2` models, 7 mandatory QA-11X controls, auto-discovery, duplicate-key/dangling-control checks & `"architecture/calm.json": "declined"` |
| 19 | `evaluate_release_gate` | `ext` | Evaluate `GO`/`NO_GO` release gate from anti-XXE JUnit XML, telemetry, defects, and additive Meta-Gates `MG-05` (`release_evolution_dr`) & `MG-06` (`supply_chain_privacy_mcp`) |
| 20 | `sync_enterprise_tms` | `ext` | Zero-infra traceability sync (`inventory`/`push`/`pull`) for Jira, Zephyr, Xray, GitHub Issues |

### `--toolset` Filtering (`QA_11X_TOOLSET`)
- `full` *(default)*: All **20** tools (`<= 22.5 KB`).
- `core`: Strictly the **13** core tools (`<= 14.3 KB`).
- `auto`: Starts with `core` and conditionally enables extension tools from workspace markers (`.bolt`/`.lovable`/`.v0`/`.replit` -> `audit_vibe_prototype`; `architecture/` or `enterprise` tier -> `validate_calm_architecture`; AI/Promptfoo markers -> `evaluate_agent_trajectory` + `run_llm_red_team`; `.qa-11x.json` -> `evaluate_release_gate` + `sync_enterprise_tms`; `>= 2` subprojects -> `analyze_ecosystem_specs`).

---

## 2. All 13 MCP Resources (`?lang=en|es`)

1. `blueprint://manifest` (`application/json`)
2. `blueprint://core/philosophy`
3. `blueprint://security/disa-owasp-22`
4. `blueprint://database/postgres-rls-worm`
5. `blueprint://{stack}/readme` *(template across all 16 stacks, incl. `blueprint://iac/readme`)*
6. `blueprint://ui/refactoring-ui/{topic}` *(template)*
7. `blueprint://core/active-task-template`
8. `blueprint://core/cleanup-script`
9. `blueprint://core/roadmap-validator`
10. `blueprint://ai/evals-redteam`
11. `blueprint://mobile-appium/readme`
12. `blueprint://vibe-rescue/readme`
13. `blueprint://skills/tactical-patterns-11x`

---

## 3. All 14 CLI Subcommands (`mcp-qa-11x`)

`quickstart` · `install-skill` (`install`) · `init-agents` (`init-agents-md`) · `reconcile-agents` · `tms-sync` · `doctor` (`status`, supports `--fleet-lock`, non-blocking Engram profile advisories, and the `remote_runner` Rule Zero probe — satisfying Rule Zero in `mode: "ssh"` on lightweight Docker-less clients when remote Docker + Compose are healthy) · `upgrade` (`cache-clean`) · `certify` (`--strict`, `--release-gate`, `--share`, `--badge`) · `audit` (`security|pyramid|vibe|calm|all`, `text|json|sarif`, `--fail-on`) · `blast-radius` (`--changed-since`, `--git-signals`) · `mcp-config` (`--client auto|all|<id>`, 21 IDEs, `--install`, `--toolset`) · `completion` (`fish|bash|zsh`) · `uninstall` (`--scope project|global|all`) · `diagnose-session` (`--discover`, `--transcript`, `--redact skeleton|evidence|full`).

---

## 4. Companion MCPs (`6` Categories) & Persistent Memory (`engram`) Handoff

`detectCompanionMcps` (`mcp-server/src/utils/companionMcpDetector.ts`) inspects JSON, JSONC, TOML, and YAML client configurations (linear non-backtracking parser honoring `#` comments and `disabled: true` / `enabled: false`, with strict `SEC-06` zero raw `env` value disclosure) across **6 Companion MCP categories**: `browser_live`, `sast_taint`, `sca_container`, `lsp_symbolic`, `mobile_live`, and **`persistent_memory` (`engram`)**:

- **Lean 8-Tool Engram Profile:** Classifies detected `engram` entries as `virgin` (absent), `broad` (e.g., `--tools=agent`), or `lean` (`engram mcp --tools=core,mem_session_summary,mem_session_start`), surfacing optional non-blocking EN/ES advisories (`COMPANION_MEMORY_INSTALL`, `COMPANION_MEMORY_TRIM_PROFILE`) in `inspect_project_config` and `mcp-qa-11x doctor` without setting `exitCode = 1`, adding blockers, or displacing `<= 3` mandatory next steps.
- **`SEC-06`-Redacted Flight-Recorder Handoff:** `session_flight_recorder(action="clear")` emits an additive `memory_handoff_hint` (`<= 500` chars, `SEC-06` redacted, preserving pre-clear `spec_path` context) across both `native-ts` and `python-ctl` backends without changing the frozen `session_checkpoint.schema.json` (`"1.0"`) disk contract or adding extra MCP tools.

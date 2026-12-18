# Skill: `qa-11x-llm-evaluator`

- **Slug:** `qa-11x-llm-evaluator` · **Role:** Dual-mode LLM, RAG, multimodal, voice, and MCP agent trajectory evaluation & OWASP LLM Top 10 red-teaming.

## Activation Trigger
Load whenever testing prompts, structured outputs, retrieval pipelines, MCP tool-calling agents, or OWASP LLM Top 10 red-teaming suites.

## Key Invariants Enforced
- **Mode 1 (`$0` Offline CI Contracts):** Deterministic Pytest suites (`make test-ai-offline`) validating JSON schema outputs, `promptGuard` injection boundaries, trace adapters (`golden_from_traces.py` for LangChain, LangGraph, LlamaIndex, CrewAI, AutoGen), WebRTC voice latency (`TTFB p95 <= 500ms`), and PDF/OCR `Decimal` accuracy.
- **Mode 2 (Opt-In Live Evaluation):** Runs DeepEval (`HallucinationMetric <= 0.05`, `FaithfulnessMetric >= 0.90`) and Promptfoo red-teaming (`run_llm_red_team`) inside ephemeral Docker (`exit 2` when API credentials are absent — never silent pass).
- **MCP Agent Trajectory Auditing (`evaluate_agent_trajectory`):** Verifies AST-first tool order, `QA-GIT-GATE-01` compliance (zero unauthorized pushes), and secret redaction across recorded `rawTrace` transcripts.

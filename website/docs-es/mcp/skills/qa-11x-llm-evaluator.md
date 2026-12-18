# Skill: `qa-11x-llm-evaluator`

- **Slug:** `qa-11x-llm-evaluator` · **Rol:** Evaluación dual-mode de LLM, RAG, multimodal, voz, trayectorias de agentes MCP y red-teaming OWASP LLM Top 10.

## Disparador de Activación
Cargar al probar prompts, salidas estructuradas, pipelines de recuperación RAG, agentes con llamadas MCP o suites de red-teaming OWASP LLM Top 10.

## Invariantes Clave Impuestas
- **Modo 1 (Contratos CI Offline `$0`):** Suites Pytest deterministas (`make test-ai-offline`) validando esquemas JSON, fronteras anti-inyección `promptGuard`, adaptadores de trazas (`golden_from_traces.py` para LangChain, LangGraph, LlamaIndex, CrewAI, AutoGen), latencia de voz WebRTC (`TTFB p95 <= 500ms`) y precisión `Decimal` en PDF/OCR.
- **Modo 2 (Evaluación Viva Opt-In):** Ejecuta DeepEval (`HallucinationMetric <= 0.05`, `FaithfulnessMetric >= 0.90`) y red-teaming Promptfoo (`run_llm_red_team`) en Docker efímero (`exit 2` si faltan credenciales API — nunca falso verde).
- **Auditoría de Trayectorias MCP (`evaluate_agent_trajectory`):** Verifica orden AST-first, cumplimiento de `QA-GIT-GATE-01` (cero push no autorizado) y redacción de secretos sobre `rawTrace`.

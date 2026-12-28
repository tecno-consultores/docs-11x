# Kubernetes Helm (`restricted`) y Sovereign AI Gateway

Ops-11X ofrece dos extensiones empresariales opt-in auditadas de forma determinista por las reglas `OPS-K8S-001..003` y `OPS-AI-001..003` del motor.

---

## 1. Kubernetes / Helm Capa 2 y GitOps Manual (`blueprints/k8s-helm/`)

### Chart Helm v2 Endurecido Multi-Release (`charts/ops11x-app/`, `_helpers.tpl`)

- **Pod Security Admission (`namespace.yaml`):** Configura `namespace.create: false` por defecto para seguridad multi-release, imponiendo `pod-security.kubernetes.io/{enforce,audit,warn}: restricted` (`enforce-version: v1.31`).
- **Endurecimiento de Workloads (`deployment.yaml`):**
  - Exige `image.digestSha256` de 64 caracteres hex en `@sha256:` minúscula (cero tags mutables).
  - `automountServiceAccountToken: false`, `hostNetwork/hostPID/hostIPC: false`.
  - UID/GID/fsGroup `10001`, `runAsNonRoot: true`, `allowPrivilegeEscalation: false`, `readOnlyRootFilesystem: true`, `capabilities.drop: [ALL]`, `seccompProfile.type: RuntimeDefault`.
  - Requests/limits explícitos de CPU y memoria, `emptyDir` en RAM `/tmp` (`32Mi`), probes liveness/readiness.
- **Red y Disponibilidad:** `NetworkPolicy` deny-by-default en `Ingress` + `Egress` (solo namespace ingress, puerto datastore y DNS `53` de `kube-system`), CRD `Middleware` real de Traefik + `Ingress` TLS/OSHP (`traefik`/`nginx`), `PodDisruptionBudget` (`minAvailable: 1`) y suite `helm lint --strict` + `helm unittest`.

### Promoción GitOps Manual (`gitops/`)
- **ArgoCD (`argocd-application.yaml`):** `targetRevision: v1.0.0` pineado, omite `syncPolicy.automated` para exigir sincronización humana explícita en producción (`OPS-K8S-003`).
- **Flux (`flux-helmrelease.yaml`):** `GitRepository` pineado a `ref.tag: v1.0.0` + `HelmRelease` con `suspend: true` y remediación de rollback documentada.

---

## 2. Sovereign AI Gateway Opt-In (`blueprints/ai-gateway/`)

Diseñado para inferencia LLM privada o air-gapped y enrutamiento MCP solo lectura sin riesgos de proxies comerciales:

!!! danger "Prohibición Permanente de `LiteLLM Proxy` (`OPS-AI-001`)"
    `LiteLLM Proxy` está permanentemente prohibido en todos los blueprints y auditorías de Ops-11X debido a incidentes de cadena de suministro PyPI / CISA KEV 2026 y licenciamiento comercial. Ops-11X estandariza estrictamente en **Ollama (MIT)** + **Bifrost en Go (Apache-2.0)**.

- **Stack Compose Endurecido (`docker-compose.ai.yml`):**
  - `ollama/ollama@sha256:<DIGEST>` (`UID 10001`, `read_only: true`, `cap_drop: [ALL]`, `4096m`, `127.0.0.1:11434`, sonda `ollama list`, `OLLAMA_ORIGINS=http://bifrost:8085`).
  - `maximhq/bifrost@sha256:<DIGEST>` (`UID 10001`, `read_only: true`, `cap_drop: [ALL]`, `512m`, `127.0.0.1:8085`, esquema oficial `v2.x` de `bifrost-config.json` con compatibilidad `v1.x`).
  - Ambos aislados en `ai_internal` (`internal: true`); cero exposición `0.0.0.0` (`OPS-AI-002`).
- **Topes de Presupuesto y MCP Solo Lectura (`bifrost-config.json`):**
  - Impone `budget_usd_monthly` finito y positivo en raíz (`250`) y por clave virtual de equipo (`100`, `rate_limit_rpm: 60`, secretos únicamente vía SOPS+age — `OPS-AI-003`).
  - Expone `/metrics` Prometheus en `8085` para VictoriaMetrics.
  - Configura `mcp_gateway` con `allow_mutating_tools: false` y `allowed_servers: ["ops-11x-ro", "qa-11x-ro"]`.
- **Ingreso Privado (`traefik-ai-route.yml`):** TLS `websecure`, `ipAllowList` a CIDRs privados (`127.0.0.1/32` + RFC1918), `rateLimit` (`average: 20`, `burst: 40`), cabeceras OSHP y cabecera `Server` suprimida.

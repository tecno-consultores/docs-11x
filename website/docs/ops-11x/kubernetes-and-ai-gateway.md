# Kubernetes Helm (`restricted`) & Sovereign AI Gateway

Ops-11X provides two opt-in enterprise extensions audited deterministically by `engine/` rules `OPS-K8S-001..003` and `OPS-AI-001..003`.

---

## 1. Layer 2 Kubernetes / Helm & Manual GitOps (`blueprints/k8s-helm/`)

### Hardened Helm v2 Chart (`charts/ops11x-app/`, `version: 1.0.0`)

- **Pod Security Admission (`namespace.yaml`):** Enforces `pod-security.kubernetes.io/{enforce,audit,warn}: restricted` (`enforce-version: v1.31`).
- **Workload Hardening (`deployment.yaml`):**
  - Requires 64-hex `image.digestSha256` (no mutable tags).
  - `automountServiceAccountToken: false`, `hostNetwork/hostPID/hostIPC: false`.
  - UID/GID/fsGroup `10001`, `runAsNonRoot: true`, `allowPrivilegeEscalation: false`, `readOnlyRootFilesystem: true`, `capabilities.drop: [ALL]`, `seccompProfile.type: RuntimeDefault`.
  - Explicit CPU/memory requests & limits, `emptyDir` memory `/tmp` (`32Mi`), liveness & readiness probes.
- **Network & Availability:** Default-deny `Ingress` + `Egress` `NetworkPolicy` (strictly allowing ingress namespace, datastore port, and `kube-system` DNS `53`), TLS + OSHP `Ingress` annotations (`traefik`/`nginx`), `PodDisruptionBudget` (`minAvailable: 1`), and `helm unittest` hardening suite.

### Manual GitOps Promotion (`gitops/`)
- **ArgoCD (`argocd-application.yaml`):** Pinned `targetRevision: v1.0.0`, omits `syncPolicy.automated` so production promotions require explicit human sync (`OPS-K8S-003`).
- **Flux (`flux-helmrelease.yaml`):** Pinned `GitRepository` `ref.tag: v1.0.0` + `HelmRelease` with `suspend: true` and documented rollback remediation.

---

## 2. Opt-In Sovereign AI Gateway (`blueprints/ai-gateway/`)

Designed for air-gapped or private enterprise LLM inference and read-only MCP routing without commercial proxy risk:

!!! danger "Permanent `LiteLLM Proxy` Ban (`OPS-AI-001`)"
    `LiteLLM Proxy` is permanently banned across all Ops-11X blueprints and engine audits due to 2026 PyPI supply-chain / CISA KEV advisories and commercial licensing constraints. Ops-11X standardizes strictly on **MIT Ollama** + **Apache-2.0 Go Bifrost**.

- **Hardened Compose Stack (`docker-compose.ai.yml`):**
  - `ollama/ollama:0.6.5@sha256:96b7667c...` (`UID 10001`, `read_only: true`, `cap_drop: [ALL]`, `4096m`, `127.0.0.1:11434`, `OLLAMA_ORIGINS=http://bifrost:8085`).
  - `maximhq/bifrost@sha256:1d0a243b...` (`UID 10001`, `read_only: true`, `cap_drop: [ALL]`, `512m`, `127.0.0.1:8085`).
  - Both isolated on `ai_internal` (`internal: true`); zero `0.0.0.0` exposure (`OPS-AI-002`).
- **Budget Caps & Read-Only MCP Routing (`bifrost-config.json`):**
  - Enforces finite positive `budget_usd_monthly` at root (`250`) and per virtual team key (`100`, `rate_limit_rpm: 60`, SOPS+age env vars only — `OPS-AI-003`).
  - Exposes Prometheus `/metrics` on `8085` for VictoriaMetrics scraping.
  - Configures `mcp_gateway` with `allow_mutating_tools: false` and `allowed_servers: ["ops-11x-ro", "qa-11x-ro"]`.
- **Private Ingress (`traefik-ai-route.yml`):** TLS `websecure`, private CIDR `ipAllowList` (`127.0.0.1/32` + RFC1918), `rateLimit` (`average: 20`, `burst: 40`), OSHP headers, and stripped `Server` header.

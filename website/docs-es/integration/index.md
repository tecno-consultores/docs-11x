# Arquitectura Desacoplada QA↔Ops

**QA-11X** y **Ops-11X** están diseñados como familias hermanas estrictamente desacopladas que comparten **cero código fuente, cero credenciales de ejecución y cero dependencias mutuas de compilación**. Interoperan únicamente mediante **contratos JSON y SARIF congelados verificables criptográficamente**.

---

## Separación de Fronteras de Confianza

| Frontera | QA-11X (`10` Repositorios) | Ops-11X (`tecno-consultores/ops-11x`) |
| :--- | :--- | :--- |
| **Responsabilidad Central** | Certifica **qué** se entrega (calidad, pruebas, SAST, STIG/ASVS, CALM, OSCAL). | Gobierna **dónde y cómo** se opera (IaC, hardening, respaldos, compuertas, drift, rollback `<15s`). |
| **Credenciales de Producción** | **Cero.** Ejecución air-gapped offline únicamente. | SOPS+age en `<cliente>-ops` + secretos CI protegidos y env `0600` / SSH forced-command (`0` en repos de app). |
| **Mutación de Infra Viva** | **Ninguna.** Auditorías solo lectura + `git commit` local. | **Solo disparador humano manual** (`OPS-DEPLOY-GATE-01`, `when: manual`, `ops-11x-deploy-gate`). |
| **Modo Independiente** | 100% utilizable sin Ops-11X. | 100% utilizable sin QA-11X (`require_qa11x_verdict` es opt-in). |

---

## Puente Bidireccional de Contratos

1. **QA-11X -> Ops-11X:** `pr_verdict_attestation.json` firmado (`schema_version: 1`) + `dist/fleet.lock.json` certificado (`schema_version: "1.0"`) con sidecars `.sha256`, `.hmac` y `.cosign.bundle` Wave 5 verificados offline por `ops-11x gate` (`engine/deploy_gate.py`, `contracts/v2.1.0-freeze.json` + preservados `v2.0.0`/`v1.1.0`).
2. **Ops-11X y MCPs de Flota -> QA-11X:** Hallazgos `*.sarif` (`2.1.0`) de hardening, CIS, CVE y drift redactados bajo `SEC-06` desde `ops-11x`, [Proxmox MCP](../proxmox-mcp/index.md) (federación [HostGrid](../hostgrid/index.md)), [HostGrid](../hostgrid/index.md) (`export_host_report`), [Nginx Proxy Manager MCP](../nginx-proxy-manager-mcp/index.md) (`npm_export_compliance_sarif`, `0600`) y [MikroTik MCP](../mikrotik-mcp/index.md) (federación `RoSGrid`) junto a `ops_deploy_verdict.json` (`"1.0.0"`), ingeridos nativamente por [`qa-11x-hub`](../qa-11x/repos/qa-11x-hub.md), [`qa-11x-ui`](../qa-11x/repos/qa-11x-ui.md) y [`qa-11x-compliance-bundle`](../qa-11x/repos/qa-11x-compliance-bundle.md).
3. **Lenguaje de Arquitectura Compartido:** FINOS CALM `1.2` (`architecture/*.calm.json`) verificado offline bajo `--network none`.

Continúa en [Mapa del Ecosistema e Instalación Fácil](ecosystem-map-and-setup.md) · [Contratos Congelados](contracts.md) · [Flujo de Extremo a Extremo](end-to-end-flow.md) · [Soberanía Local](local-sovereignty.md) · [Gobernanza, Seguridad y Licencias](governance-security-and-licenses.md).

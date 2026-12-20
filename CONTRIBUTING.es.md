<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (C) 2026 Tecno Consultores -->

# 🤝 Contribuir a `docs-11x`

> 🌐 **Idioma:** [🇬🇧 Read in English](CONTRIBUTING.md) · **Español (Espejo)**

Gracias por contribuir a `tecno-consultores/docs-11x` (MIT Open Source). Quienes contribuyan deben cumplir el [Código de Conducta](CODE_OF_CONDUCT.es.md), la [Política de Seguridad](SECURITY.es.md) y el **Estándar QA-11X (Tier: `enterprise`, Pure Thin-Repo)**.

## Reglas de Ingeniería

1. **Paridad Bilingüe 1:1:** Cada cambio en `website/docs/` (EN) debe incluir su espejo exacto en `website/docs-es/` (ES), sincronizado en `zensical.toml` y `zensical.es.toml`, manteniendo `stylesheets/extra.css` idéntico byte a byte.
2. **Fidelidad Técnica:** Comandos CLI, códigos de salida, herramientas MCP, contratos y controles de seguridad deben corresponder al código real de los repositorios — nunca inventar banderas o rutas.
3. **Ejecución Rule Zero:** Ejecuta validaciones Python/Bash, compilaciones Zensical y el laboratorio trimodal dentro de Docker (`make qa-ci`). Nunca ejecutes linters/tests directamente en el host.
4. **Endpoints IA Deterministas:** Regenera `website/docs/llms.txt` y `website/docs/llms-full.txt` con `make docs-llms` tras cualquier cambio en navegación o documentación EN.
5. **Soberanía Local (`QA-GIT-GATE-01`):** Actualiza `CHANGELOG.{md,es.md}`, limpia `site/` y cachés (`make clean`), aprueba `certify` y crea commits locales con Conventional Commits. Nunca automatices `git push` ni despliegues a Cloudflare.
6. **Bandeja de Escritor Único (`propuestas/`):** Los agentes de repositorios hermanos (`qa-11x`, `ops-11x`, `mygit`, `mcp-proxmox-rest`, `mcp-mikrotik-rest`) nunca deben editar directamente `website/docs/**` ni `website/docs-es/**`; deben depositar una propuesta sin secretos (`SEC-06`) en la ruta ignorada `propuestas/YYYY-MM-DD-<proyecto>-<resumen>.md`. Solo el agente dedicado de `docs-11x` verifica los datos en solo lectura, aplica los cambios en paridad 1:1 EN/ES, certifica en Docker Rule Zero y archiva cada propuesta procesada en `propuestas/implementados-no-tocar/`.

# Skill: `qa-11x-screenplay-builder`

- **Slug:** `qa-11x-screenplay-builder` · **Rol:** Arquitecto de pruebas de aceptación y E2E Screenplay para Playwright, WebdriverIO/Appium, RBAC multi-rol y SSR.

## Disparador de Activación
Cargar al crear, refactorizar o revisar suites Playwright, WebdriverIO/Appium o pruebas de aceptación UI/API en aplicaciones mono-rol, RBAC multi-rol o multi-tenant.

## Invariantes Clave Impuestas
- **Patrón Screenplay (Actores, Habilidades, Tareas, Preguntas):** Separa la intención de negocio de selectores CSS frágiles mediante localizadores ARIA-first (`getByRole`, `getByLabel`, `data-testid`) y resiliencia semántica.
- **Anti-JSDOM, Navegador Real e Imágenes Pineadas (`QA-PLAYWRIGHT-PIN-01`):** Certifica geometría real (`375px`/`768px`/`1440px`), cero colisiones `position: fixed` (`UI-11X-01`), paridad de hidratación SSR (`QA-SSR-HYDRATION-01`), `@axe-core/playwright` (`0` violaciones WCAG 2.1/2.2 AA) y Lighthouse CI (`Perf >= 90`, `A11y >= 95`, `CLS = 0`) en `mcr.microsoft.com/playwright` (Noble Chromium) pineado.
- **RBAC Multi-Rol y Móvil MASVS v2.1:** Verifica contextos autenticados distintos (`OWNER`, `AUDITOR`, `USER`, cross-tenant) contra backends vivos sin mocks, más guardias Appium 3 de deep-links y biometría (`SEC-MOB-01`).

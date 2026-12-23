# Skill: `qa-11x-screenplay-builder`

- **Slug:** `qa-11x-screenplay-builder` · **Role:** Screenplay acceptance & E2E test architect for Playwright, WebdriverIO/Appium, multi-role RBAC, and SSR.

## Activation Trigger
Load whenever creating, refactoring, or reviewing Playwright, WebdriverIO/Appium, or UI/API acceptance suites across single-role or multi-role RBAC and multi-tenant applications.

## Key Invariants Enforced
- **Screenplay Pattern (Actors, Abilities, Tasks, Questions):** Separates business intent from brittle CSS selectors using ARIA-first locators (`getByRole`, `getByLabel`, `data-testid`) and self-healing semantic fallbacks.
- **Anti-JSDOM, Real Browser & Pinned Images (`QA-PLAYWRIGHT-PIN-01`):** Certifies real viewport geometry (`375px`/`768px`/`1440px`), zero `position: fixed` collisions (`UI-11X-01`), SSR hydration parity (`QA-SSR-HYDRATION-01`), `@axe-core/playwright` (`0` WCAG 2.1/2.2 AA violations), and Lighthouse CI (`Perf >= 90`, `A11y >= 95`, `CLS = 0`) inside pinned `mcr.microsoft.com/playwright` (Noble Chromium).
- **Multi-Role RBAC & Mobile MASVS v2.1:** Tests distinct authenticated contexts (`OWNER`, `AUDITOR`, `USER`, cross-tenant) against live backends without mocks, plus Appium 3 deep-link and biometric guards (`SEC-MOB-01`).

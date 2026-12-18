# Skill: `refactoring-ui`

- **Slug:** `refactoring-ui` · **Role:** Frontend visual design system, hierarchy, dark-mode tokens, and WCAG 2.1/2.2 AA layout certification.

## Activation Trigger
Load whenever building or restyling UI components, diagnosing cluttered interfaces, preventing fixed-footer viewport collisions, or selecting spacing, typography, color, and light/dark tokens.

## Key Invariants Enforced
- **Systems, Not Magic Numbers:** Derive spacing, typography, radii, and solid colors from named token scales (never translucent `opacity: 0.5` text that breaks contrast).
- **In-Flow Footers & Anti-JSDOM Geometry (`UI-11X-01`):** Never place `position: fixed` footers over tables or forms; place `<footer>` in-flow (`margin-top: auto`) outside `<main>`.
- **Zero Overflow, Zero CLS & Low INP (`< 200ms`):** Certify `scrollWidth <= innerWidth` across `375px`, `768px`, and `1440px`; apply `font-variant-numeric: tabular-nums` on numeric tables/counters; enforce `scroll-padding-top` (WCAG 2.2 SC 2.4.11) and `>= 24x24px` desktop / `>= 44x44px` touch target sizes (SC 2.5.8).
- **WCAG 2.1/2.2 AA & Forced Colors:** Contrast `>= 4.5:1` normal text / `>= 3:1` large text and UI boundaries; pair color with icons/text indicators; maintain 100% token parity across light, dark, and `forced-colors` themes.

# Skill: `refactoring-ui`

- **Slug:** `refactoring-ui` · **Rol:** Sistema de diseño visual frontend, jerarquía, tokens de modo oscuro y certificación de diseño WCAG 2.1/2.2 AA.

## Disparador de Activación
Cargar al diseñar o refactorizar componentes UI, diagnosticar interfaces saturadas, prevenir colisiones de footers fijos o definir tokens de espaciado, tipografía, color y tema claro/oscuro.

## Invariantes Clave Impuestas
- **Sistemas, No Números Mágicos:** Derivar espaciado, tipografía, radios y colores sólidos desde escalas de tokens nombrados (nunca texto translúcido `opacity: 0.5` que rompe contraste).
- **Footers En Flujo y Geometría Anti-JSDOM (`UI-11X-01`):** Nunca usar footers `position: fixed` sobre tablas o formularios; colocar `<footer>` en flujo (`margin-top: auto`) fuera de `<main>`.
- **Cero Overflow, Cero CLS y Bajo INP (`< 200ms`):** Certificar `scrollWidth <= innerWidth` en `375px`, `768px` y `1440px`; aplicar `font-variant-numeric: tabular-nums` en tablas numéricas; imponer `scroll-padding-top` (WCAG 2.2 SC 2.4.11) y tamaños táctiles `>= 24x24px` escritorio / `>= 44x44px` táctil (SC 2.5.8).
- **WCAG 2.1/2.2 AA y Forced Colors:** Contraste `>= 4.5:1` en texto normal / `>= 3:1` en texto grande y bordes UI; acompañar colores con iconos/etiquetas; mantener paridad 100% de tokens en claro, oscuro y `forced-colors`.

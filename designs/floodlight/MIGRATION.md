# Floodlight: WordPress migration

Block theme. `theme.json` is a real v3 file; `style.css` only uses `--wp--preset--*` variables.

## Templates
- header -> parts/header.html (alert bar, core/site-logo, core/navigation with submenus, status chip, button)
- footer -> parts/footer.html
- front_page -> templates/front-page.html, one pattern per section: hero, stats, facilities, programs, session, racquet (pickleball and badminton), news (core/query), award, visit
- page / single / archive -> page.html, single.html, home.html + archive.html; `page_membership` and `page_visit` -> page-membership.html, page-visit.html
- Bodies use core blocks only (gallery, image, table, list, details). The table styling targets `.wp-block-table`.

## Motion and how it attaches in WP
All JS is one file, `script.js`, enqueued with `wp_enqueue_script` (defer). The `js` class and 4 s fallback are a tiny inline script in `wp_head`.
- Floodlight canvas, spotlight mask, hero entrance: cover block with class `prc-hero` plus a canvas injected by JS (or a small `render_block` filter). Reduced motion draws one still frame.
- Pointer spotlight / touch drift: CSS vars `--mx --my` on `.prc-hero`, set by JS.
- Live status line: `[data-status]` paragraph (core/paragraph with custom attributes, or a tiny shortcode). Hours are data attributes; update them if hours change.
- Weather ("Stay inside tonight?"): `[data-weather]` paragraph, Open-Meteo, fails silently.
- 3D tilt: any group with class `is-style-prc-glass` (register a block style) plus `data-tilt` added by JS to `.prc-glass`.
- Glow border trace and header line trace: pure CSS scroll-driven animation (`animation-timeline: view()`), on `.prc-glass`, `.prc-news-card`, `.trace-line`. Falls back to a static border.
- Reveals and count-ups: JS adds `.reveal` to blocks with class `reveal`; IntersectionObserver. Visible with JS off.
- Program filter: buttons are JS-only; or replace with a category filter on a core/query block.
- Sticky compact header: `.is-scrolled` toggled by JS; mobile menu uses core/navigation's overlay or this small toggle.
- Page transitions: `@view-transition { navigation: auto; }` in CSS, `view-transition-name` on header and main. No JS.
- Film grain: CSS only (`body::after`).

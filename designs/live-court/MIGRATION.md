# Live Court: migration notes (concept 10)

Block theme layout: `theme.json` as is (presets give `--wp--preset--*`), `style.css` as the theme stylesheet, `script.js` enqueued in the footer, `templates.py` functions map to `parts/header.html`, `parts/footer.html`, `templates/front-page.html`, `page.html`, `single.html`, `home.html`/`archive.html`, `page-pickleball.html`, `page-membership.html`, `page-visit.html`, `page-facilities-and-features.html`, `page-indoor-complex.html`, `page-outdoor-complex.html`. Fonts (Outfit, JetBrains Mono) are enqueued from Google Fonts. No vendored libraries.

## Homepage sections to patterns
- `#hero` -> pattern `live-court/hero` (core/cover, columns, buttons, image). Stats row is a core/group of 4 stat blocks.
- `#live` -> pattern `live-court/dashboard` (5 cards, each a core/group with a `data-*` hook).
- `#map` -> pattern `live-court/court-map`. The SVG is a core/html block, the card and the text list are core/group and core/list. Reused as a synced pattern on the 3 facilities pages (`data-focus` = all, indoor, outdoor).
- `#pickleball` -> pattern `live-court/pickleball-week` (core/html timeline plus core/list).
- `#programs` -> `live-court/programs` (core/query over a Program post type, or 10 core/group cards).
- `#rates` -> `live-court/rates` (core/html toggle, core/group cards).
- `#facilities`, award, news (core/query + core/post-template), visit (core/columns + core/embed or core/html iframe).

## Behaviour and WordPress replacement
Everything is progressive enhancement: the page is complete without JS, and `prefers-reduced-motion` gets a fully static version.
| Behaviour | Attached by | In WP |
|---|---|---|
| `js` class, reveal on scroll (`.reveal`) | script.js + CSS | add class via block "Additional CSS class" |
| Court line draw-in (`[data-draw]`, `.ln`) | CSS + IntersectionObserver | map pattern markup, no plugin |
| Court map hover, focus, arrow keys, detail card | script.js `[data-court-map]` | same script, content from the text list in the pattern |
| Open now ring and strips (Eastern time, hours 6:30 am to 11 pm weekdays, 10 pm weekends) | script.js `renderOpen` | hours are constants in script.js; move to `wp_localize_script` from a Site Options field |
| Season dial | script.js `[data-dial]` | same, months are in the markup |
| Weather (Open-Meteo, fails silently) | script.js `[data-weather]` | same, no key needed |
| Pickleball timeline and countdown | script.js reads `.tl-bar` data attributes | generate bars from a Sessions custom post type or block attributes |
| Rates Premier/Member toggle and number tickers | script.js `[data-rates]`, `[data-count]` | core/html block, or a small block with two attributes |
| Program filter chips | script.js `[data-chips]` | core/query with a taxonomy filter, or keep the chips |
| Header scroll state, mobile menu, dropdown toggles | script.js | core/navigation overlay replaces the custom menu; keep scroll class via script |
| Scroll progress bar, cross-document view transitions | CSS only (`@view-transition`, `animation-timeline: scroll()`) | stylesheet only |
| Hero tilt and parallax | script.js pointer events | script only, optional |
| Season switch on schedule pages | links with `.seg` styling | core/buttons block style variation |
Booking buttons always go to CourtReserve (`target="_blank" rel="noopener"`).

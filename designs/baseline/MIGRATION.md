# Baseline (concept 9): WordPress migration

Block theme. `theme.json` is real v3 (palette paper/ink/signal, Inter Tight + Instrument Serif, spacing 20 to 80). `style.css` only uses `--wp--preset--*` variables plus a few local custom properties. Fonts load from Google Fonts (swap to `fontFace` entries in theme.json to self-host).

## Template parts and patterns
- `header()` -> parts/header.html (core/navigation with submenus, phone, core/buttons "Book a court"). `footer()` -> parts/footer.html.
- Grid lines overlay (`.gridlines`) -> a `core/html` block in the header part.
- Alert bar -> pattern `baseline/alert`.
- Home sections, each a self-contained pattern: `baseline/hero` (cover/group + heading + image + buttons), `baseline/stats` (columns), `baseline/strip` (01 Courts), `baseline/marquee-band` (group), `baseline/programs` (query loop over a "program" custom post type, or a list of links), `baseline/play`, `baseline/news` (core/query, 4 posts, post-featured-image + post-date + post-title), `baseline/visit`.
- `page` -> templates/page.html (post-title, post-featured-image, post-content, "In this section" via a small page-list block). `page_membership`, `page_visit` -> page-membership.html, page-visit.html. `single` -> single.html. `archive` -> home.html / archive.html (core/query with post-template, taxonomy filter as core/categories).
- Body copy is untouched classic content normalised to core blocks. `.entry-content` is `.wp-block-post-content`; table, gallery, image, list and quote styles apply to core blocks directly.

## Animations and how each attaches in WordPress
All motion is in `script.js` plus CSS. Enqueue both on `wp_enqueue_scripts` (script in footer, `defer`). The tiny inline snippet in `head_extra` (adds the `js` class, and removes it if the script never runs) goes in the header via `wp_head`.
- Masked line reveals: headings carry `data-lines` and `.ln > span` markup. In WP use a block style or `render_block` filter on `core/heading` with className `is-style-masked`; JS splits nothing, so for editor headings add the spans in the filter. Hero/section titles are static patterns, so no filter is needed there.
- Reveal on enter (`data-reveal`): add the attribute with a `render_block` filter on group/column blocks (or an `is-style-reveal` block style that the script would be extended to read).
- Image unmask (`data-unmask`): applied by script to `.entry-content .wp-block-image` and gallery figures; no editor work. Hero and play figures are pattern markup.
- Sticky horizontal photo strip: pattern `baseline/strip`. Pure CSS (`animation-timeline: view()`), `.strip-run` / `.strip-pane` / `.strip-track` are group blocks; each item is a core/image with caption. Fallback in script.js sets `html.strip-js` and drives the transform on scroll. Reduced motion or no JS: a normal scrollable row.
- Marquee band: CSS scroll-driven only, no autoplay.
- Count-up numerals: `data-count` on the stat number (core/paragraph with className `stat-n`).
- Custom cursor and magnetic buttons: script only. Cursor is created in JS, only for `(hover:hover) and (pointer:fine)` and no reduced motion. Magnetic: the script targets `.magnetic`; in WP add it to `.wp-block-button__link` with the `render_block` filter on core/button.
- Header hide on scroll down: script toggles `.is-hidden` on the header part.
- Mobile menu: the header part uses a custom button with `aria-expanded`; alternatively core/navigation `overlayMenu: mobile` with the same CSS skin.
- Open now chip and weather (Open-Meteo, no key): script reads `data-open` and `data-weather` elements in the hero pattern. Hours are hard-coded in script.js for Eastern time; move to a data attribute fed from a theme option.
- View Transitions: `@view-transition { navigation: auto; }` in CSS (cross-document, Chromium; ignored elsewhere). Shared elements use `view-transition-name`:
  - news image -> post hero: `vt-post-<ID>` on the `post-featured-image` img in the news card, archive card and single. In WP emit it with `render_block` on `core/post-featured-image` (`style="view-transition-name:vt-post-{$post_id}"`).
  - program card -> page header: `vt-page-<slug>` on the program thumbnail (first card per destination page) and on the page's featured image. Same filter, using `get_post_field('post_name')`.
  - Names must be unique per page; the template guarantees one holder per name.
- Reduced motion: `@media (prefers-reduced-motion: reduce)` disables view transitions, strip pinning, reveals, marquee motion and the cursor; the layout stays complete.

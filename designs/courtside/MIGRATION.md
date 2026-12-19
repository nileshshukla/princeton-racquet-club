# Courtside: WordPress migration notes

Theme type: block theme. `theme.json` is v3; `style.css` uses only `--wp--preset--*` variables.

## Template parts and templates
- `header()` -> parts/header.html (alert bar, brand, `core/navigation`, phone, Book button). The mobile bottom bar (Book, Call, Directions) is part of `footer()` -> parts/footer.html.
- `front_page` -> templates/front-page.html, built from these patterns, one per section:
  - `courtside/hero` (cover-free group: heading, lede, status, image, four action tiles as a `core/list` of links)
  - `courtside/session-hours` (columns: session card, hours table)
  - `courtside/rates` (three `core/table` blocks in columns; data from CourtReserve rates, edited by hand)
  - `courtside/schedules` (season tabs)
  - `courtside/programs` (list of linked rows)
  - `courtside/facilities` (stats group, three image columns, `core/details` for amenities)
  - `courtside/award`, `courtside/news` (`core/query` limited to 5 posts, date plus title list), `courtside/visit` (columns: facts, map `core/html` iframe), `courtside/closing-cta`.
- `page` -> page.html (sticky aside is a second column with `core/navigation` set to the page's children). `page_membership` -> page-membership.html, `page_visit` -> page-visit.html.
- `single` -> single.html (`core/post-title`, `core/post-date`, `core/post-terms`, `core/post-content`, `core/post-navigation-link`). `archive` -> home.html and archive.html (`core/query` grid, category links via `core/categories`).

## JavaScript and its WordPress replacement
- Menu and submenu toggles: replaced by `core/navigation` overlay and submenu behaviour. Delete that part of script.js.
- Open now / Closed status: needs a small plugin or the theme's `script.js` enqueued via `wp_enqueue_script`. It reads hours from a `data-hours` attribute; render that from a Site Option or block attribute. Without JS the static hours table is shown. Sunset for "dusk" is approximated in JS for Princeton, NJ.
- Season tabs: progressive enhancement over a plain list of links. Without JS all four seasons list for juniors and adults. Replace with two `core/details` per audience, or keep the script in a `courtside/schedules` pattern.
- Amenities disclosure: `core/details`, no JS.

## Notes
- All Book, Register and Log in buttons are `core/button` blocks pointing at CourtReserve with `rel="noopener"` and `target="_blank"`.
- Fonts: Inter via Google Fonts; in WP register with `theme.json` `fontFace` and self-host for performance.
- The preview ribbon nudge for the mobile bar (`.prc-preview-ribbon` bottom offset in style.css) is for the preview only and should be deleted.

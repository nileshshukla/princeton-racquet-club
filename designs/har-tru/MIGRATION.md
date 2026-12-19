# Har-Tru: WordPress migration notes

theme.json is a real v3 theme.json. style.css uses only the generated `--wp--preset--*` variables, so it can be the block theme's style.css unchanged.

## Template parts and templates
- `header()` -> parts/header.html (alert bar plus sticky header). Alert bar can be its own part or a pattern.
- `footer()` -> parts/footer.html
- `front_page()` -> templates/front-page.html, composed of the patterns below
- `page()` -> templates/page.html; `page_membership`, `page_visit` -> page-membership.html, page-visit.html
- `single()` -> templates/single.html; `archive()` -> templates/home.html and archive.html (core/query, category pills via core/categories)

## Homepage sections to block patterns
hero, scoreboard (stats), seasons (indoor/outdoor columns), why-clay, places (Barn, Court 2, Memorial Garden), programs, session (sticky note), racquets (core/cover), noticeboard (core/query, post-template), award, people, visit.

## JavaScript (script.js)
- Mobile menu and submenu toggles: replaced by core/navigation overlay menu (responsive, built in). The hover dropdown is CSS only.
- Program filter tabs: optional enhancement. In WP use a Query Loop per audience with core/details, or keep this 20 line script enqueued.
- No other JS.

## Notes
- Polaroid frames are the `polaroid` block style on core/image (register with register_block_style). Tilts are CSS only.
- Season tabs on schedule pages are a pattern of links to the four session pages.
- Fonts (Young Serif, DM Sans, Caveat) go in theme.json fontFamilies with fontFace entries to self-host.

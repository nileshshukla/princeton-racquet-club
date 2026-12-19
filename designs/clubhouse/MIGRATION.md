# Clubhouse: migration notes

Palette, fonts, sizes and spacing live in `theme.json` (v3) and `style.css` only uses `--wp--preset--*` variables. Fonts come from Google Fonts (enqueue in `functions.php` or declare `fontFace` in theme.json).

## Parts and templates
- `header` -> `parts/header.html`: alert group, utility bar, masthead (site logo + site title), sticky navbar (core/navigation + buttons).
- `footer` -> `parts/footer.html`. `front_page` -> `templates/front-page.html`. `page` -> `templates/page.html`. `single` -> `templates/single.html`. `archive` -> `templates/home.html` and `archive.html`. `page_membership` and `page_visit` -> `templates/page-membership.html`, `page-visit.html`.

## Homepage patterns (one per section)
`prc/hero` (core/cover), `prc/spec-strip` (group, 4 columns), `prc/tile-grid` (columns of cover or image links), `prc/programs` (3 columns of lists), `prc/facilities` (columns plus list), `prc/session` (group with buttons), `prc/racquet-sports` (columns), `prc/award` (media-text), `prc/news` (core/query, 1 lead plus a list variation), `prc/visit` (columns: table plus map html block).

## Behaviour
- Mobile menu, submenu toggles and the sticky "is-stuck" shadow in `script.js`. In WP, core/navigation with overlayMenu "mobile" replaces the menu toggle and submenu buttons; the sticky bar is a group with position sticky; drop the shadow or keep this 20 line script.
- Season tabs on schedule pages are plain links (a pattern with a navigation block, or a button group).
- Membership page: the build strips the first paragraph and first list from the synthetic body, because the price cards and intro already show them. In WP build those as a pattern at the top of `page-membership.html`.
- Featured image on pages and posts is hidden when it already appears in the body (core/post-featured-image conditional or just omit).

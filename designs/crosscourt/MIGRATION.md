# Crosscourt: WordPress migration notes

theme.json is a real v3 file: palette (charcoal, graphite, paper, three sport accents with deep variants for light backgrounds), Space Grotesk and Inter, fluid sizes, spacing 20 to 80, content 760px, wide 1240px. style.css only reads `--wp--preset--*` variables.

## Homepage sections to block patterns
- `hero` (sport switcher) -> pattern `crosscourt/hero-sports`. Three `core/group` panels with `core/columns` (text, `core/image`) and `core/buttons`. Tabs are the only custom piece.
- `statbar` -> `crosscourt/stats` (group with list).
- `bento-sec` -> `crosscourt/bento` (group with CSS grid layout; each `.tile` is a `core/group` with a block style per sport, `is-style-tennis`, `-pickleball`, `-badminton`).
- `schedule-sec` -> `crosscourt/pickleball-week`. Seven `core/group` day columns with list blocks. Static content, editable by staff. Also reused on the Pickleball page.
- `programs-sec` -> `crosscourt/programs` (`core/query` over a Programs post type or manual cards).
- `fac-sec`, `visit-sec`, `news-sec` -> patterns; news uses `core/query` + `core/post-template` with post-title, post-date, post-excerpt, featured image.
- Header and footer -> parts/header.html (`core/navigation` with submenus, button for Book) and parts/footer.html. `closing` -> pattern in page and single templates.

## JavaScript
- Sport switcher (`script.js`): progressive enhancement. All three panels are in the HTML and visible without JS; JS adds tablist behaviour (arrow keys, Home, End). In WP: ship as a small theme script enqueued only on the front page, or replace with three stacked `core/details` blocks.
- Mobile menu, submenu toggles: replaced by `core/navigation` overlay menu (responsive, `overlayMenu: mobile`).
- Program filter chips (All, Juniors, Adults): small script, or a `core/query` taxonomy filter.
- Sticky/compact header on scroll: CSS `position: sticky` is native; the compact class is optional.

## Templates
front-page, page, single, home/archive map as in BRIEF. `page_pickleball`, `page_membership`, `page_visit` become page-pickleball.html etc. Season switcher on schedule pages becomes a navigation block or pattern with page links.

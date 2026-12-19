# Rally: WordPress migration notes

Block theme. `theme.json` is v3 and already holds palette, fonts, sizes and spacing; `style.css` only uses `--wp--preset--*` variables plus a few custom properties.

## Homepage sections to patterns
| Section | Pattern | Blocks |
| --- | --- | --- |
| Hero (`.hero`) | `rally/hero` | core/cover (clipped via block style), heading, buttons |
| Stats and quick links | `rally/stats` | group, list (stat numbers), buttons |
| Programs | `rally/programs` | group + query-like list of group cards (one per program; or a `program` custom post type with core/query) |
| Facilities | `rally/facilities` | columns of cover blocks, list |
| Current session | `rally/session` | group with optic background, buttons (edit dates here each season) |
| Pickleball and badminton | `rally/sports` | columns, image, heading |
| News | `rally/results` | core/query + post-template (post-featured-image, post-date, post-title, post-excerpt) |
| Award | `rally/award` | media-text |
| Visit | `rally/visit` | columns, list, core/html (map iframe) |

Parts: `header` (ticker + site-header) and `footer` (CTA band, directory, hours). Templates: front-page, page, single, home, archive, page-membership, page-visit.

## JavaScript
- Mobile menu and submenu toggles: replaced by core/navigation (overlay menu, submenus on click).
- Header shadow on scroll: purely cosmetic; drop or keep in a tiny theme script.
- Program filter tabs: progressive enhancement (all cards show without JS). In WP use a category-filtered query, or keep this ~10 line script.
- Ticker pause button: CSS-only marquee plus a small script. In WP, build as a block pattern with a custom HTML block, or a tiny plugin that outputs the alert option.
- Season tabs and sub-navigation: core/page-list or navigation block per section.

## Block styles to register
`is-style-optic`, `is-style-outline-light`, `is-style-navy`, `is-style-outline-navy` (buttons; slanted clip-path already in CSS), `is-style-stripes` for tables.

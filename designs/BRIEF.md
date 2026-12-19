# Design brief (shared by all six concepts)

We are pitching a redesign to Princeton Racquet Club (princetonracquetclub.com), an independent
tennis club in Princeton / South Brunswick, NJ. Six concepts, each a complete, working, static site
built from the club's real content, and each convertible to a WordPress block theme later.

Read first: `research/tennis-club-ia.md`, `scripts/build.py` (the template contract and the `Ctx`
helpers), `content/curated.json`, and skim `content/site.json`. `designs/_starter/` is a bare
reference for the contract only. Do not copy its look.

## Rules

1. Work only inside your own `designs/<slug>/` folder. Do not edit `scripts/`, `content/`, other
   designs or `docs/` by hand. If you need a change to shared code or data, say so in your report.
2. Do not commit or push. Do not stop the preview server.
3. **Never use the em-dash character (U+2014)** anywhere: copy, comments, alt text, CSS, JS. Also
   no en-dash or " - " as a substitute. Rewrite with a full stop, colon, comma or brackets.
4. Facts come only from `site.json` / `curated.json` (courts, rates, hours, names, phone, email,
   programs). You may write new headlines and short marketing copy, but no invented facts, no fake
   testimonials, no invented prices, no street number (the site does not publish one; use
   `ctx.address_line`). The live site's pages are rendered with `ctx.content(page)`; do not rewrite
   their body copy.
5. Plain HTML, CSS and optional vanilla JS. No frameworks, no npm, no CDNs except Google Fonts.
6. CourtReserve is the booking system. Every Book / Register / Log in button goes to
   `ctx.book_url` / `ctx.register_url` with `target="_blank" rel="noopener"`. We are not rebuilding
   booking.

## WordPress compatibility (this is the point of the pitch)

- `theme.json` is a real WordPress theme.json v3. The build turns its presets into the exact CSS
  variables WordPress generates (`--wp--preset--color--<slug>`, `--wp--preset--font-family--<slug>`,
  `--wp--preset--font-size--<slug>`, `--wp--preset--spacing--<slug>`, `--wp--style--global--content-size`).
  `style.css` must use those variables for colour, type and spacing so the same CSS works in WP.
- Mark up sections with core block class names where a block exists: `wp-block-group`,
  `wp-block-columns` / `wp-block-column`, `wp-block-cover`, `wp-block-buttons` / `wp-block-button` /
  `wp-block-button__link wp-element-button`, `wp-block-image`, `wp-block-gallery`, `wp-block-table`,
  `wp-block-navigation`, `wp-block-post-title`, `wp-block-post-date`, `wp-block-post-excerpt`,
  `wp-block-query`, `wp-block-post-template`, `wp-block-separator`, `wp-block-details`.
- Template functions map to block theme files: `header` -> parts/header.html, `footer` ->
  parts/footer.html, `front_page` -> templates/front-page.html, `page` -> templates/page.html,
  `single` -> templates/single.html, `archive` -> templates/home.html and archive.html,
  `page_<slug>` -> templates/page-<slug>.html. Keep each homepage section a self-contained block
  of markup (it becomes a block pattern).
- Page and post bodies are classic WP HTML normalised to core blocks: `figure.wp-block-gallery` with
  nested `figure.wp-block-image`, `figure.wp-block-table > table` (often no thead, messy rate
  tables), `figcaption.wp-element-caption`, h2/h3, p, ul/ol, strong/b, links. Style all of it well
  inside your content wrapper (call it `.entry-content`). Long rate tables must scroll on mobile.
- Write a short `MIGRATION.md` in your folder: which homepage sections become which patterns, any
  JS behaviour and what replaces it in WP (e.g. core/details, a small plugin, or a block style).

## What every concept must include

- Pages: everything the build emits (front page, all 22 live pages, the new `/membership/` and
  `/visit/` pages, 30 posts, `/news/`, category archives). All must look finished, not just home.
- Header: logo (`ctx.img('logo')`, a laurel "PRC" crest PNG on white) or a wordmark, full nav from
  `ctx.nav` with dropdowns for children, phone, a primary "Book a court" button. Accessible mobile
  menu (button with aria-expanded, works with keyboard). Sticky or compact on scroll if it suits.
- Alert bar from `ctx.alert`.
- Home: hero with Book and Register CTAs; quick facts from `curated.stats`; programs from
  `curated.programs`; facilities (indoor and outdoor, surfaces, `curated.facility_features`);
  current session from `curated.current_session`; pickleball and badminton; latest news (3 to 6
  posts via `ctx.posts`); USTA Outstanding Facility Award; hours, phone, email, address, map
  (`ctx.map_embed_url` in an iframe with a title, or a styled link to `ctx.map_link`); footer.
- Page template: title, breadcrumbs (`ctx.breadcrumbs(page)`), featured image if any, body,
  sub-navigation (children / siblings via `ctx.children`, `ctx.parent`), and a closing CTA
  (call / book). Program schedule pages should offer season switching using `ctx.schedules`.
- Single post: title, date (`fmt_date` from build or your own), categories, body, prev/next or
  "more news". Archive: card grid with image, date, title, excerpt; category filter links
  (`ctx.categories`, URLs `/category/<slug>/`).
- `/membership/` and `/visit/` may get custom templates (`page_membership`, `page_visit`).
- Footer: nav directory, hours, phone, email, address, CourtReserve link, proprietors,
  "© 2026 Princeton Racquet Club".

## Photography reality

Many club photos are only 640px wide and phone-quality. Never stretch a small image full-bleed.
Full-width heroes may only use the 1600px keys: `hero_indoor_wide`, `hero_indoor_hall`,
`hero_outdoor_adults`, `hero_juniors_outdoor`, `hero_coach_juniors`, `hero_usta_team`,
`pickleball_men`. Small images work in cards, collages, frames or with duotone / overlay treatment.
Use `object-fit: cover` with fixed aspect ratios so mixed photos look consistent. Use `ctx.img(key)`.

## Quality bar

- Responsive from 360px to 1600px. Check 1440 and 390 wide.
- Accessible: semantic landmarks, one h1 per page, visible focus styles, AA contrast, alt text,
  `prefers-reduced-motion` respected.
- Fast: no heavy JS, images lazy (except the hero), fonts with `display=swap`.
- Looks like a real, premium, modern site a club would pay for. Not a template demo.

## Workflow

    python3 scripts/build.py --design <slug>      # builds docs/<slug>/
    python3 scripts/check_links.py <slug>         # every internal link and image must resolve
    scripts/shot.sh /<slug>/ /tmp/<slug>-home.png 1440 3200
    scripts/shot.sh /<slug>/ /tmp/<slug>-home-m.png 390 3200

A preview server is already running on http://localhost:8765/princeton-racquet-club/. Read the PNGs
to see your work. Review at least: home, /tennis-network/junior-programs/,
/about-us/facilities-and-features/indoor-complex/ (big messy rate table), /pickleball/,
/membership/, /visit/, /news/, and one post, at desktop and mobile. Do at least two full rounds of
looking at screenshots and fixing what is off. `check_links.py` must print ok.

The build adds the noindex meta tag and a small "Concept N" ribbon bottom-left on every page. Do not
remove or restyle them.

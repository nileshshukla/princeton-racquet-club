# Topspin: WordPress migration notes

Block theme. `theme.json` is the real v3 file; `style.css` uses only `--wp--preset--*` variables plus a few local custom properties. `script.js` is enqueued once on the front end (`wp_enqueue_script` with `defer`, in `functions.php` or a tiny companion plugin). It has no dependencies. A one line inline script in `<head>` adds the `js` class (`wp_add_inline_script` or a head hook).

## Homepage sections to patterns

| Section | Pattern | Core blocks |
| --- | --- | --- |
| `.hero` | `topspin/hero` | cover-like `wp-block-group` alignfull, heading (h1), paragraph, `wp-block-buttons`, image, SVG as a custom HTML block |
| `.marquee` | `topspin/marquee` | group with two list blocks (class `marquee__track`) |
| `.stats` | `topspin/stats` | group, list (`stats__grid`) with `.count` spans, `data-count` set in a custom HTML block |
| `.chapters` | `topspin/chapters` | group containing four `article.chapter` groups (image + heading + paragraph + buttons) |
| `.programs` | `topspin/programs` | `wp-block-query` over a "Program" custom post type, or a static list |
| `.session` | `topspin/session` | group alignfull, heading, buttons |
| `.facilities` | `topspin/facilities` | columns/list, image |
| `.award` | `topspin/award` | group alignfull, image, heading |
| `.news` | `topspin/news` | `wp-block-query` + `wp-block-post-template`, 7 posts, first card `card--big` via `is-style-feature` block style |
| `.visit` | `topspin/visit` | group, table (hours), custom HTML (iframe) |

Parts: `header` -> `parts/header.html` (navigation block + site logo + buttons), `footer` -> `parts/footer.html`. Templates: front page, `page.html`, `single.html`, `home.html` / `archive.html`, `page-membership.html`, `page-visit.html`.

## Animations and how each attaches in WP

- **Hero ball on scroll** (`[data-hero]`, `[data-art]`): the group with class `hero` plus an HTML block holding the SVG. `script.js` finds them by data attribute and builds the path from the stage size. Needs the `hero` class and the SVG markup in the pattern.
- **Word by word headline**: pure CSS, `.w > .wi` spans. In WP, a tiny `render_block` filter on a heading with class `is-style-split-words` wraps each word. Without it the headline is plain text.
- **Sticky chapters** (`[data-chapters]`, `.chapters--live`): group with class `chapters`; JS adds `chapters--live` only when motion is allowed. Pure CSS sticky positioning, crossfade through an `is-active` class. No scroll hijack.
- **Count-up** (`[data-count]`): any element with `data-count`; final value is in the markup.
- **Marquee**: CSS only (`marquee` class); JS only pauses it off screen.
- **Magnetic CTAs**: the class `magnetic` on `.wp-block-button__link`. Add it through a block style variation or the `render_block` filter.
- **View Transitions**: pure CSS (`@view-transition`, `view-transition-name: page-title` on `.wp-block-post-title`). No script. Disabled under reduced motion.
- **Reading progress bar and ball**: markup lives in the header part; JS writes `--read` on `<html>`. Hidden on the front page.
- **Header hide on scroll down, show on scroll up**: `data-header` on the header part (sticky). Mobile menu and dropdown toggles are in the same script; the navigation block can be replaced with a custom nav that outputs `.sub-toggle` buttons, or the core "overlay menu" can be used and the dropdown JS dropped.
- **Scroll reveals** (`.reveal`, `.entry-content > *`): CSS scroll-driven animation (`animation-timeline: view()`); JS IntersectionObserver fallback for browsers without it. Add `reveal` through a block style or a `render_block` filter on cards and tiles.
- **Live open now, season and weather** (`[data-live]`): a custom HTML block carrying `data-hours` JSON. Weather comes from Open-Meteo in the visitor's browser and fails silently.

Reduced motion: no sticky pinning, no marquee loop, no parallax, no word animation, no view transitions; the hero ball is drawn once at a fixed point. The layout stays complete and designed.

Fonts: Bricolage Grotesque and Figtree from Google Fonts. In WP register them in `theme.json` `fontFace` (self-hosted copies recommended).

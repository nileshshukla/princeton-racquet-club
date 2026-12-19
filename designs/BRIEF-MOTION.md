# Motion concepts 7 to 10: addendum to BRIEF.md

Everything in `designs/BRIEF.md` still applies (rules, content, WordPress contract, pages, quality
bar). The client saw concepts 1 to 6 and wants something **more modern and more creative, with live
animation and interaction**. These four should feel like 2026 award-site work (think Awwwards / Site
of the Day for a sports brand), while still being a usable club website a parent can book from.

Do not copy concepts 1 to 6. Look at one or two of them (`docs/<slug>/` via screenshots) only to
avoid repeating them.

## What is now allowed

- Modern platform features: CSS scroll-driven animations (`animation-timeline: view()` /
  `scroll()`), cross-document View Transitions (`@view-transition { navigation: auto; }` plus
  `view-transition-name`), `@property` animated custom properties, container queries, `:has()`,
  SVG path animation, `<canvas>` 2D, IntersectionObserver, `requestAnimationFrame`, Web Animations
  API, pointer-reactive effects.
- Libraries, only if they earn their weight, **vendored** into `designs/<slug>/assets/vendor/`
  (download with curl from jsdelivr/unpkg, keep the license header): GSAP + ScrollTrigger (free),
  Lenis (smooth scroll). Nothing else. Total JS under ~120 KB gzipped. No WebGL / three.js.
- Live data from the visitor's browser, no API keys: Open-Meteo for Princeton weather
  (`https://api.open-meteo.com/v1/forecast?latitude=40.3808&longitude=-74.5853&current=temperature_2m,precipitation,wind_speed_10m,weather_code&temperature_unit=fahrenheit&wind_speed_unit=mph&timezone=America%2FNew_York`).
  Must fail silently and look fine without it.
- Live time-based UI from the hours in facts (Eastern time): open now, closing soon, season.

## Non-negotiable

1. Progressive enhancement. Every piece of content is visible and readable with JS off. JS adds a
   `js` class on `<html>`; only then may elements start hidden for reveal animations. Nothing may
   stay invisible if a script fails.
2. `prefers-reduced-motion: reduce` gives a calm, complete, static version (no parallax, no
   auto-playing loops, no smooth-scroll hijack). `REDUCED=1 scripts/shot.sh ...` shows it.
3. No scroll hijacking that breaks normal scrolling, keyboard use, find-in-page or the back button.
   Smooth scroll, if used, must be subtle and disabled for reduced motion.
4. 60fps: animate `transform` / `opacity` / filters only; no layout thrash; pause loops when
   off-screen or the tab is hidden.
5. Inner pages, the rate tables and posts must be as polished as the homepage. Motion on inner pages
   can be lighter (page transitions, reveals, header behaviour).
6. `scripts/console.sh /<slug>/` must print no errors on home and on a few inner pages. (A stray
   `"sending message  {` line comes from a browser extension on this machine; ignore it.)
7. Same CourtReserve booking links, same nav, same facts. No invented facts.

## WordPress note

Motion lives in `script.js` and CSS, enqueued by the block theme; markup stays core-block friendly.
In `MIGRATION.md`, list each animation and how it is attached in WP (block class names, a block
style variation, or a pattern-specific script).

## Verifying motion you cannot watch

Screenshots are stills, so:
- `REDUCED=1 scripts/shot.sh` for the static version, normal `scripts/shot.sh` for the animated end
  state (it waits 15 s of virtual time; `WAIT=500` captures an early frame).
- Give long pages anchor ids so you can screenshot `/<slug>/#section`.
- Read your JS carefully for edge cases; run `scripts/console.sh`.

## Review requirement

The first six agents stopped early. Do not. Before you reply, you must have read screenshots, at
1440 and 390, of: home (normal and REDUCED), /tennis-network/junior-programs/,
/about-us/facilities-and-features/indoor-complex/, /pickleball/, /membership/, /visit/, /news/, and
one post. Fix what is off and re-shoot. In your final reply, list the screenshot files you read.

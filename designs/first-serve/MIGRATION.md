# First Serve: WordPress migration notes

Patterns (each homepage section is self-contained markup): hero, quick actions, program chooser, camp and session spotlights, three steps, facilities, pickleball and badminton, award, latest news (core/query), visit and map, closing CTA. Waves are a decorative group pattern (inline SVG).

Parts: header (core/navigation with submenus, buttons group), footer (columns).
Templates: front-page, page, single, home/archive, page-membership, page-visit.

JS (script.js):
- Mobile menu and submenu toggles: replace with the core/navigation overlay menu.
- Program chooser filter: a small plugin or block variation. Cards are plain posts of a "program" custom post type with an age-group taxonomy. Without JS all cards show, so it degrades safely.
- Season tabs on schedule pages are plain links (no JS).

"""Render every design in designs/ into docs/ for GitHub Pages.

    python3 scripts/build.py                 # all designs + gallery
    python3 scripts/build.py --design rally  # one design only

Each design is a folder with:
    theme.json    WordPress theme.json (v3). Presets become CSS variables with
                  the exact names WordPress generates (--wp--preset--color--x).
    style.css     The design's CSS. Must only rely on those preset variables
                  plus its own custom properties.
    templates.py  Python functions that return HTML strings:
                    header(ctx) footer(ctx)           -> parts/header.html, parts/footer.html
                    front_page(ctx)                   -> templates/front-page.html
                    page(ctx, page)                   -> templates/page.html
                    single(ctx, post)                 -> templates/single.html
                    archive(ctx, title, posts, intro) -> templates/home.html / archive.html
                  Optional: head_extra(ctx) for font links, page_<slug>(ctx, page)
                  for a custom page template (WordPress: page-<slug>.html).
    script.js     Optional, plain JS, no build step.
    meta.json     {"name", "tagline", "concept"} shown on the gallery page.

URLs mirror the live WordPress permalinks so a migration keeps every link.
Every generated page gets <meta name="robots" content="noindex, nofollow">.
"""

from __future__ import annotations

import argparse
import html
import importlib.util
import json
import re
import shutil
import sys
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
DESIGNS = ROOT / "designs"
DOCS = ROOT / "docs"
BASE = "/princeton-racquet-club"  # GitHub Pages project path

NOINDEX = '<meta name="robots" content="noindex, nofollow, noarchive">'


# ------------------------------------------------------------------ helpers

def esc(s) -> str:
    return html.escape(str(s or ""), quote=True)


def fmt_date(iso: str, style: str = "long") -> str:
    d = datetime.fromisoformat(iso)
    if style == "short":
        return d.strftime("%b %-d")
    if style == "numeric":
        return d.strftime("%m.%d.%y")
    return d.strftime("%B %-d, %Y")


def tokens_css(theme: dict) -> str:
    """Emit the CSS custom properties WordPress would generate from theme.json."""
    s = theme.get("settings", {})
    lines = [":root {"]
    for c in s.get("color", {}).get("palette", []):
        lines.append(f"  --wp--preset--color--{c['slug']}: {c['color']};")
    for g in s.get("color", {}).get("gradients", []):
        lines.append(f"  --wp--preset--gradient--{g['slug']}: {g['gradient']};")
    for f in s.get("typography", {}).get("fontFamilies", []):
        lines.append(f"  --wp--preset--font-family--{f['slug']}: {f['fontFamily']};")
    for f in s.get("typography", {}).get("fontSizes", []):
        size = f.get("fluid") and isinstance(f["fluid"], dict) and f"clamp({f['fluid']['min']}, calc({f['fluid']['min']} + ((1vw - 0.2rem) * 1.2)), {f['fluid']['max']})" or f["size"]
        lines.append(f"  --wp--preset--font-size--{f['slug']}: {size};")
    for sp in s.get("spacing", {}).get("spacingSizes", []):
        lines.append(f"  --wp--preset--spacing--{sp['slug']}: {sp['size']};")
    for sh in s.get("shadow", {}).get("presets", []):
        lines.append(f"  --wp--preset--shadow--{sh['slug']}: {sh['shadow']};")
    layout = s.get("layout", {})
    if layout.get("contentSize"):
        lines.append(f"  --wp--style--global--content-size: {layout['contentSize']};")
    if layout.get("wideSize"):
        lines.append(f"  --wp--style--global--wide-size: {layout['wideSize']};")
    for k, v in (s.get("custom") or {}).items():
        if isinstance(v, (str, int, float)):
            lines.append(f"  --wp--custom--{_kebab(k)}: {v};")
        elif isinstance(v, dict):
            for k2, v2 in v.items():
                if isinstance(v2, (str, int, float)):
                    lines.append(f"  --wp--custom--{_kebab(k)}--{_kebab(k2)}: {v2};")
    lines.append("}")
    return "\n".join(lines) + "\n"


def _kebab(s: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "-", s).lower()


@dataclass
class Ctx:
    """Everything a template needs. Passed to every template function."""

    design: str
    meta: dict
    site: dict
    curated: dict
    base: str
    media_base: str
    current: str = "/"
    title: str = ""
    kind: str = "page"
    _pages_by_slug: dict = field(default_factory=dict)
    _pages_by_path: dict = field(default_factory=dict)

    # --- data
    @property
    def facts(self) -> dict:
        return self.site["facts"]

    @property
    def pages(self) -> list[dict]:
        return self.site["pages"]

    @property
    def posts(self) -> list[dict]:
        return self.site["posts"]

    @property
    def nav(self) -> list[dict]:
        """Recommended nav. Each item: title, path, children (title, path)."""
        return NAV

    @property
    def categories(self) -> list[dict]:
        return [c for c in self.site["categories"] if c["slug"] in CATEGORY_ARCHIVES]

    def page_by_slug(self, slug: str) -> dict | None:
        return self._pages_by_slug.get(slug)

    def page_by_path(self, path: str) -> dict | None:
        return self._pages_by_path.get(path)

    def children(self, page: dict) -> list[dict]:
        return sorted((p for p in self.pages if p["parent"] == page["id"]), key=lambda p: p["title"])

    def parent(self, page: dict) -> dict | None:
        return next((p for p in self.pages if p["id"] == page["parent"]), None)

    def breadcrumbs(self, page: dict) -> list[tuple[str, str]]:
        """[(title, url), ...] from Home to the page's parent."""
        trail = []
        p = self.parent(page)
        while p:
            trail.insert(0, (p["title"], self.url(p["path"])))
            p = self.parent(p)
        return [("Home", self.url("/"))] + trail

    def posts_in(self, category_slug: str) -> list[dict]:
        return [p for p in self.posts if category_slug in p["categories"]]

    def img(self, key_or_path: str) -> str:
        """URL for a curated image key ('hero_indoor_wide') or a media/ path."""
        path = self.curated["images"].get(key_or_path, key_or_path)
        if not path:
            return ""
        return self.media(path)

    # --- urls
    def url(self, path: str) -> str:
        if path.startswith("http"):
            return path
        return self.base + (path if path.startswith("/") else "/" + path)

    def media(self, path: str | None) -> str:
        if not path:
            return ""
        return self.media_base + "/" + path.removeprefix("media/")

    def asset(self, name: str) -> str:
        return f"{self.base}/assets/{name}"

    def is_current(self, path: str) -> bool:
        return self.current == path or (path != "/" and self.current.startswith(path))

    @property
    def book_url(self) -> str:
        return self.facts["booking"]["portal"]

    @property
    def register_url(self) -> str:
        return self.facts["booking"]["register"]

    @property
    def phone(self) -> str:
        return self.facts["phone"]

    @property
    def phone_href(self) -> str:
        return "tel:+1" + re.sub(r"\D", "", self.facts["phone"])

    @property
    def email(self) -> str:
        return self.facts["email"]

    @property
    def address_line(self) -> str:
        a = self.facts["address"]
        return f"{a['street']}, {a['locality']}, {a['region']} {a['postal_code']}"

    @property
    def map_embed_url(self) -> str:

        # Google's keyless embed now returns 404, so use OpenStreetMap's embed.
        loc = self.curated["location"]
        lat, lon = loc["lat"], loc["lon"]
        bbox = f"{lon - 0.009},{lat - 0.0045},{lon + 0.009},{lat + 0.0045}"
        return f"https://www.openstreetmap.org/export/embed.html?bbox={bbox}&layer=mapnik&marker={lat},{lon}"

    @property
    def map_link(self) -> str:
        from urllib.parse import quote_plus

        return f"https://www.google.com/maps/search/?api=1&query={quote_plus(self.facts['map_query'])}"

    @property
    def alert(self) -> dict:
        a = self.curated["alert"]
        post = next((p for p in self.posts if p["slug"] == a["post_slug"]), None)
        return {"text": a["text"], "url": self.url(post["path"]) if post else self.url("/news/")}

    def content(self, item: dict) -> str:
        """The page/post body with {{base}} and {{media}} resolved."""
        return item["content"].replace("{{base}}", self.base).replace("{{media}}", self.media_base)


esc_ = esc

# Recommended IA (from research/tennis-club-ia.md). Paths are live-site paths
# except /news/, /visit/ and /membership/ which are new pages.
NAV = [
    {
        "title": "Tennis",
        "path": "/tennis-network/",
        "children": [
            {"title": "Tennis Network and Lessons", "path": "/tennis-network/"},
            {"title": "Junior Programs", "path": "/tennis-network/junior-programs/"},
            {"title": "Adult Programs", "path": "/tennis-network/adult-programs/"},
            {"title": "Summer Tennis Camp", "path": "/tennis-network/summer-tennis-camps/"},
            {"title": "Adult Leagues and Tournaments", "path": "/tennis-network/adult-programs/adult-leagues-and-tournaments/"},
            {"title": "Junior Tournaments", "path": "/tennis-network/junior-programs/junior-tournaments/"},
        ],
    },
    {"title": "Pickleball", "path": "/pickleball/", "children": []},
    {"title": "Badminton", "path": "/badminton/", "children": []},
    {
        "title": "Facilities",
        "path": "/about-us/facilities-and-features/",
        "children": [
            {"title": "Facilities and Features", "path": "/about-us/facilities-and-features/"},
            {"title": "Indoor Complex", "path": "/about-us/facilities-and-features/indoor-complex/"},
            {"title": "Outdoor Complex", "path": "/about-us/facilities-and-features/outdoor-complex/"},
            {"title": "Pro Shop", "path": "/pro-shop/"},
        ],
    },
    {"title": "Membership and Rates", "path": "/membership/", "children": []},
    {"title": "News", "path": "/news/", "children": []},
    {
        "title": "About",
        "path": "/about-us/",
        "children": [
            {"title": "About PRC", "path": "/about-us/"},
            {"title": "Visit and Contact", "path": "/visit/"},
        ],
    },
]

# Session schedule pages, grouped for "schedule" UIs.
SCHEDULES = {
    "juniors": [
        ("Fall", "/tennis-network/junior-programs/junior-fall-schedule/"),
        ("Winter", "/junior-winter-schedule/"),
        ("Spring", "/tennis-network/junior-programs/junior-fall-and-winter-schedule/"),
        ("Summer", "/tennis-network/junior-programs/junior-summer-schedule/"),
    ],
    "adults": [
        ("Fall", "/tennis-network/adult-programs/adult-fall-instructional-programs/"),
        ("Winter", "/tennis-network/adult-programs/adult-winter-instructional-programs/"),
        ("Spring", "/tennis-network/adult-programs/adult-fall-and-winter-schedule/"),
        ("Summer", "/tennis-network/adult-programs/adult-summer-instructional-programs/"),
    ],
}

CATEGORY_ARCHIVES = ["news", "adult", "juniors", "usta", "leagues", "events", "tournaments", "pickleball", "social"]


# ------------------------------------------------------------------ synthetic pages

def synthetic_pages(site: dict, curated: dict) -> list[dict]:
    """New pages composed only from existing live-site content."""
    f = site["facts"]
    r = curated["rates"]

    def table(rows):
        body = "".join(
            f"<tr><td>{esc(x['item'])}</td><td>{esc(x['premier'])}</td><td>{esc(x['member'])}</td></tr>" for x in rows
        )
        return (
            '<figure class="wp-block-table is-style-stripes"><table><thead><tr><th>Item</th>'
            "<th>Premier Member</th><th>Member</th></tr></thead><tbody>" + body + "</tbody></table></figure>"
        )

    prem = "".join(f"<li><strong>{esc(p['label'])}</strong> {esc(p['price'])} per year</li>" for p in f["membership"]["premier"])
    membership = f"""
<p>{esc(f['membership']['basic'])} Premier Membership is optional.</p>
<h2>Premier Membership</h2>
<ul class="wp-block-list">{prem}</ul>
<p>{esc(f['membership']['premier_note'])} The membership year runs August 1 to July 31.</p>
<div class="wp-block-buttons"><div class="wp-block-button"><a class="wp-block-button__link wp-element-button" href="{f['booking']['register']}" rel="noopener">Join or log in on CourtReserve</a></div></div>
<h2>Seasonal contract court time</h2>
<p>Play weekly on a scheduled day and time during the main indoor season (September to May). The tennis season runs 32 weeks; pickleball and badminton contracts run 40 weeks. A court captain submits the application with a $300 nonrefundable deposit. Full details and the 2026-27 contract rates are on the <a href="{{{{base}}}}/about-us/facilities-and-features/indoor-complex/">Indoor Complex</a> page.</p>
<h2>Outdoor and summer court rates</h2>
{table(r['outdoor'])}
<h2>Lesson rates</h2>
<p>Effective summer 2025. Tennis Network professionals are the only instructors permitted at PRC.</p>
{table(r['lessons'])}
<h2>Pickleball</h2>
{table(r['pickleball'])}
<p>Questions? Call the front desk at <a href="tel:+17323296200">{esc(f['phone'])}</a> or email <a href="mailto:{f['email']}">{f['email']}</a>.</p>
"""
    hours = "".join(f"<tr><td>{esc(h['label'])}</td><td>{esc(h['value'])}</td></tr>" for h in f["hours"])
    a = f["address"]
    visit = f"""
<h2>Front desk</h2>
<p><a href="tel:+17323296200">{esc(f['phone'])}</a><br><a href="mailto:{f['email']}">{f['email']}</a></p>
<h2>Find us</h2>
<p>{esc(a['street'])}, {esc(a['locality'])}, {esc(a['region'])} {esc(a['postal_code'])}<br>{esc(a['note'])}</p>
<h2>Hours</h2>
<figure class="wp-block-table"><table><tbody>{hours}</tbody></table></figure>
<p>Indoor season: {esc(f['seasons']['indoor'])}. Outdoor season: {esc(f['seasons']['outdoor'])}. Holiday hours are posted in <a href="{{{{base}}}}/news/">News</a>.</p>
<h2>People</h2>
<p><strong>Proprietors</strong> {esc(' and '.join(f['proprietors']))}<br>
<strong>Administration</strong> {esc(', '.join(f['staff']['administration']))}<br>
<strong>Facilities</strong> {esc(', '.join(f['staff']['facilities']))}</p>
<h2>Booking</h2>
<p>Courts, lessons, clinics and events are booked on <a href="{f['booking']['portal']}" rel="noopener">CourtReserve</a>. Everyone who plays creates a free account.</p>
"""
    return [
        {
            "id": -1, "slug": "membership", "path": "/membership/", "parent": 0,
            "title": "Membership and Rates", "modified": site["fetched"], "content": membership,
            "excerpt": "Free Member accounts, optional Premier Membership, court and lesson rates.",
            "featured_image": curated["images"]["hero_indoor_wide"], "images": [], "synthetic": True,
        },
        {
            "id": -2, "slug": "visit", "path": "/visit/", "parent": 0,
            "title": "Visit and Contact", "modified": site["fetched"], "content": visit,
            "excerpt": "Phone, email, hours and directions.",
            "featured_image": curated["images"]["entrance_garden"], "images": [], "synthetic": True,
        },
    ]


# ------------------------------------------------------------------ build

def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def wrap_document(ctx: Ctx, mod, body: str, title: str, description: str) -> str:
    head_extra = mod.head_extra(ctx) if hasattr(mod, "head_extra") else ""
    full_title = f"{title} | {ctx.facts['name']}" if title and title != ctx.facts["name"] else f"{ctx.facts['name']} | Tennis, Pickleball and Badminton in Princeton, NJ"
    js = f'<script src="{ctx.asset("script.js")}" defer></script>' if (DESIGNS / ctx.design / "script.js").exists() else ""
    body_class = f"kind-{ctx.kind} design-{ctx.design}"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{NOINDEX}
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="icon" href="{ctx.media(ctx.curated['images']['logo'])}">
{head_extra}
<link rel="stylesheet" href="{ctx.asset('tokens.css')}">
<link rel="stylesheet" href="{ctx.asset('style.css')}">
{js}
</head>
<body class="{body_class}">
<a class="skip-link screen-reader-text" href="#main">Skip to content</a>
{mod.header(ctx)}
<main id="main">
{body}
</main>
{mod.footer(ctx)}
{preview_ribbon(ctx)}
</body>
</html>
"""


def preview_ribbon(ctx: Ctx) -> str:
    return f"""<div class="prc-preview-ribbon" style="position:fixed;left:12px;bottom:12px;z-index:9999;font:500 12px/1.2 system-ui,sans-serif;background:rgba(17,17,17,.85);color:#fff;padding:8px 12px;border-radius:999px;box-shadow:0 2px 10px rgba(0,0,0,.25)">
<a href="{BASE}/" style="color:#fff;text-decoration:none">Concept {ctx.meta.get('number', '')}: {esc(ctx.meta.get('name', ctx.design))} &middot; all concepts</a></div>"""


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def build_design(name: str, site: dict, curated: dict) -> int:
    ddir = DESIGNS / name
    meta = json.loads((ddir / "meta.json").read_text()) if (ddir / "meta.json").exists() else {"name": name}
    theme = json.loads((ddir / "theme.json").read_text())
    mod = load_module(ddir / "templates.py", f"design_{name.replace('-', '_')}")

    out = DOCS / name
    if out.exists():
        shutil.rmtree(out)
    (out / "assets").mkdir(parents=True)

    write(out / "assets" / "tokens.css", tokens_css(theme))
    shutil.copy(ddir / "style.css", out / "assets" / "style.css")
    if (ddir / "script.js").exists():
        shutil.copy(ddir / "script.js", out / "assets" / "script.js")
    if (ddir / "assets").exists():
        shutil.copytree(ddir / "assets", out / "assets", dirs_exist_ok=True)

    all_pages = site["pages"] + synthetic_pages(site, curated)
    ctx = Ctx(design=name, meta=meta, site={**site, "pages": all_pages}, curated=curated, base=f"{BASE}/{name}", media_base=f"{BASE}/media")
    ctx._pages_by_slug = {p["slug"]: p for p in all_pages}
    ctx._pages_by_path = {p["path"]: p for p in all_pages}
    ctx.schedules = SCHEDULES

    count = 0

    def emit(path: str, kind: str, title: str, desc: str, render):
        nonlocal count
        ctx.current, ctx.kind, ctx.title = path, kind, title
        body = render()
        doc = wrap_document(ctx, mod, body, title, desc)
        doc = doc.replace("{{base}}", ctx.base).replace("{{media}}", ctx.media_base)
        if "{{" in doc and re.search(r"\{\{(base|media)\}\}", doc):
            raise SystemExit(f"{name}{path}: unresolved token")
        write(out / path.strip("/") / "index.html" if path != "/" else out / "index.html", doc)
        count += 1

    emit("/", "front-page", ctx.facts["name"], "Indoor and outdoor tennis, pickleball and badminton in Princeton, NJ. 16 courts, junior and adult programs, Tennis Network lessons.", lambda: mod.front_page(ctx))
    for p in all_pages:
        custom = getattr(mod, "page_" + p["slug"].replace("-", "_"), None)
        emit(p["path"], "page", p["title"], p["excerpt"], (lambda p=p, custom=custom: custom(ctx, p) if custom else mod.page(ctx, p)))
    for p in site["posts"]:
        emit(p["path"], "single", p["title"], p["excerpt"], lambda p=p: mod.single(ctx, p))
    emit("/news/", "archive", "News", "Club news, schedules and results.", lambda: mod.archive(ctx, "News", site["posts"], "Schedules, results and club announcements."))
    for c in ctx.categories:
        posts = ctx.posts_in(c["slug"])
        if posts:
            emit(f"/category/{c['slug']}/", "archive", c["name"], f"{c['name']} posts", lambda c=c, posts=posts: mod.archive(ctx, c["name"], posts, None))
    # 404 for GitHub Pages lives at the site root; per-design 404 kept for reference.
    if hasattr(mod, "not_found"):
        emit("/404/", "404", "Page not found", "Page not found", lambda: mod.not_found(ctx))
    return count


def sync_media() -> None:
    dest = DOCS / "media"
    dest.mkdir(parents=True, exist_ok=True)
    for f in (CONTENT / "media").rglob("*"):
        if f.is_file():
            t = dest / f.relative_to(CONTENT / "media")
            if not t.exists() or t.stat().st_size != f.stat().st_size:
                t.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, t)


def build_gallery(designs: list[str]) -> None:
    cards = []
    metas = {d: json.loads((DESIGNS / d / "meta.json").read_text()) for d in designs}
    for d in sorted(designs, key=lambda d: metas[d].get("number", 99)):
        meta = metas[d]
        shot = f"{BASE}/gallery/{d}.jpg"
        cards.append(
            f"""<a class="card" href="{BASE}/{d}/"><img src="{shot}" alt="" loading="lazy"><div><span class="n">Concept {meta.get('number','')}</span><h2>{esc(meta['name'])}</h2><p>{esc(meta.get('tagline',''))}</p></div></a>"""
        )
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">{NOINDEX}
<title>Princeton Racquet Club: website concepts</title>
<style>
body{{margin:0;font:16px/1.5 system-ui,-apple-system,Segoe UI,sans-serif;background:#f4f4f1;color:#1b1b1b}}
header{{max-width:1200px;margin:0 auto;padding:56px 24px 24px}}h1{{font-size:clamp(28px,4vw,44px);margin:0 0 8px;letter-spacing:-.02em}}
header p{{margin:0;color:#555;max-width:720px}}
.grid{{max-width:1200px;margin:0 auto;padding:24px;display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:24px}}
.card{{background:#fff;border-radius:14px;overflow:hidden;text-decoration:none;color:inherit;box-shadow:0 1px 2px rgba(0,0,0,.06),0 8px 24px rgba(0,0,0,.06);transition:transform .2s}}
.card:hover{{transform:translateY(-3px)}}.card img{{width:100%;aspect-ratio:16/10;object-fit:cover;object-position:top;display:block;background:#ddd}}
.card div{{padding:16px 20px 20px}}.card h2{{margin:2px 0 4px;font-size:20px}}.card p{{margin:0;color:#555;font-size:14px}}.n{{font-size:12px;text-transform:uppercase;letter-spacing:.08em;color:#2f6b3a;font-weight:600}}
footer{{max-width:1200px;margin:0 auto;padding:24px 24px 64px;color:#777;font-size:13px}}
</style></head><body>
<header><h1>Princeton Racquet Club: website concepts</h1>
<p>Concepts 1 to 6 are content-first layouts; 7 to 10 add live motion and interaction. Each concept uses the club's real content: pages, recent news, photos, rates and CourtReserve links. Built to convert into a WordPress block theme.</p></header>
<section class="grid">{''.join(cards)}</section>
<footer>Concept preview, not the official club website. Live site: <a href="https://www.princetonracquetclub.com/">princetonracquetclub.com</a>.</footer>
</body></html>"""
    write(DOCS / "index.html", page)
    write(DOCS / ".nojekyll", "")
    write(
        DOCS / "404.html",
        f'<!doctype html><meta charset="utf-8">{NOINDEX}<title>Not found</title><p style="font:16px system-ui;padding:40px">Page not found. <a href="{BASE}/">See all concepts</a>.</p>',
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--design", action="append", help="build only these designs")
    args = ap.parse_args()

    site = json.loads((CONTENT / "site.json").read_text())
    curated = json.loads((CONTENT / "curated.json").read_text())
    for k, v in curated["images"].items():
        if not (CONTENT / v).exists():
            sys.exit(f"curated image missing: {k} -> {v}")

    all_designs = sorted(d.name for d in DESIGNS.iterdir() if (d / "templates.py").exists() and not d.name.startswith("_"))
    targets = args.design or all_designs
    sync_media()
    for d in targets:
        n = build_design(d, site, curated)
        print(f"built {d}: {n} pages")
    if not args.design:
        build_gallery(all_designs)
        print("built gallery")


if __name__ == "__main__":
    main()

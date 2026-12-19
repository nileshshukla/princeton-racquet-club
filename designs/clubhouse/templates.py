"""Clubhouse: private-club editorial concept for Princeton Racquet Club.

Each template function maps to a block theme file (see MIGRATION.md).
"""
from __future__ import annotations

import re
import struct
from datetime import datetime
from html import escape as e, unescape
from pathlib import Path

CONTENT_DIR = Path(__file__).resolve().parents[2] / "content"
_DIMS: dict[str, tuple[int, int]] = {}


# ------------------------------------------------------------------ helpers

def img_size(path: str) -> tuple[int, int]:
    """Pixel size of a media file (JPEG or PNG), (0, 0) if unknown."""
    if path in _DIMS:
        return _DIMS[path]
    w = h = 0
    try:
        data = (CONTENT_DIR / path).read_bytes()
        if data[:8] == b"\x89PNG\r\n\x1a\n":
            w, h = struct.unpack(">II", data[16:24])
        elif data[:2] == b"\xff\xd8":
            i = 2
            while i < len(data):
                if data[i] != 0xFF:
                    i += 1
                    continue
                marker = data[i + 1]
                if marker in (0xC0, 0xC1, 0xC2):
                    h, w = struct.unpack(">HH", data[i + 5:i + 9])
                    break
                i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    except Exception:
        pass
    _DIMS[path] = (w, h)
    return w, h


def date_long(iso: str) -> str:
    return datetime.fromisoformat(iso).strftime("%B %-d, %Y")


def date_short(iso: str) -> str:
    return datetime.fromisoformat(iso).strftime("%b %-d, %Y")


def plain(s: str) -> str:
    return e(unescape(re.sub(r"<[^>]+>", "", s or "")).strip())


def ext(url: str) -> str:
    return f'href="{e(url)}" target="_blank" rel="noopener"'


def button(label: str, href: str, cls: str = "", external: bool = False) -> str:
    target = f'href="{e(href)}" target="_blank" rel="noopener"' if external else f'href="{e(href)}"'
    return (f'<div class="wp-block-button {cls}"><a class="wp-block-button__link wp-element-button" {target}>{e(label)}</a></div>')


def book_btn(ctx, label="Book a court", cls=""):
    return button(label, ctx.book_url, cls, True)


def register_btn(ctx, label="Register", cls="is-style-outline"):
    return button(label, ctx.register_url, cls, True)


def eyebrow(text: str) -> str:
    return f'<p class="prc-eyebrow">{e(text)}</p>'


def section_head(label: str, title: str, intro: str = "", align: str = "center") -> str:
    p = f'<p class="prc-lede">{e(intro)}</p>' if intro else ""
    return f'<header class="prc-section-head is-{align}">{eyebrow(label)}<h2 class="wp-block-heading">{e(title)}</h2>{p}</header>'


def arrow() -> str:
    return '<svg class="prc-arrow" viewBox="0 0 24 12" width="22" height="11" aria-hidden="true" focusable="false"><path d="M0 6h22M17 1l5 5-5 5" fill="none" stroke="currentColor" stroke-width="1.2"/></svg>'


def filter_body_dupe(page_or_post: dict, ctx) -> bool:
    """True when the featured image already appears in the body."""
    fi = page_or_post.get("featured_image") or ""
    if not fi:
        return True
    name = fi.split("/")[-1].rsplit(".", 1)[0]
    base = re.sub(r"-(scaled|rotated|e\d+)$", "", name)
    return base in (page_or_post.get("content") or "")


def featured_figure(ctx, item: dict) -> str:
    fi = item.get("featured_image")
    if not fi or filter_body_dupe(item, ctx):
        return ""
    w, h = img_size(fi)
    wide = w >= 1200
    cls = "prc-featured is-wide" if wide else "prc-featured is-small"
    return (f'<figure class="wp-block-image {cls}"><img src="{ctx.media(fi)}" alt="" '
            f'width="{w or ""}" height="{h or ""}" loading="eager"></figure>')


# ------------------------------------------------------------------ head, header, footer

def head_extra(ctx) -> str:
    return ('<link rel="preconnect" href="https://fonts.googleapis.com">'
            '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400;1,500&amp;family=Jost:wght@400;500;600&amp;display=swap">')


def _nav_items(ctx) -> str:
    out = []
    for item in ctx.nav:
        cur = ' aria-current="page"' if ctx.current == item["path"] else ""
        active = " is-active" if ctx.is_current(item["path"]) and item["path"] != "/" else ""
        if item["children"]:
            subs = "".join(
                f'<li class="wp-block-navigation-item"><a class="wp-block-navigation-item__content" href="{ctx.url(c["path"])}"'
                f'{" aria-current=page" if ctx.current == c["path"] else ""}>{e(c["title"])}</a></li>'
                for c in item["children"])
            out.append(
                f'<li class="wp-block-navigation-item has-child{active}">'
                f'<a class="wp-block-navigation-item__content" href="{ctx.url(item["path"])}"{cur}>{e(item["title"])}</a>'
                f'<button class="wp-block-navigation__submenu-icon prc-sub-toggle" type="button" aria-expanded="false" aria-label="Show {e(item["title"])} pages">'
                f'<svg viewBox="0 0 12 8" width="10" height="7" aria-hidden="true" focusable="false"><path d="M1 1l5 5 5-5" fill="none" stroke="currentColor" stroke-width="1.4"/></svg></button>'
                f'<ul class="wp-block-navigation__submenu-container">{subs}</ul></li>')
        else:
            out.append(
                f'<li class="wp-block-navigation-item{active}"><a class="wp-block-navigation-item__content" href="{ctx.url(item["path"])}"{cur}>{e(item["title"])}</a></li>')
    return "".join(out)


def header(ctx) -> str:
    logo = ctx.img("logo")
    hours = ctx.facts["hours"][0]
    return f"""<header class="site-header wp-block-template-part">
<div class="prc-alert wp-block-group" role="region" aria-label="Club notice"><p><a href="{e(ctx.alert['url'])}"><span class="prc-alert-tag">Notice</span> {e(ctx.alert['text'])}</a></p></div>
<div class="prc-utility wp-block-group"><div class="prc-wrap prc-utility-inner">
<p class="prc-utility-hours"><span>Indoor weekdays {e(hours['value'])}</span></p>
<ul class="prc-utility-links">
<li><a href="{ctx.phone_href}">{e(ctx.phone)}</a></li>
<li><a href="{ctx.url('/visit/')}">Hours and directions</a></li>
<li><a {ext(ctx.register_url)}>Member log in</a></li>
</ul></div></div>
<div class="prc-masthead wp-block-group"><div class="prc-wrap">
<a class="prc-crest" href="{ctx.url('/')}" aria-label="Princeton Racquet Club, home"><img class="wp-block-site-logo" src="{logo}" alt="Princeton Racquet Club crest" width="140" height="140"></a>
<p class="prc-wordmark wp-block-site-title"><a href="{ctx.url('/')}">Princeton Racquet Club</a></p>
<p class="prc-wordmark-sub">and Tennis Network &middot; Princeton, New Jersey</p>
</div></div>
<div class="prc-navbar wp-block-group"><div class="prc-wrap prc-navbar-inner">
<a class="prc-mini-crest" href="{ctx.url('/')}" tabindex="-1" aria-hidden="true"><img src="{logo}" alt="" width="44" height="44"></a>
<button class="prc-menu-toggle" type="button" aria-expanded="false" aria-controls="prc-nav"><span class="prc-menu-icon" aria-hidden="true"></span><span>Menu</span></button>
<nav id="prc-nav" class="wp-block-navigation prc-nav" aria-label="Primary"><ul class="wp-block-navigation__container">{_nav_items(ctx)}</ul></nav>
<div class="wp-block-buttons prc-nav-cta">{book_btn(ctx)}</div>
</div></div>
</header>"""


def footer(ctx) -> str:
    f = ctx.facts
    logo = ctx.img("logo")
    cols = []
    for item in [i for i in ctx.nav if i["children"]]:
        links = "".join(f'<li><a href="{ctx.url(c["path"])}">{e(c["title"])}</a></li>' for c in item["children"])
        cols.append(f'<div class="prc-foot-col"><h2 class="prc-foot-h"><a href="{ctx.url(item["path"])}">{e(item["title"])}</a></h2>'
                    + (f"<ul>{links}</ul>" if links else "") + "</div>")
    hours = "".join(f'<li><span>{e(h["label"])}</span><span>{e(h["value"])}</span></li>' for h in f["hours"])
    return f"""<footer class="site-footer wp-block-template-part">
<div class="prc-wrap">
<div class="prc-foot-top">
<a class="prc-foot-crest" href="{ctx.url('/')}"><img src="{logo}" alt="Princeton Racquet Club crest" width="96" height="96" loading="lazy"></a>
<div><p class="prc-foot-name">{e(f['name'])}</p><p class="prc-foot-sub">and Tennis Network</p></div>
<div class="wp-block-buttons">{book_btn(ctx, "Book a court", "is-style-brass")}{register_btn(ctx, "Log in", "is-style-ghost")}</div>
</div>
<hr class="wp-block-separator prc-foot-rule">
<div class="prc-foot-grid">
<div class="prc-foot-col prc-foot-contact"><h2 class="prc-foot-h">Contact</h2>
<p><a href="{ctx.phone_href}">{e(ctx.phone)}</a><br><a href="mailto:{e(ctx.email)}">{e(ctx.email)}</a></p>
<p>{e(ctx.address_line)}<br><span class="prc-dim">{e(f['address']['note'])}</span></p>
<p><a {ext(ctx.book_url)}>CourtReserve booking portal</a><br><a href="{ctx.map_link}" target="_blank" rel="noopener">Directions</a></p></div>
<div class="prc-foot-col"><h2 class="prc-foot-h">Hours</h2><ul class="prc-foot-hours">{hours}</ul>
<p class="prc-dim">Indoor season {e(f['seasons']['indoor'])}. Outdoor season {e(f['seasons']['outdoor'])}.</p></div>
{''.join(cols[:3])}
</div>
<nav class="prc-foot-dir" aria-label="Footer"><ul>{''.join(f'<li><a href="{ctx.url(i["path"])}">{e(i["title"])}</a></li>' for i in ctx.nav if not i["children"])}<li><a href="{ctx.url('/co-vid-19-guidelines/')}">COVID-19 guidelines</a></li></ul></nav>
<hr class="wp-block-separator prc-foot-rule">
<div class="prc-foot-base"><p>&copy; 2026 Princeton Racquet Club</p><p>Proprietors {e(' and '.join(f['proprietors']))}</p></div>
</div>
</footer>"""


# ------------------------------------------------------------------ front page sections

def _hero(ctx) -> str:
    return f"""<section class="prc-hero wp-block-cover alignfull">
<div class="prc-wrap prc-hero-frame">
<img class="wp-block-cover__image-background" src="{ctx.img('hero_indoor_wide')}" alt="Players on the indoor courts at Princeton Racquet Club" width="1600" height="1067" fetchpriority="high">
<span class="wp-block-cover__background" aria-hidden="true"></span>
<div class="wp-block-cover__inner-container">
<p class="prc-eyebrow is-light">Princeton, New Jersey &middot; Sixteen courts</p>
<h1 class="wp-block-heading">Tennis, pickleball and badminton, indoors and out</h1>
<p class="prc-hero-sub">An independent club on Raymond Road with six indoor courts, ten outdoor courts and a full calendar of lessons, leagues and play.</p>
<div class="wp-block-buttons">{book_btn(ctx, "Book a court", "is-style-brass")}{register_btn(ctx, "Register", "is-style-ghost")}</div>
</div></div></section>"""


def _spec_strip(ctx) -> str:
    items = "".join(f'<li><span class="prc-spec-num">{e(s["value"])}</span><span class="prc-spec-label">{e(s["label"])}</span></li>'
                    for s in ctx.curated["stats"])
    return f"""<section class="prc-spec wp-block-group alignfull" aria-label="The courts at a glance"><div class="prc-wrap">
<ul class="prc-spec-list">{items}</ul>
<p class="prc-spec-note">Indoor play {e(ctx.facts['seasons']['indoor'])}. Outdoor play {e(ctx.facts['seasons']['outdoor'])}.</p>
</div></section>"""


def _tiles(ctx) -> str:
    tiles = [
        ("Tennis", "Lessons and play", "/tennis-network/", "clay_courts"),
        ("Juniors", "Ages 4 to 17", "/tennis-network/junior-programs/", "hero_juniors_outdoor"),
        ("Adults", "Clinics and leagues", "/tennis-network/adult-programs/", "hero_outdoor_adults"),
        ("Pickleball", "Supervised and open play", "/pickleball/", "pickleball_men"),
        ("Badminton", "Private courts", "/badminton/", "barn_court"),
        ("Facilities", "Indoor and outdoor", "/about-us/facilities-and-features/", "hero_indoor_hall"),
        ("Membership", "Free and Premier", "/membership/", "entrance_garden"),
        ("Pro Shop", "Racquets and stringing", "/pro-shop/", "pro_shop"),
    ]
    cells = "".join(
        f'<li class="prc-tile"><a href="{ctx.url(p)}"><img src="{ctx.img(k)}" alt="" loading="lazy"><span class="prc-tile-cap"><span class="prc-tile-sub">{e(sub)}</span><span class="prc-tile-title">{e(t)}</span>{arrow()}</span></a></li>'
        for t, sub, p, k in tiles)
    return f"""<section class="prc-tiles wp-block-group alignfull"><div class="prc-wrap">
{section_head('The Club', 'Find your way around')}
<ul class="prc-tile-grid">{cells}</ul></div></section>"""


def _programs(ctx) -> str:
    progs = ctx.curated["programs"]
    groups = [("Juniors", "juniors"), ("Adults", "adults"), ("For everyone", "multi")]
    cols = []
    for label, key in groups:
        rows = "".join(
            f'<li><a href="{ctx.url(p["path"])}"><span class="prc-prog-ages">{e(p["ages"])}</span>'
            f'<span class="prc-prog-body"><span class="prc-prog-title">{e(p["title"])}</span><span class="prc-prog-sum">{e(p["summary"])}</span></span>{arrow()}</a></li>'
            for p in progs if p["audience"] == key)
        cols.append(f'<div class="wp-block-column"><h3 class="prc-group-h">{label}</h3><ul class="prc-prog-list">{rows}</ul></div>')
    return f"""<section class="prc-programs wp-block-group alignfull"><div class="prc-wrap">
{section_head('Programs', 'Learn, train and compete', 'Tennis Network professionals coach every lesson and clinic at the club.')}
<div class="wp-block-columns prc-prog-cols">{''.join(cols)}</div>
</div></section>"""


def _facilities(ctx) -> str:
    c = ctx.facts["courts"]
    feats = "".join(
        f'<li><span class="prc-feat-n">{i + 1:02d}</span><h3>{e(ft["title"])}</h3><p>{e(ft["text"])}</p></li>'
        for i, ft in enumerate(ctx.curated["facility_features"]))
    return f"""<section class="prc-facilities wp-block-group alignfull"><div class="prc-wrap">
{section_head('Facilities', 'Courts for every season', '', 'center')}
<div class="wp-block-columns prc-fac-cols">
<div class="wp-block-column"><figure class="wp-block-image"><img src="{ctx.img('hero_indoor_hall')}" alt="The indoor complex" loading="lazy" width="1600" height="1200"></figure>
<h3>Indoor complex</h3><p class="prc-fac-spec">{c['indoor']['count']} courts &middot; {e(c['indoor']['surface'])} &middot; {e(ctx.facts['seasons']['indoor'])}</p>
<p>Courts 1 and 2 are private courts, also lined for two pickleball and badminton courts. Courts 3 to 6 are the main courts.</p>
<p><a class="prc-more" href="{ctx.url('/about-us/facilities-and-features/indoor-complex/')}">Indoor complex {arrow()}</a></p></div>
<div class="wp-block-column"><figure class="wp-block-image"><img src="{ctx.img('clay_courts')}" alt="Har-Tru clay courts" loading="lazy" width="640" height="480"></figure>
<h3>Outdoor complex</h3><p class="prc-fac-spec">{c['outdoor_clay']['count']} {e(c['outdoor_clay']['surface'])} &middot; {c['outdoor_hard']['count']} {e(c['outdoor_hard']['surface'])} &middot; {e(ctx.facts['seasons']['outdoor'])}</p>
<p>Clay and hard courts, a memorial garden beside the clay and a solar array that powers the club.</p>
<p><a class="prc-more" href="{ctx.url('/about-us/facilities-and-features/outdoor-complex/')}">Outdoor complex {arrow()}</a></p></div>
</div>
<ul class="prc-feat-list">{feats}</ul>
</div></section>"""


def _session(ctx) -> str:
    s = ctx.curated["current_session"]
    return f"""<section class="prc-session wp-block-group alignfull"><div class="prc-wrap">
<div class="prc-session-card">
<div class="prc-session-text">{eyebrow('Now enrolling')}<h2 class="wp-block-heading">{e(s['name'])}</h2><p class="prc-session-dates">{e(s['dates'])}</p>
<p>Juniors and adults can see the full schedule, then register on CourtReserve.</p></div>
<div class="wp-block-buttons prc-session-actions">
{button('Junior schedule', ctx.url(s['juniors_path']), 'is-style-outline')}
{button('Adult schedule', ctx.url(s['adults_path']), 'is-style-outline')}
{register_btn(ctx, 'Register now', 'is-style-solid')}
</div></div></div></section>"""


def _racquet_sports(ctx) -> str:
    pb = ctx.curated["rates"]["pickleball"]
    pbl = "".join(f'<li><span>{e(r["item"])}</span><span>{e(r["premier"])} Premier &middot; {e(r["member"])} Member</span></li>' for r in pb)
    bd = next(p for p in ctx.curated["programs"] if p["key"] == "badminton")
    pk = next(p for p in ctx.curated["programs"] if p["key"] == "pickleball")
    return f"""<section class="prc-racquet wp-block-group alignfull"><div class="prc-wrap">
<div class="wp-block-columns">
<div class="wp-block-column prc-rs"><figure class="wp-block-image"><img src="{ctx.img('pickleball_men')}" alt="Pickleball at Princeton Racquet Club" loading="lazy" width="1600" height="1067"></figure>
{eyebrow('Pickleball')}<h2 class="wp-block-heading">{e('Supervised play and open play')}</h2><p>{e(pk['summary'])}</p>
<ul class="prc-ruled">{pbl}</ul>
<p><a class="prc-more" href="{ctx.url('/pickleball/')}">About pickleball {arrow()}</a></p></div>
<div class="wp-block-column prc-rs"><figure class="wp-block-image"><img src="{ctx.img('barn_court')}" alt="The Barn court, lined for badminton and pickleball" loading="lazy" width="640" height="480"></figure>
{eyebrow('Badminton')}<h2 class="wp-block-heading">Two private courts</h2><p>{e(bd['summary'])}</p>
<p><a class="prc-more" href="{ctx.url('/badminton/')}">About badminton {arrow()}</a></p></div>
</div></div></section>"""


def _award(ctx) -> str:
    return f"""<section class="prc-award wp-block-group alignfull"><div class="prc-wrap">
<figure class="wp-block-image prc-award-img"><img src="{ctx.img('facility_award')}" alt="Receiving the facility award" loading="lazy" width="640" height="480"></figure>
<div class="prc-award-text">{eyebrow('Recognition')}<h2 class="wp-block-heading">{e(ctx.facts['award'])}</h2>
<p>Princeton Racquet Club has been honoured by the USTA as an outstanding facility. The club is also committed to renewable energy: {e(ctx.facts['sustainability'].lower())}.</p></div>
</div></section>"""


def _news(ctx) -> str:
    posts = ctx.posts[:5]
    lead, rest = posts[0], posts[1:]
    cats = {c["slug"]: c["name"] for c in ctx.site["categories"]}

    def cat_line(p):
        names = [cats[s] for s in p["categories"] if s in cats and s not in ("news", "uncategorized")][:2]
        return " &middot; ".join(e(n) for n in names)

    lead_img = f'<a class="prc-lead-img" href="{ctx.url(lead["path"])}"><img src="{ctx.media(lead["featured_image"])}" alt="" loading="lazy"></a>' if lead.get("featured_image") else ""
    items = "".join(
        f'<li class="wp-block-post"><time class="wp-block-post-date" datetime="{p["date"][:10]}">{date_short(p["date"])}</time>'
        f'<h3 class="wp-block-post-title"><a href="{ctx.url(p["path"])}">{e(p["title"])}</a></h3><span class="prc-news-cat">{cat_line(p)}</span></li>'
        for p in rest)
    return f"""<section class="prc-news wp-block-group alignfull"><div class="prc-wrap">
{section_head('News', 'From the clubhouse')}
<div class="wp-block-query prc-news-grid">
<article class="prc-news-lead">{lead_img}<time class="wp-block-post-date" datetime="{lead['date'][:10]}">{date_long(lead['date'])}</time>
<h3 class="wp-block-post-title"><a href="{ctx.url(lead['path'])}">{e(lead['title'])}</a></h3><p class="wp-block-post-excerpt">{plain(lead['excerpt'])}</p></div>
<ul class="wp-block-post-template prc-news-list">{items}</ul>
</div>
<p class="prc-center"><a class="prc-more" href="{ctx.url('/news/')}">All news {arrow()}</a></p>
</div></section>"""


def _visit_block(ctx) -> str:
    f = ctx.facts
    hours = "".join(f'<tr><th scope="row">{e(h["label"])}</th><td>{e(h["value"])}</td></tr>' for h in f["hours"])
    return f"""<section class="prc-visit wp-block-group alignfull"><div class="prc-wrap">
<div class="wp-block-columns">
<div class="wp-block-column prc-visit-info">{eyebrow('Visit')}<h2 class="wp-block-heading">Find the club</h2>
<p>{e(ctx.address_line)}<br><span class="prc-dim">{e(f['address']['note'])}</span></p>
<figure class="wp-block-table prc-hours"><table><tbody>{hours}</tbody></table></figure>
<p><a href="{ctx.phone_href}">{e(ctx.phone)}</a><br><a href="mailto:{e(ctx.email)}">{e(ctx.email)}</a></p>
<div class="wp-block-buttons">{book_btn(ctx)}{button('Directions', ctx.map_link, 'is-style-outline', True)}</div></div>
<div class="wp-block-column prc-visit-map"><iframe title="Map showing Princeton Racquet Club" src="{ctx.map_embed_url}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>
</div></div></section>"""


def front_page(ctx) -> str:
    return "\n".join([_hero(ctx), _spec_strip(ctx), _tiles(ctx), _programs(ctx), _facilities(ctx), _session(ctx),
                      _racquet_sports(ctx), _award(ctx), _news(ctx), _visit_block(ctx)])


# ------------------------------------------------------------------ pages

def _crumbs(ctx, page) -> str:
    items = "".join(f'<li><a href="{u}">{e(t)}</a></li>' for t, u in ctx.breadcrumbs(page))
    return f'<nav class="prc-crumbs" aria-label="Breadcrumb"><ol>{items}<li aria-current="page">{e(page["title"])}</li></ol></nav>'


def _subnav(ctx, page) -> str:
    kids = ctx.children(page)
    parent = ctx.parent(page)
    if kids:
        head, links = page, kids
    elif parent:
        head, links = parent, ctx.children(parent)
    else:
        return ""
    items = "".join(
        f'<li><a href="{ctx.url(p["path"])}"{" aria-current=page" if p["id"] == page["id"] else ""}>{e(p["title"])}</a></li>' for p in links)
    top = f'<li><a href="{ctx.url(head["path"])}"{" aria-current=page" if head["id"] == page["id"] else ""}>{e(head["title"])}</a></li>'
    return f'<aside class="prc-subnav" aria-label="In this section"><p class="prc-eyebrow">In this section</p><ul>{top}{items}</ul></aside>'


def _seasons(ctx, page) -> str:
    for audience, seasons in ctx.schedules.items():
        paths = [p for _, p in seasons]
        if page["path"] in paths:
            tabs = "".join(
                f'<li><a href="{ctx.url(p)}"{" aria-current=page" if p == page["path"] else ""}>{e(n)}</a></li>' for n, p in seasons)
            label = "Junior" if audience == "juniors" else "Adult"
            return f'<nav class="prc-seasons" aria-label="{label} seasons"><span class="prc-eyebrow">{label} schedules</span><ul>{tabs}</ul></nav>'
    return ""


def _cta(ctx, heading="Questions about playing at PRC?") -> str:
    return f"""<section class="prc-cta wp-block-group alignfull"><div class="prc-wrap">
<h2 class="wp-block-heading">{e(heading)}</h2>
<p>Call the front desk on <a href="{ctx.phone_href}">{e(ctx.phone)}</a> or book online on CourtReserve.</p>
<div class="wp-block-buttons">{book_btn(ctx, 'Book a court', 'is-style-brass')}{button('Call ' + ctx.phone, ctx.phone_href, 'is-style-ghost')}</div></div></section>"""


def _page_head(ctx, page, eyebrow_text="") -> str:
    return f"""<header class="prc-page-head wp-block-group alignfull"><div class="prc-wrap">
{_crumbs(ctx, page)}{eyebrow(eyebrow_text) if eyebrow_text else ''}<h1 class="wp-block-post-title">{e(page['title'])}</h1></div></header>"""


def page(ctx, page) -> str:
    sub = _subnav(ctx, page)
    layout = "has-aside" if sub else "no-aside"
    top = ctx.parent(page)
    label = top["title"] if top else "Princeton Racquet Club"
    return f"""{_page_head(ctx, page, label)}
<div class="prc-wrap prc-page-layout {layout}">
{sub}
<article class="prc-article">
{_seasons(ctx, page)}
{featured_figure(ctx, page)}
<div class="entry-content wp-block-post-content">{ctx.content(page)}</div>
</article></div>
{_cta(ctx)}"""


def page_membership(ctx, page) -> str:
    f = ctx.facts
    cards = "".join(
        f'<li><span class="prc-eyebrow">{e(p["label"])}</span><span class="prc-price">{e(p["price"])}</span><span class="prc-per">per year</span></li>'
        for p in f["membership"]["premier"])
    body = re.sub(r'<ul class="wp-block-list">.*?</ul>', "", ctx.content(page), count=1, flags=re.S)
    body = re.sub(r"^\s*<p>.*?</p>", "", body, count=1, flags=re.S)
    return f"""{_page_head(ctx, page, 'Join the club')}
<div class="prc-wrap prc-member-intro">
<div class="prc-member-free"><h2 class="wp-block-heading">Everyone is a Member</h2><p>{e(f['membership']['basic'])}</p>
<div class="wp-block-buttons">{register_btn(ctx, 'Create a free account', 'is-style-solid')}</div></div>
<div class="prc-member-premier"><p class="prc-eyebrow">Premier Membership</p><ul class="prc-price-list">{cards}</ul>
<p class="prc-dim">{e(f['membership']['premier_note'])}</p></div>
</div>
<div class="prc-wrap prc-page-layout no-aside"><article class="prc-article"><div class="entry-content wp-block-post-content">{body}</div></article></div>
{_cta(ctx, 'Ready to play?')}"""


def page_visit(ctx, page) -> str:
    return f"""{_page_head(ctx, page, 'Princeton, New Jersey')}
<div class="prc-wrap prc-visit-quick"><ul>
<li><a href="{ctx.phone_href}"><span class="prc-eyebrow">Call</span><span>{e(ctx.phone)}</span></a></li>
<li><a href="mailto:{e(ctx.email)}"><span class="prc-eyebrow">Email</span><span>{e(ctx.email)}</span></a></li>
<li><a href="{ctx.map_link}" target="_blank" rel="noopener"><span class="prc-eyebrow">Directions</span><span>Open in Maps</span></a></li>
<li><a {ext(ctx.book_url)}><span class="prc-eyebrow">Book</span><span>CourtReserve</span></a></li>
</ul></div>
<div class="prc-wrap prc-page-layout no-aside"><article class="prc-article">
<div class="entry-content wp-block-post-content">{ctx.content(page)}</div></article></div>
<div class="prc-wrap prc-map-wide"><iframe title="Map showing Princeton Racquet Club" src="{ctx.map_embed_url}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>
{_cta(ctx, 'We look forward to seeing you')}"""


# ------------------------------------------------------------------ posts

def _cat_links(ctx, post) -> str:
    names = {c["slug"]: c["name"] for c in ctx.categories}
    links = "".join(f'<a href="{ctx.url("/category/" + s + "/")}">{e(names[s])}</a>' for s in post["categories"] if s in names)
    return f'<span class="wp-block-post-terms prc-terms">{links}</span>' if links else ""


def single(ctx, post) -> str:
    i = next((n for n, p in enumerate(ctx.posts) if p["id"] == post["id"]), 0)
    newer = ctx.posts[i - 1] if i > 0 else None
    older = ctx.posts[i + 1] if i + 1 < len(ctx.posts) else None
    pn = ""
    if newer:
        pn += f'<a class="prc-pn-prev" href="{ctx.url(newer["path"])}"><span class="prc-eyebrow">Newer</span><span>{e(newer["title"])}</span></a>'
    if older:
        pn += f'<a class="prc-pn-next" href="{ctx.url(older["path"])}"><span class="prc-eyebrow">Older</span><span>{e(older["title"])}</span></a>'
    more = [p for p in ctx.posts if p["id"] != post["id"]][:3]
    cards = "".join(_card(ctx, p) for p in more)
    return f"""<header class="prc-page-head prc-post-head wp-block-group alignfull"><div class="prc-wrap">
<nav class="prc-crumbs" aria-label="Breadcrumb"><ol><li><a href="{ctx.url('/')}">Home</a></li><li><a href="{ctx.url('/news/')}">News</a></li></ol></nav>
<p class="prc-meta"><time class="wp-block-post-date" datetime="{post['date'][:10]}">{date_long(post['date'])}</time>{_cat_links(ctx, post)}</p>
<h1 class="wp-block-post-title">{e(post['title'])}</h1></div></header>
<div class="prc-wrap prc-page-layout no-aside"><article class="prc-article">
{featured_figure(ctx, post)}
<div class="entry-content wp-block-post-content">{ctx.content(post)}</div>
<nav class="prc-pn" aria-label="Posts">{pn}</nav></article></div>
<section class="prc-more-news wp-block-group alignfull"><div class="prc-wrap">{section_head('More news', 'Also from the club')}
<ul class="prc-card-grid wp-block-post-template">{cards}</ul></div></section>
{_cta(ctx)}"""


def _card(ctx, p) -> str:
    img = (f'<a class="prc-card-img" href="{ctx.url(p["path"])}" tabindex="-1" aria-hidden="true"><img src="{ctx.media(p["featured_image"])}" alt="" loading="lazy"></a>'
           if p.get("featured_image") else f'<a class="prc-card-img is-empty" href="{ctx.url(p["path"])}" tabindex="-1" aria-hidden="true"></a>')
    return (f'<li class="wp-block-post prc-card">{img}<time class="wp-block-post-date" datetime="{p["date"][:10]}">{date_short(p["date"])}</time>'
            f'<h3 class="wp-block-post-title"><a href="{ctx.url(p["path"])}">{e(p["title"])}</a></h3>'
            f'<p class="wp-block-post-excerpt">{plain(p["excerpt"])}</p></li>')


def archive(ctx, title, posts, intro) -> str:
    chips = f'<li><a href="{ctx.url("/news/")}"{" aria-current=page" if ctx.current == "/news/" else ""}>All news</a></li>' + "".join(
        f'<li><a href="{ctx.url("/category/" + c["slug"] + "/")}"{" aria-current=page" if ctx.current == "/category/" + c["slug"] + "/" else ""}>{e(c["name"])}</a></li>'
        for c in ctx.categories if ctx.posts_in(c["slug"]))
    cards = "".join(_card(ctx, p) for p in posts)
    lede = f'<p class="prc-lede">{e(intro)}</p>' if intro else ""
    return f"""<header class="prc-page-head wp-block-group alignfull"><div class="prc-wrap">
<nav class="prc-crumbs" aria-label="Breadcrumb"><ol><li><a href="{ctx.url('/')}">Home</a></li><li aria-current="page">News</li></ol></nav>
{eyebrow('From the clubhouse')}<h1 class="wp-block-query-title">{e(title)}</h1>{lede}</div></header>
<div class="prc-wrap"><nav class="prc-filters" aria-label="News categories"><ul>{chips}</ul></nav>
<div class="wp-block-query"><ul class="prc-card-grid wp-block-post-template">{cards}</ul></div></div>
{_cta(ctx, 'Stay in the loop')}"""


def not_found(ctx) -> str:
    return f"""<section class="prc-page-head"><div class="prc-wrap">{eyebrow('404')}<h1>Page not found</h1><p class="prc-lede">That page is not on the books.</p>
<div class="wp-block-buttons">{button('Back to the clubhouse', ctx.url('/'), 'is-style-solid')}</div></div></section>"""

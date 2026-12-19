"""Courtside: booking-first utility concept. See scripts/build.py for the contract."""
from __future__ import annotations

import json
import re
from html import escape as e

from datetime import datetime

BTN = "wp-block-button__link wp-element-button"
EXT = 'target="_blank" rel="noopener"'


def fmt_date(iso, style="long"):
    d = datetime.fromisoformat(iso)
    return d.strftime("%b %-d, %Y") if style == "long" else d.strftime("%b %-d")


def head_extra(ctx):
    return (
        '<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">'
        "<script>document.documentElement.className+=' js'</script>"
    )


def icon(name):
    paths = {
        "cal": '<rect x="3" y="4.5" width="18" height="16" rx="2"/><path d="M3 9.5h18M8 3v3M16 3v3"/>',
        "ticket": '<path d="M4 8a2 2 0 0 0 0 4v0a2 2 0 0 0 0 4v2h16v-2a2 2 0 0 1 0-4v0a2 2 0 0 1 0-4V6H4z"/><path d="M14 6v12" stroke-dasharray="2 2"/>',
        "phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
        "pin": '<path d="M12 21s7-6.2 7-11.5A7 7 0 0 0 5 9.5C5 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
        "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
        "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
        "close": '<path d="M6 6l12 12M18 6L6 18"/>',
        "chev": '<path d="M6 9l6 6 6-6"/>',
    }
    return f'<svg class="ico" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{paths[name]}</svg>'


def btn(href, label, cls="", ext=False, extra=""):
    return f'<div class="wp-block-button {cls}"><a class="{BTN}" href="{href}" {EXT if ext else ""} {extra}>{label}</a></div>'


# ---------------------------------------------------------------- hours / status

def _t(s):
    m = re.match(r"(\d+):(\d+)\s*(am|pm)", s.strip(), re.I)
    if not m:
        return "dusk"
    h, mi, ap = int(m.group(1)), int(m.group(2)), m.group(3).lower()
    h = h % 12 + (12 if ap == "pm" else 0)
    return f"{h:02d}:{mi:02d}"


def hours_data(ctx):
    out = {}
    for h in ctx.facts["hours"]:
        a, b = h["value"].split(" to ")
        key = "wk" if "weekdays" in h["label"] else "we" if "weekends" in h["label"] else "out"
        out[key] = [_t(a), _t(b)]
    out["indoor_months"] = [9, 10, 11, 12, 1, 2, 3, 4, 5]
    out["outdoor_months"] = [4, 5, 6, 7, 8, 9, 10]
    return out


def status_chip(ctx, cls=""):
    data = e(json.dumps(hours_data(ctx)))
    return (
        f'<p class="status {cls}" data-hours="{data}" aria-live="polite">'
        '<span class="status__dot" aria-hidden="true"></span>'
        '<span class="status__main">See hours below</span>'
        '<span class="status__sub"></span></p>'
    )


def hours_table(ctx):
    rows = "".join(f"<tr><th scope='row'>{e(h['label'])}</th><td>{e(h['value'])}</td></tr>" for h in ctx.facts["hours"])
    s = ctx.facts["seasons"]
    return (
        f'<figure class="wp-block-table hours-table"><table><tbody>{rows}</tbody></table></figure>'
        f'<p class="note">Indoor season {e(s["indoor"])}. Outdoor season {e(s["outdoor"])}. Eastern time. Holiday hours are in <a href="{ctx.url("/news/")}">News</a>.</p>'
    )


# ---------------------------------------------------------------- chrome

def alert_bar(ctx):
    a = ctx.alert
    return f'<div class="alert-bar"><p><span class="alert-bar__tag">Notice</span> {e(a["text"])} <a href="{a["url"]}">Details {icon("arrow")}</a></p></div>'


def nav_html(ctx):
    items = []
    for i, it in enumerate(ctx.nav):
        cur = ' aria-current="page"' if ctx.is_current(it["path"]) and it["path"] != "/" else ""
        if it["children"]:
            sub = "".join(f'<li class="wp-block-navigation-item"><a href="{ctx.url(c["path"])}">{e(c["title"])}</a></li>' for c in it["children"])
            items.append(
                f'<li class="wp-block-navigation-item has-child"><a href="{ctx.url(it["path"])}"{cur}>{e(it["title"])}</a>'
                f'<button class="sub-toggle" type="button" aria-expanded="false" aria-label="Show {e(it["title"])} pages">{icon("chev")}</button>'
                f'<ul class="wp-block-navigation__submenu-container">{sub}</ul></li>'
            )
        else:
            items.append(f'<li class="wp-block-navigation-item"><a href="{ctx.url(it["path"])}"{cur}>{e(it["title"])}</a></li>')
    return f'<nav class="wp-block-navigation" aria-label="Primary"><ul class="wp-block-navigation__container">{"".join(items)}</ul></nav>'


def header(ctx):
    return f"""{alert_bar(ctx)}
<header class="site-header wp-block-group">
<div class="site-header__inner">
<a class="brand" href="{ctx.url('/')}"><img src="{ctx.img('logo')}" alt="" width="40" height="40"><span class="brand__text"><strong>Princeton Racquet Club</strong><small>and Tennis Network</small></span></a>
<button class="menu-toggle" type="button" aria-expanded="false" aria-controls="site-nav"><span class="screen-reader-text">Menu</span>{icon('menu')}</button>
<div class="site-header__panel" id="site-nav">
{nav_html(ctx)}
<div class="site-header__actions"><a class="phone-link" href="{ctx.phone_href}">{icon('phone')}<span>{e(ctx.phone)}</span></a>
<div class="wp-block-buttons">{btn(ctx.book_url, 'Book a court', ext=True)}</div></div>
</div>
</div>
</header>"""


def mobile_bar(ctx):
    return f"""<nav class="mobile-bar" aria-label="Quick actions">
<a class="mobile-bar__book" href="{ctx.book_url}" {EXT}>{icon('cal')}<span>Book</span></a>
<a href="{ctx.phone_href}">{icon('phone')}<span>Call</span></a>
<a href="{ctx.map_link}" {EXT}>{icon('pin')}<span>Directions</span></a>
</nav>"""


def footer(ctx):
    cols = []
    singles = [it for it in ctx.nav if not it["children"]]
    if singles:
        sl = "".join(f'<li><a href="{ctx.url(i["path"])}">{e(i["title"])}</a></li>' for i in singles)
        cols.append(f'<div class="wp-block-column"><h2 class="foot-h">Explore</h2><ul>{sl}</ul></div>')
    for it in ctx.nav:
        if not it["children"]:
            continue
        kids = it["children"] or []
        links = "".join(f'<li><a href="{ctx.url(c["path"])}">{e(c["title"])}</a></li>' for c in kids)
        head = f'<a href="{ctx.url(it["path"])}">{e(it["title"])}</a>'
        cols.append(f'<div class="wp-block-column"><h2 class="foot-h">{head}</h2>' + (f"<ul>{links}</ul>" if links else "") + "</div>")
    hours = "".join(f"<li><span>{e(h['label'])}</span> {e(h['value'])}</li>" for h in ctx.facts["hours"])
    f = ctx.facts
    return f"""<footer class="site-footer wp-block-group">
<div class="wrap">
<div class="foot-top wp-block-columns">
<div class="wp-block-column foot-contact">
<a class="brand" href="{ctx.url('/')}"><img src="{ctx.img('logo')}" alt="" width="40" height="40" loading="lazy"><span class="brand__text"><strong>Princeton Racquet Club</strong><small>and Tennis Network</small></span></a>
<p>{e(ctx.address_line)}<br><span class="muted">{e(f['address']['note'])}</span></p>
<p><a href="{ctx.phone_href}">{e(ctx.phone)}</a><br><a href="mailto:{ctx.email}">{e(ctx.email)}</a></p>
<p><a class="inline-cta" href="{ctx.book_url}" {EXT}>Book on {e(f['booking']['label'])} {icon('arrow')}</a></p>
</div>
<div class="wp-block-column foot-hours"><h2 class="foot-h">Hours</h2><ul class="plain">{hours}</ul>
<p class="muted small">Indoor {e(f['seasons']['indoor'])}. Outdoor {e(f['seasons']['outdoor'])}.</p></div>
</div>
<div class="foot-nav wp-block-columns">{"".join(cols)}</div>
<div class="foot-bottom"><p>&copy; 2026 Princeton Racquet Club. Proprietors {e(' and '.join(f['proprietors']))}.</p><p><a href="{ctx.url('/membership/')}">Membership and rates</a> &middot; <a href="{ctx.url('/visit/')}">Visit and contact</a></p></div>
</div>
</footer>
{mobile_bar(ctx)}"""


# ---------------------------------------------------------------- shared blocks

def rate_table(rows, title, note=""):
    body = "".join(
        f"<tr><th scope='row'>{e(r['item'])}</th><td>{e(r['premier'])}</td><td>{e(r['member'])}</td></tr>" for r in rows
    )
    return (
        f'<div class="rate-card"><h3>{e(title)}</h3><figure class="wp-block-table"><table><thead><tr><th scope="col">Item</th><th scope="col">Premier</th><th scope="col">Member</th></tr></thead><tbody>{body}</tbody></table></figure>'
        + (f'<p class="note">{note}</p>' if note else "")
        + "</div>"
    )


def rates_section(ctx, compact=False):
    r = ctx.curated["rates"]
    prem = ctx.facts["membership"]["premier"]
    chips = "".join(f'<li><strong>{e(p["price"])}</strong><span>{e(p["label"])} Premier, per year</span></li>' for p in prem)
    return f"""<section class="section rates wp-block-group" id="rates" aria-labelledby="rates-h">
<div class="wrap">
<div class="section-head"><h2 id="rates-h">Rates</h2><a class="more" href="{ctx.url('/membership/')}">Membership and all rates {icon('arrow')}</a></div>
<div class="rates-intro">
<p>{e(ctx.facts['membership']['basic'])} Premier Membership is optional and gets lower rates plus earlier booking.</p>
<ul class="chips">{chips}</ul>
</div>
<div class="wp-block-columns rates-grid">
<div class="wp-block-column">{rate_table(r['outdoor'], 'Court time')}</div>
<div class="wp-block-column">{rate_table(r['lessons'], 'Lessons', 'Effective summer 2025.')}</div>
<div class="wp-block-column">{rate_table(r['pickleball'], 'Pickleball', 'Barn and Court 2.')}</div>
</div>
</div>
</section>"""


def _season_heading(ctx, path):
    p = ctx.page_by_path(path)
    if not p:
        return ""
    m = re.search(r"<h[23][^>]*>(.*?)</h[23]>", p["content"], re.S)
    t = re.sub(r"<[^>]+>", "", m.group(1)) if m else ""
    return re.sub(r"\s+", " ", t).strip()


def schedules_section(ctx, heading=True):
    groups = []
    cs = ctx.curated["current_session"]
    for aud, label in (("juniors", "Juniors"), ("adults", "Adults")):
        items = ""
        for season, path in ctx.schedules[aud]:
            cur = path == cs[f"{aud}_path"]
            sub = _season_heading(ctx, path)
            items += (
                f'<li class="sched-item{" is-current" if cur else ""}" data-season="{season.lower()}">'
                f'<a href="{ctx.url(path)}"><span class="sched-season">{season}</span>'
                f'<span class="sched-sub">{e(sub) if sub else "Schedule and registration"}</span>'
                f'{"<span class=badge>Current</span>" if cur else ""}{icon("arrow")}</a></li>'
            )
        groups.append(f'<div class="sched-group" data-aud="{aud}" data-label="{label}"><h3 class="sched-title">{label}</h3><ul class="sched-list">{items}</ul></div>')
    return f"""<section class="section schedules wp-block-group" id="schedules" aria-labelledby="sched-h">
<div class="wrap">
<div class="section-head"><h2 id="sched-h">Season schedules</h2><a class="more" href="{ctx.url('/tennis-network/')}">Tennis Network {icon('arrow')}</a></div>
<div class="sched" data-tabs>{"".join(groups)}</div>
</div>
</section>"""


def session_card(ctx):
    cs = ctx.curated["current_session"]
    return f"""<div class="card session-card wp-block-group">
<p class="eyebrow"><span class="dot-live"></span>Current session</p>
<h2>{e(cs['name'])}</h2>
<p class="big">{e(cs['dates'])}</p>
<div class="wp-block-buttons">{btn(ctx.register_url, 'Register on CourtReserve', ext=True)}</div>
<p class="links"><a href="{ctx.url(cs['juniors_path'])}">Junior schedule {icon('arrow')}</a> <a href="{ctx.url(cs['adults_path'])}">Adult schedule {icon('arrow')}</a></p>
</div>"""


def news_list(ctx, n=5):
    rows = ""
    for p in ctx.posts[:n]:
        rows += f'<li><time datetime="{p["date"][:10]}">{fmt_date(p["date"], "short")}</time><a href="{ctx.url(p["path"])}">{e(p["title"])}</a></li>'
    return f"""<section class="section news wp-block-group" aria-labelledby="news-h">
<div class="wrap narrow-wrap">
<div class="section-head"><h2 id="news-h">Latest news</h2><a class="more" href="{ctx.url('/news/')}">All news {icon('arrow')}</a></div>
<ul class="news-list wp-block-post-template">{rows}</ul>
</div>
</section>"""


def closing_cta(ctx, title="Ready to play?"):
    return f"""<section class="closing wp-block-group" aria-label="Book or call">
<div class="wrap closing__inner"><div><h2>{e(title)}</h2><p>Courts, lessons and clinics are booked on CourtReserve. For anything else, call the front desk at <a href="{ctx.phone_href}">{e(ctx.phone)}</a>.</p></div>
<div class="wp-block-buttons">{btn(ctx.book_url, 'Book a court', ext=True)}{btn(ctx.register_url, 'Register', 'is-style-outline', ext=True)}{btn(ctx.phone_href, 'Call front desk', 'is-style-outline')}</div></div>
</section>"""


def crumbs(ctx, page):
    items = "".join(f'<li><a href="{u}">{e(t)}</a></li>' for t, u in ctx.breadcrumbs(page))
    return f'<nav class="breadcrumbs" aria-label="Breadcrumb"><ol>{items}<li aria-current="page">{e(page["title"])}</li></ol></nav>'


# ---------------------------------------------------------------- front page

def front_page(ctx):
    f = ctx.facts
    tiles = [
        ("cal", "Book a court", "Courts, lessons and clinics", ctx.book_url, True, "primary"),
        ("ticket", "Register for programs", "Juniors and adults, all seasons", ctx.register_url, True, ""),
        ("phone", "Call the front desk", ctx.phone, ctx.phone_href, False, ""),
        ("pin", "Get directions", "Raymond Road, off US Route 1", ctx.map_link, True, ""),
    ]
    tile_html = "".join(
        f'<li><a class="tile {c}" href="{h}" {EXT if x else ""}>{icon(i)}<span class="tile__t">{t}</span><span class="tile__s">{e(s)}</span><span class="tile__go">{icon("arrow")}</span></a></li>'
        for i, t, s, h, x, c in tiles
    )
    stats = "".join(f'<li><strong>{e(s["value"])}</strong><span>{e(s["label"])}</span></li>' for s in ctx.curated["stats"])
    progs = ""
    for p in ctx.curated["programs"]:
        progs += f'<li><a href="{ctx.url(p["path"])}"><span class="prog__t">{e(p["title"])}</span><span class="chip">{e(p["ages"])}</span><span class="prog__s">{e(p["summary"])}</span></a></li>'
    feats = "".join(f"<li><strong>{e(x['title'])}</strong><span>{e(x['text'])}</span></li>" for x in ctx.curated["facility_features"])
    c = f["courts"]
    return f"""
<section class="hero wp-block-group">
<div class="wrap hero__grid">
<div class="hero__copy">
<h1>Tennis, pickleball and badminton in Princeton.</h1>
<p class="lede">Six indoor courts, ten outdoor courts and programs for every age. Everything you need to book, register or visit is below.</p>
{status_chip(ctx, 'status--hero')}
</div>
<figure class="hero__photo wp-block-image"><img src="{ctx.img('hero_indoor_wide')}" alt="Indoor courts at Princeton Racquet Club" width="1600" height="1200" fetchpriority="high"></figure>
</div>
<div class="wrap"><ul class="tiles">{tile_html}</ul></div>
</section>

<section class="section now wp-block-group" aria-label="This week at PRC">
<div class="wrap wp-block-columns now__grid">
<div class="wp-block-column">{session_card(ctx)}</div>
<div class="wp-block-column"><div class="card wp-block-group"><p class="eyebrow">Hours</p><h2>Opening hours</h2>{hours_table(ctx)}<p class="links"><a href="{ctx.url('/visit/')}">Visit and contact {icon('arrow')}</a></p></div></div>
</div>
</section>

{rates_section(ctx)}

{schedules_section(ctx)}

<section class="section programs wp-block-group" aria-labelledby="prog-h">
<div class="wrap">
<div class="section-head"><h2 id="prog-h">Programs</h2><a class="more" href="{ctx.url('/tennis-network/')}">All programs {icon('arrow')}</a></div>
<ul class="prog-list">{progs}</ul>
</div>
</section>

<section class="section facilities wp-block-group" aria-labelledby="fac-h">
<div class="wrap">
<div class="section-head"><h2 id="fac-h">Facilities</h2><a class="more" href="{ctx.url('/about-us/facilities-and-features/')}">Facilities and features {icon('arrow')}</a></div>
<ul class="stats">{stats}</ul>
<div class="wp-block-columns fac-grid">
<div class="wp-block-column fac-card"><figure class="wp-block-image"><img src="{ctx.img('barn_court')}" alt="Indoor court inside the Barn" loading="lazy" width="640" height="420"></figure><h3>Indoor, September to May</h3><p>{c['indoor']['count']} courts, {e(c['indoor']['surface'])}. Courts are also open for summer rentals.</p><a class="more" href="{ctx.url('/about-us/facilities-and-features/indoor-complex/')}">Indoor Complex {icon('arrow')}</a></div>
<div class="wp-block-column fac-card"><figure class="wp-block-image"><img src="{ctx.img('clay_courts')}" alt="Har-Tru clay courts" loading="lazy" width="640" height="420"></figure><h3>Outdoor, April to October</h3><p>{c['outdoor_clay']['count']} {e(c['outdoor_clay']['surface'])} courts and {c['outdoor_hard']['count']} {e(c['outdoor_hard']['surface'])} courts.</p><a class="more" href="{ctx.url('/about-us/facilities-and-features/outdoor-complex/')}">Outdoor Complex {icon('arrow')}</a></div>
<div class="wp-block-column fac-card"><figure class="wp-block-image"><img src="{ctx.img('pickleball_men')}" alt="Pickleball players" loading="lazy" width="1600" height="1067"></figure><h3>Pickleball and badminton</h3><p>{e(c['pickleball_badminton'])}.</p><a class="more" href="{ctx.url('/pickleball/')}">Pickleball {icon('arrow')}</a> <a class="more" href="{ctx.url('/badminton/')}">Badminton {icon('arrow')}</a></div>
</div>
<details class="wp-block-details feat-details"><summary>Amenities</summary><ul class="feat-list">{feats}</ul></details>
</div>
</section>

<section class="section award wp-block-group" aria-label="Award">
<div class="wrap award__inner"><img src="{ctx.img('facility_award')}" alt="" width="200" height="150" loading="lazy"><div><p class="eyebrow">Recognition</p><h2>{e(f['award'])}</h2><p>The USTA recognises PRC as an outstanding tennis facility. {e(f['sustainability'])}.</p></div></div>
</section>

{news_list(ctx)}

<section class="section visit wp-block-group" aria-labelledby="visit-h">
<div class="wrap wp-block-columns visit__grid">
<div class="wp-block-column"><h2 id="visit-h">Visit</h2>
<dl class="facts"><dt>Address</dt><dd>{e(ctx.address_line)}<br><span class="muted">{e(f['address']['note'])}</span></dd>
<dt>Phone</dt><dd><a href="{ctx.phone_href}">{e(ctx.phone)}</a></dd>
<dt>Email</dt><dd><a href="mailto:{ctx.email}">{e(ctx.email)}</a></dd></dl>
{hours_table(ctx)}
</div>
<div class="wp-block-column"><div class="map"><iframe title="Map to Princeton Racquet Club" src="{ctx.map_embed_url}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div><p><a class="more" href="{ctx.map_link}" {EXT}>Open in Google Maps {icon('arrow')}</a></p></div>
</div>
</section>
{closing_cta(ctx)}
"""


# ---------------------------------------------------------------- pages

def sub_nav(ctx, page):
    parent = ctx.parent(page)
    kids = ctx.children(page)
    group = None
    heading = ""
    if kids:
        group, heading = kids, page["title"]
    elif parent:
        group, heading = ctx.children(parent), parent["title"]
    if not group:
        return ""
    links = ""
    if parent or kids:
        root = page if kids else parent
        links += f'<li><a href="{ctx.url(root["path"])}"{" aria-current=page" if root["path"] == page["path"] else ""}>Overview</a></li>'
    for p in group:
        cur = ' aria-current="page"' if p["path"] == page["path"] else ""
        links += f'<li><a href="{ctx.url(p["path"])}"{cur}>{e(p["title"])}</a></li>'
    return f'<nav class="subnav" aria-label="In this section"><h2>{e(heading)}</h2><ul>{links}</ul></nav>'


def season_switch(ctx, page):
    for aud, items in ctx.schedules.items():
        if any(p == page["path"] for _, p in items):
            lis = "".join(
                f'<li><a href="{ctx.url(p)}"{" aria-current=page" if p == page["path"] else ""}>{s}</a></li>' for s, p in items
            )
            return f'<nav class="season-switch" aria-label="Season"><span>{aud.capitalize()}</span><ul>{lis}</ul></nav>'
    return ""


def aside(ctx, page):
    return f"""<aside class="page-aside">{sub_nav(ctx, page)}
<div class="card aside-card"><h2>Quick actions</h2><div class="wp-block-buttons">{btn(ctx.book_url, 'Book a court', ext=True)}{btn(ctx.register_url, 'Register', 'is-style-outline', ext=True)}</div>
<p><a href="{ctx.phone_href}">{e(ctx.phone)}</a></p>{status_chip(ctx, 'status--small')}</div></aside>"""


def page_head(ctx, page, sub=""):
    return f'<header class="page-head"><div class="wrap">{crumbs(ctx, page)}<h1 class="wp-block-post-title">{e(page["title"])}</h1>{sub}</div></header>'


def feature_img(ctx, page):
    if not page.get("featured_image") or page.get("synthetic"):
        return ""
    stem = page["featured_image"].rsplit("/", 1)[-1].rsplit(".", 1)[0]
    if stem in page["content"] or "<img" in page["content"][:900]:
        return ""
    return f'<figure class="feature wp-block-image"><img src="{ctx.media(page["featured_image"])}" alt="" loading="lazy"></figure>'


def page(ctx, page):
    return f"""<article class="page wp-block-group">
{page_head(ctx, page)}
<div class="wrap page-grid">
<div class="page-main">{season_switch(ctx, page)}{feature_img(ctx, page)}<div class="entry-content wp-block-post-content">{ctx.content(page)}</div></div>
{aside(ctx, page)}
</div>
</article>
{closing_cta(ctx)}"""


def page_membership(ctx, page):
    f = ctx.facts
    tiles = f'<li class="plan plan--free"><span class="plan__n">Member</span><strong>Free</strong><span>Automatic with a CourtReserve account</span></li>' + "".join(
        f'<li class="plan"><span class="plan__n">Premier {e(p["label"])}</span><strong>{e(p["price"])}</strong><span>per year, tax included</span></li>' for p in f["membership"]["premier"]
    )
    return f"""<article class="page wp-block-group">
{page_head(ctx, page)}
<div class="wrap"><ul class="plans">{tiles}</ul></div>
<div class="wrap page-grid">
<div class="page-main"><div class="entry-content wp-block-post-content">{ctx.content(page)}</div></div>
{aside(ctx, page)}
</div>
</article>
{closing_cta(ctx)}"""


def page_visit(ctx, page):
    f = ctx.facts
    return f"""<article class="page wp-block-group">
{page_head(ctx, page, status_chip(ctx, 'status--hero'))}
<div class="wrap page-grid">
<div class="page-main">
<div class="map map--tall"><iframe title="Map to Princeton Racquet Club" src="{ctx.map_embed_url}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>
<div class="entry-content wp-block-post-content">{ctx.content(page)}</div></div>
{aside(ctx, page)}
</div>
</article>
{closing_cta(ctx)}"""


# ---------------------------------------------------------------- posts

def cat_names(ctx, post):
    names = {c["slug"]: c["name"] for c in ctx.site["categories"]}
    return [(s, names.get(s, s.title())) for s in post["categories"] if s in names]


def single(ctx, post):
    posts = ctx.posts
    i = next((k for k, p in enumerate(posts) if p["slug"] == post["slug"]), None)
    newer = posts[i - 1] if i and i > 0 else None
    older = posts[i + 1] if i is not None and i + 1 < len(posts) else None
    cats = "".join(f'<a class="chip" href="{ctx.url("/category/" + s + "/")}">{e(n)}</a>' for s, n in cat_names(ctx, post) if s in [c["slug"] for c in ctx.categories])
    pn = ""
    if older:
        pn += f'<a class="pn pn--prev" href="{ctx.url(older["path"])}"><span>Older</span>{e(older["title"])}</a>'
    if newer:
        pn += f'<a class="pn pn--next" href="{ctx.url(newer["path"])}"><span>Newer</span>{e(newer["title"])}</a>'
    more = "".join(f'<li><time>{fmt_date(p["date"], "short")}</time><a href="{ctx.url(p["path"])}">{e(p["title"])}</a></li>' for p in posts[:5] if p["slug"] != post["slug"])
    img = ""
    if post.get("featured_image") and "<img" not in post["content"][:900]:
        img = f'<figure class="feature wp-block-image"><img src="{ctx.media(post["featured_image"])}" alt="" loading="lazy"></figure>'
    return f"""<article class="post wp-block-group">
<header class="page-head"><div class="wrap"><nav class="breadcrumbs" aria-label="Breadcrumb"><ol><li><a href="{ctx.url('/')}">Home</a></li><li><a href="{ctx.url('/news/')}">News</a></li></ol></nav>
<h1 class="wp-block-post-title">{e(post['title'])}</h1>
<p class="post-meta"><time class="wp-block-post-date" datetime="{post['date'][:10]}">{fmt_date(post['date'])}</time> {cats}</p></div></header>
<div class="wrap page-grid">
<div class="page-main">{img}<div class="entry-content wp-block-post-content">{ctx.content(post)}</div>
<nav class="post-nav" aria-label="Posts">{pn}</nav></div>
<aside class="page-aside"><div class="card aside-card"><h2>More news</h2><ul class="news-list news-list--aside">{more}</ul><p><a class="more" href="{ctx.url('/news/')}">All news {icon('arrow')}</a></p></div>
<div class="card aside-card"><h2>Quick actions</h2><div class="wp-block-buttons">{btn(ctx.book_url, 'Book a court', ext=True)}{btn(ctx.register_url, 'Register', 'is-style-outline', ext=True)}</div></div></aside>
</div></article>
{closing_cta(ctx)}"""


def archive(ctx, title, posts, intro):
    cur = ctx.current
    chips = f'<a class="chip chip--filter" href="{ctx.url("/news/")}"{" aria-current=page" if cur == "/news/" else ""}>All</a>' + "".join(
        f'<a class="chip chip--filter" href="{ctx.url("/category/" + c["slug"] + "/")}"{" aria-current=page" if cur.startswith("/category/" + c["slug"]) else ""}>{e(c["name"])}</a>'
        for c in ctx.categories
    )
    cards = ""
    fallback = ctx.img("logo")
    for p in posts:
        im = p.get("featured_image")
        pic = f'<img src="{ctx.media(im)}" alt="" loading="lazy">' if im else f'<span class="card-ph"><img src="{fallback}" alt="" loading="lazy"></span>'
        cards += (
            f'<li class="post-card"><a class="post-card__img" href="{ctx.url(p["path"])}" tabindex="-1" aria-hidden="true">{pic}</a>'
            f'<div><time class="wp-block-post-date" datetime="{p["date"][:10]}">{fmt_date(p["date"])}</time>'
            f'<h2 class="wp-block-post-title"><a href="{ctx.url(p["path"])}">{e(p["title"])}</a></h2>'
            f'<p class="wp-block-post-excerpt">{e(p["excerpt"][:150])}</p></div></li>'
        )
    return f"""<section class="archive wp-block-query">
<header class="page-head"><div class="wrap"><nav class="breadcrumbs" aria-label="Breadcrumb"><ol><li><a href="{ctx.url('/')}">Home</a></li><li aria-current="page">{e(title)}</li></ol></nav>
<h1 class="wp-block-post-title">{e(title)}</h1>{f'<p class="lede">{e(intro)}</p>' if intro else ''}
<nav class="chips-row" aria-label="Categories">{chips}</nav></div></header>
<div class="wrap"><ul class="post-grid wp-block-post-template">{cards}</ul></div>
</section>
{closing_cta(ctx)}"""

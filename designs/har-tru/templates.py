"""Har-Tru: warm, local, community club concept for Princeton Racquet Club."""
from html import escape as e
from datetime import datetime

FONTS = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
    '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Caveat:wght@500;600&family=DM+Sans:ital,opsz,wght@0,9..40,400;0,9..40,500;0,9..40,700;1,9..40,400&family=Young+Serif&display=swap">'
)

BTN = "wp-block-button__link wp-element-button"


def head_extra(ctx):
    return FONTS


def fmt_date(iso, style="long"):
    d = datetime.fromisoformat(iso)
    if style == "short":
        return d.strftime("%b %-d")
    return d.strftime("%B %-d, %Y")


def button(href, label, cls="", external=False):
    rel = ' target="_blank" rel="noopener"' if external else ""
    return f'<div class="wp-block-button {cls}"><a class="{BTN}" href="{href}"{rel}>{e(label)}</a></div>'


def book_btn(ctx, label="Book a court", cls=""):
    return button(ctx.book_url, label, cls, True)


def register_btn(ctx, label="Register", cls="is-style-outline"):
    return button(ctx.register_url, label, cls, True)


def hand(text, cls=""):
    return f'<span class="hand {cls}">{e(text)}</span>'


def polaroid(src, alt, caption="", cls="", ratio=""):
    cap = f'<figcaption class="wp-element-caption">{e(caption)}</figcaption>' if caption else ""
    return (
        f'<figure class="wp-block-image polaroid {cls}"><div class="polaroid-photo {ratio}">'
        f'<img src="{src}" alt="{e(alt)}" loading="lazy" decoding="async"></div>{cap}</figure>'
    )


def in_body(path, html):
    """True if the body already shows this image (ignoring -scaled and size suffixes)."""
    stem = path.rsplit("/", 1)[-1].rsplit(".", 1)[0].replace("-scaled", "")
    return stem in html


def body_html(ctx, item):
    """Posts are bare text with blank lines; wrap them into paragraphs."""
    c = ctx.content(item)
    if "<p" not in c:
        parts = []
        for chunk in c.split("\n\n"):
            chunk = chunk.strip()
            if not chunk:
                continue
            if chunk.startswith("<figure") or chunk.startswith("<div") or chunk.startswith("<h"):
                parts.append(chunk)
            else:
                parts.append("<p>" + chunk.replace("\n", "<br>") + "</p>")
        return "\n".join(parts)
    return c


# ------------------------------------------------------------------ header / footer

def header(ctx):
    a = ctx.alert
    items = []
    for i in ctx.nav:
        cur = ' aria-current="page"' if ctx.is_current(i["path"]) and i["path"] != "/" else ""
        if i["children"]:
            sub = "".join(
                f'<li><a href="{ctx.url(c["path"])}"{" aria-current=page" if ctx.current == c["path"] else ""}>{e(c["title"])}</a></li>'
                for c in i["children"]
            )
            items.append(
                f'<li class="has-sub wp-block-navigation-item"><span class="nav-row"><a href="{ctx.url(i["path"])}"{cur}>{e(i["title"])}</a>'
                f'<button class="sub-toggle" type="button" aria-expanded="false" aria-label="Show {e(i["title"])} submenu"><span aria-hidden="true"></span></button></span>'
                f'<ul class="sub">{sub}</ul></li>'
            )
        else:
            items.append(f'<li class="wp-block-navigation-item"><a href="{ctx.url(i["path"])}"{cur}>{e(i["title"])}</a></li>')
    return f"""<div class="alert-bar"><p class="alert-inner"><span class="hand">Pinned</span> <a href="{a['url']}">{e(a['text'])}</a></p></div>
<header class="site-header wp-block-group" id="site-header">
<div class="header-inner">
<a class="brand" href="{ctx.url('/')}" aria-label="{e(ctx.facts['name'])}, home">
<span class="brand-crest"><img src="{ctx.img('logo')}" alt="" width="56" height="56"></span>
<span class="brand-text"><span class="brand-name">Princeton<br>Racquet Club</span><span class="hand brand-sub">and Tennis Network</span></span>
</a>
<button class="menu-toggle" type="button" aria-expanded="false" aria-controls="primary-nav"><span class="bars" aria-hidden="true"></span><span class="menu-label">Menu</span></button>
<nav class="primary-nav wp-block-navigation" id="primary-nav" aria-label="Primary"><ul>{''.join(items)}</ul>
<div class="nav-actions"><a class="nav-phone" href="{ctx.phone_href}">{e(ctx.phone)}</a>
<div class="wp-block-buttons">{book_btn(ctx)}</div></div></nav>
</div>
</header>"""


def footer(ctx):
    cols = []
    for i in ctx.nav:
        kids = i["children"] or []
        links = "".join(f'<li><a href="{ctx.url(c["path"])}">{e(c["title"])}</a></li>' for c in kids) if kids else ""
        head = f'<a href="{ctx.url(i["path"])}">{e(i["title"])}</a>'
        cols.append(f'<li>{head}{"<ul>" + links + "</ul>" if links else ""}</li>')
    hours = "".join(f"<li><span>{e(h['label'])}</span> {e(h['value'])}</li>" for h in ctx.facts["hours"])
    f = ctx.facts
    return f"""<footer class="site-footer wp-block-group">
<div class="footer-top">
<div class="footer-card">
<p class="hand footer-hand">See you on court</p>
<p class="footer-title">Princeton Racquet Club</p>
<p>{e(ctx.address_line)}<br><span class="muted-on-dark">{e(f['address']['note'])}</span></p>
<p><a href="{ctx.phone_href}">{e(ctx.phone)}</a><br><a href="mailto:{ctx.email}">{e(ctx.email)}</a></p>
<div class="wp-block-buttons">{book_btn(ctx, 'Book on CourtReserve')}</div>
</div>
<div class="footer-hours"><h2 class="footer-h">Hours</h2><ul>{hours}</ul>
<p class="small">Indoor season {e(f['seasons']['indoor'])}. Outdoor season {e(f['seasons']['outdoor'])}.</p></div>
<div class="footer-dir"><h2 class="footer-h">Around the club</h2><ul class="dir">{''.join(cols)}</ul></div>
</div>
<div class="footer-people">
<p><strong>Proprietors</strong> {e(' and '.join(f['proprietors']))}</p>
<p><strong>Administration</strong> {e(', '.join(f['staff']['administration']))}</p>
<p><strong>Facilities</strong> {e(', '.join(f['staff']['facilities']))}</p>
</div>
<div class="footer-bottom"><p>&copy; 2026 Princeton Racquet Club</p>
<p><a href="{ctx.book_url}" target="_blank" rel="noopener">CourtReserve</a> &middot; <a href="{ctx.url('/visit/')}">Visit and contact</a> &middot; <a href="{ctx.url('/news/')}">News</a></p></div>
</footer>"""


# ------------------------------------------------------------------ home

def post_note(ctx, p, i=0):
    img = ""
    if p.get("featured_image"):
        img = f'<div class="note-photo"><img src="{ctx.img(p["featured_image"])}" alt="" loading="lazy" decoding="async"></div>'
    cat = ""
    names = {c["slug"]: c["name"] for c in ctx.site["categories"]}
    first = next((c for c in p["categories"] if c in names and c != "uncategorized"), None)
    if first:
        cat = f'<span class="note-cat">{e(names[first])}</span>'
    return f"""<li class="note"><article class="wp-block-group">
<span class="pin" aria-hidden="true"></span>
{img}
<div class="note-body"><p class="note-meta">{cat}<time class="wp-block-post-date" datetime="{p['date'][:10]}">{fmt_date(p['date'])}</time></p>
<h3 class="wp-block-post-title"><a href="{ctx.url(p['path'])}">{e(p['title'])}</a></h3></div>
</article></li>"""


def front_page(ctx):
    f = ctx.facts
    cur = ctx.curated
    stats = "".join(
        f'<li><span class="stat-n">{e(s["value"])}</span><span class="stat-l">{e(s["label"])}</span></li>' for s in cur["stats"]
    )
    # programs
    groups = {"juniors": "Juniors", "adults": "Adults", "multi": "Pickleball and badminton"}
    cards = []
    for p in cur["programs"]:
        cards.append(
            f"""<li class="prog-card" data-audience="{p['audience']}"><a href="{ctx.url(p['path'])}">
<div class="prog-photo"><img src="{ctx.img(p['image'])}" alt="" loading="lazy" decoding="async"></div>
<div class="prog-text"><p class="prog-ages">{e(groups[p['audience']])}, {e(p['ages'])}</p><h3>{e(p['title'])}</h3><p>{e(p['summary'])}</p><span class="more">Read more</span></div></a></li>"""
        )
    tabs = '<div class="filter-tabs" role="group" aria-label="Filter programs"><button type="button" class="is-active" data-filter="all" aria-pressed="true">Everyone</button><button type="button" data-filter="juniors" aria-pressed="false">Juniors</button><button type="button" data-filter="adults" aria-pressed="false">Adults</button><button type="button" data-filter="multi" aria-pressed="false">Pickleball and badminton</button></div>'
    feats = "".join(f"<li><strong>{e(x['title'])}</strong> {e(x['text'])}</li>" for x in cur["facility_features"])
    session = cur["current_session"]
    posts = "".join(post_note(ctx, p, i) for i, p in enumerate(ctx.posts[:6]))
    prem = ", ".join(f"{m['label']} {m['price']}" for m in f["membership"]["premier"])
    hours = "".join(f"<tr><th scope='row'>{e(h['label'])}</th><td>{e(h['value'])}</td></tr>" for h in f["hours"])
    return f"""
<section class="hero wp-block-group alignfull" aria-labelledby="hero-title">
<div class="hero-grid wp-block-columns">
<div class="hero-copy wp-block-column">
{hand('Six Har-Tru courts, one friendly club', 'hero-hand')}
<h1 id="hero-title" class="wp-block-heading">Clay under your feet, neighbours on the next court.</h1>
<p class="hero-lede">Indoor and outdoor tennis, pickleball and badminton in South Brunswick, just off Route 1. Sixteen courts, programs for every age, and a front desk that knows your name.</p>
<div class="wp-block-buttons">{book_btn(ctx)}{register_btn(ctx, 'Register for programs')}</div>
<p class="hero-note">Free account for everyone who plays. Premier Membership is optional ({e(prem)} per year).</p>
</div>
<div class="hero-photos wp-block-column" aria-hidden="false">
{polaroid(ctx.img('hero_outdoor_adults'), 'Adults playing on the outdoor courts at Princeton Racquet Club', 'Outdoors, April to October', 'p-main tilt-r', 'r43')}
{polaroid(ctx.img('barn_court_2'), 'Inside the Barn, Court 1', 'The Barn, Court 1', 'p-small p-a tilt-l', 'r43')}
{polaroid(ctx.img('rainbow'), 'Memorial Garden beside the clay courts', 'Memorial Garden', 'p-small p-b tilt-r2', 'r43')}
</div>
</div>
</section>

<section class="scoreboard wp-block-group alignfull" aria-label="The club at a glance">
<ul class="stats">{stats}</ul>
</section>

<section class="seasons wp-block-group alignwide" aria-labelledby="seasons-title">
<div class="section-head">{hand('Two seasons under one roof', 'tag')}<h2 id="seasons-title" class="wp-block-heading">Indoor in winter. Clay in summer.</h2>
<p>The same friendly club all year. Indoor courts run {e(f['seasons']['indoor'])}; the outdoor complex runs {e(f['seasons']['outdoor'])}.</p></div>
<div class="season-cols wp-block-columns">
<article class="season-card season-in wp-block-column">
<div class="season-photo"><img src="{ctx.img('hero_indoor_wide')}" alt="Indoor courts at Princeton Racquet Club" loading="lazy" decoding="async"></div>
<div class="season-text"><p class="season-when">{e(f['seasons']['indoor'])}</p><h3>Indoor complex</h3>
<p>Six cushioned DecoTurf hard courts. Play weekly on contract court time, grab open time, or join one of the many programs run each week.</p>
<p><a class="arrow-link" href="{ctx.url('/about-us/facilities-and-features/indoor-complex/')}">Indoor courts and rates</a></p></div>
</article>
<article class="season-card season-out wp-block-column">
<div class="season-photo"><img src="{ctx.img('clay_courts')}" alt="Har-Tru clay courts" loading="lazy" decoding="async"></div>
<div class="season-text"><p class="season-when">{e(f['seasons']['outdoor'])}</p><h3>Outdoor complex</h3>
<p>Six Har-Tru clay courts and four hard courts, open daily from 6:30 am to dusk. Clay is $20 an hour for Premier Members and $22 for Members.</p>
<p><a class="arrow-link" href="{ctx.url('/about-us/facilities-and-features/outdoor-complex/')}">Outdoor courts and rates</a></p></div>
</article>
</div>
</section>

<section class="why-clay wp-block-group alignfull" aria-labelledby="clay-title">
<div class="why-inner">
<div class="why-text">{hand('Why Har-Tru?', 'tag on-dark')}<h2 id="clay-title" class="wp-block-heading">Why clay courts?</h2>
<ul class="clay-list">
<li>Softer on hip, knee and ankle</li><li>Reduce risk of injury</li><li>Cooler temperatures</li><li>Slower ball for more enjoyment</li><li>Surface dries quickly after rain</li><li>Easier on eyes, clothing and equipment</li></ul>
<div class="wp-block-buttons">{book_btn(ctx, 'Book a clay court', 'is-style-cream')}</div></div>
<div class="why-photo">{polaroid(ctx.img('outdoor_fall'), 'Clay courts in the fall at Princeton Racquet Club', 'Six clay courts, open April to October', 'tilt-l', 'r43')}</div>
</div>
</section>

<section class="places wp-block-group alignwide" aria-labelledby="places-title">
<div class="section-head">{hand('Little corners we love', 'tag')}<h2 id="places-title" class="wp-block-heading">A club with a bit of history</h2></div>
<div class="places-grid wp-block-columns">
<article class="wp-block-column place">{polaroid(ctx.img('barn_court'), 'Court 1, the Barn', 'Court 1', 'tilt-l', 'r43')}
<h3>The Barn</h3><p>Court 1, fondly known as "the barn", is one of the oldest indoor courts in the area. A private court, lined for two pickleball or badminton courts, with its own locker rooms.</p></article>
<article class="wp-block-column place">{polaroid(ctx.img('ten_and_under'), 'Children learning on Court 2', 'Court 2', 'tilt-r', 'r43')}
<h3>Court 2, the old chapel</h3><p>Court 2 was formerly a chapel for the 7th Day Adventist. Today it is a private court and a favorite for group lessons and the 10 and under program.</p></article>
<article class="wp-block-column place">{polaroid(ctx.img('rainbow'), 'The Memorial Garden', 'Memorial Garden', 'tilt-l2', 'r43')}
<h3>The Memorial Garden</h3><p>A quiet garden next to the clay courts. Sit a while and pay tribute to the players who have a tree planted in their memory.</p></article>
</div>
</section>

<section class="programs wp-block-group alignwide" aria-labelledby="programs-title">
<div class="section-head">{hand('Something for every age', 'tag')}<h2 id="programs-title" class="wp-block-heading">Programs, lessons and leagues</h2>
<p>Taught by the Tennis Network professionals, the official program of the club.</p></div>
{tabs}
<ul class="prog-grid" id="prog-grid">{''.join(cards)}</ul>
</section>

<section class="session wp-block-group alignwide" aria-labelledby="session-title">
<div class="session-card">
<span class="tape" aria-hidden="true"></span>
{hand('Now open', 'tag')}
<h2 id="session-title" class="wp-block-heading">{e(session['name'])}</h2>
<p class="session-dates">{e(session['dates'])}</p>
<p>Priority registration is open for juniors and adults. Pick your day and time on CourtReserve.</p>
<div class="wp-block-buttons">{register_btn(ctx, 'Register on CourtReserve', '')}
{button(ctx.url(session['juniors_path']), 'Junior schedule', 'is-style-outline')}
{button(ctx.url(session['adults_path']), 'Adult schedule', 'is-style-outline')}</div>
</div>
</section>

<section class="racquets wp-block-group alignfull" aria-labelledby="pb-title">
<div class="racquets-inner wp-block-cover">
<img class="wp-block-cover__image-background" src="{ctx.img('pickleball_men')}" alt="" loading="lazy" decoding="async">
<span class="wp-block-cover__background"></span>
<div class="wp-block-cover__inner-container">
{hand('More ways to play', 'tag on-dark')}
<h2 id="pb-title" class="wp-block-heading">Pickleball and badminton, indoors</h2>
<p>Courts 1 (the Barn) and 2 are each lined for two pickleball or badminton courts. Join supervised play, open play, or rent a court. Badminton has coaching with Coach Kul.</p>
<p class="small">Pickleball: supervised play $18 (Premier) and $21 (Member). Open play $10 and $13.</p>
<div class="wp-block-buttons">{button(ctx.url('/pickleball/'), 'Pickleball', 'is-style-cream')}{button(ctx.url('/badminton/'), 'Badminton', 'is-style-ghost')}</div>
</div></div>
</section>

<section class="noticeboard wp-block-group alignfull" aria-labelledby="news-title">
<div class="board-inner">
<div class="section-head">{hand('Pinned up at the front desk', 'tag')}<h2 id="news-title" class="wp-block-heading">The noticeboard</h2>
<p>Schedules, congratulations, holiday greetings and results from around the club.</p></div>
<ul class="notes wp-block-post-template">{posts}</ul>
<p class="board-more"><a class="arrow-link" href="{ctx.url('/news/')}">See everything on the board</a></p>
</div>
</section>

<section class="award wp-block-group alignwide" aria-labelledby="award-title">
<div class="award-grid wp-block-columns">
<div class="wp-block-column award-photo">{polaroid(ctx.img('facility_award'), 'Andy Andrews, VP USTA, presents the USTA Outstanding Facility Award to the Princeton Racquet Club', 'Presenting the award to PRC', 'tilt-r', 'r43')}</div>
<div class="wp-block-column award-text">{hand('We are proud of this one', 'tag')}<h2 id="award-title" class="wp-block-heading">{e(f['award'])}</h2>
<p>Andy Andrews, VP of the USTA, presented the award to the Princeton Racquet Club. {e(f['sustainability'])}, because we like looking after the place.</p>
<p><a class="arrow-link" href="{ctx.url('/about-us/facilities-and-features/')}">Facilities and features</a></p></div>
</div>
<ul class="features">{feats}</ul>
</section>

<section class="people wp-block-group alignwide" aria-labelledby="people-title">
<div class="section-head">{hand('The folks behind the desk', 'tag')}<h2 id="people-title" class="wp-block-heading">Who looks after the club</h2></div>
<div class="people-grid wp-block-columns">
<div class="wp-block-column person"><p class="role">Proprietors</p><p class="name">{e(f['proprietors'][0])}</p><p class="name">{e(f['proprietors'][1])}</p><p class="cred">USPTA/PTR</p></div>
<div class="wp-block-column person"><p class="role">Administration</p><p class="name">{e(', '.join(f['staff']['administration']))}</p></div>
<div class="wp-block-column person"><p class="role">Facilities</p><p class="name">{e(', '.join(f['staff']['facilities']))}</p></div>
<div class="wp-block-column person"><p class="role">Stringing and badminton</p><p class="name">{e(f['staff']['stringer'])}, stringer</p><p class="name">{e(f['staff']['badminton_coach'])}, badminton</p></div>
</div>
</section>

<section class="visit wp-block-group alignwide" aria-labelledby="visit-title">
<div class="visit-grid wp-block-columns">
<div class="wp-block-column visit-text">{hand('Come and say hello', 'tag')}<h2 id="visit-title" class="wp-block-heading">Find us</h2>
<p class="visit-addr">{e(ctx.address_line)}<br>{e(f['address']['note'])}</p>
<p><a href="{ctx.phone_href}">{e(ctx.phone)}</a><br><a href="mailto:{ctx.email}">{e(ctx.email)}</a></p>
<figure class="wp-block-table is-style-stripes"><table><tbody>{hours}</tbody></table></figure>
<div class="wp-block-buttons">{book_btn(ctx)}{button(ctx.url('/visit/'), 'Visit and contact', 'is-style-outline')}</div></div>
<div class="wp-block-column visit-map"><iframe title="Map showing Princeton Racquet Club" src="{ctx.map_embed_url}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>
<p><a href="{ctx.map_link}" target="_blank" rel="noopener">Open in Google Maps</a></p></div>
</div>
</section>
"""


# ------------------------------------------------------------------ pages

def crumbs(ctx, page):
    items = "".join(f'<li><a href="{u}">{e(t)}</a></li>' for t, u in ctx.breadcrumbs(page))
    return f'<nav class="breadcrumbs" aria-label="Breadcrumb"><ol>{items}<li aria-current="page">{e(page["title"])}</li></ol></nav>'


def season_tabs(ctx, page):
    for group, rows in ctx.schedules.items():
        for label, path in rows:
            if path == page["path"]:
                tabs = "".join(
                    f'<li><a href="{ctx.url(p)}"{" aria-current=page class=is-active" if p == page["path"] else ""}>{e(l)}</a></li>'
                    for l, p in rows
                )
                who = "Junior" if group == "juniors" else "Adult"
                return f'<nav class="season-tabs" aria-label="{who} sessions"><span class="hand">{who} sessions</span><ul>{tabs}</ul></nav>'
    return ""


def subnav(ctx, page):
    kids = ctx.children(page)
    par = ctx.parent(page)
    sibs = [s for s in ctx.children(par)] if par else []
    items, title = (kids, "In this section") if kids else (sibs, f"More from {par['title']}" if par else "")
    if not items:
        return ""
    lis = "".join(
        f'<li><a href="{ctx.url(c["path"])}"{" aria-current=page" if c["path"] == page["path"] else ""}>{e(c["title"])}</a></li>' for c in items
    )
    back = f'<p class="back"><a href="{ctx.url(par["path"])}">Back to {e(par["title"])}</a></p>' if par and kids == [] else ""
    return f'<nav class="subnav" aria-label="{e(title)}"><h2 class="subnav-h">{e(title)}</h2><ul>{lis}</ul>{back}</nav>'


def closing_cta(ctx):
    return f"""<section class="closing-cta wp-block-group alignwide"><div class="cta-card">
{hand('Questions? Just ask.', 'tag')}
<h2 class="wp-block-heading">Give the front desk a call</h2>
<p><a class="big-phone" href="{ctx.phone_href}">{e(ctx.phone)}</a></p>
<div class="wp-block-buttons">{book_btn(ctx)}{register_btn(ctx, 'Register')}</div></div></section>"""


def page_shell(ctx, page, extra_after=""):
    feat = ""
    fi = page.get("featured_image")
    if fi and not in_body(fi, page["content"]):
        feat = f'<div class="page-photo">{polaroid(ctx.img(fi), "", "", "tilt-r", "r43")}</div>'
    sub = subnav(ctx, page)
    return f"""
<header class="page-hero wp-block-group alignfull"><div class="page-hero-inner">
{crumbs(ctx, page)}
<h1 class="wp-block-post-title">{e(page['title'])}</h1>
</div>{feat}</header>
<div class="page-layout wp-block-group alignwide{' has-sub' if sub else ''}">
<article class="page-article">
{season_tabs(ctx, page)}
<div class="entry-content wp-block-post-content">
{ctx.content(page)}
</div>
{extra_after}
</article>
{('<aside class="page-aside">' + sub + '</aside>') if sub else ''}
</div>
{closing_cta(ctx)}
"""


def page(ctx, page):
    return page_shell(ctx, page)


def page_membership(ctx, page):
    f = ctx.facts
    cards = "".join(
        f'<li class="member-card"><span class="hand">{e(m["label"])}</span><span class="price">{e(m["price"])}</span><span class="per">per year</span></li>'
        for m in f["membership"]["premier"]
    )
    extra = ""
    out = page_shell(ctx, page)
    block = f'<section class="member-cards alignwide"><p class="member-lede">Premier Membership, per year (tax included)</p><ul>{cards}</ul></section>'
    return out.replace('<div class="page-layout', block + '<div class="page-layout', 1)


def page_visit(ctx, page):
    extra = f"""<div class="visit-map-inline"><iframe title="Map showing Princeton Racquet Club" src="{ctx.map_embed_url}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>
<p><a href="{ctx.map_link}" target="_blank" rel="noopener">Open in Google Maps</a></p></div>"""
    return page_shell(ctx, page, extra)


# ------------------------------------------------------------------ posts

def single(ctx, post):
    names = {c["slug"]: c["name"] for c in ctx.site["categories"]}
    cats = "".join(
        f'<li><a href="{ctx.url("/category/" + c + "/")}">{e(names[c])}</a></li>'
        for c in post["categories"]
        if c in names and c in [x["slug"] for x in ctx.categories]
    )
    posts = ctx.posts
    idx = next((i for i, p in enumerate(posts) if p["slug"] == post["slug"] and p["path"] == post["path"]), None)
    nav = ""
    if idx is not None:
        newer = posts[idx - 1] if idx > 0 else None
        older = posts[idx + 1] if idx + 1 < len(posts) else None
        n = f'<a class="pn pn-newer" href="{ctx.url(newer["path"])}"><span class="hand">Newer</span>{e(newer["title"])}</a>' if newer else "<span></span>"
        o = f'<a class="pn pn-older" href="{ctx.url(older["path"])}"><span class="hand">Older</span>{e(older["title"])}</a>' if older else "<span></span>"
        nav = f'<nav class="post-nav" aria-label="More news">{n}{o}</nav>'
    more = "".join(post_note(ctx, p) for p in posts[:3] if p["path"] != post["path"])[:100000]
    feat = ""
    body = body_html(ctx, post)
    if post.get("featured_image") and not in_body(post["featured_image"], body):
        feat = f'<div class="post-photo">{polaroid(ctx.img(post["featured_image"]), "", "", "tilt-r", "r43")}</div>'
    return f"""
<header class="page-hero post-hero wp-block-group alignfull"><div class="page-hero-inner">
<nav class="breadcrumbs" aria-label="Breadcrumb"><ol><li><a href="{ctx.url('/')}">Home</a></li><li><a href="{ctx.url('/news/')}">News</a></li><li aria-current="page">Post</li></ol></nav>
<p class="post-meta"><time class="wp-block-post-date" datetime="{post['date'][:10]}">{fmt_date(post['date'])}</time></p>
<h1 class="wp-block-post-title">{e(post['title'])}</h1>
{('<ul class="post-cats">' + cats + '</ul>') if cats else ''}
</div>{feat}</header>
<div class="page-layout single-layout wp-block-group alignwide"><article class="page-article">
<div class="entry-content wp-block-post-content">{body}</div>
{nav}
</article></div>
<section class="more-news wp-block-group alignwide"><h2 class="wp-block-heading">More from the noticeboard</h2><ul class="notes wp-block-post-template">{more}</ul></section>
{closing_cta(ctx)}
"""


def archive(ctx, title, posts, intro):
    cur = ctx.current
    pills = [f'<li><a href="{ctx.url("/news/")}"{" aria-current=page" if cur == "/news/" else ""}>All news</a></li>']
    for c in ctx.categories:
        if c["slug"] == "news":
            continue
        pills.append(
            f'<li><a href="{ctx.url("/category/" + c["slug"] + "/")}"{" aria-current=page" if cur == "/category/" + c["slug"] + "/" else ""}>{e(c["name"])}</a></li>'
        )
    notes = "".join(post_note(ctx, p, i) for i, p in enumerate(posts[:60]))
    more = ""
    if len(posts) > 60:
        more = f'<p class="board-more">Showing the 60 most recent posts of {len(posts)}.</p>'
    return f"""
<header class="page-hero wp-block-group alignfull"><div class="page-hero-inner">
<nav class="breadcrumbs" aria-label="Breadcrumb"><ol><li><a href="{ctx.url('/')}">Home</a></li><li aria-current="page">{e(title)}</li></ol></nav>
{hand('Pinned up at the front desk', 'tag')}
<h1 class="wp-block-post-title">{e(title if title != 'News' else 'The Noticeboard')}</h1>
<p>{e(intro or 'Posts filed under ' + title + '.')}</p>
</div></header>
<section class="noticeboard archive-board wp-block-group alignfull"><div class="board-inner">
<nav class="cat-pills" aria-label="News categories"><ul>{''.join(pills)}</ul></nav>
<div class="wp-block-query"><ul class="notes wp-block-post-template">{notes}</ul></div>{more}
</div></section>
{closing_cta(ctx)}
"""

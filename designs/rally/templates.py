"""Rally: sporty, energetic, athletic-brand concept for Princeton Racquet Club."""
from html import escape as e
from datetime import datetime

EXT = 'target="_blank" rel="noopener"'

COURT_SVG = (
    '<svg class="court-lines" viewBox="0 0 360 170" fill="none" stroke="currentColor" stroke-width="2" '
    'aria-hidden="true" focusable="false" preserveAspectRatio="xMidYMid meet">'
    '<rect x="6" y="6" width="348" height="158"/><line x1="6" y1="28" x2="354" y2="28"/>'
    '<line x1="6" y1="142" x2="354" y2="142"/><line x1="180" y1="6" x2="180" y2="164" stroke-width="3"/>'
    '<line x1="96" y1="28" x2="96" y2="142"/><line x1="264" y1="28" x2="264" y2="142"/>'
    '<line x1="96" y1="85" x2="264" y2="85"/></svg>'
)

BALL_SVG = (
    '<svg class="ball" viewBox="0 0 100 100" aria-hidden="true" focusable="false">'
    '<circle cx="50" cy="50" r="46" fill="currentColor"/>'
    '<path d="M8 36c24 4 40 20 40 44M92 64C68 60 52 44 52 20" fill="none" stroke="#fff" stroke-width="4" opacity=".7"/></svg>'
)


def fmt(iso, style="long"):
    d = datetime.fromisoformat(iso)
    return d.strftime("%B %-d, %Y") if style == "long" else d.strftime(style)


def head_extra(ctx):
    return (
        '<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700;800'
        '&family=Inter:wght@400;500;600;700&display=swap">'
        f'<meta name="theme-color" content="#0a1f44">'
    )


def btn(href, label, cls="", ext=False):
    return (
        f'<div class="wp-block-button {cls}"><a class="wp-block-button__link wp-element-button" href="{href}"'
        f'{" " + EXT if ext else ""}>{label}</a></div>'
    )


def buttons(ctx, book="Book a court", register="Register", extra=""):
    return (
        '<div class="wp-block-buttons">'
        + btn(ctx.book_url, e(book), "is-style-optic", True)
        + btn(ctx.register_url, e(register), "is-style-outline-light", True)
        + extra
        + "</div>"
    )


def cat_names(ctx):
    return {c["slug"]: c["name"] for c in ctx.site["categories"]}


RESULT_CATS = ["usta", "leagues", "tournaments", "juniors", "adult", "pickleball", "events", "news", "social"]


def primary_cat(ctx, p):
    names = cat_names(ctx)
    for s in RESULT_CATS:
        if s in p["categories"]:
            return names.get(s, s.title())
    return "News"


def post_img(ctx, p, cls=""):
    if p.get("featured_image"):
        return f'<img src="{ctx.media(p["featured_image"])}" alt="" loading="lazy" decoding="async">'
    return f'<span class="fallback-art">{COURT_SVG}</span>'


def post_card(ctx, p, big=False):
    d = datetime.fromisoformat(p["date"])
    cat = primary_cat(ctx, p)
    return f"""<li class="wp-block-post result-card{' is-big' if big else ''}">
<a class="result-link" href="{ctx.url(p['path'])}">
<span class="wp-block-post-featured-image result-media">{post_img(ctx, p)}<span class="result-date" aria-hidden="true"><b>{d.strftime('%-d')}</b>{d.strftime('%b')}</span></span>
<span class="result-body"><span class="chip">{e(cat)}</span>
<span class="wp-block-post-title result-title">{e(p['title'])}</span>
<span class="screen-reader-text">{fmt(p['date'])}</span>
<span class="wp-block-post-excerpt__excerpt result-excerpt">{e(p['excerpt'])[:150]}</span>
<span class="more">Full story <span aria-hidden="true">&rarr;</span></span></span></a></li>"""


# ------------------------------------------------------------------ header / footer

def ticker_items(ctx):
    a = ctx.alert
    cs = ctx.curated["current_session"]
    h = ctx.facts["hours"][0]
    items = [
        f'<a href="{a["url"]}">{e(a["text"])}</a>',
        f'<span>{e(cs["name"])}: {e(cs["dates"])}</span>',
        f'<span>{e(h["label"])} {e(h["value"])}</span>',
        f'<span>{e(ctx.facts["award"])}</span>',
        f'<a href="{ctx.register_url}" {EXT}>Register on CourtReserve</a>',
    ]
    return items


def header(ctx):
    items = ticker_items(ctx)
    sep = '<span class="tick-sep" aria-hidden="true">&#9679;</span>'
    group = sep.join(f"<span class='tick'>{i}</span>" for i in items) + sep
    ticker = f"""<div class="ticker" role="region" aria-label="Club alerts">
<div class="ticker-viewport"><div class="ticker-track"><div class="ticker-group">{group}</div><div class="ticker-group" aria-hidden="true">{group.replace('<a ', '<a tabindex="-1" ')}</div></div></div>
<button class="ticker-toggle" type="button" aria-pressed="false" aria-label="Pause alerts"><span aria-hidden="true" class="ico-pause"></span></button></div>"""
    nav = []
    for i, it in enumerate(ctx.nav):
        cur = ' aria-current="page"' if ctx.is_current(it["path"]) and it["path"] != "/" else ""
        if it["children"]:
            kids = "".join(
                f'<li class="wp-block-navigation-item"><a class="wp-block-navigation-item__content" href="{ctx.url(c["path"])}">{e(c["title"])}</a></li>'
                for c in it["children"]
            )
            nav.append(
                f'<li class="wp-block-navigation-item has-child"><a class="wp-block-navigation-item__content" href="{ctx.url(it["path"])}"{cur}>{e(it["title"])}</a>'
                f'<button class="sub-toggle" type="button" aria-expanded="false" aria-label="Show {e(it["title"])} submenu"><span aria-hidden="true"></span></button>'
                f'<ul class="wp-block-navigation__submenu-container">{kids}</ul></li>'
            )
        else:
            nav.append(f'<li class="wp-block-navigation-item"><a class="wp-block-navigation-item__content" href="{ctx.url(it["path"])}"{cur}>{e(it["title"])}</a></li>')
    return f"""{ticker}
<header class="site-header wp-block-group" id="top">
<div class="wrap header-inner">
<a class="brand" href="{ctx.url('/')}" aria-label="{e(ctx.facts['name'])}, home"><img src="{ctx.img('logo')}" alt="" width="56" height="56"><span class="brand-text"><b>Princeton</b><b>Racquet Club</b><i>{e(ctx.facts['tagline'])}</i></span></a>
<button class="menu-toggle" type="button" aria-expanded="false" aria-controls="primary-nav"><span class="bars" aria-hidden="true"></span><span class="menu-label">Menu</span></button>
<nav class="wp-block-navigation primary-nav" id="primary-nav" aria-label="Primary"><ul class="wp-block-navigation__container">{''.join(nav)}</ul>
<div class="nav-cta"><a class="nav-phone" href="{ctx.phone_href}">{e(ctx.phone)}</a><div class="wp-block-button is-style-optic"><a class="wp-block-button__link wp-element-button" href="{ctx.book_url}" {EXT}>Book a court</a></div></div></nav>
</div></header>"""


def footer(ctx):
    f = ctx.facts
    cols = []
    for it in ctx.nav:
        kids = "".join(f'<li><a href="{ctx.url(c["path"])}">{e(c["title"])}</a></li>' for c in it["children"][1:] if it["children"]) if it["children"] else ""
        cols.append(f'<li><a class="foot-top" href="{ctx.url(it["path"])}">{e(it["title"])}</a>{"<ul>" + kids + "</ul>" if kids else ""}</li>')
    hours = "".join(f"<li><span>{e(h['label'])}</span><b>{e(h['value'])}</b></li>" for h in f["hours"])
    return f"""<footer class="site-footer wp-block-group">
<div class="foot-cta"><div class="wrap"><h2>Ready to play?</h2>{buttons(ctx)}</div></div>
<div class="wrap foot-grid">
<div class="foot-brand"><a class="brand brand-on-dark" href="{ctx.url('/')}"><img src="{ctx.img('logo')}" alt="" width="64" height="64" loading="lazy"><span class="brand-text"><b>Princeton</b><b>Racquet Club</b></span></a>
<p>{e(ctx.address_line)}<br>{e(f['address']['note'])}</p>
<p><a href="{ctx.phone_href}">{e(ctx.phone)}</a><br><a href="mailto:{f['email']}">{e(f['email'])}</a></p>
<p><a href="{ctx.book_url}" {EXT}>CourtReserve portal</a></p></div>
<nav aria-label="Site directory" class="foot-nav"><ul>{''.join(cols)}</ul></nav>
<div class="foot-hours"><h2 class="foot-h">Hours</h2><ul>{hours}</ul><p class="small">Indoor season {e(f['seasons']['indoor'])}. Outdoor season {e(f['seasons']['outdoor'])}.</p>
<h2 class="foot-h">Proprietors</h2><p>{e(' and '.join(f['proprietors']))}</p></div>
</div>
<div class="wrap foot-legal"><span>&copy; 2026 Princeton Racquet Club</span><a href="#top">Back to top</a></div>
</footer>"""


# ------------------------------------------------------------------ home

def front_page(ctx):
    c = ctx.curated
    f = ctx.facts
    stats = "".join(
        f'<li class="stat"><span class="stat-num">{e(s["value"])}</span><span class="stat-label">{e(s["label"])}</span></li>'
        for s in c["stats"]
    )
    quick = f"""<ul class="quick">
<li><a href="{ctx.book_url}" {EXT}><b>Book</b><span>Reserve a court</span></a></li>
<li><a href="{ctx.register_url}" {EXT}><b>Register</b><span>Clinics and lessons</span></a></li>
<li><a href="{ctx.phone_href}"><b>Call</b><span>{e(ctx.phone)}</span></a></li>
<li><a href="{ctx.map_link}" {EXT}><b>Directions</b><span>Raymond Road, Princeton</span></a></li></ul>"""
    hero = f"""<section class="hero wp-block-cover alignfull" aria-labelledby="hero-title">
<div class="hero-clip"><img class="wp-block-cover__image-background" src="{ctx.img('hero_indoor_wide')}" alt="" fetchpriority="high" decoding="async">
<span class="wp-block-cover__background has-background-dim" aria-hidden="true"></span>
<span class="hero-lines" aria-hidden="true">{COURT_SVG}</span>
<div class="wp-block-cover__inner-container wrap">
<p class="eyebrow">Princeton, NJ &middot; Tennis, pickleball, badminton</p>
<h1 id="hero-title" class="wp-block-heading">Game on,<br><em>all year.</em></h1>
<p class="hero-sub">{e(c['stats'][0]['value'])} courts. Indoor DecoTurf, outdoor Har-Tru clay and hard courts. Junior and adult programs with Tennis Network professionals.</p>
{buttons(ctx)}
</div></div><span class="hero-stripe" aria-hidden="true"></span></section>"""
    stats_sec = f"""<section class="band band-navy stats-band wp-block-group alignfull" aria-label="The courts">
<div class="wrap"><ul class="stats">{stats}</ul>{quick}</div></section>"""

    chips = '<div class="filters" role="group" aria-label="Filter programs" hidden>' + "".join(
        f'<button type="button" class="filter{" is-active" if k == "all" else ""}" data-filter="{k}" aria-pressed="{"true" if k == "all" else "false"}">{lab}</button>'
        for k, lab in [("all", "All"), ("juniors", "Juniors"), ("adults", "Adults"), ("multi", "Pickleball and badminton")]
    ) + "</div>"
    cards = "".join(
        f"""<li class="program wp-block-group" data-aud="{p['audience']}"><a href="{ctx.url(p['path'])}">
<span class="program-media"><img src="{ctx.media(p['image'])}" alt="" loading="lazy" decoding="async"><span class="chip chip-optic">{e(('Ages ' if p['audience']=='juniors' and p['ages'][0].isdigit() else '') + p['ages'])}</span></span>
<span class="program-body"><span class="program-n" aria-hidden="true">{i+1:02d}</span><h3 class="wp-block-heading">{e(p['title'])}</h3><span class="program-text">{e(p['summary'])}</span><span class="more">View program <span aria-hidden="true">&rarr;</span></span></span></a></li>"""
        for i, p in enumerate(c["programs"])
    )
    programs = f"""<section class="band wp-block-group alignfull" id="programs" aria-labelledby="programs-h"><div class="wrap">
<div class="sec-head"><p class="eyebrow eyebrow-dark">Train</p><h2 id="programs-h" class="wp-block-heading">Pick your program</h2></div>
{chips}<ul class="programs">{cards}</ul></div></section>"""

    feats = "".join(f"<li><b>{e(x['title'])}</b><span>{e(x['text'])}</span></li>" for x in c["facility_features"][:6])
    fac = f"""<section class="band band-mist wp-block-group alignfull" aria-labelledby="fac-h"><div class="wrap">
<div class="sec-head"><p class="eyebrow eyebrow-dark">Facilities</p><h2 id="fac-h" class="wp-block-heading">Indoors when it rains. Outdoors when it shines.</h2></div>
<div class="wp-block-columns fac-cols">
<div class="wp-block-column fac-card fac-in"><figure class="wp-block-image"><img src="{ctx.img('hero_indoor_hall')}" alt="Indoor courts at Princeton Racquet Club" loading="lazy"></figure>
<div class="fac-copy"><span class="fac-num">6</span><h3 class="wp-block-heading">Indoor complex</h3><p>{e(f['courts']['indoor']['surface'])} courts, open {e(f['seasons']['indoor'])}. Weekdays {e(f['hours'][0]['value'])}.</p><a class="more" href="{ctx.url('/about-us/facilities-and-features/indoor-complex/')}">Indoor rates and contracts <span aria-hidden="true">&rarr;</span></a></div></div>
<div class="wp-block-column fac-card fac-out"><figure class="wp-block-image"><img src="{ctx.img('clay_courts')}" alt="Har-Tru clay courts" loading="lazy"></figure>
<div class="fac-copy"><span class="fac-num">10</span><h3 class="wp-block-heading">Outdoor complex</h3><p>6 {e(f['courts']['outdoor_clay']['surface'])} and 4 {e(f['courts']['outdoor_hard']['surface'])} courts, open {e(f['seasons']['outdoor'])}.</p><a class="more" href="{ctx.url('/about-us/facilities-and-features/outdoor-complex/')}">Outdoor rates <span aria-hidden="true">&rarr;</span></a></div></div></div>
<ul class="feature-list">{feats}</ul></div></section>"""

    cs = c["current_session"]
    session = f"""<section class="session wp-block-group alignfull" aria-labelledby="sess-h"><div class="wrap session-inner">
<div><p class="eyebrow eyebrow-navy">Now enrolling</p><h2 id="sess-h" class="wp-block-heading">{e(cs['name'])}</h2><p class="session-dates">{e(cs['dates'])}</p></div>
<div class="wp-block-buttons"><div class="wp-block-button is-style-navy"><a class="wp-block-button__link wp-element-button" href="{ctx.url(cs['juniors_path'])}">Junior schedule</a></div>
<div class="wp-block-button is-style-navy"><a class="wp-block-button__link wp-element-button" href="{ctx.url(cs['adults_path'])}">Adult schedule</a></div>
<div class="wp-block-button is-style-outline-navy"><a class="wp-block-button__link wp-element-button" href="{ctx.register_url}" {EXT}>Register</a></div></div></div></section>"""

    pb = f"""<section class="band wp-block-group alignfull" aria-labelledby="pb-h"><div class="wrap">
<div class="sec-head"><p class="eyebrow eyebrow-dark">Beyond tennis</p><h2 id="pb-h" class="wp-block-heading">Pickleball and badminton</h2></div>
<div class="wp-block-columns split">
<div class="wp-block-column split-card"><img src="{ctx.img('pickleball_men')}" alt="Pickleball players" loading="lazy"><div><h3 class="wp-block-heading">Pickleball</h3><p>Supervised play, open play and court rentals in the Barn and Court 2.</p><a class="more" href="{ctx.url('/pickleball/')}">Pickleball <span aria-hidden="true">&rarr;</span></a></div></div>
<div class="wp-block-column split-card"><img src="{ctx.img('barn_court')}" alt="The Barn courts" loading="lazy"><div><h3 class="wp-block-heading">Badminton</h3><p>Two private courts lined for badminton, open time, contracts and coaching with Coach Kul.</p><a class="more" href="{ctx.url('/badminton/')}">Badminton <span aria-hidden="true">&rarr;</span></a></div></div></div></div></section>"""

    posts = ctx.posts[:6]
    news = f"""<section class="band band-navy wp-block-group alignfull news-band" aria-labelledby="news-h"><div class="wrap">
<div class="sec-head sec-head-row"><div><p class="eyebrow">Scoreboard</p><h2 id="news-h" class="wp-block-heading">Latest from the club</h2></div><a class="more more-light" href="{ctx.url('/news/')}">All news <span aria-hidden="true">&rarr;</span></a></div>
<div class="wp-block-query"><ul class="wp-block-post-template results">{''.join(post_card(ctx, p) for p in posts)}</ul></div></div></section>"""

    award = f"""<section class="award wp-block-group alignfull" aria-labelledby="award-h"><div class="wrap award-inner">
<figure class="wp-block-image"><img src="{ctx.img('facility_award')}" alt="PRC staff with the USTA facility award" loading="lazy"></figure>
<div><span class="medal" aria-hidden="true">{BALL_SVG}</span><p class="eyebrow eyebrow-dark">Recognised by the USTA</p><h2 id="award-h" class="wp-block-heading">{e(f['award'])}</h2><p>Proudly run by {e(' and '.join(f['proprietors']))}, USPTA/PTR certified directors. Solar powered since 2012.</p></div></div></section>"""

    hours = "".join(f"<li><span>{e(h['label'])}</span><b>{e(h['value'])}</b></li>" for h in f["hours"])
    visit = f"""<section class="band wp-block-group alignfull" aria-labelledby="visit-h"><div class="wrap visit-grid">
<div><p class="eyebrow eyebrow-dark">Visit</p><h2 id="visit-h" class="wp-block-heading">Come hit with us</h2>
<ul class="hours">{hours}</ul>
<p class="contact-lines"><a class="big-link" href="{ctx.phone_href}">{e(ctx.phone)}</a><a href="mailto:{f['email']}">{e(f['email'])}</a><span>{e(ctx.address_line)}</span><span>{e(f['address']['note'])}</span></p>
<div class="wp-block-buttons"><div class="wp-block-button is-style-navy"><a class="wp-block-button__link wp-element-button" href="{ctx.url('/visit/')}">Visit and contact</a></div><div class="wp-block-button is-style-outline-navy"><a class="wp-block-button__link wp-element-button" href="{ctx.map_link}" {EXT}>Directions</a></div></div></div>
<div class="map"><iframe title="Map to Princeton Racquet Club" src="{ctx.map_embed_url}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div></div></section>"""
    return hero + stats_sec + programs + fac + session + pb + news + award + visit


# ------------------------------------------------------------------ pages

def crumbs(ctx, page):
    items = "".join(f'<li><a href="{u}">{e(t)}</a></li>' for t, u in ctx.breadcrumbs(page))
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{items}<li aria-current="page">{e(page["title"])}</li></ol></nav>'


def page_hero(ctx, title, kicker, crumb_html, img=None):
    return f"""<section class="page-hero alignfull wp-block-group"><span class="hero-lines" aria-hidden="true">{COURT_SVG}</span>
<div class="wrap">{crumb_html}<p class="eyebrow">{e(kicker)}</p><h1 class="wp-block-post-title">{title}</h1></div><span class="hero-stripe" aria-hidden="true"></span></section>"""


def season_tabs(ctx, page):
    for key, label in (("juniors", "Junior"), ("adults", "Adult")):
        seasons = ctx.schedules[key]
        paths = [p for _, p in seasons]
        parent_path = "/tennis-network/junior-programs/" if key == "juniors" else "/tennis-network/adult-programs/"
        if page["path"] in paths or page["path"] == parent_path:
            links = "".join(
                f'<li><a href="{ctx.url(p)}"{" aria-current=page" if p == page["path"] else ""}>{s}</a></li>'
                for s, p in seasons
            )
            return f'<nav class="seasons" aria-label="{label} schedule by season"><span class="seasons-label">{label} schedules</span><ul>{links}</ul></nav>'
    return ""


def subnav(ctx, page):
    kids = ctx.children(page)
    par = ctx.parent(page)
    sibs = ctx.children(par) if par else []
    title, items = (None, [])
    if kids:
        title, items = page["title"], kids
    elif sibs:
        title, items = par["title"], sibs
    if not items:
        return ""
    lis = "".join(
        f'<li><a href="{ctx.url(p["path"])}"{" aria-current=page" if p["id"] == page["id"] else ""}>{e(p["title"])}</a></li>' for p in items
    )
    return f'<nav class="subnav" aria-label="In this section"><h2 class="subnav-h">In this section</h2><ul>{lis}</ul></nav>'


def cta_block(ctx, text="Questions? Call the front desk or book online."):
    return f"""<section class="closing-cta wp-block-group alignfull"><span class="hero-lines" aria-hidden="true">{COURT_SVG}</span><div class="wrap"><h2 class="wp-block-heading">{e(text)}</h2>
{buttons(ctx, extra=btn(ctx.phone_href, 'Call ' + e(ctx.phone), 'is-style-outline-light'))}</div></section>"""


def page(ctx, page):
    side = subnav(ctx, page)
    feat = ""
    if page.get("featured_image") and not page.get("synthetic"):
        feat = f'<figure class="wp-block-post-featured-image page-feature"><img src="{ctx.media(page["featured_image"])}" alt="" loading="lazy" decoding="async"></figure>'
    return f"""{page_hero(ctx, e(page['title']), 'Princeton Racquet Club', crumbs(ctx, page))}
<div class="wrap page-layout{' has-side' if side else ''}">
<article class="page-main">{season_tabs(ctx, page)}{feat}<div class="entry-content wp-block-post-content">{ctx.content(page)}</div></article>
{('<aside class="page-side">' + side + '<div class="side-card"><b>Book a court</b><p>Courts, lessons and clinics on CourtReserve.</p>' + btn(ctx.book_url, 'Book now', 'is-style-optic', True) + '</div></aside>') if True else ''}
</div>{cta_block(ctx)}"""


def membership_body(ctx, page):
    """Body without the intro and Premier list, which the price band above already shows."""
    body = ctx.content(page)
    i = body.find("<h2>Premier Membership</h2>")
    j = body.find("<h2>Seasonal contract")
    if i != -1 and j != -1:
        k = body.find("<div class=\"wp-block-buttons\">", i, j)
        body = (body[k:j] if k != -1 else "") + body[j:]
    return body


def page_membership(ctx, page):
    f = ctx.facts
    tiles = "".join(
        f'<li class="price-tile"><span class="price-label">{e(p["label"])}</span><span class="price-num">{e(p["price"])}</span><span class="price-per">per year</span></li>'
        for p in f["membership"]["premier"]
    )
    return f"""{page_hero(ctx, e(page['title']), 'Join the club', crumbs(ctx, page))}
<section class="band band-navy alignfull wp-block-group price-band"><div class="wrap"><div class="price-grid"><div class="price-intro"><span class="free-num">$0</span><h2 class="wp-block-heading">Member</h2><p>{e(f['membership']['basic'])}</p></div>
<div><h2 class="wp-block-heading price-h">Premier Membership</h2><ul class="price-tiles">{tiles}</ul><p class="price-note">{e(f['membership']['premier_note'])}</p></div></div></div></section>
<div class="wrap page-layout"><article class="page-main"><div class="entry-content wp-block-post-content">{membership_body(ctx, page)}</div></article></div>{cta_block(ctx, 'Create your free account and get on court.')}"""


def page_visit(ctx, page):
    f = ctx.facts
    hours = "".join(f"<li><span>{e(h['label'])}</span><b>{e(h['value'])}</b></li>" for h in f["hours"])
    return f"""{page_hero(ctx, e(page['title']), 'Find the club', crumbs(ctx, page))}
<div class="wrap visit-page">
<div class="visit-cards"><a class="vcard" href="{ctx.phone_href}"><span>Call</span><b>{e(ctx.phone)}</b></a><a class="vcard" href="mailto:{f['email']}"><span>Email</span><b class="small-b">{e(f['email'])}</b></a>
<a class="vcard" href="{ctx.map_link}" {EXT}><span>Directions</span><b class="small-b">{e(ctx.address_line)}</b></a></div>
<div class="visit-grid"><div class="map map-tall"><iframe title="Map to Princeton Racquet Club" src="{ctx.map_embed_url}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>
<div class="side-card hours-card"><h2 class="wp-block-heading">Hours</h2><ul class="hours">{hours}</ul><p class="small">{e(f['address']['note'])}</p></div></div>
<article class="page-main"><div class="entry-content wp-block-post-content">{ctx.content(page)}</div></article></div>{cta_block(ctx)}"""


def single(ctx, post):
    idx = next((i for i, p in enumerate(ctx.posts) if p["id"] == post["id"]), 0)
    newer = ctx.posts[idx - 1] if idx > 0 else None
    older = ctx.posts[idx + 1] if idx + 1 < len(ctx.posts) else None
    names = cat_names(ctx)
    cats = "".join(
        f'<a class="chip chip-link" href="{ctx.url("/category/" + s + "/")}">{e(names.get(s, s))}</a>'
        if s in [c["slug"] for c in ctx.categories] else f'<span class="chip">{e(names.get(s, s))}</span>'
        for s in post["categories"]
    )
    pn = ""
    if newer:
        pn += f'<a class="pn pn-prev" href="{ctx.url(newer["path"])}"><span>Newer</span><b>{e(newer["title"])}</b></a>'
    if older:
        pn += f'<a class="pn pn-next" href="{ctx.url(older["path"])}"><span>Older</span><b>{e(older["title"])}</b></a>'
    more = [p for p in ctx.posts[:5] if p["id"] != post["id"]][:3]
    return f"""<section class="page-hero alignfull wp-block-group post-hero"><span class="hero-lines" aria-hidden="true">{COURT_SVG}</span><div class="wrap">
<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="{ctx.url('/')}">Home</a></li><li><a href="{ctx.url('/news/')}">News</a></li></ol></nav>
<p class="eyebrow"><time class="wp-block-post-date" datetime="{post['date'][:10]}">{fmt(post['date'])}</time></p><h1 class="wp-block-post-title">{e(post['title'])}</h1><div class="chips">{cats}</div></div><span class="hero-stripe" aria-hidden="true"></span></section>
<div class="wrap page-layout"><article class="page-main"><div class="entry-content wp-block-post-content">{ctx.content(post)}</div>
<nav class="post-nav" aria-label="More posts">{pn}</nav></article></div>
<section class="band band-mist alignfull wp-block-group"><div class="wrap"><div class="sec-head sec-head-row"><div><p class="eyebrow eyebrow-dark">Keep reading</p><h2 class="wp-block-heading">More news</h2></div><a class="more" href="{ctx.url('/news/')}">All news <span aria-hidden="true">&rarr;</span></a></div>
<div class="wp-block-query"><ul class="wp-block-post-template results results-light">{''.join(post_card(ctx, p) for p in more)}</ul></div></div></section>{cta_block(ctx)}"""


def archive(ctx, title, posts, intro):
    cur = ctx.current
    tabs = f'<li><a href="{ctx.url("/news/")}"{" aria-current=page" if cur == "/news/" else ""}>All</a></li>' + "".join(
        f'<li><a href="{ctx.url("/category/" + c["slug"] + "/")}"{" aria-current=page" if cur == "/category/" + c["slug"] + "/" else ""}>{e(c["name"])}</a></li>'
        for c in ctx.categories
    )
    shown = posts[:60]
    return f"""<section class="page-hero alignfull wp-block-group"><span class="hero-lines" aria-hidden="true">{COURT_SVG}</span><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="{ctx.url('/')}">Home</a></li><li aria-current="page">News</li></ol></nav>
<p class="eyebrow">{e(intro or 'Club news')}</p><h1 class="wp-block-post-title">{e(title)}</h1></div><span class="hero-stripe" aria-hidden="true"></span></section>
<div class="wrap archive-wrap"><nav class="cat-filter" aria-label="News categories"><ul>{tabs}</ul></nav>
<div class="wp-block-query"><ul class="wp-block-post-template results results-light">{''.join(post_card(ctx, p) for p in shown)}</ul></div>
{'<p class="archive-note">Showing the latest ' + str(len(shown)) + ' of ' + str(len(posts)) + ' posts.</p>' if len(posts) > len(shown) else ''}</div>{cta_block(ctx)}"""


def not_found(ctx):
    return f'<div class="wrap page-layout"><h1>Out of bounds</h1><p>That page is not here. <a href="{ctx.url("/")}">Back to the home court.</a></p></div>'

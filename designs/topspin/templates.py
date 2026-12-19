"""Topspin: scroll-driven kinetic storytelling concept for Princeton Racquet Club."""
import json
from html import escape as e
from datetime import datetime

FONTS = (
    "https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wdth,wght@12..96,75..100,200..800"
    "&family=Figtree:wght@400..800&display=swap"
)

# Tiny SVG tennis ball, reused everywhere.
def ball(cls="ball-ico", size=28):
    return (
        f'<svg class="{cls}" width="{size}" height="{size}" viewBox="0 0 40 40" aria-hidden="true" focusable="false">'
        '<circle cx="20" cy="20" r="18" fill="#e6f03a" stroke="#11123a" stroke-width="2.5"/>'
        '<path d="M5.5 10.5c7 3 11 8.500 11 9.500s-4 6.500-11 9.500M34.500 10.500c-7 3-11 8.500-11 9.500s4 6.500 11 9.500" '
        'fill="none" stroke="#fbf6ea" stroke-width="2.600" stroke-linecap="round"/></svg>'
    )


def head_extra(ctx):
    return (
        '<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        f'<link rel="stylesheet" href="{FONTS}">'
        '<meta name="theme-color" content="#fbf6ea">'
        "<script>document.documentElement.classList.add('js');</script>"
    )


# ------------------------------------------------------------ small pieces

def words(text, cls="split"):
    """Split text into word spans (animated in CSS on the home headline)."""
    out = []
    for i, w in enumerate(text.split()):
        out.append(f'<span class="w"><span class="wi" style="--i:{i}">{e(w)}</span></span>')
    return " ".join(out)


def btn(href, label, style="fill", external=True, extra=""):
    ext = ' target="_blank" rel="noopener"' if external else ""
    return (
        f'<div class="wp-block-button is-style-{style} magnetic-wrap"><a class="wp-block-button__link wp-element-button magnetic" '
        f'href="{e(href)}"{ext}{extra}><span>{e(label)}</span></a></div>'
    )


def buttons(*items, cls=""):
    return f'<div class="wp-block-buttons {cls}">' + "".join(items) + "</div>"


def hours_data(ctx):
    return e(json.dumps({"weekday": ["06:30", "23:00"], "weekend": ["06:30", "22:00"]}))


def live_chip(ctx, cls=""):
    h = ctx.facts["hours"]
    return (
        f'<div class="live {cls}" data-live data-hours="{hours_data(ctx)}">'
        '<span class="live__dot" aria-hidden="true"></span>'
        f'<span class="live__text" data-live-text>Indoor: {e(h[0]["value"])} on weekdays</span>'
        '<span class="live__wx" data-live-wx hidden></span></div>'
    )


def img_tag(ctx, key, alt="", cls="", lazy=True, w=None, h=None):
    path = ctx.img(key)
    return f'<img src="{path}" alt="{e(alt)}" class="{cls}"{" loading=lazy" if lazy else ""} decoding="async">'


def post_card(ctx, p, big=False):
    from html import escape
    date = datetime.fromisoformat(p["date"]).strftime("%b %-d, %Y")
    if p.get("featured_image"):
        fig = f'<img src="{ctx.media(p["featured_image"])}" alt="" loading="lazy" decoding="async">'
    else:
        fig = f'<span class="card__ph">{ball("", 72)}</span>'
    return (
        f'<article class="card reveal{" card--big" if big else ""}"><a class="card__link" href="{ctx.url(p["path"])}">'
        f'<div class="card__img">{fig}</div><div class="card__body"><time datetime="{e(p["date"][:10])}">{date}</time>'
        f'<h3 class="card__title">{e(p["title"])}</h3><p>{e(p["excerpt"])}</p></div></a></article>'
    )


# ------------------------------------------------------------ header / footer

def header(ctx):
    a = ctx.alert
    items = []
    for i, n in enumerate(ctx.nav):
        cur = ' aria-current="page"' if ctx.is_current(n["path"]) and (n["path"] != "/" ) else ""
        if n["children"]:
            sub = "".join(
                f'<li class="wp-block-navigation-item"><a href="{ctx.url(c["path"])}">{e(c["title"])}</a></li>'
                for c in n["children"]
            )
            items.append(
                f'<li class="wp-block-navigation-item has-child"><div class="nav-row"><a href="{ctx.url(n["path"])}"{cur}>{e(n["title"])}</a>'
                f'<button class="sub-toggle" type="button" aria-expanded="false" aria-label="Show {e(n["title"])} pages"><svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true"><path d="M2 4l4 4 4-4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></button></div>'
                f'<ul class="wp-block-navigation__submenu-container">{sub}</ul></li>'
            )
        else:
            items.append(f'<li class="wp-block-navigation-item"><a href="{ctx.url(n["path"])}"{cur}>{e(n["title"])}</a></li>')
    return f"""
<div class="alert-bar"><a href="{a['url']}"><span class="alert-bar__pip" aria-hidden="true"></span><span>{e(a['text'])}</span><span class="alert-bar__go" aria-hidden="true">Read more</span></a></div>
<header class="site-header" data-header>
  <div class="site-header__in">
    <a class="brand" href="{ctx.url('/')}" aria-label="Princeton Racquet Club, home"><img src="{ctx.img('logo')}" alt="" width="44" height="44"><span class="brand__name">Princeton<br>Racquet Club</span></a>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="site-nav" data-menu><span class="menu-btn__bars" aria-hidden="true"></span><span class="menu-btn__label">Menu</span></button>
    <div class="site-nav-wrap" id="site-nav">
      <nav class="wp-block-navigation site-nav" aria-label="Primary"><ul class="wp-block-navigation__container">{''.join(items)}</ul></nav>
      <div class="site-header__cta">
        <a class="phone-link" href="{ctx.phone_href}">{e(ctx.phone)}</a>
        <div class="wp-block-buttons"><div class="wp-block-button is-style-fill"><a class="wp-block-button__link wp-element-button magnetic" href="{ctx.book_url}" target="_blank" rel="noopener"><span>Book a court</span></a></div></div>
      </div>
    </div>
  </div>
  <div class="read-progress" aria-hidden="true" data-progress><span class="read-progress__bar"></span><span class="read-progress__ball">{ball('', 18)}</span></div>
</header>"""


def footer(ctx):
    f = ctx.facts
    hours = "".join(f'<li><span>{e(h["label"])}</span><strong>{e(h["value"])}</strong></li>' for h in f["hours"])
    cols = []
    for n in ctx.nav:
        kids = n["children"] or []
        sub = "".join(f'<li><a href="{ctx.url(c["path"])}">{e(c["title"])}</a></li>' for c in kids)
        cols.append(f'<div class="foot-col"><h2 class="foot-h"><a href="{ctx.url(n["path"])}">{e(n["title"])}</a></h2>' + (f"<ul>{sub}</ul>" if sub else "") + "</div>")
    return f"""
<footer class="site-footer">
  <div class="site-footer__big" aria-hidden="true"><span>See you</span> <span>on court.</span></div>
  <div class="wrap site-footer__grid">
    <div class="foot-contact">
      <p class="foot-kicker">{e(f['name'])} {e(f['tagline'])}</p>
      <p><a class="foot-phone" href="{ctx.phone_href}">{e(ctx.phone)}</a></p>
      <p><a href="mailto:{e(ctx.email)}">{e(ctx.email)}</a></p>
      <p>{e(ctx.address_line)}<br>{e(f['address']['note'])}</p>
      {buttons(btn(ctx.book_url, 'Book on CourtReserve', 'fill'), btn(ctx.register_url, 'Register or log in', 'outline'), cls='foot-btns')}
    </div>
    <div class="foot-hours"><h2 class="foot-h">Hours</h2><ul class="hours-list">{hours}</ul>
      <p class="foot-small">Indoor season {e(f['seasons']['indoor'])}. Outdoor season {e(f['seasons']['outdoor'])}.</p></div>
    <nav class="foot-nav" aria-label="Footer">{''.join(cols)}</nav>
  </div>
  <div class="wrap site-footer__base">
    <p>Proprietors {e(' and '.join(f['proprietors']))}. {e(f['award'])}.</p>
    <p>&copy; 2026 Princeton Racquet Club</p>
  </div>
</footer>"""


# ------------------------------------------------------------ home sections

def sec_hero(ctx):
    return f"""
<section class="hero wp-block-group alignfull" id="top" data-hero aria-labelledby="hero-title">
  <span class="hero__anchor" id="rally" aria-hidden="true"></span>
  <div class="hero__stage">
    <div class="hero__copy">
      <p class="eyebrow"><span class="eyebrow__dot"></span>Tennis, pickleball and badminton in Princeton, NJ</p>
      <h1 class="hero__title page-title" id="hero-title" aria-label="Sixteen courts. Your move.">
        <span class="line" aria-hidden="true">{words('Sixteen')}</span>
        <span class="line line--blue" aria-hidden="true">{words('courts.')}</span>
        <span class="line line--clay" aria-hidden="true">{words('Your move.')}</span>
      </h1>
      <p class="hero__lede">Six indoor courts, six Har-Tru clay and four hard courts outside. Junior and adult programs, Tennis Network lessons and a friendly club that has been serving the area for years.</p>
      {buttons(btn(ctx.book_url, 'Book a court', 'fill'), btn(ctx.register_url, 'Register or log in', 'outline'), cls='hero__btns')}
    </div>
    <figure class="hero__photo" data-parallax>
      <img src="{ctx.img('hero_indoor_wide')}" alt="Players rallying on the indoor courts at Princeton Racquet Club" fetchpriority="high" decoding="async">
      {live_chip(ctx, 'live--hero')}
    </figure>
    <svg class="hero__art" data-art viewBox="0 0 1600 560" preserveAspectRatio="xMidYMax meet" aria-hidden="true" focusable="false">
      <path class="court-line" data-court d="M-20 480 C 200 474 420 486 640 480 S 1100 476 1620 482"/>
      <path class="court-line court-line--thin" data-service d="M1180 480 C 1184 440 1178 400 1182 360"/>
      <path class="trail-path" data-trail d="M-40 80 Q 120 120 240 480 Q 400 100 560 480 Q 700 260 840 480 Q 960 380 1060 480 Q 1160 440 1260 480 L1640 480"/>
      <g data-marks></g>
      <ellipse class="ball-shadow" data-shadow cx="560" cy="486" rx="20" ry="5"/>
      <g class="ball-g" data-ball transform="translate(560 300)">
        <g data-spin><circle r="24" fill="#e6f03a" stroke="#11123a" stroke-width="3"/>
        <path d="M-17-15c8 5 13 11 13 15s-5 10-13 15M17-15c-8 5-13 11-13 15s5 10 13 15" transform="scale(1.02)" fill="none" stroke="#fbf6ea" stroke-width="3.200" stroke-linecap="round"/></g>
      </g>
    </svg>
    <a class="scroll-cue" href="#marquee" aria-label="Scroll to programs"><span></span></a>
  </div>
</section>"""


def sec_marquee(ctx):
    progs = [p["title"] for p in ctx.curated["programs"]]
    def row(items, cls):
        one = "".join(f'<li>{e(t)}</li>' for t in items)
        return (
            f'<div class="marquee__row {cls}"><ul class="marquee__track">{one}</ul>'
            f'<ul class="marquee__track" aria-hidden="true">{one}</ul></div>'
        )
    rev = progs[3:] + progs[:3]
    return f"""
<section class="marquee" id="marquee" aria-label="Programs at PRC" data-marquee>
  {row(progs, 'marquee__row--a')}
  {row(rev, 'marquee__row--b')}
</section>"""


def sec_stats(ctx):
    st = ctx.curated["stats"]
    cells = []
    for i, s in enumerate(st):
        cells.append(
            f'<li class="stat stat--{i}"><span class="stat__num"><span class="count" data-count="{e(s["value"])}">{e(s["value"])}</span></span>'
            f'<span class="stat__label">{e(s["label"])}</span></li>'
        )
    return f"""
<section class="stats wp-block-group alignwide" id="stats" aria-labelledby="stats-h">
  <div class="wrap">
    <h2 class="section-title" id="stats-h">Room to <em>play</em>.</h2>
    <ul class="stats__grid">{''.join(cells)}</ul>
    <p class="stats__note">Indoor season runs {e(ctx.facts['seasons']['indoor'])}. Outdoor season runs {e(ctx.facts['seasons']['outdoor'])}.</p>
  </div>
</section>"""


def sec_chapters(ctx):
    f = ctx.facts
    chapters = [
        dict(id="indoor", n="01", title="Indoor", big="6 DecoTurf courts",
             text=f"Six cushioned DecoTurf hard courts, open {f['hours'][0]['value']} on weekdays, all season long from {f['seasons']['indoor']}. Court side viewing from the upper lobby, coffee downstairs.",
             img="hero_indoor_hall", alt="The indoor courts hall", link=("/about-us/facilities-and-features/indoor-complex/", "Indoor complex and rates")),
        dict(id="outdoor", n="02", title="Outdoor", big="6 Har-Tru clay, 4 hard",
             text=f"Six soft Har-Tru clay courts and four hard courts, open daily from 6:30 am to dusk, {f['seasons']['outdoor']}. A memorial garden sits beside the clay.",
             img="hero_outdoor_adults", alt="Adults playing on the outdoor courts", link=("/about-us/facilities-and-features/outdoor-complex/", "Outdoor complex")),
        dict(id="paddle", n="03", title="Pickleball and Badminton", big="The Barn and Court 2",
             text="Court 1 (the Barn) and Court 2 are each lined for two pickleball or badminton courts. Supervised play, open play, rentals and coaching with Coach Kul.",
             img="pickleball_men", alt="Pickleball players on court", link=("/pickleball/", "Pickleball"), link2=("/badminton/", "Badminton")),
        dict(id="programs", n="04", title="Programs", big="From first ball to high performance",
             text="Hot Shots for ages 4 to 6 through high school prep, adult clinics, leagues, private lessons and a summer camp. Every Tennis Network professional, every level.",
             img="hero_coach_juniors", alt="A coach working with juniors", link=("/tennis-network/junior-programs/", "Junior programs"), link2=("/tennis-network/adult-programs/", "Adult programs")),
    ]
    arts, rail = [], []
    for i, c in enumerate(chapters):
        l2 = f'<a class="chapter__link chapter__link--alt" href="{ctx.url(c["link2"][0])}">{e(c["link2"][1])}</a>' if c.get("link2") else ""
        arts.append(f"""
    <article class="chapter" id="chapter-{c['id']}" data-chapter>
      <figure class="chapter__img"><img src="{ctx.img(c['img'])}" alt="{e(c['alt'])}" loading="lazy" decoding="async"></figure>
      <div class="chapter__copy">
        <p class="chapter__n"><span>{c['n']}</span> / 04</p>
        <h3 class="chapter__title">{e(c['title'])}</h3>
        <p class="chapter__big">{e(c['big'])}</p>
        <p class="chapter__text">{e(c['text'])}</p>
        <p class="chapter__links"><a class="chapter__link" href="{ctx.url(c['link'][0])}">{e(c['link'][1])}</a>{l2}</p>
      </div>
    </article>""")
        rail.append(f'<li><a href="#chapter-{c["id"]}" data-rail><span class="rail__n">{c["n"]}</span><span class="rail__t">{e(c["title"])}</span></a></li>')
    return f"""
<section class="chapters" id="chapters" data-chapters style="--n:{len(chapters)}" aria-labelledby="chapters-h">
  <div class="chapters__sticky">
    <div class="chapters__head"><h2 class="section-title" id="chapters-h">Four ways to <em>play</em></h2>
      <ol class="rail" aria-label="Chapters">{''.join(rail)}</ol></div>
    <div class="chapters__stage">{''.join(arts)}</div>
    <div class="chapters__meter" aria-hidden="true"><span></span></div>
  </div>
</section>"""


def sec_programs(ctx):
    cards = []
    for p in ctx.curated["programs"]:
        cards.append(
            f'<li class="prog reveal" data-aud="{e(p["audience"])}"><a href="{ctx.url(p["path"])}"><div class="prog__img"><img src="{ctx.media(p["image"])}" alt="" loading="lazy" decoding="async"></div>'
            f'<div class="prog__body"><span class="prog__tag">{e(p["ages"])}</span><h3>{e(p["title"])}</h3><p>{e(p["summary"])}</p><span class="prog__go" aria-hidden="true">&rarr;</span></div></a></li>'
        )
    return f"""
<section class="programs wp-block-group alignwide" id="programs" aria-labelledby="programs-h">
  <div class="wrap">
    <div class="section-head"><h2 class="section-title" id="programs-h">Find your <em>level</em>.</h2>
    <p class="section-lede">Juniors, adults and everyone who just wants to hit. All coached by Tennis Network professionals.</p></div>
    <ul class="programs__grid">{''.join(cards)}</ul>
  </div>
</section>"""


def sec_session(ctx):
    s = ctx.curated["current_session"]
    return f"""
<section class="session wp-block-group alignfull" id="session" aria-labelledby="session-h">
  <div class="wrap session__in">
    <div><p class="eyebrow eyebrow--dark"><span class="eyebrow__dot"></span>Registration open</p>
    <h2 class="session__title" id="session-h">{e(s['name'])}</h2>
    <p class="session__dates">{e(s['dates'])}</p></div>
    {buttons(btn(ctx.url(s['juniors_path']), 'Junior schedule', 'dark', False), btn(ctx.url(s['adults_path']), 'Adult schedule', 'dark', False), btn(ctx.register_url, 'Register', 'light'), cls='session__btns')}
  </div>
</section>"""


def sec_facilities(ctx):
    feats = "".join(
        f'<li class="feat reveal"><span class="feat__n">{i+1:02d}</span><h3>{e(x["title"])}</h3><p>{e(x["text"])}</p></li>'
        for i, x in enumerate(ctx.curated["facility_features"])
    )
    return f"""
<section class="facilities wp-block-group alignwide" id="facilities" aria-labelledby="fac-h">
  <div class="wrap">
    <div class="fac__top">
      <div><h2 class="section-title" id="fac-h">The club, <em>between points</em>.</h2>
      <p class="section-lede">Everything you need around the court, from stringing to a memorial garden.</p></div>
      <figure class="fac__photo reveal"><img src="{ctx.img('aerial')}" alt="Aerial view of the Princeton Racquet Club facilities" loading="lazy" decoding="async"></figure>
    </div>
    <ul class="feats">{feats}</ul>
  </div>
</section>"""


def sec_award(ctx):
    return f"""
<section class="award wp-block-group alignfull" id="award" aria-labelledby="award-h">
  <div class="wrap award__in">
    <figure class="award__photo reveal"><img src="{ctx.img('facility_award')}" alt="Club staff with the facility award" loading="lazy" decoding="async"></figure>
    <div class="award__copy reveal">
      <div class="award__seal" aria-hidden="true">{ball('', 56)}</div>
      <h2 id="award-h">{e(ctx.facts['award'])}</h2>
      <p>Recognised by the USTA for the way the club is run, cared for and shared. Powered in part by the sun: {e(ctx.facts['sustainability'].lower())}.</p>
    </div>
  </div>
</section>"""


def sec_news(ctx):
    posts = ctx.posts[:7]
    cards = "".join(post_card(ctx, p, big=(i == 0)) for i, p in enumerate(posts))
    return f"""
<section class="news wp-block-group alignwide" id="news" aria-labelledby="news-h">
  <div class="wrap">
    <div class="section-head"><h2 class="section-title" id="news-h">Latest from <em>the club</em></h2>
    <a class="more-link" href="{ctx.url('/news/')}">All news</a></div>
    <div class="cards wp-block-query"><div class="wp-block-post-template">{cards}</div></div>
  </div>
</section>"""


def map_block(ctx):
    return f"""<div class="map reveal"><iframe title="Map showing Princeton Racquet Club on Raymond Road, Princeton, NJ" src="{ctx.map_embed_url}" loading="lazy" referrerpolicy="no-referrer"></iframe>
<a class="map__link" href="{ctx.map_link}" target="_blank" rel="noopener">Open in Google Maps</a></div>"""


def sec_visit(ctx):
    f = ctx.facts
    hours = "".join(f'<li><span>{e(h["label"])}</span><strong>{e(h["value"])}</strong></li>' for h in f["hours"])
    return f"""
<section class="visit wp-block-group alignwide" id="visit" aria-labelledby="visit-h">
  <div class="wrap visit__grid">
    <div class="visit__info">
      <h2 class="section-title" id="visit-h">Come <em>say hi</em>.</h2>
      {live_chip(ctx, 'live--block')}
      <ul class="hours-list hours-list--big">{hours}</ul>
      <p><a class="big-link" href="{ctx.phone_href}">{e(ctx.phone)}</a><br><a class="big-link big-link--sm" href="mailto:{e(ctx.email)}">{e(ctx.email)}</a></p>
      <p class="visit__addr">{e(ctx.address_line)}<br>{e(f['address']['note'])}</p>
      {buttons(btn(ctx.book_url, 'Book a court', 'fill'), btn(ctx.url('/visit/'), 'Visit and contact', 'outline', False))}
    </div>
    {map_block(ctx)}
  </div>
</section>"""


def front_page(ctx):
    return "".join([sec_hero(ctx), sec_marquee(ctx), sec_stats(ctx), sec_chapters(ctx), sec_programs(ctx), sec_session(ctx),
                    sec_facilities(ctx), sec_award(ctx), sec_news(ctx), sec_visit(ctx)])


# ------------------------------------------------------------ inner pages

def crumbs(ctx, page):
    bc = ctx.breadcrumbs(page)
    li = "".join(f'<li><a href="{u}">{e(t)}</a></li>' for t, u in bc)
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{li}<li aria-current="page">{e(page["title"])}</li></ol></nav>'


def sched_pills(ctx, page):
    path = page["path"]
    group = None
    for key, seasons in ctx.schedules.items():
        if any(p == path for _, p in seasons):
            group = (key, seasons)
    if not group and path.endswith("/junior-programs/"):
        group = ("juniors", ctx.schedules["juniors"])
    if not group and path.endswith("/adult-programs/"):
        group = ("adults", ctx.schedules["adults"])
    if not group:
        return ""
    key, seasons = group
    pills = "".join(
        f'<li><a href="{ctx.url(p)}"{" aria-current=page" if p == path else ""}>{e(n)}</a></li>' for n, p in seasons
    )
    return f'<nav class="seasons" aria-label="{e(key.title())} schedule seasons"><span class="seasons__label">{e(key.title())} schedules</span><ul>{pills}</ul></nav>'


def subnav(ctx, page):
    kids = ctx.children(page)
    title = "In this section"
    if not kids:
        par = ctx.parent(page)
        if par:
            kids = ctx.children(par)
            title = e(par["title"])
        else:
            return ""
    if len(kids) < 1:
        return ""
    li = "".join(
        f'<li><a href="{ctx.url(k["path"])}"{" aria-current=page" if k["id"] == page["id"] else ""}>{e(k["title"])}</a></li>' for k in kids
    )
    return f'<nav class="subnav" aria-label="Section pages"><h2 class="subnav__h">{title}</h2><ul>{li}</ul></nav>'


def closing_cta(ctx, text="Ready to play?"):
    return f"""
<section class="closing alignfull" aria-labelledby="closing-h">
  <div class="wrap closing__in">
    <h2 id="closing-h">{e(text)}</h2>
    <p>Call the front desk at <a href="{ctx.phone_href}">{e(ctx.phone)}</a> or book online.</p>
    {buttons(btn(ctx.book_url, 'Book a court', 'dark'), btn(ctx.phone_href, 'Call ' + ctx.phone, 'darkline', False), cls='closing__btns')}
  </div>
</section>"""


def page_head(ctx, page, img_key=None, lede=""):
    fi = page.get("featured_image")
    if fi and fi.rsplit("/", 1)[-1].rsplit(".", 1)[0] in page.get("content", ""):
        fi = None
    fig = ""
    if fi:
        fig = f'<figure class="page-head__img"><img src="{ctx.media(fi)}" alt="" decoding="async" fetchpriority="high"></figure>'
    return f"""
<header class="page-head{' has-img' if fi else ''}">
  <div class="wrap page-head__in">
    <div class="page-head__copy">
      {crumbs(ctx, page)}
      <h1 class="wp-block-post-title page-title">{e(page['title'])}</h1>
      {f'<p class="page-head__lede">{e(lede)}</p>' if lede else ''}
    </div>
    {fig}
  </div>
</header>"""


def page(ctx, page):
    body = ctx.content(page)
    return f"""
<article class="page-article">
{page_head(ctx, page)}
<div class="wrap page-layout">
  <div class="page-main">
    {sched_pills(ctx, page)}
    <div class="entry-content wp-block-post-content">{body}</div>
  </div>
  <aside class="page-side">{subnav(ctx, page)}
    <div class="side-cta"><p>Questions about this page?</p><a href="{ctx.phone_href}">{e(ctx.phone)}</a></div>
  </aside>
</div>
</article>
{closing_cta(ctx)}"""


def page_membership(ctx, pg):
    m = ctx.facts["membership"]
    prem = "".join(
        f'<li class="plan plan--prem reveal"><span class="plan__who">Premier {e(p["label"])}</span><span class="plan__price">{e(p["price"])}</span><span class="plan__per">per year, tax included</span></li>'
        for p in m["premier"]
    )
    plans = f"""
<section class="plans wrap" aria-label="Membership options">
  <ul class="plans__grid">
    <li class="plan plan--free reveal"><span class="plan__who">Member</span><span class="plan__price">Free</span><span class="plan__per">{e(m['basic'])}</span></li>
    {prem}
  </ul>
  <p class="plans__note">{e(m['premier_note'])}</p>
</section>"""
    return f"""
<article class="page-article">
{page_head(ctx, pg, lede="Free to join, optional Premier for better rates and earlier booking.")}
{plans}
<div class="wrap page-layout">
  <div class="page-main"><div class="entry-content wp-block-post-content">{ctx.content(pg)}</div></div>
  <aside class="page-side">{subnav(ctx, pg)}<div class="side-cta"><p>Questions about this page?</p><a href="{ctx.phone_href}">{e(ctx.phone)}</a></div></aside>
</div>
</article>
{closing_cta(ctx, 'Join the club.')}"""


def page_visit(ctx, pg):
    f = ctx.facts
    hours = "".join(f'<li><span>{e(h["label"])}</span><strong>{e(h["value"])}</strong></li>' for h in f["hours"])
    return f"""
<article class="page-article">
{page_head(ctx, pg, lede="Phone, email, hours and directions.")}
<section class="wrap visit-page">
  <div class="visit-cards">
    <div class="vcard vcard--blue reveal"><h2>Call</h2><a class="big-link" href="{ctx.phone_href}">{e(ctx.phone)}</a></div>
    <div class="vcard vcard--clay reveal"><h2>Email</h2><a class="big-link big-link--sm" href="mailto:{e(ctx.email)}">{e(ctx.email)}</a></div>
    <div class="vcard vcard--yellow reveal"><h2>Find us</h2><p>{e(ctx.address_line)}</p><p class="vcard__note">{e(f['address']['note'])}</p></div>
    <div class="vcard vcard--sand reveal"><h2>Hours</h2>{live_chip(ctx, 'live--block')}<ul class="hours-list">{hours}</ul></div>
  </div>
  {map_block(ctx)}
</section>
<div class="wrap page-layout">
  <div class="page-main"><div class="entry-content wp-block-post-content">{ctx.content(pg)}</div></div>
  <aside class="page-side">{subnav(ctx, pg)}</aside>
</div>
</article>
{closing_cta(ctx)}"""


def single(ctx, post):
    date = datetime.fromisoformat(post["date"])
    cats = {c["slug"]: c["name"] for c in ctx.site["categories"]}
    cat_html = "".join(
        f'<a href="{ctx.url("/category/" + s + "/")}">{e(cats[s])}</a>' for s in post["categories"] if s in cats and s in [c["slug"] for c in ctx.categories]
    )
    posts = ctx.posts
    idx = next((i for i, p in enumerate(posts) if p["id"] == post["id"]), None)
    nav = ""
    if idx is not None:
        newer = posts[idx - 1] if idx > 0 else None
        older = posts[idx + 1] if idx + 1 < len(posts) else None
        nav = '<nav class="postnav" aria-label="More news">'
        if newer:
            nav += f'<a class="postnav__a" href="{ctx.url(newer["path"])}"><span>Newer</span><strong>{e(newer["title"])}</strong></a>'
        if older:
            nav += f'<a class="postnav__a postnav__a--r" href="{ctx.url(older["path"])}"><span>Older</span><strong>{e(older["title"])}</strong></a>'
        nav += "</nav>"
    fi = post.get("featured_image")
    if fi and fi.rsplit("/", 1)[-1].rsplit(".", 1)[0] in post.get("content", ""):
        fi = None
    fig = f'<figure class="page-head__img"><img src="{ctx.media(fi)}" alt="" decoding="async" fetchpriority="high"></figure>' if fi else ""
    return f"""
<article class="page-article post-article">
<header class="page-head{' has-img' if fi else ''}">
  <div class="wrap page-head__in">
    <div class="page-head__copy">
      <nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="{ctx.url('/')}">Home</a></li><li><a href="{ctx.url('/news/')}">News</a></li></ol></nav>
      <h1 class="wp-block-post-title page-title">{e(post['title'])}</h1>
      <p class="post-meta"><time class="wp-block-post-date" datetime="{e(post['date'][:10])}">{date.strftime('%B %-d, %Y')}</time>{('<span class="post-meta__cats">' + cat_html + '</span>') if cat_html else ''}</p>
    </div>
    {fig}
  </div>
</header>
<div class="wrap page-layout page-layout--single">
  <div class="page-main"><div class="entry-content wp-block-post-content">{ctx.content(post)}</div>{nav}</div>
</div>
</article>
{closing_cta(ctx)}"""


def archive(ctx, title, posts, intro):
    cur = ctx.current
    pills = [f'<li><a href="{ctx.url("/news/")}"{" aria-current=page" if cur == "/news/" else ""}>All</a></li>']
    for c in ctx.categories:
        p = f"/category/{c['slug']}/"
        pills.append(f'<li><a href="{ctx.url(p)}"{" aria-current=page" if cur == p else ""}>{e(c["name"])}</a></li>')
    cards = "".join(post_card(ctx, p, big=(i == 0)) for i, p in enumerate(posts))
    return f"""
<header class="page-head page-head--archive">
  <div class="wrap page-head__in">
    <div class="page-head__copy">
      <nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="{ctx.url('/')}">Home</a></li><li aria-current="page">News</li></ol></nav>
      <h1 class="wp-block-post-title page-title">{e(title)}</h1>
      <p class="page-head__lede">{e(intro or 'Club news, schedules and results.')}</p>
    </div>
  </div>
</header>
<section class="wrap archive">
  <nav class="filters" aria-label="Filter news by category"><ul>{''.join(pills)}</ul></nav>
  <div class="cards cards--archive wp-block-query"><div class="wp-block-post-template">{cards}</div></div>
</section>
{closing_cta(ctx)}"""

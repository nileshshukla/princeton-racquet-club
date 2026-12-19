"""First Serve: family and juniors first concept for Princeton Racquet Club."""
from html import escape as e

from datetime import datetime


def fmt_date(iso):
    return datetime.fromisoformat(iso).strftime("%B %-d, %Y")


BTN = "wp-block-button__link wp-element-button"
EXT = 'target="_blank" rel="noopener"'

# Chooser: which age groups each curated program belongs to.
GROUPS = {
    "hot-shots": ["4-6"],
    "ten-and-under": ["7-10"],
    "junior-dev": ["11-17"],
    "high-performance": ["11-17"],
    "camp": ["7-10", "11-17"],
    "adult-clinics": ["adults"],
    "leagues": ["adults"],
    "private": ["4-6", "7-10", "11-17", "adults"],
    "pickleball": ["pickleball"],
    "badminton": ["pickleball"],
}
AGE_LABEL = {"camp": "Ages 6 to 16", "high-performance": "Teens", "private": "All ages"}
CHIPS = [
    ("all", "All programs"),
    ("4-6", "Ages 4 to 6"),
    ("7-10", "Ages 7 to 10"),
    ("11-17", "Ages 11 to 17"),
    ("adults", "Adults"),
    ("pickleball", "Pickleball and badminton"),
]
TONES = ["sky", "sun", "coral", "court"]


def head_extra(ctx):
    return (
        '<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link href="https://fonts.googleapis.com/css2?family=Baloo+2:wght@500;600;700;800&family=Nunito+Sans:ital,wght@0,400;0,600;0,700;1,400&display=swap" rel="stylesheet">'
        "<script>document.documentElement.classList.add('js')</script>"
    )


def wave(frm, to, flip=False, kind="a"):
    """Gentle wave divider between two section backgrounds (frm above, to below)."""
    fill = f"from-{frm} to-{to}"
    paths = {
        "a": "M0,40 C240,90 480,0 720,30 C960,60 1200,90 1440,35 L1440,100 L0,100 Z",
        "b": "M0,60 C200,10 420,20 640,55 C880,92 1120,95 1440,25 L1440,100 L0,100 Z",
    }
    return (
        f'<div class="fs-wave {fill}{" is-flipped" if flip else ""}" aria-hidden="true">'
        f'<svg viewBox="0 0 1440 100" preserveAspectRatio="none" focusable="false"><path d="{paths[kind]}" fill="currentColor"/></svg></div>'
    )


def btn(href, label, cls="", ext=False):
    return (
        f'<div class="wp-block-button {cls}"><a class="{BTN}" href="{href}"'
        f'{" " + EXT if ext else ""}>{e(label)}</a></div>'
    )


# ------------------------------------------------------------------ header / footer

def header(ctx):
    a = ctx.alert
    items = []
    for i, it in enumerate(ctx.nav):
        cur = ' aria-current="page"' if ctx.is_current(it["path"]) and it["path"] != "/" else ""
        if it["children"]:
            sub = "".join(
                f'<li class="wp-block-navigation-item"><a class="wp-block-navigation-item__content" href="{ctx.url(c["path"])}">{e(c["title"])}</a></li>'
                for c in it["children"]
            )
            items.append(
                f'<li class="wp-block-navigation-item has-child{" is-current" if cur else ""}">'
                f'<a class="wp-block-navigation-item__content" href="{ctx.url(it["path"])}"{cur}>{e(it["title"])}</a>'
                f'<button class="fs-caret" type="button" aria-expanded="false" aria-label="Show {e(it["title"])} pages"><svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true"><path d="M2 4l4 4 4-4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></button>'
                f'<ul class="wp-block-navigation__submenu-container">{sub}</ul></li>'
            )
        else:
            items.append(
                f'<li class="wp-block-navigation-item{" is-current" if cur else ""}"><a class="wp-block-navigation-item__content" href="{ctx.url(it["path"])}"{cur}>{e(it["title"])}</a></li>'
            )
    return f"""<div class="fs-alert"><div class="fs-alert__in"><span class="fs-dot" aria-hidden="true"></span><a href="{a['url']}">{e(a['text'])}</a></div></div>
<header class="fs-header wp-block-group">
  <div class="fs-header__in">
    <a class="fs-brand" href="{ctx.url('/')}" aria-label="Princeton Racquet Club home">
      <img src="{ctx.img('logo')}" alt="" width="52" height="52">
      <span class="fs-brand__text"><strong>Princeton Racquet Club</strong><small>Tennis, pickleball and badminton</small></span>
    </a>
    <button class="fs-menu-btn" type="button" aria-expanded="false" aria-controls="fs-nav"><span class="fs-menu-btn__bars" aria-hidden="true"></span><span>Menu</span></button>
    <div class="fs-nav-wrap" id="fs-nav">
      <nav class="wp-block-navigation fs-nav" aria-label="Main"><ul class="wp-block-navigation__container">{''.join(items)}</ul></nav>
      <div class="fs-header__cta">
        <a class="fs-phone" href="{ctx.phone_href}">{e(ctx.phone)}</a>
        <div class="wp-block-buttons"><div class="wp-block-button is-style-sun"><a class="{BTN}" href="{ctx.book_url}" {EXT}>Book a court</a></div></div>
      </div>
    </div>
  </div>
</header>"""


def footer(ctx):
    f = ctx.facts
    cols = []
    for it in ctx.nav:
        kids = it["children"] or []
        sub = "".join(f'<li><a href="{ctx.url(c["path"])}">{e(c["title"])}</a></li>' for c in kids)
        cols.append(
            f'<div class="wp-block-column"><h2 class="fs-foot-h"><a href="{ctx.url(it["path"])}">{e(it["title"])}</a></h2>'
            + (f"<ul>{sub}</ul>" if sub else "") + "</div>"
        )
    hours = "".join(f"<li><span>{e(h['label'])}</span> {e(h['value'])}</li>" for h in f["hours"])
    return f"""{wave('cream','ink')}
<footer class="fs-footer wp-block-group">
  <div class="fs-footer__in">
    <div class="fs-footer__top wp-block-columns">
      <div class="wp-block-column fs-footer__brand">
        <img src="{ctx.img('logo')}" alt="Princeton Racquet Club crest" width="88" height="88" loading="lazy">
        <p class="fs-footer__tag">Where every player gets a first serve.</p>
        <div class="wp-block-buttons"><div class="wp-block-button is-style-sun"><a class="{BTN}" href="{ctx.register_url}" {EXT}>Register on CourtReserve</a></div></div>
      </div>
      <div class="wp-block-column"><h2 class="fs-foot-h">Say hello</h2>
        <p><a href="{ctx.phone_href}">{e(ctx.phone)}</a><br><a href="mailto:{ctx.email}">{e(ctx.email)}</a></p>
        <p>{e(ctx.address_line)}<br>{e(f['address']['note'])}</p>
        <p><a href="{ctx.map_link}" {EXT}>Get directions</a></p></div>
      <div class="wp-block-column"><h2 class="fs-foot-h">Hours</h2><ul class="fs-hours">{hours}</ul>
        <p class="fs-small">Indoor season {e(f['seasons']['indoor'])}. Outdoor season {e(f['seasons']['outdoor'])}.</p></div>
    </div>
    <div class="fs-footer__dir wp-block-columns">{''.join(cols)}</div>
    <div class="fs-footer__bottom">
      <p>Proprietors {e(' and '.join(f['proprietors']))}. Bookings on <a href="{ctx.book_url}" {EXT}>CourtReserve</a>.</p>
      <p>&copy; 2026 Princeton Racquet Club</p>
    </div>
  </div>
</footer>"""


# ------------------------------------------------------------------ pieces

def program_card(ctx, p, i):
    groups = GROUPS.get(p["key"], [])
    tone = TONES[i % 4]
    ages = AGE_LABEL.get(p["key"], p["ages"])
    return f"""<article class="fs-card fs-program tone-{tone}" data-groups="{' '.join(groups)}">
  <a class="fs-card__img" href="{ctx.url(p['path'])}" tabindex="-1" aria-hidden="true"><img src="{ctx.img(p['image'])}" alt="" loading="lazy" width="640" height="480"></a>
  <div class="fs-card__body">
    <span class="fs-pill tone-{tone}">{e(ages)}</span>
    <h3 class="fs-card__title"><a href="{ctx.url(p['path'])}">{e(p['title'])}</a></h3>
    <p>{e(p['summary'])}</p>
    <a class="fs-more" href="{ctx.url(p['path'])}">See details<span class="screen-reader-text"> for {e(p['title'])}</span> <span aria-hidden="true">&rarr;</span></a>
  </div>
</article>"""


def chooser(ctx):
    chips = "".join(
        f'<button type="button" class="fs-chip" data-filter="{k}" aria-pressed="{"true" if k == "all" else "false"}">{e(l)}</button>'
        for k, l in CHIPS
    )
    cards = "".join(program_card(ctx, p, i) for i, p in enumerate(ctx.curated["programs"]))
    return f"""<section class="fs-chooser wp-block-group alignfull" id="programs" aria-labelledby="chooser-h">
  <div class="fs-wrap">
    <p class="fs-eyebrow">Find the right program</p>
    <h2 id="chooser-h">Who is playing?</h2>
    <p class="fs-lead">Tap an age group and we will show the programs that fit. Not sure? Call the front desk at <a href="{ctx.phone_href}">{e(ctx.phone)}</a> and we will help you pick.</p>
    <div class="fs-chips" role="group" aria-label="Filter programs by age group">{chips}</div>
    <p class="fs-count" aria-live="polite" data-count></p>
    <div class="fs-grid fs-programs">{cards}</div>
  </div>
</section>"""


def spotlights(ctx):
    cs = ctx.curated["current_session"]
    return f"""<section class="fs-spots wp-block-group alignfull" aria-label="Camp and current session">
  <div class="fs-wrap wp-block-columns">
    <article class="fs-spot fs-spot--camp wp-block-column">
      <img src="{ctx.img('camp_kids')}" alt="Campers on court at PRC summer tennis camp" loading="lazy" width="640" height="480">
      <div class="fs-spot__body">
        <span class="fs-pill tone-sun">Summer</span>
        <h2>Summer Tennis Camp</h2>
        <p>Ages 6 to 16, beginner through intermediate. Pick morning, afternoon or all day, with players grouped by ability on the first day. Younger campers may use the indoor courts to stay out of the sun and heat.</p>
        <div class="wp-block-buttons">{btn(ctx.url('/tennis-network/summer-tennis-camps/'), 'Camp details', 'is-style-coral')}{btn(ctx.url('/tennis-network/junior-programs/junior-summer-schedule/'), 'Summer schedule', 'is-style-outline')}</div>
      </div>
    </article>
    <article class="fs-spot fs-spot--session wp-block-column">
      <span class="fs-pill tone-sky">Now open</span>
      <h2>{e(cs['name'])}</h2>
      <p class="fs-spot__dates">{e(cs['dates'])}</p>
      <p>Registration is open for juniors and adults. Browse the schedule, then register on CourtReserve.</p>
      <ul class="fs-ticks"><li><a href="{ctx.url(cs['juniors_path'])}">Junior winter schedule</a></li><li><a href="{ctx.url(cs['adults_path'])}">Adult winter programs</a></li></ul>
      <div class="wp-block-buttons">{btn(ctx.register_url, 'Register now', 'is-style-sun', True)}</div>
    </article>
  </div>
</section>"""


def steps(ctx):
    return f"""<section class="fs-steps wp-block-group alignfull" aria-labelledby="steps-h">
  <div class="fs-wrap">
    <p class="fs-eyebrow">New to PRC?</p>
    <h2 id="steps-h">Three easy steps for parents</h2>
    <ol class="fs-steps__list">
      <li><span class="fs-num tone-sky">1</span><h3>Pick a program</h3><p>Use the chooser above, or browse the <a href="{ctx.url('/tennis-network/junior-programs/')}">junior programs</a> and <a href="{ctx.url('/tennis-network/adult-programs/')}">adult programs</a> pages.</p></li>
      <li><span class="fs-num tone-sun">2</span><h3>Register on CourtReserve</h3><p>{e(ctx.facts['membership']['basic'])} <a href="{ctx.register_url}" {EXT}>Log in or sign up</a>.</p></li>
      <li><span class="fs-num tone-coral">3</span><h3>Show up and play</h3><p>We are at {e(ctx.address_line)}. Questions first? Call <a href="{ctx.phone_href}">{e(ctx.phone)}</a>.</p></li>
    </ol>
  </div>
</section>"""


def facilities(ctx):
    s = ctx.curated["stats"]
    stats = "".join(f'<li><strong>{e(x["value"])}</strong><span>{e(x["label"])}</span></li>' for x in s)
    feats = "".join(f'<li><strong>{e(x["title"])}</strong> {e(x["text"])}</li>' for x in ctx.curated["facility_features"][:6])
    c = ctx.facts["courts"]
    return f"""<section class="fs-fac wp-block-group alignfull" aria-labelledby="fac-h">
  <div class="fs-wrap">
    <p class="fs-eyebrow">Our home courts</p>
    <h2 id="fac-h">Indoors when it rains, outdoors when it shines</h2>
    <ul class="fs-stats">{stats}</ul>
    <div class="wp-block-columns fs-fac__cols">
      <figure class="wp-block-image fs-frame wp-block-column"><img src="{ctx.img('hero_indoor_hall')}" alt="Indoor courts at Princeton Racquet Club" loading="lazy"><figcaption><strong>Indoor</strong> {c['indoor']['count']} courts, {e(c['indoor']['surface'])}. {e(ctx.facts['seasons']['indoor'])}.</figcaption></figure>
      <figure class="wp-block-image fs-frame wp-block-column"><img src="{ctx.img('clay_courts')}" alt="Har-Tru clay courts at PRC" loading="lazy"><figcaption><strong>Outdoor</strong> {c['outdoor_clay']['count']} {e(c['outdoor_clay']['surface'])} and {c['outdoor_hard']['count']} hard courts. {e(ctx.facts['seasons']['outdoor'])}.</figcaption></figure>
    </div>
    <ul class="fs-feats">{feats}</ul>
    <div class="wp-block-buttons">{btn(ctx.url('/about-us/facilities-and-features/'), 'Tour the club', 'is-style-outline')}</div>
  </div>
</section>"""


def paddle(ctx):
    rows = "".join(
        f'<tr><td>{e(r["item"])}</td><td>{e(r["premier"])}</td><td>{e(r["member"])}</td></tr>' for r in ctx.curated["rates"]["pickleball"]
    )
    return f"""<section class="fs-paddle wp-block-group alignfull" aria-labelledby="pb-h">
  <div class="fs-wrap wp-block-columns">
    <div class="wp-block-column">
      <p class="fs-eyebrow">Beyond tennis</p>
      <h2 id="pb-h">Pickleball and badminton</h2>
      <p>Supervised play, open play and court rentals for pickleball in the Barn and Court 2. Two private courts are lined for badminton, with open time, contracts and coaching with Coach Kul.</p>
      <figure class="wp-block-table"><table><thead><tr><th>Pickleball</th><th>Premier</th><th>Member</th></tr></thead><tbody>{rows}</tbody></table></figure>
      <div class="wp-block-buttons">{btn(ctx.url('/pickleball/'), 'Pickleball', 'is-style-sun')}{btn(ctx.url('/badminton/'), 'Badminton', 'is-style-outline')}</div>
    </div>
    <figure class="wp-block-image fs-blob wp-block-column"><img src="{ctx.img('pickleball_men')}" alt="Pickleball players at PRC" loading="lazy"></figure>
  </div>
</section>"""


def award(ctx):
    return f"""<section class="fs-award wp-block-group alignfull" aria-label="Award">
  <div class="fs-wrap fs-award__in">
    <img src="{ctx.img('facility_award')}" alt="Andy with the facility award" loading="lazy" width="640" height="480">
    <div><p class="fs-eyebrow">Recognised</p><h2>{e(ctx.facts['award'])}</h2><p>Proudly independent, family run and solar powered since 2012.</p></div>
  </div>
</section>"""


def post_card(ctx, p):
    img = p.get("featured_image")
    media = f'<img src="{ctx.img(img)}" alt="" loading="lazy">' if img else f'<img class="is-logo" src="{ctx.img("logo")}" alt="" loading="lazy">'
    return f"""<article class="fs-card fs-post">
  <a class="fs-card__img" href="{ctx.url(p['path'])}" tabindex="-1" aria-hidden="true">{media}</a>
  <div class="fs-card__body">
    <time class="wp-block-post-date" datetime="{e(p['date'][:10])}">{fmt_date(p['date'])}</time>
    <h3 class="wp-block-post-title fs-card__title"><a href="{ctx.url(p['path'])}">{e(p['title'])}</a></h3>
    <div class="wp-block-post-excerpt"><p class="wp-block-post-excerpt__excerpt">{e(p['excerpt'])}</p></div>
  </div>
</article>"""


def news(ctx):
    posts = (ctx.posts_in("news") or ctx.posts)[:3]
    return f"""<section class="fs-news wp-block-group alignfull" aria-labelledby="news-h">
  <div class="fs-wrap">
    <div class="fs-head"><div><p class="fs-eyebrow">What is happening</p><h2 id="news-h">Latest news</h2></div><a class="fs-more" href="{ctx.url('/news/')}">All news <span aria-hidden="true">&rarr;</span></a></div>
    <div class="wp-block-query"><div class="fs-grid fs-grid--3 wp-block-post-template">{''.join(post_card(ctx, p) for p in posts)}</div></div>
  </div>
</section>"""


def visit_block(ctx):
    f = ctx.facts
    hours = "".join(f"<li><span>{e(h['label'])}</span><strong>{e(h['value'])}</strong></li>" for h in f["hours"])
    return f"""<section class="fs-visit wp-block-group alignfull" aria-labelledby="visit-h">
  <div class="fs-wrap wp-block-columns">
    <div class="wp-block-column">
      <p class="fs-eyebrow">Come and see us</p>
      <h2 id="visit-h">Visit PRC</h2>
      <ul class="fs-hours fs-hours--big">{hours}</ul>
      <p><a class="fs-big-link" href="{ctx.phone_href}">{e(ctx.phone)}</a><br><a href="mailto:{ctx.email}">{e(ctx.email)}</a></p>
      <p>{e(ctx.address_line)}<br>{e(f['address']['note'])}</p>
      <div class="wp-block-buttons">{btn(ctx.map_link, 'Get directions', 'is-style-outline', True)}{btn(ctx.url('/visit/'), 'Visit page', 'is-style-sun')}</div>
    </div>
    <div class="wp-block-column fs-map"><iframe title="Map of Princeton Racquet Club" src="{ctx.map_embed_url}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>
  </div>
</section>"""


def closing_cta(ctx, heading="Ready for a first serve?"):
    return f"""<section class="fs-cta wp-block-group alignfull" aria-label="Get started">
  <div class="fs-wrap fs-cta__in">
    <div><h2>{e(heading)}</h2><p>Book a court, register for a program or call the front desk.</p></div>
    <div class="wp-block-buttons">{btn(ctx.book_url, 'Book a court', 'is-style-sun', True)}{btn(ctx.register_url, 'Register', 'is-style-white', True)}{btn(ctx.phone_href, 'Call ' + ctx.phone, 'is-style-outline-light')}</div>
  </div>
</section>"""


# ------------------------------------------------------------------ templates

def front_page(ctx):
    quick = [
        ("Book a court", "Reserve on CourtReserve", ctx.book_url, True),
        ("Register", "Programs and lessons", ctx.register_url, True),
        ("Call us", ctx.phone, ctx.phone_href, False),
        ("Directions", "Raymond Road, Princeton", ctx.map_link, True),
    ]
    q = "".join(
        f'<li><a href="{h}"{" " + EXT if x else ""}><strong>{e(t)}</strong><span>{e(s)}</span></a></li>' for t, s, h, x in quick
    )
    return f"""<section class="fs-hero wp-block-group alignfull">
  <div class="fs-wrap fs-hero__in">
    <div class="fs-hero__text">
      <p class="fs-eyebrow">Princeton and South Brunswick, NJ</p>
      <h1>Every player starts with a first serve.</h1>
      <p class="fs-lead">Friendly tennis lessons, camps and clinics for ages 4 and up, plus adult programs, pickleball and badminton. 16 courts, indoors and out.</p>
      <div class="wp-block-buttons">{btn('#programs', 'Find a program', 'is-style-coral')}{btn(ctx.book_url, 'Book a court', 'is-style-sun', True)}{btn(ctx.register_url, 'Register', 'is-style-outline', True)}</div>
    </div>
    <figure class="wp-block-image fs-hero__img"><img src="{ctx.img('hero_juniors_outdoor')}" alt="Juniors playing on the outdoor courts at PRC" width="1600" height="1200"><span class="fs-ball fs-ball--a" aria-hidden="true"></span><span class="fs-ball fs-ball--b" aria-hidden="true"></span></figure>
  </div>
</section>
<ul class="fs-quick fs-wrap">{q}</ul>
{wave('cream','white')}
{chooser(ctx)}
{wave('white','sky', kind='b')}
{spotlights(ctx)}
{wave('sky','cream')}
{steps(ctx)}
{wave('cream','green', kind='b')}
{facilities(ctx)}
{wave('green','sun')}
{paddle(ctx)}
{wave('sun','cream', kind='b')}
{award(ctx)}
{news(ctx)}
{visit_block(ctx)}
{closing_cta(ctx)}"""


def crumbs(ctx, page):
    parts = "".join(f'<li><a href="{u}">{e(t)}</a></li>' for t, u in ctx.breadcrumbs(page))
    return f'<nav class="fs-crumbs" aria-label="Breadcrumb"><ol>{parts}<li aria-current="page">{e(page["title"])}</li></ol></nav>'


def page_head(ctx, page, kicker=None):
    return f"""<section class="fs-pagehead wp-block-group alignfull">
  <div class="fs-wrap">{crumbs(ctx, page)}<h1 class="wp-block-post-title">{e(page['title'])}</h1></div>
</section>{wave('sky','cream')}"""


def seasons(ctx, page):
    for audience, items in ctx.schedules.items():
        if any(p == page["path"] for _, p in items):
            links = "".join(
                f'<li><a href="{ctx.url(p)}"{" aria-current=page" if p == page["path"] else ""}>{e(l)}</a></li>' for l, p in items
            )
            return f'<nav class="fs-seasons" aria-label="Choose a season"><span>{audience.title()} schedule</span><ul>{links}</ul></nav>'
    return ""


def subnav(ctx, page):
    kids = ctx.children(page)
    par = ctx.parent(page)
    sibs = ctx.children(par) if par else []
    show = kids or sibs
    if not show:
        return ""
    title = "In this section" if kids else f"More in {par['title']}"
    li = "".join(
        f'<li><a href="{ctx.url(p["path"])}"{" aria-current=page" if p["id"] == page["id"] else ""}>{e(p["title"])}</a></li>' for p in show
    )
    return f'<aside class="fs-subnav" aria-label="{title}"><h2>{title}</h2><ul>{li}</ul></aside>'


def page(ctx, page, before=""):
    img = page.get("featured_image")
    fig = ""
    stem = (img or "").rsplit("/", 1)[-1].rsplit(".", 1)[0][:9] or "~~none~~"
    if img and "Logo" not in img and stem not in page["content"]:
        fig = f'<figure class="wp-block-image fs-feature"><img src="{ctx.img(img)}" alt="" loading="eager"></figure>'
    return f"""{page_head(ctx, page)}
<div class="fs-wrap fs-page">
  {seasons(ctx, page)}
  {fig}
  {before}
  <article class="entry-content wp-block-post-content">{ctx.content(page)}</article>
  {subnav(ctx, page)}
</div>
{closing_cta(ctx)}"""


def page_membership(ctx, p):
    cards = "".join(
        f'<li class="tone-{TONES[i]}"><span>{e(x["label"])}</span><strong>{e(x["price"])}</strong><small>per year</small></li>'
        for i, x in enumerate(ctx.facts["membership"]["premier"])
    )
    before = f'<div class="fs-prices"><p class="fs-eyebrow">Premier Membership</p><ul>{cards}</ul></div>'
    return page(ctx, p, before)


def page_visit(ctx, p):
    f = ctx.facts
    hours = "".join(f"<li><span>{e(h['label'])}</span><strong>{e(h['value'])}</strong></li>" for h in f["hours"])
    before = f"""<div class="fs-visitcards">
  <div class="fs-infocard tone-sky"><h2>Call</h2><a class="fs-big-link" href="{ctx.phone_href}">{e(ctx.phone)}</a><a href="mailto:{ctx.email}">{e(ctx.email)}</a></div>
  <div class="fs-infocard tone-sun"><h2>Hours</h2><ul class="fs-hours fs-hours--big">{hours}</ul></div>
  <div class="fs-infocard tone-court"><h2>Find us</h2><p>{e(ctx.address_line)}</p><p class="fs-small">{e(f['address']['note'])}</p><a href="{ctx.map_link}" {EXT}>Open in Maps</a></div>
</div>
<div class="fs-map fs-map--wide"><iframe title="Map of Princeton Racquet Club" src="{ctx.map_embed_url}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>"""
    return page(ctx, p, before)


def single(ctx, post):
    cats = {c["slug"]: c["name"] for c in ctx.categories}
    pills = "".join(f'<a class="fs-pill tone-sky" href="{ctx.url("/category/" + c + "/")}">{e(cats[c])}</a>' for c in post["categories"] if c in cats)
    idx = next((i for i, p in enumerate(ctx.posts) if p["slug"] == post["slug"]), 0)
    newer = ctx.posts[idx - 1] if idx > 0 else None
    older = ctx.posts[idx + 1] if idx + 1 < len(ctx.posts) else None
    pn = ""
    if newer:
        pn += f'<a class="fs-pn" href="{ctx.url(newer["path"])}"><small>Newer</small><span>{e(newer["title"])}</span></a>'
    if older:
        pn += f'<a class="fs-pn fs-pn--next" href="{ctx.url(older["path"])}"><small>Older</small><span>{e(older["title"])}</span></a>'
    more = "".join(post_card(ctx, p) for p in ctx.posts_in("news")[:3] if p["slug"] != post["slug"])
    fi = post.get("featured_image")
    fstem = (fi or "").rsplit("/", 1)[-1].rsplit(".", 1)[0][:9] or "~~none~~"
    fig = f'<figure class="wp-block-image fs-feature"><img src="{ctx.img(fi)}" alt="" loading="eager"></figure>' if fi and fstem not in post["content"] else ""
    return f"""<section class="fs-pagehead wp-block-group alignfull"><div class="fs-wrap">
  <nav class="fs-crumbs" aria-label="Breadcrumb"><ol><li><a href="{ctx.url('/')}">Home</a></li><li><a href="{ctx.url('/news/')}">News</a></li></ol></nav>
  <h1 class="wp-block-post-title">{e(post['title'])}</h1>
  <p class="fs-meta"><time class="wp-block-post-date" datetime="{e(post['date'][:10])}">{fmt_date(post['date'])}</time> {pills}</p></div></section>{wave('sky','cream')}
<div class="fs-wrap fs-page fs-page--post">
  {fig}
  <article class="entry-content wp-block-post-content">{ctx.content(post)}</article>
  <nav class="fs-pns" aria-label="More posts">{pn}</nav>
</div>
<section class="fs-news wp-block-group alignfull"><div class="fs-wrap"><h2>More news</h2><div class="fs-grid fs-grid--3">{more}</div></div></section>
{closing_cta(ctx)}"""


def archive(ctx, title, posts, intro):
    cur = ctx.current
    links = f'<li><a href="{ctx.url("/news/")}"{" aria-current=page" if cur == "/news/" else ""}>All news</a></li>' + "".join(
        f'<li><a href="{ctx.url("/category/" + c["slug"] + "/")}"{" aria-current=page" if cur == "/category/" + c["slug"] + "/" else ""}>{e(c["name"])}</a></li>'
        for c in ctx.categories if c["slug"] != "news"
    )
    shown = posts[:36]
    return f"""<section class="fs-pagehead wp-block-group alignfull"><div class="fs-wrap">
  <nav class="fs-crumbs" aria-label="Breadcrumb"><ol><li><a href="{ctx.url('/')}">Home</a></li><li aria-current="page">{e(title)}</li></ol></nav>
  <h1 class="wp-block-post-title">{e(title)}</h1>{f'<p class="fs-lead">{e(intro)}</p>' if intro else ''}</div></section>{wave('sky','cream')}
<div class="fs-wrap fs-page">
  <nav class="fs-filter" aria-label="Filter by category"><ul>{links}</ul></nav>
  <div class="wp-block-query"><div class="fs-grid fs-grid--3 wp-block-post-template">{''.join(post_card(ctx, p) for p in shown)}</div></div>
  <p class="fs-small fs-center">Showing the {len(shown)} most recent of {len(posts)} posts.</p>
</div>
{closing_cta(ctx)}"""

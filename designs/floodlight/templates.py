"""Floodlight: a night session at the indoor club. See MIGRATION.md."""
from html import escape as e

from datetime import datetime

# Facts used by the live status line. Source: site.json facts.hours (Eastern time).
HOURS_ATTRS = 'data-open="06:30" data-close-weekday="23:00" data-close-weekend="22:00"'


def fmt_date(iso, style="long"):
    d = datetime.fromisoformat(iso)
    if style == "short":
        return d.strftime("%b %-d")
    return d.strftime("%B %-d, %Y")


def head_extra(ctx):
    return (
        '<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Manrope:wght@300;400;500;600;700;800'
        '&family=Syne:wght@500;600;700;800&display=swap">'
        '<meta name="color-scheme" content="dark">'
        '<meta name="theme-color" content="#060a13">'
        "<script>document.documentElement.classList.add('js');"
        "setTimeout(function(){if(!window.__prcReady)document.documentElement.classList.add('no-motion-js')},4000)</script>"
    )


# ------------------------------------------------------------------ small parts

def btn(href, label, style="primary", external=True, cls=""):
    ext = ' target="_blank" rel="noopener"' if external else ""
    return (
        f'<div class="wp-block-button is-style-{style} {cls}"><a class="wp-block-button__link wp-element-button" '
        f'href="{href}"{ext}>{e(label)}</a></div>'
    )


def eyebrow(text):
    return f'<p class="prc-eyebrow"><span class="prc-eyebrow__dot" aria-hidden="true"></span>{e(text)}</p>'


def heading(kicker, title, lead=None, tag="h2"):
    lead_html = f'<p class="prc-lead">{e(lead)}</p>' if lead else ""
    return (
        f'<header class="prc-heading reveal">{eyebrow(kicker)}<{tag} class="wp-block-heading">{e(title)}</{tag}>'
        f'<span class="trace-line" aria-hidden="true"></span>{lead_html}</header>'
    )


def status_chip(cls=""):
    return (
        f'<p class="prc-status {cls}" data-status {HOURS_ATTRS} aria-live="polite">'
        '<span class="prc-status__lamp" aria-hidden="true"></span>'
        '<span class="prc-status__text">Indoor courts: weekdays 6:30 am to 11:00 pm</span></p>'
    )


def cat_names(ctx, post):
    names = {c["slug"]: c["name"] for c in ctx.site["categories"]}
    return [names[s] for s in post["categories"] if s in names and s != "uncategorized"]


def post_card(ctx, p, i=0, big=False):
    img = ctx.media(p["featured_image"]) if p.get("featured_image") else ctx.img("hero_indoor_hall")
    cats = "".join(f'<li>{e(n)}</li>' for n in cat_names(ctx, p)[:2])
    cats_html = f'<ul class="prc-chips">{cats}</ul>' if cats else ""
    return f"""<li class="wp-block-post prc-news-card reveal{' is-big' if big else ''}" style="--i:{i}" data-tilt>
<a class="prc-news-card__link" href="{ctx.url(p['path'])}">
<figure class="wp-block-post-featured-image"><img src="{img}" alt="" loading="lazy" decoding="async"><span class="prc-moon" aria-hidden="true"></span></figure>
<div class="prc-news-card__body">
<p class="wp-block-post-date"><time datetime="{p['date'][:10]}">{fmt_date(p['date'])}</time></p>
<h3 class="wp-block-post-title">{e(p['title'])}</h3>
<div class="wp-block-post-excerpt">{e(p['excerpt'])}</div>
{cats_html}
</div></a></li>"""


def menu_item(ctx, item):
    cur = ' aria-current="page"' if ctx.is_current(item["path"]) and item["path"] != "/" else ""
    if not item["children"]:
        return f'<li class="wp-block-navigation-item"><a class="wp-block-navigation-item__content" href="{ctx.url(item["path"])}"{cur}>{e(item["title"])}</a></li>'
    subs = "".join(
        f'<li class="wp-block-navigation-item"><a class="wp-block-navigation-item__content" href="{ctx.url(c["path"])}">{e(c["title"])}</a></li>'
        for c in item["children"]
    )
    return f"""<li class="wp-block-navigation-item has-child">
<a class="wp-block-navigation-item__content" href="{ctx.url(item['path'])}"{cur}>{e(item['title'])}</a>
<button class="wp-block-navigation-submenu__toggle" aria-expanded="false" aria-label="Show {e(item['title'])} submenu"><svg width="10" height="10" viewBox="0 0 10 10" aria-hidden="true"><path d="M1 3l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.6"/></svg></button>
<ul class="wp-block-navigation__submenu-container">{subs}</ul></li>"""


# ------------------------------------------------------------------ header / footer

def header(ctx):
    a = ctx.alert
    items = "".join(menu_item(ctx, i) for i in ctx.nav)
    logo = ctx.img("logo")
    return f"""<div class="prc-alert"><a href="{a['url']}"><span class="prc-alert__tag">Notice</span> {e(a['text'])}</a></div>
<header class="prc-header wp-block-group" id="site-header">
<div class="prc-header__bar">
<a class="prc-brand wp-block-site-logo" href="{ctx.url('/')}" aria-label="{e(ctx.facts['name'])}, home">
<span class="prc-brand__crest"><img src="{logo}" alt="" width="44" height="44"></span>
<span class="prc-brand__word"><strong>Princeton</strong><span>Racquet Club</span></span></a>
<button class="prc-burger" aria-expanded="false" aria-controls="prc-nav"><span class="screen-reader-text">Menu</span><span class="prc-burger__bars" aria-hidden="true"></span></button>
<nav class="prc-nav wp-block-navigation" id="prc-nav" aria-label="Primary"><ul class="wp-block-navigation__container">{items}</ul>
<div class="prc-nav__cta"><a class="prc-phone" href="{ctx.phone_href}">{e(ctx.phone)}</a>
<div class="wp-block-buttons">{btn(ctx.book_url, 'Book a court')}</div></div></nav>
</div>
<div class="prc-header__status">{status_chip()}</div>
</header>"""


def footer(ctx):
    f = ctx.facts
    dirs = ""
    for item in ctx.nav:
        kids = item["children"] or []
        sub = "".join(f'<li><a href="{ctx.url(c["path"])}">{e(c["title"])}</a></li>' for c in kids)
        dirs += f'<div class="wp-block-column"><h3 class="prc-foot__h"><a href="{ctx.url(item["path"])}">{e(item["title"])}</a></h3>' + (f"<ul>{sub}</ul>" if sub else "") + "</div>"
    hours = "".join(f'<li><span>{e(h["label"])}</span><b>{e(h["value"])}</b></li>' for h in f["hours"])
    return f"""<footer class="prc-footer wp-block-group alignfull">
<div class="prc-footer__word" aria-hidden="true">PRC</div>
<div class="prc-footer__inner">
<div class="prc-footer__top wp-block-columns">
<div class="wp-block-column prc-footer__about">
<p class="prc-eyebrow"><span class="prc-eyebrow__dot" aria-hidden="true"></span>See you under the lights</p>
<p class="prc-footer__big">{e(f['name'])}</p>
{status_chip('prc-status--foot')}
<div class="wp-block-buttons">{btn(ctx.book_url, 'Book a court')}{btn(ctx.register_url, 'Register or log in', 'outline')}</div>
</div>
<div class="wp-block-column"><h3 class="prc-foot__h">Hours</h3><ul class="prc-footer__hours">{hours}</ul>
<p class="prc-small">Indoor season {e(f['seasons']['indoor'])}. Outdoor season {e(f['seasons']['outdoor'])}.</p></div>
<div class="wp-block-column"><h3 class="prc-foot__h">Reach us</h3>
<p><a href="{ctx.phone_href}">{e(ctx.phone)}</a><br><a href="mailto:{f['email']}">{e(f['email'])}</a></p>
<p>{e(ctx.address_line)}<br><span class="prc-small">{e(f['address']['note'])}</span></p>
<p><a href="{ctx.map_link}" target="_blank" rel="noopener">Directions</a> &nbsp;/&nbsp; <a href="{ctx.book_url}" target="_blank" rel="noopener">{e(f['booking']['label'])}</a></p></div>
</div>
<nav class="prc-footer__dir wp-block-columns" aria-label="Site directory">{dirs}</nav>
<div class="prc-footer__bottom"><p>&copy; 2026 Princeton Racquet Club</p>
<p>Proprietors: {e(' and '.join(f['proprietors']))}</p></div>
</div></footer>"""


# ------------------------------------------------------------------ home

def hero(ctx):
    return f"""<section class="prc-hero wp-block-cover alignfull" id="top" data-hero>
<div class="prc-hero__media" aria-hidden="true">
<img class="prc-hero__img prc-hero__img--dim" src="{ctx.img('hero_indoor_wide')}" alt="" fetchpriority="high">
<img class="prc-hero__img prc-hero__img--lit" src="{ctx.img('hero_indoor_wide')}" alt="">
<div class="prc-hero__glow"></div>
</div>
<canvas class="prc-hero__lights" aria-hidden="true"></canvas>
<div class="prc-hero__shade" aria-hidden="true"></div>
<div class="prc-hero__inner wp-block-cover__inner-container">
{eyebrow('Indoor courts lit until 11:00 pm on weekdays')}
<h1 class="wp-block-heading prc-hero__title"><span class="line"><span>The night</span></span> <span class="line"><span>session</span></span> <span class="line"><span class="glow">is on.</span></span></h1>
<p class="prc-hero__lede">Princeton Racquet Club has six indoor courts under the lights, ten more outdoors, and a front desk that answers the phone. Tennis, pickleball and badminton, booked on CourtReserve.</p>
<div class="wp-block-buttons prc-hero__cta">{btn(ctx.book_url, 'Book a court')}{btn(ctx.register_url, 'Register', 'outline')}</div>
<p class="prc-weather" data-weather hidden><span class="prc-weather__q"></span> <span class="prc-weather__a"></span></p>
</div>
<p class="prc-hero__hint" aria-hidden="true"><span class="hint-pointer">Move the light</span><span class="hint-touch">The light drifts</span></p>
</section>"""


def stats_section(ctx):
    cells = ""
    for i, s in enumerate(ctx.curated["stats"]):
        cells += f'<li class="prc-stat reveal" style="--i:{i}"><b class="prc-stat__n" data-count>{e(s["value"])}</b><span>{e(s["label"])}</span></li>'
    return f'<section class="prc-stats wp-block-group alignfull" id="facts"><ul class="prc-stats__list">{cells}</ul></section>'


def facilities_section(ctx):
    feats = ""
    for i, fe in enumerate(ctx.curated["facility_features"]):
        feats += f'<li class="prc-glass reveal" style="--i:{i % 4}" data-tilt><h3>{e(fe["title"])}</h3><p>{e(fe["text"])}</p></li>'
    c = ctx.facts["courts"]
    return f"""<section class="prc-section prc-facilities wp-block-group alignfull" id="facilities">
<div class="prc-wrap">
{heading('The grounds', 'Two seasons, sixteen courts, one address', 'Indoors from September to May, outdoors from April to October.')}
<div class="prc-split wp-block-columns">
<article class="prc-feature wp-block-column prc-glass reveal" data-tilt>
<figure class="wp-block-image"><img src="{ctx.img('hero_indoor_hall')}" alt="The indoor hall at Princeton Racquet Club" loading="lazy"></figure>
<div class="prc-feature__body"><p class="prc-tag">Indoor</p><h3>{c['indoor']['count']} indoor courts</h3><p>{e(c['indoor']['surface'])}. Courts 1 and 2 are also lined for pickleball and badminton. Open until 11:00 pm on weekdays and 10:00 pm on weekends.</p>
<p><a class="prc-arrow" href="{ctx.url('/about-us/facilities-and-features/indoor-complex/')}">Indoor complex and rates</a></p></div></article>
<article class="prc-feature wp-block-column prc-glass reveal" style="--i:1" data-tilt>
<figure class="wp-block-image"><img src="{ctx.img('clay_courts')}" alt="Har-Tru clay courts at Princeton Racquet Club" loading="lazy"></figure>
<div class="prc-feature__body"><p class="prc-tag">Outdoor</p><h3>{c['outdoor_clay']['count']} clay and {c['outdoor_hard']['count']} hard courts</h3><p>{e(c['outdoor_clay']['surface'])} and {e(c['outdoor_hard']['surface'])}, open 6:30 am to dusk daily.</p>
<p><a class="prc-arrow" href="{ctx.url('/about-us/facilities-and-features/outdoor-complex/')}">Outdoor complex</a></p></div></article>
</div>
<ul class="prc-feats">{feats}</ul>
</div></section>"""


def programs_section(ctx):
    cards = ""
    for i, p in enumerate(ctx.curated["programs"]):
        cards += f"""<li class="prc-program prc-glass reveal" style="--i:{i % 3}" data-audience="{p['audience']}" data-tilt>
<a href="{ctx.url(p['path'])}"><figure><img src="{ctx.media(p['image'])}" alt="" loading="lazy"></figure>
<div><p class="prc-tag">{e(p['ages'])}</p><h3>{e(p['title'])}</h3><p>{e(p['summary'])}</p><span class="prc-arrow">Learn more</span></div></a></li>"""
    return f"""<section class="prc-section prc-programs wp-block-group alignfull" id="programs">
<div class="prc-wrap">
{heading('Programs', 'Pick your court time', 'Lessons, clinics, leagues and camp for every age, run by Tennis Network professionals.')}
<div class="prc-filter" role="group" aria-label="Filter programs" hidden>
<button type="button" class="is-on" data-filter="all" aria-pressed="true">All</button>
<button type="button" data-filter="juniors" aria-pressed="false">Juniors</button>
<button type="button" data-filter="adults" aria-pressed="false">Adults</button>
<button type="button" data-filter="multi" aria-pressed="false">Pickleball and badminton</button></div>
<ul class="prc-program-grid">{cards}</ul>
</div></section>"""


def session_section(ctx):
    s = ctx.curated["current_session"]
    return f"""<section class="prc-session wp-block-group alignfull" id="session">
<div class="prc-session__inner prc-wrap reveal">
<div><p class="prc-eyebrow"><span class="prc-eyebrow__dot" aria-hidden="true"></span>Now enrolling</p>
<h2 class="wp-block-heading">{e(s['name'])}</h2><p class="prc-session__dates">{e(s['dates'])}</p></div>
<div class="wp-block-buttons">{btn(ctx.url(s['juniors_path']), 'Junior schedule', 'primary', False)}{btn(ctx.url(s['adults_path']), 'Adult schedule', 'outline', False)}{btn(ctx.register_url, 'Register', 'outline')}</div>
</div></section>"""


def racquet_section(ctx):
    return f"""<section class="prc-section prc-racquet wp-block-group alignfull" id="pickleball">
<div class="prc-racquet__bg" aria-hidden="true"><img src="{ctx.img('pickleball_men')}" alt="" loading="lazy"></div>
<div class="prc-wrap prc-racquet__inner">
{heading('Beyond tennis', 'Pickleball and badminton, same lights')}
<div class="prc-split wp-block-columns">
<article class="wp-block-column prc-glass reveal" data-tilt><p class="prc-tag">Courts 1 and 2</p><h3>Pickleball</h3><p>Supervised play, open play and court rentals in the Barn and on Court 2. Every player has a free CourtReserve account; Premier Members get lower rates.</p><p><a class="prc-arrow" href="{ctx.url('/pickleball/')}">Pickleball details</a></p></article>
<article class="wp-block-column prc-glass reveal" style="--i:1" data-tilt><p class="prc-tag">With Coach Kul</p><h3>Badminton</h3><p>Two private courts lined for badminton, open time, seasonal contracts and coaching.</p><p><a class="prc-arrow" href="{ctx.url('/badminton/')}">Badminton details</a></p></article>
</div></div></section>"""


def news_section(ctx):
    cards = "".join(post_card(ctx, p, i % 3, big=(i == 0)) for i, p in enumerate(ctx.posts[:5]))
    return f"""<section class="prc-section prc-news wp-block-group alignfull" id="news">
<div class="prc-wrap wp-block-query">
{heading('Club news', 'After hours at PRC')}
<ul class="prc-news-grid wp-block-post-template">{cards}</ul>
<p class="prc-center"><a class="prc-arrow" href="{ctx.url('/news/')}">All news</a></p>
</div></section>"""


def award_section(ctx):
    return f"""<section class="prc-award wp-block-group alignfull" id="award">
<div class="prc-wrap prc-award__inner reveal">
<figure class="wp-block-image prc-award__img"><img src="{ctx.img('facility_award')}" alt="Accepting the USTA Outstanding Facility Award" loading="lazy"></figure>
<div><p class="prc-eyebrow"><span class="prc-eyebrow__dot" aria-hidden="true"></span>Recognised</p><h2 class="wp-block-heading">{e(ctx.facts['award'])}</h2>
<p>A solar powered, family run club. {e(ctx.facts['sustainability'])}.</p></div>
</div></section>"""


def visit_section(ctx, standalone=False):
    f = ctx.facts
    hours = "".join(f'<li><span>{e(h["label"])}</span><b>{e(h["value"])}</b></li>' for h in f["hours"])
    return f"""<section class="prc-section prc-visit wp-block-group alignfull" id="visit">
<div class="prc-wrap">
{heading('Visit', 'Find the lights off Route 1')}
<div class="prc-visit__grid wp-block-columns">
<div class="wp-block-column prc-glass reveal"><h3>Hours</h3><ul class="prc-footer__hours">{hours}</ul>{status_chip()}
<h3>Contact</h3><p><a href="{ctx.phone_href}">{e(ctx.phone)}</a><br><a href="mailto:{f['email']}">{e(f['email'])}</a></p>
<p>{e(ctx.address_line)}<br><span class="prc-small">{e(f['address']['note'])}</span></p>
<div class="wp-block-buttons">{btn(ctx.book_url, 'Book a court')}{btn(ctx.map_link, 'Directions', 'outline')}</div></div>
<div class="wp-block-column prc-map reveal" style="--i:1"><iframe title="Map of Princeton Racquet Club" src="{ctx.map_embed_url}" loading="lazy" referrerpolicy="no-referrer"></iframe></div>
</div></div></section>"""


def front_page(ctx):
    return "".join([
        hero(ctx), stats_section(ctx), facilities_section(ctx), programs_section(ctx), session_section(ctx),
        racquet_section(ctx), news_section(ctx), award_section(ctx), visit_section(ctx),
    ])


# ------------------------------------------------------------------ inner pages

def crumbs(ctx, page):
    parts = "".join(f'<li><a href="{u}">{e(t)}</a></li>' for t, u in ctx.breadcrumbs(page))
    return f'<nav class="prc-crumbs" aria-label="Breadcrumb"><ol>{parts}<li aria-current="page">{e(page["title"])}</li></ol></nav>'


def page_head(ctx, page, image=None, kicker="Princeton Racquet Club"):
    img = image if image is not None else (ctx.media(page["featured_image"]) if page.get("featured_image") else "")
    if img and page.get("featured_image") and page["featured_image"].split("/")[-1].rsplit(".", 1)[0] in page["content"]:
        img = ""
    fig = f'<figure class="prc-pagehead__img wp-block-post-featured-image"><img src="{img}" alt="" decoding="async"></figure>' if img else ""
    return f"""<section class="prc-pagehead wp-block-group alignfull{' has-image' if img else ''}">
<div class="prc-wrap prc-pagehead__inner">
<div class="prc-pagehead__text">{crumbs(ctx, page)}{eyebrow(kicker)}<h1 class="wp-block-post-title">{e(page['title'])}</h1></div>{fig}</div></section>"""


def season_tabs(ctx, page):
    for group, tabs in ctx.schedules.items():
        if any(path == page["path"] for _, path in tabs):
            label = "Junior schedule" if group == "juniors" else "Adult schedule"
            li = "".join(
                f'<li><a href="{ctx.url(path)}"{" aria-current=\"page\"" if path == page["path"] else ""}>{n}</a></li>' for n, path in tabs
            )
            return f'<nav class="prc-seasons" aria-label="Season"><span>{label}</span><ul>{li}</ul></nav>'
    return ""


def subnav(ctx, page):
    kids = ctx.children(page)
    parent = ctx.parent(page)
    title = "In this section"
    if kids:
        items = kids
    elif parent:
        items = ctx.children(parent)
        title = f"More in {parent['title']}"
    else:
        items = []
    if not items:
        return ""
    li = "".join(
        f'<li><a href="{ctx.url(c["path"])}"{" aria-current=\"page\"" if c["id"] == page["id"] else ""}>{e(c["title"])}</a></li>' for c in items
    )
    return f'<nav class="prc-subnav" aria-label="{e(title)}"><h2>{e(title)}</h2><ul>{li}</ul></nav>'


def closing_cta(ctx, heading_text="Ready for your night session?"):
    return f"""<section class="prc-cta wp-block-group alignfull"><div class="prc-wrap prc-cta__inner reveal">
<h2 class="wp-block-heading">{e(heading_text)}</h2>
<p>Call the front desk on <a href="{ctx.phone_href}">{e(ctx.phone)}</a> or book online.</p>
<div class="wp-block-buttons">{btn(ctx.book_url, 'Book a court')}{btn(ctx.register_url, 'Register', 'outline')}</div></div></section>"""


def page(ctx, page):
    return f"""{page_head(ctx, page)}
<article class="prc-article prc-wrap wp-block-group">
{season_tabs(ctx, page)}
<div class="prc-article__grid">
<div class="entry-content wp-block-post-content">{ctx.content(page)}</div>
<aside class="prc-aside">{subnav(ctx, page)}</aside>
</div></article>
{closing_cta(ctx)}"""


def page_membership(ctx, page):
    f = ctx.facts
    plans = "".join(
        f'<li class="prc-plan prc-glass reveal" style="--i:{i}" data-tilt><p class="prc-tag">Premier {e(p["label"])}</p><p class="prc-plan__price">{e(p["price"])}<span>per year</span></p></li>'
        for i, p in enumerate(f["membership"]["premier"])
    )
    return f"""{page_head(ctx, page, kicker='Membership')}
<article class="prc-article prc-wrap wp-block-group">
<section class="prc-plans"><p class="prc-plans__lead">Premier Membership, per year. Optional, and prices include tax.</p><ul>{plans}</ul></section>
<div class="prc-article__grid"><div class="entry-content wp-block-post-content">{ctx.content(page)}</div>
<aside class="prc-aside">{subnav(ctx, page)}</aside></div></article>
{closing_cta(ctx, 'Join before the next session')}"""


def page_visit(ctx, page):
    return f"""{page_head(ctx, page, kicker='Visit')}
<article class="prc-article prc-wrap wp-block-group">
{status_chip('prc-status--big')}
<div class="prc-article__grid"><div class="entry-content wp-block-post-content">{ctx.content(page)}</div>
<aside class="prc-aside"><div class="prc-map"><iframe title="Map of Princeton Racquet Club" src="{ctx.map_embed_url}" loading="lazy" referrerpolicy="no-referrer"></iframe></div>
<p><a class="prc-arrow" href="{ctx.map_link}" target="_blank" rel="noopener">Open in Google Maps</a></p></aside></div></article>
{closing_cta(ctx, 'Come see the courts')}"""


def single(ctx, post):
    names = {c["slug"]: c["name"] for c in ctx.categories}
    cats = "".join(f'<li><a href="{ctx.url("/category/" + s + "/")}">{e(names[s])}</a></li>' for s in post["categories"] if s in names)
    posts = ctx.posts
    idx = next((i for i, p in enumerate(posts) if p["id"] == post["id"]), None)
    nav = ""
    if idx is not None:
        newer = posts[idx - 1] if idx > 0 else None
        older = posts[idx + 1] if idx + 1 < len(posts) else None
        nav = '<nav class="prc-prevnext" aria-label="More news">'
        nav += f'<a class="prev" href="{ctx.url(older["path"])}"><span>Older</span>{e(older["title"])}</a>' if older else "<span></span>"
        nav += f'<a class="next" href="{ctx.url(newer["path"])}"><span>Newer</span>{e(newer["title"])}</a>' if newer else ""
        nav += "</nav>"
    img = ctx.media(post["featured_image"]) if post.get("featured_image") else ""
    if img and post["featured_image"].split("/")[-1].rsplit(".", 1)[0] in post["content"]:
        img = ""
    fig = f'<figure class="prc-pagehead__img wp-block-post-featured-image"><img src="{img}" alt="" decoding="async"></figure>' if img else ""
    return f"""<section class="prc-pagehead wp-block-group alignfull{' has-image' if img else ''}"><div class="prc-wrap prc-pagehead__inner">
<div class="prc-pagehead__text"><nav class="prc-crumbs" aria-label="Breadcrumb"><ol><li><a href="{ctx.url('/')}">Home</a></li><li><a href="{ctx.url('/news/')}">News</a></li></ol></nav>
<p class="wp-block-post-date"><time datetime="{post['date'][:10]}">{fmt_date(post['date'])}</time></p>
<h1 class="wp-block-post-title">{e(post['title'])}</h1>{f'<ul class="prc-chips">{cats}</ul>' if cats else ''}</div>{fig}</div></section>
<article class="prc-article prc-wrap prc-article--post wp-block-group"><div class="entry-content wp-block-post-content">{ctx.content(post)}</div>{nav}</article>
{closing_cta(ctx, 'Book your next court')}"""


def archive(ctx, title, posts, intro):
    pills = f'<li><a href="{ctx.url("/news/")}"{" aria-current=\"page\"" if ctx.current == "/news/" else ""}>All</a></li>' + "".join(
        f'<li><a href="{ctx.url("/category/" + c["slug"] + "/")}"{" aria-current=\"page\"" if ctx.current == "/category/" + c["slug"] + "/" else ""}>{e(c["name"])}</a></li>'
        for c in ctx.categories
    )
    cards = "".join(post_card(ctx, p, i % 3) for i, p in enumerate(posts))
    return f"""<section class="prc-pagehead wp-block-group alignfull"><div class="prc-wrap prc-pagehead__inner"><div class="prc-pagehead__text">
<nav class="prc-crumbs" aria-label="Breadcrumb"><ol><li><a href="{ctx.url('/')}">Home</a></li></ol></nav>{eyebrow('Club news')}
<h1 class="wp-block-heading">{e(title)}</h1>{f'<p class="prc-lead">{e(intro)}</p>' if intro else ''}</div></div></section>
<section class="prc-wrap prc-archive wp-block-query"><nav class="prc-pills" aria-label="Categories"><ul>{pills}</ul></nav>
<ul class="prc-news-grid wp-block-post-template">{cards}</ul></section>
{closing_cta(ctx, 'See you on court')}"""


def not_found(ctx):
    return f'<section class="prc-pagehead"><div class="prc-wrap"><h1>Page not found</h1><p><a href="{ctx.url("/")}">Back to the lobby</a></p></div></section>'

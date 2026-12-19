"""Crosscourt: multi-sport racquet club concept (tennis, pickleball, badminton)."""
from html import escape as e

from datetime import datetime


def fmt_date(iso):
    return datetime.fromisoformat(iso).strftime("%B %-d, %Y")


# --------------------------------------------------------------- data (from the live pickleball page)

PB_DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
PB_FULL = {"Mon": "Monday", "Tue": "Tuesday", "Wed": "Wednesday", "Thu": "Thursday", "Fri": "Friday", "Sat": "Saturday", "Sun": "Sunday"}
# (kind, time) per day. S = supervised, O = open play.
PB_SLOTS = {
    "Tue": [("S", "9:30 to 11:00 am")],
    "Thu": [("S", "9:30 to 11:00 am")],
    "Fri": [("S", "9:30 to 11:00 am"), ("O", "11:00 am to 12:30 pm"), ("S", "6:30 to 8:00 pm"), ("O", "8:00 to 9:30 pm")],
    "Sat": [("S", "4:00 to 5:30 pm"), ("O", "5:30 to 7:00 pm")],
    "Sun": [("O", "6:30 to 8:00 pm")],
}


# --------------------------------------------------------------- small helpers

def head_extra(ctx):
    return (
        '<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&amp;family=Space+Grotesk:wght@500;600;700&amp;display=swap">'
        '<script>document.documentElement.classList.add("js")</script>'
    )


def btn(href, label, kind="primary", external=False, sport=None):
    ext = ' target="_blank" rel="noopener"' if external else ""
    sp = f' data-sport="{sport}"' if sport else ""
    return (
        f'<div class="wp-block-button is-style-{kind}"{sp}><a class="wp-block-button__link wp-element-button" href="{e(href)}"{ext}>{e(label)}</a></div>'
    )


def book_btn(ctx, label="Book a court", kind="primary", sport=None):
    return btn(ctx.book_url, label, kind, True, sport)


def register_btn(ctx, label="Register", kind="outline", sport=None):
    return btn(ctx.register_url, label, kind, True, sport)


def buttons(*items):
    return '<div class="wp-block-buttons">' + "".join(items) + "</div>"


def sport_of(path):
    if path.startswith("/pickleball"):
        return "pickleball"
    if path.startswith("/badminton"):
        return "badminton"
    return "tennis"


def img(ctx, key, alt="", cls="", lazy=True, w=None, h=None):
    src = ctx.img(key)
    size = f' width="{w}" height="{h}"' if w else ""
    ld = ' loading="lazy"' if lazy else ""
    c = f' class="{cls}"' if cls else ""
    return f'<img{c} src="{e(src)}" alt="{e(alt)}"{size}{ld} decoding="async">'


def eyebrow(text):
    return f'<p class="eyebrow">{e(text)}</p>'


def arrow():
    return '<svg class="arr" viewBox="0 0 16 16" width="14" height="14" aria-hidden="true" focusable="false"><path d="M3 8h9M8.5 3.5 13 8l-4.5 4.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def sport_icon(sport):
    if sport == "pickleball":
        return '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="9" cy="9" r="1.2"/><circle cx="14.5" cy="8.5" r="1.2"/><circle cx="8.5" cy="14" r="1.2"/><circle cx="15" cy="14.5" r="1.2"/><circle cx="12" cy="11.8" r="1.2"/></svg>'
    if sport == "badminton":
        return '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" focusable="false"><path d="M12 21v-6M8.5 15h7l1.7-8.5L12 3 6.8 6.5z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M9 7l1 8M15 7l-1 8M7.5 10h9" stroke="currentColor" stroke-width="1.4" fill="none"/></svg>'
    return '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M4.5 7.5c4 1.5 4 7.5 0 9M19.5 7.5c-4 1.5-4 7.5 0 9" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>'


# --------------------------------------------------------------- header and footer

def _nav_item(ctx, item):
    cur = ' aria-current="page"' if ctx.is_current(item["path"]) and item["path"] != "/" else ""
    if not item["children"]:
        return f'<li class="wp-block-navigation-item"><a class="wp-block-navigation-item__content" href="{ctx.url(item["path"])}"{cur}>{e(item["title"])}</a></li>'
    sub = "".join(
        f'<li><a href="{ctx.url(c["path"])}"{" aria-current=page" if ctx.current == c["path"] else ""}>{e(c["title"])}</a></li>'
        for c in item["children"]
    )
    return (
        f'<li class="wp-block-navigation-item has-child"><a class="wp-block-navigation-item__content" href="{ctx.url(item["path"])}"{cur}>{e(item["title"])}</a>'
        f'<button class="sub-toggle" type="button" aria-expanded="false" aria-label="Show {e(item["title"])} submenu">'
        '<svg viewBox="0 0 12 12" width="12" height="12" aria-hidden="true" focusable="false"><path d="M2 4.5 6 8.5 10 4.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></button>'
        f'<ul class="wp-block-navigation__submenu-container">{sub}</ul></li>'
    )


def header(ctx):
    a = ctx.alert
    items = "".join(_nav_item(ctx, i) for i in ctx.nav)
    logo = f'<a class="brand" href="{ctx.url("/")}" aria-label="Princeton Racquet Club, home"><span class="brand-crest"><img src="{ctx.img("logo")}" alt="" width="44" height="44"></span><span class="brand-word"><strong>Princeton</strong> Racquet Club</span></a>'
    return f"""<div class="alert-bar"><p><span class="alert-dot" aria-hidden="true"></span><a href="{a['url']}">{e(a['text'])} <span class="alert-more">Read more</span></a></p></div>
<header class="site-header" id="top">
<div class="site-header__inner">
{logo}
<button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav"><span class="nav-toggle__bars" aria-hidden="true"></span><span>Menu</span></button>
<nav id="site-nav" class="wp-block-navigation site-nav" aria-label="Primary"><ul class="wp-block-navigation__container">{items}</ul>
<div class="nav-actions"><a class="nav-phone" href="{ctx.phone_href}">{e(ctx.phone)}</a>{book_btn(ctx)}</div></nav>
</div>
</header>"""


def footer(ctx):
    cols = ""
    for i in ctx.nav:
        if i["children"]:
            links = "".join(f'<li><a href="{ctx.url(c["path"])}">{e(c["title"])}</a></li>' for c in i["children"])
            cols += f'<div class="wp-block-column"><h2 class="foot-h">{e(i["title"])}</h2><ul class="foot-list">{links}</ul></div>'
    singles = "".join(f'<li><a href="{ctx.url(i["path"])}">{e(i["title"])}</a></li>' for i in ctx.nav if not i["children"])
    cols += f'<div class="wp-block-column"><h2 class="foot-h">Club</h2><ul class="foot-list">{singles}<li><a href="{ctx.url("/co-vid-19-guidelines/")}">Health guidelines</a></li></ul></div>'
    hours = "".join(f'<li><span>{e(h["label"])}</span><b>{e(h["value"])}</b></li>' for h in ctx.facts["hours"])
    return f"""<footer class="site-footer">
<div class="wrap">
<div class="foot-cta wp-block-group">
<div><p class="foot-cta__t">Pick a sport. We will have a court.</p><p class="foot-cta__s">Free CourtReserve account for every player. Premier Membership is optional.</p></div>
{buttons(book_btn(ctx), register_btn(ctx, "Create an account"), btn(ctx.phone_href, "Call " + ctx.phone, "ghost"))}
</div>
<div class="foot-grid wp-block-columns">
<div class="wp-block-column foot-about">
<p class="brand brand--foot"><span class="brand-crest"><img src="{ctx.img("logo")}" alt="" width="44" height="44" loading="lazy"></span><span class="brand-word"><strong>Princeton</strong> Racquet Club</span></p>
<p>{e(ctx.address_line)}<br>{e(ctx.facts["address"]["note"])}</p>
<p><a href="{ctx.phone_href}">{e(ctx.phone)}</a><br><a href="mailto:{e(ctx.email)}">{e(ctx.email)}</a></p>
<p><a href="{ctx.book_url}" target="_blank" rel="noopener">CourtReserve portal</a></p>
<h2 class="foot-h">Hours</h2><ul class="foot-hours">{hours}</ul>
</div>
{cols}
</div>
<div class="foot-base">
<p>&copy; 2026 Princeton Racquet Club</p>
<p>Proprietors: {e(" and ".join(ctx.facts["proprietors"]))}. Tennis Network and PRC, Princeton, NJ.</p>
<p><a href="#top">Back to top</a></p>
</div>
</div>
</footer>"""


# --------------------------------------------------------------- home pieces

def _hero(ctx):
    stats = {s["label"]: s["value"] for s in ctx.curated["stats"]}
    c = ctx.facts["courts"]
    panels = [
        {
            "key": "tennis",
            "label": "Tennis",
            "kicker": "16 courts, indoor and out",
            "title": "Tennis, on every surface.",
            "text": "Cushioned DecoTurf indoors from September to May, Har-Tru clay and hard courts outdoors from April to October. Juniors, adults, leagues and Tennis Network lessons.",
            "facts": [("16", "courts in total"), ("6", "indoor DecoTurf"), ("6", "outdoor Har-Tru clay")],
            "img": "hero_indoor_wide",
            "alt": "Indoor tennis courts at Princeton Racquet Club",
            "ctas": buttons(book_btn(ctx, "Book a court", sport="tennis"), btn(ctx.url("/tennis-network/"), "Tennis programs", "outline", False, "tennis")),
        },
        {
            "key": "pickleball",
            "label": "Pickleball",
            "kicker": "Supervised play, open play, rentals",
            "title": "Pickleball, indoors, all year.",
            "text": "Court 1 (the Barn) and Court 2 are each lined for two pickleball courts. Join supervised play with rotations and tips, or bring a paddle for open play. Membership is not required.",
            "facts": [("$10", "open play, Premier"), ("$18", "supervised, Premier"), ("2", "lined courts per room")],
            "img": "pickleball_men",
            "alt": "Supervised men's pickleball play at PRC",
            "ctas": buttons(book_btn(ctx, "Book pickleball", sport="pickleball"), btn(ctx.url("/pickleball/"), "See the schedule", "outline", False, "pickleball")),
        },
        {
            "key": "badminton",
            "label": "Badminton",
            "kicker": "Two private courts, Coach Kul",
            "title": "Badminton, two matches at a time.",
            "text": "The Barn and Court 2 are private courts with two lined badminton courts each. Join a group, organise your own, or take lessons with certified coach Kul. Membership is not required.",
            "facts": [("2", "private courts"), ("90", "minute minimum rental"), ("Kul", "certified coach")],
            "img": "barn_court_2",
            "alt": "Two badminton matches on court at PRC",
            "ctas": buttons(book_btn(ctx, "Reserve a court", sport="badminton"), btn(ctx.url("/badminton/"), "Badminton at PRC", "outline", False, "badminton")),
        },
    ]
    tabs = "".join(
        f'<button class="sport-tab" role="tab" id="tab-{p["key"]}" aria-controls="panel-{p["key"]}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}" data-sport="{p["key"]}" type="button"><span class="sport-tab__ico">{sport_icon(p["key"])}</span>{e(p["label"])}</button>'
        for i, p in enumerate(panels)
    )
    body = ""
    for i, p in enumerate(panels):
        facts = "".join(f'<li><b>{e(v)}</b><span>{e(l)}</span></li>' for v, l in p["facts"])
        h1 = "h1" if i == 0 else "h2"
        body += f"""<div class="sport-panel" role="tabpanel" id="panel-{p['key']}" aria-labelledby="tab-{p['key']}" data-sport="{p['key']}">
<div class="sport-panel__text">
<p class="eyebrow">{e(p['kicker'])}</p>
<{h1} class="hero-title">{e(p['title'])}</{h1}>
<p class="hero-lede">{e(p['text'])}</p>
{p['ctas']}
<ul class="fact-row">{facts}</ul>
</div>
<figure class="sport-panel__photo wp-block-image">{img(ctx, p['img'], p['alt'], lazy=(i != 0))}<span class="photo-chip">{sport_icon(p['key'])}{e(p['label'])}</span></figure>
</div>"""
    return f"""<section class="hero wp-block-group alignfull" data-sport="tennis" aria-label="Choose a sport">
<div class="wrap hero__inner">
<div class="sport-tabs" role="tablist" aria-label="Sport">{tabs}</div>
<div class="sport-panels">{body}</div>
</div>
</section>"""


def _stats(ctx):
    items = "".join(f'<li><b>{e(s["value"])}</b><span>{e(s["label"])}</span></li>' for s in ctx.curated["stats"])
    extra = f'<li class="stat-award"><b>USTA</b><span>{e(ctx.facts["award"])}</span></li>'
    return f'<section class="statbar wp-block-group alignfull" aria-label="Club at a glance"><div class="wrap"><ul>{items}{extra}</ul></div></section>'


def _bento(ctx):
    pb = ctx.curated["rates"]["pickleball"]
    cs = ctx.curated["current_session"]
    prem = ctx.facts["membership"]["premier"]
    prem_html = "".join(f'<li><span>{e(p["label"])}</span><b>{e(p["price"])}</b></li>' for p in prem)
    return f"""<section class="bento-sec wp-block-group alignfull">
<div class="wrap">
<div class="sec-head"><div>{eyebrow("One club, three sports")}<h2 class="sec-title">Everything under one roof, and a few courts outside.</h2></div>
<a class="more" href="{ctx.url('/about-us/facilities-and-features/')}">All facilities {arrow()}</a></div>
<div class="bento">
<article class="tile tile--tennis" data-sport="tennis">
<p class="tile__tag">{sport_icon("tennis")} Tennis</p>
<h3 class="tile__title">16 courts. Clay, hard and cushioned indoor.</h3>
<p>Tennis Network professionals run lessons, clinics, leagues and juniors programs for every level.</p>
<a class="tile__link" href="{ctx.url('/tennis-network/')}">Explore tennis {arrow()}</a>
</article>
<article class="tile tile--barn" id="barn">
<div class="tile__media"><img src="{ctx.img('barn_court')}" alt="The Barn, Court 1, lined for pickleball and badminton" loading="lazy" decoding="async"><span class="photo-chip">Court 1, the Barn</span></div>
<div class="tile__body">
<p class="tile__tag">The Barn and Court 2</p>
<h3 class="tile__title">Two courts built for the other racquet sports.</h3>
<p>Court 1, fondly known as the Barn, and Court 2 each have two lined pickleball and badminton courts. Court 1 has the higher ceilings. Both are private courts with their own locker rooms and showers in the Barn.</p>
<a class="tile__link" href="{ctx.url('/badminton/')}">Badminton {arrow()}</a> <a class="tile__link" href="{ctx.url('/pickleball/')}">Pickleball {arrow()}</a>
</div>
</article>
<article class="tile tile--pickle" data-sport="pickleball">
<p class="tile__tag">{sport_icon("pickleball")} Pickleball rates</p>
<ul class="price-pair">
<li><span>Supervised play</span><b>{e(pb[0]['premier'])}</b><small>Premier. Member {e(pb[0]['member'])}</small></li>
<li><span>Open play</span><b>{e(pb[1]['premier'])}</b><small>Premier. Member {e(pb[1]['member'])}</small></li>
</ul>
<a class="tile__link" href="{ctx.url('/pickleball/')}">Weekly schedule {arrow()}</a>
</article>
<article class="tile tile--bad" data-sport="badminton">
<p class="tile__tag">{sport_icon("badminton")} Badminton</p>
<h3 class="tile__title">Join a group or bring your own.</h3>
<p>Open time and seasonal contracts on Courts 1 and 2, with coaching from {e(ctx.facts['staff']['badminton_coach'])}.</p>
<a class="tile__link" href="{ctx.url('/badminton/')}">Court time and coaching {arrow()}</a>
</article>
<article class="tile tile--session">
<p class="tile__tag">Now enrolling</p>
<h3 class="tile__title">{e(cs['name'])}</h3>
<p>{e(cs['dates'])}. Juniors and adults.</p>
<p class="tile__links"><a class="tile__link" href="{ctx.url(cs['juniors_path'])}">Juniors {arrow()}</a> <a class="tile__link" href="{ctx.url(cs['adults_path'])}">Adults {arrow()}</a></p>
</article>
<article class="tile tile--member">
<p class="tile__tag">Premier Membership</p>
<ul class="mini-prices">{prem_html}</ul>
<p class="tile__small">Per year. Free Member account for everyone who plays.</p>
<a class="tile__link" href="{ctx.url('/membership/')}">Membership and rates {arrow()}</a>
</article>
<article class="tile tile--facility">
<div class="tile__media">{img(ctx, 'aerial', 'Aerial view of the PRC campus')}</div>
<div class="tile__body">
<p class="tile__tag">Campus</p>
<h3 class="tile__title">Indoor in winter. Outdoor in summer.</h3>
<p>Six indoor courts September to May. Six Har-Tru clay and four hard courts April to October. Pro shop, stringing, lobbies and a memorial garden.</p>
<a class="tile__link" href="{ctx.url('/about-us/facilities-and-features/')}">Take the tour {arrow()}</a>
</div>
</article>
<article class="tile tile--award">
<img class="tile__badge" src="{ctx.img('facility_award')}" alt="PRC proprietor accepting an award" loading="lazy" decoding="async">
<p class="tile__tag">Recognised</p>
<h3 class="tile__title">{e(ctx.facts['award'])}</h3>
<p class="tile__small">{e(ctx.facts['sustainability'])}.</p>
</article>
</div>
</div>
</section>"""


def _pb_schedule(ctx, heading=True):
    cols = ""
    for d in PB_DAYS:
        slots = PB_SLOTS.get(d, [])
        if slots:
            lis = "".join(
                f'<li class="slot slot--{"sup" if k == "S" else "open"}"><span class="slot__kind">{"Supervised" if k == "S" else "Open play"}</span><span class="slot__time">{e(t)}</span></li>'
                for k, t in slots
            )
        else:
            lis = '<li class="slot slot--none"><span class="slot__time">No sessions</span></li>'
        cols += f'<div class="day{"" if slots else " day--empty"}"><h3 class="day__name"><span aria-hidden="true">{d}</span><span class="screen-reader-text">{PB_FULL[d]}</span></h3><ul>{lis}</ul></div>'
    pb = ctx.curated["rates"]["pickleball"]
    head = (
        f"""<div class="sec-head"><div>{eyebrow("Pickleball week")}<h2 class="sec-title">Find your session.</h2></div>
<ul class="legend"><li><i class="sw sw--sup"></i>Supervised {e(pb[0]['premier'])} Premier, {e(pb[0]['member'])} Member</li><li><i class="sw sw--open"></i>Open play {e(pb[1]['premier'])} Premier, {e(pb[1]['member'])} Member</li></ul></div>"""
        if heading
        else f'<ul class="legend legend--solo"><li><i class="sw sw--sup"></i>Supervised {e(pb[0]["premier"])} Premier, {e(pb[0]["member"])} Member</li><li><i class="sw sw--open"></i>Open play {e(pb[1]["premier"])} Premier, {e(pb[1]["member"])} Member</li></ul>'
    )
    return f"""<div class="pb-schedule" data-sport="pickleball">{head}
<div class="week" role="group" aria-label="Weekly pickleball schedule">{cols}</div>
<p class="week-note"><b>Supervised (beginner to advanced):</b> players are supervised and assisted with rotations, rules, scoring and tips. <b>Open play (advanced beginner to advanced):</b> bring your paddle and ball, form your own matches and rotate. All players need a free CourtReserve account and a signed waiver.</p></div>"""


def _schedule_section(ctx):
    return f"""<section class="schedule-sec wp-block-group alignfull"><div class="wrap">{_pb_schedule(ctx)}
{buttons(book_btn(ctx, "Book on CourtReserve", sport="pickleball"), btn(ctx.url("/pickleball/"), "Pickleball details", "outline-dark", False, "pickleball"))}
</div></section>"""


def _programs(ctx):
    progs = [p for p in ctx.curated["programs"] if p["audience"] in ("juniors", "adults")]
    cards = ""
    for p in progs:
        cards += f"""<li class="pcard" data-aud="{p['audience']}"><a href="{ctx.url(p['path'])}">
<span class="pcard__img"><img src="{ctx.media(p['image'])}" alt="" loading="lazy" decoding="async"></span>
<span class="pcard__body"><span class="pcard__meta"><i>{e(p['audience'].title())}</i> {e(p['ages'])}</span><b class="pcard__t">{e(p['title'])}</b><span class="pcard__s">{e(p['summary'])}</span></span></a></li>"""
    return f"""<section class="programs-sec wp-block-group alignfull"><div class="wrap">
<div class="sec-head"><div>{eyebrow("Tennis programs")}<h2 class="sec-title">From first rally to league night.</h2></div>
<div class="filter" role="group" aria-label="Filter programs"><button type="button" class="chip is-on" data-filter="all" aria-pressed="true">All</button><button type="button" class="chip" data-filter="juniors" aria-pressed="false">Juniors</button><button type="button" class="chip" data-filter="adults" aria-pressed="false">Adults</button></div></div>
<ul class="pgrid">{cards}</ul>
</div></section>"""


def _facilities(ctx):
    feats = "".join(
        f'<li><b>{e(f["title"])}</b><span>{e(f["text"])}</span></li>' for f in ctx.curated["facility_features"]
    )
    return f"""<section class="fac-sec wp-block-group alignfull"><div class="wrap">
<div class="fac-split wp-block-columns">
<div class="wp-block-column fac-photos">
<figure class="wp-block-image">{img(ctx, 'clay_courts', 'Har-Tru clay courts')}<figcaption class="wp-element-caption">Outdoor Har-Tru</figcaption></figure>
<figure class="wp-block-image">{img(ctx, 'hero_indoor_hall', 'Indoor courts at PRC')}<figcaption class="wp-element-caption">Indoor DecoTurf</figcaption></figure>
</div>
<div class="wp-block-column fac-text">{eyebrow("Facilities")}<h2 class="sec-title">Six courts under cover. Ten more in the open air.</h2>
<p>Indoor courts are cushioned DecoTurf hard, open {e(ctx.facts['seasons']['indoor'])}. Outdoors there are six Har-Tru clay courts and four DecoTurf hard courts, open {e(ctx.facts['seasons']['outdoor'])}.</p>
<p><a class="more" href="{ctx.url('/about-us/facilities-and-features/indoor-complex/')}">Indoor complex {arrow()}</a> &nbsp; <a class="more" href="{ctx.url('/about-us/facilities-and-features/outdoor-complex/')}">Outdoor complex {arrow()}</a></p></div>
</div>
<ul class="feat-grid">{feats}</ul>
</div></section>"""


def _post_card(ctx, p, big=False):
    if p.get("featured_image"):
        im = f'<img src="{ctx.media(p["featured_image"])}" alt="" loading="lazy" decoding="async">'
    else:
        im = '<span class="card__ph"></span>'
    cats = {c["slug"]: c["name"] for c in ctx.site["categories"]}
    tag = next((cats[c] for c in p["categories"] if c in cats and c != "uncategorized"), "")
    t = f'<span class="card__tag">{e(tag)}</span>' if tag else ""
    return f"""<article class="card wp-block-post"><a class="card__media" href="{ctx.url(p['path'])}" tabindex="-1" aria-hidden="true">{im}</a>
<div class="card__body">{t}<time class="wp-block-post-date" datetime="{e(p['date'][:10])}">{fmt_date(p['date'])}</time>
<h3 class="wp-block-post-title card__title"><a href="{ctx.url(p['path'])}">{e(p['title'])}</a></h3>
<p class="wp-block-post-excerpt card__ex">{e(p['excerpt'])}</p></div></article>"""


def _news(ctx):
    cards = "".join(_post_card(ctx, p) for p in ctx.posts[:6])
    return f"""<section class="news-sec wp-block-group alignfull"><div class="wrap">
<div class="sec-head"><div>{eyebrow("Latest")}<h2 class="sec-title">News from the courts.</h2></div><a class="more" href="{ctx.url('/news/')}">All news {arrow()}</a></div>
<div class="wp-block-query"><div class="cards wp-block-post-template">{cards}</div></div>
</div></section>"""


def _visit(ctx):
    hours = "".join(f'<li><span>{e(h["label"])}</span><b>{e(h["value"])}</b></li>' for h in ctx.facts["hours"])
    return f"""<section class="visit-sec wp-block-group alignfull"><div class="wrap">
<div class="visit-grid wp-block-columns">
<div class="wp-block-column visit-info">{eyebrow("Visit")}<h2 class="sec-title">Find us off Route 1.</h2>
<ul class="hours">{hours}</ul>
<p class="visit-lines"><a href="{ctx.phone_href}">{e(ctx.phone)}</a><br><a href="mailto:{e(ctx.email)}">{e(ctx.email)}</a><br>{e(ctx.address_line)}<br><span class="dim">{e(ctx.facts['address']['note'])}</span></p>
{buttons(book_btn(ctx), btn(ctx.map_link, "Open in Maps", "outline", True), btn(ctx.url("/visit/"), "Visit and contact", "ghost"))}
</div>
<div class="wp-block-column visit-map"><iframe title="Map showing Princeton Racquet Club" src="{ctx.map_embed_url}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe></div>
</div></div></section>"""


def front_page(ctx):
    return _hero(ctx) + _stats(ctx) + _bento(ctx) + _schedule_section(ctx) + _programs(ctx) + _facilities(ctx) + _news(ctx) + _visit(ctx)


# --------------------------------------------------------------- inner pages

def _crumbs(ctx, page):
    parts = "".join(f'<li><a href="{u}">{e(t)}</a></li>' for t, u in ctx.breadcrumbs(page))
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{parts}<li aria-current="page">{e(page["title"])}</li></ol></nav>'


def _season_switch(ctx, page):
    for grp, seasons in ctx.schedules.items():
        paths = [p for _, p in seasons]
        if page["path"] in paths:
            label = "Juniors" if grp == "juniors" else "Adults"
            links = "".join(
                f'<li><a href="{ctx.url(p)}"{" aria-current=page" if p == page["path"] else ""}>{e(n)}</a></li>' for n, p in seasons
            )
            return f'<nav class="season-switch" aria-label="{label} seasons"><span>{label} season</span><ul>{links}</ul></nav>'
    if page["path"].endswith("/junior-programs/") or page["path"].endswith("/adult-programs/"):
        grp = "juniors" if "junior" in page["path"] else "adults"
        links = "".join(f'<li><a href="{ctx.url(p)}">{e(n)}</a></li>' for n, p in ctx.schedules[grp])
        return f'<nav class="season-switch" aria-label="Seasonal schedules"><span>Seasonal schedules</span><ul>{links}</ul></nav>'
    return ""


def _subnav(ctx, page):
    parent = ctx.parent(page)
    kids = ctx.children(page)
    if kids:
        title, items = page["title"], kids
    elif parent:
        title, items = parent["title"], ctx.children(parent)
        parent_link = f'<li><a href="{ctx.url(parent["path"])}">{e(parent["title"])} overview</a></li>'
    else:
        return ""
    lis = "".join(
        f'<li><a href="{ctx.url(c["path"])}"{" aria-current=page" if c["id"] == page["id"] else ""}>{e(c["title"])}</a></li>' for c in items
    )
    if not kids:
        lis = parent_link + lis
    return f'<nav class="subnav" aria-label="In this section"><h2 class="subnav__h">{e(title)}</h2><ul>{lis}</ul></nav>'


def _closing(ctx, sport):
    return f"""<section class="closing wp-block-group alignfull" data-sport="{sport}"><div class="wrap closing__in">
<div><p class="closing__t">Ready to play?</p><p class="closing__s">Call the front desk or book straight on CourtReserve.</p></div>
{buttons(book_btn(ctx, "Book a court", sport=sport), btn(ctx.phone_href, "Call " + ctx.phone, "outline", False, sport))}
</div></section>"""


def _page_head(ctx, page, sport):
    thumb = ""
    if page.get("featured_image"):
        thumb = f'<figure class="pagehead__photo wp-block-image"><img src="{ctx.media(page["featured_image"])}" alt="" decoding="async"></figure>'
    return f"""<section class="pagehead wp-block-group alignfull" data-sport="{sport}"><div class="wrap pagehead__in">
<div>{_crumbs(ctx, page)}<h1 class="wp-block-post-title pagehead__t">{e(page['title'])}</h1>{f'<p class="pagehead__lede">{e(page["excerpt"])}</p>' if page.get('synthetic') else ''}</div>{thumb}
</div></section>"""


def _page_shell(ctx, page, extra_top="", sport=None):
    sport = sport or sport_of(page["path"])
    sub = _subnav(ctx, page)
    layout = "page-layout has-sub" if sub else "page-layout"
    return f"""{_page_head(ctx, page, sport)}
<section class="page-body wp-block-group alignfull" data-sport="{sport}"><div class="wrap {layout}">
{sub}
<article class="page-main">{_season_switch(ctx, page)}{extra_top}<div class="entry-content wp-block-post-content">{ctx.content(page)}</div></article>
</div></section>
{_closing(ctx, sport)}"""


def page(ctx, page):
    return _page_shell(ctx, page)


def page_pickleball(ctx, page):
    return _page_shell(ctx, page, extra_top=_pb_schedule(ctx, heading=False), sport="pickleball")


def page_badminton(ctx, page):
    return _page_shell(ctx, page, sport="badminton")


def page_membership(ctx, page):
    prem = "".join(
        f'<li class="plan"><span class="plan__l">{e(p["label"])}</span><b class="plan__p">{e(p["price"])}</b><span class="plan__s">per year</span></li>'
        for p in ctx.facts["membership"]["premier"]
    )
    top = f"""<div class="plans"><div class="plan plan--free"><span class="plan__l">Member</span><b class="plan__p">Free</b><span class="plan__s">Every player has a CourtReserve account</span></div>
<ul class="plan-list">{prem}</ul></div>"""
    return _page_shell(ctx, page, extra_top=top)


def page_visit(ctx, page):
    top = f'<div class="visit-embed"><iframe title="Map showing Princeton Racquet Club" src="{ctx.map_embed_url}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>'
    return _page_shell(ctx, page, extra_top=top)


# --------------------------------------------------------------- posts

def _cat_names(ctx, post):
    cats = {c["slug"]: c["name"] for c in ctx.site["categories"]}
    out = []
    for s in post["categories"]:
        if s in cats and s != "uncategorized":
            link = ctx.url(f"/category/{s}/") if any(c["slug"] == s for c in ctx.categories) else None
            out.append(f'<a href="{link}">{e(cats[s])}</a>' if link else f"<span>{e(cats[s])}</span>")
    return "".join(f"<li>{c}</li>" for c in out)


def single(ctx, post):
    posts = ctx.posts
    idx = next((i for i, p in enumerate(posts) if p["slug"] == post["slug"]), 0)
    newer = posts[idx - 1] if idx > 0 else None
    older = posts[idx + 1] if idx + 1 < len(posts) else None
    pn = ""
    if newer:
        pn += f'<a class="pn pn--new" href="{ctx.url(newer["path"])}"><span>Newer</span><b>{e(newer["title"])}</b></a>'
    if older:
        pn += f'<a class="pn pn--old" href="{ctx.url(older["path"])}"><span>Older</span><b>{e(older["title"])}</b></a>'
    more = [p for p in posts[:5] if p["slug"] != post["slug"]][:3]
    more_html = "".join(_post_card(ctx, p) for p in more)
    thumb = ""
    fi = post.get("featured_image") or ""
    if fi and fi.rsplit("/", 1)[-1] not in post["content"]:
        thumb = f'<figure class="pagehead__photo wp-block-image"><img src="{ctx.media(post["featured_image"])}" alt="" decoding="async"></figure>'
    return f"""<section class="pagehead wp-block-group alignfull" data-sport="tennis"><div class="wrap pagehead__in">
<div><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="{ctx.url('/')}">Home</a></li><li><a href="{ctx.url('/news/')}">News</a></li></ol></nav>
<h1 class="wp-block-post-title pagehead__t">{e(post['title'])}</h1>
<p class="post-meta"><time class="wp-block-post-date" datetime="{e(post['date'][:10])}">{fmt_date(post['date'])}</time></p>
<ul class="cat-list wp-block-post-terms">{_cat_names(ctx, post)}</ul></div>{thumb}
</div></section>
<section class="page-body wp-block-group alignfull" data-sport="tennis"><div class="wrap"><article class="page-main page-main--post"><div class="entry-content wp-block-post-content">{ctx.content(post)}</div>
<nav class="post-nav" aria-label="Post navigation">{pn}</nav></article></div></section>
<section class="news-sec news-sec--more wp-block-group alignfull"><div class="wrap"><div class="sec-head"><div>{eyebrow("More news")}<h2 class="sec-title">Keep reading.</h2></div><a class="more" href="{ctx.url('/news/')}">All news {arrow()}</a></div>
<div class="cards wp-block-post-template">{more_html}</div></div></section>
{_closing(ctx, "tennis")}"""


def archive(ctx, title, posts, intro):
    chips = f'<li><a href="{ctx.url("/news/")}"{" aria-current=page" if ctx.current == "/news/" else ""}>All</a></li>'
    for c in ctx.categories:
        if ctx.posts_in(c["slug"]):
            cur = " aria-current=page" if ctx.current == "/category/" + c["slug"] + "/" else ""
            chips += f'<li><a href="{ctx.url("/category/" + c["slug"] + "/")}"{cur}>{e(c["name"])}</a></li>'
    cards = "".join(_post_card(ctx, p) for p in posts)
    return f"""<section class="pagehead wp-block-group alignfull" data-sport="tennis"><div class="wrap pagehead__in pagehead__in--solo">
<div><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="{ctx.url('/')}">Home</a></li><li>News</li></ol></nav>
<h1 class="wp-block-post-title pagehead__t">{e(title)}</h1>{f'<p class="pagehead__lede">{e(intro)}</p>' if intro else ''}</div></div></section>
<section class="page-body wp-block-group alignfull"><div class="wrap">
<nav class="catbar" aria-label="News categories"><ul>{chips}</ul></nav>
<div class="wp-block-query"><div class="cards wp-block-post-template">{cards}</div></div>
</div></section>
{_closing(ctx, "tennis")}"""

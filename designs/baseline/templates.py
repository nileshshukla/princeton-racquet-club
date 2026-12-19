"""Baseline (concept 9): Swiss editorial motion. See MIGRATION.md for the WordPress mapping."""
from html import escape as e
import re

FONTS = "https://fonts.googleapis.com/css2?family=Inter+Tight:wght@300..900&family=Instrument+Serif:ital@0;1&display=swap"


# ------------------------------------------------------------------ helpers

BLOCKS = {"figure", "p", "h1", "h2", "h3", "h4", "h5", "h6", "ul", "ol", "table", "div", "blockquote", "iframe", "hr", "pre", "section", "details", "style", "script"}
VOID = {"br", "img", "hr", "input", "source", "meta", "link"}


def autop(html):
    """Some legacy posts are bare text between blocks. Wrap those runs in <p> so the content grid places them."""
    toks = re.findall(r"<[^>]+>|[^<]+", html)
    out, run, depth, stack_block = [], [], 0, None

    def flush():
        txt = "".join(run).strip()
        run.clear()
        if txt:
            for para in re.split(r"\n\s*\n", txt):
                if para.strip():
                    out.append("<p>" + para.strip().replace("\n", "<br>") + "</p>")

    for t in toks:
        if t.startswith("<"):
            m = re.match(r"<(/?)(\w+)", t)
            if not m:
                (run if depth == 0 else out).append(t)
                continue
            closing, name = bool(m.group(1)), m.group(2).lower()
            selfc = t.endswith("/>") or name in VOID
            if depth == 0 and not closing and name in BLOCKS:
                flush()
            if depth == 0 and (name in BLOCKS or stack_block):
                out.append(t)
                if not selfc:
                    depth += -1 if closing else 1
                continue
            if depth > 0:
                out.append(t)
                if not selfc:
                    depth += -1 if closing else 1
                continue
            # depth 0 inline element: part of a bare text run
            run.append(t)
        else:
            (run if depth == 0 else out).append(t)
    flush()
    return "".join(out)


def in_content(img, content):
    stem = re.sub(r"(-scaled|-e\d+|-rotated)*\.\w+$", "", (img or "").rsplit("/", 1)[-1])
    return bool(stem) and stem in content


def body(ctx, item):
    return autop(ctx.content(item))

def head_extra(ctx):
    return (
        '<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        f'<link rel="stylesheet" href="{FONTS}">'
        # progressive enhancement: `js` hides reveal targets, and is dropped again if script.js never runs
        '<script>document.documentElement.classList.add("js");'
        'setTimeout(function(){if(!window.__baseline)document.documentElement.classList.remove("js")},3500);</script>'
        '<style>@view-transition{navigation:auto}</style>'
    )


def fmt_date(iso, style="long"):
    from datetime import datetime
    d = datetime.fromisoformat(iso)
    if style == "short":
        return d.strftime("%b %-d, %Y")
    return d.strftime("%B %-d, %Y")


def lines(parts, tag="span"):
    """Masked headline lines. parts: list of html strings, one per visual line."""
    out = []
    for i, p in enumerate(parts):
        out.append(f'<span class="ln" style="--i:{i}"><span>{p}</span></span>')
    return "".join(out)


def sec_head(num, label, title_parts, lede=""):
    return f"""<header class="sec-head wrap g12" data-reveal>
<p class="sec-no"><span>{num}</span><span class="sec-label">{e(label)}</span></p>
<h2 class="sec-title" data-lines>{lines(title_parts)}</h2>
{f'<p class="sec-lede">{lede}</p>' if lede else ''}
</header>"""


def btn(href, label, cls="", external=True, primary=True):
    ext = ' target="_blank" rel="noopener"' if external else ""
    return (f'<div class="wp-block-button {"is-primary" if primary else "is-ghost"} {cls}">'
            f'<a class="wp-block-button__link wp-element-button magnetic" href="{href}"{ext}><span>{label}</span></a></div>')


def page_slug(ctx, path):
    p = ctx.page_by_path(path)
    return p["slug"] if p else re.sub(r"\W+", "-", path.strip("/"))


def hours_rows(ctx):
    return "".join(f'<tr><th scope="row">{e(h["label"])}</th><td>{e(h["value"])}</td></tr>' for h in ctx.facts["hours"])


# ------------------------------------------------------------------ header / footer

def _nav_item(ctx, it):
    cur = ' aria-current="page"' if ctx.is_current(it["path"]) else ""
    if it["children"]:
        kids = "".join(f'<li><a href="{ctx.url(c["path"])}">{e(c["title"])}</a></li>' for c in it["children"])
        return (f'<li class="has-sub wp-block-navigation-item"><a href="{ctx.url(it["path"])}"{cur}>{e(it["title"])}</a>'
                f'<button class="sub-toggle" aria-expanded="false" aria-label="Open {e(it["title"])} submenu"><span aria-hidden="true">+</span></button>'
                f'<ul class="sub">{kids}</ul></li>')
    return f'<li class="wp-block-navigation-item"><a href="{ctx.url(it["path"])}"{cur}>{e(it["title"])}</a></li>'


def header(ctx):
    items = "".join(_nav_item(ctx, i) for i in ctx.nav)
    a = ctx.alert
    return f"""<div class="gridlines" aria-hidden="true"><i style="--n:0"></i><i style="--n:1"></i><i style="--n:2"></i><i style="--n:3"></i><i style="--n:4"></i><i style="--n:5"></i><i style="--n:6"></i><i style="--n:7"></i><i style="--n:8"></i><i style="--n:9"></i><i style="--n:10"></i><i style="--n:11"></i></div>
<div class="alertbar"><div class="wrap"><span class="dot" aria-hidden="true"></span><a href="{a['url']}">{e(a['text'])}</a></div></div>
<header class="site-header wp-block-group" id="top">
<div class="wrap hdr">
<a class="brand" href="{ctx.url('/')}" aria-label="Princeton Racquet Club, home"><span class="brand-mark">PRC</span><span class="brand-name">Princeton<br>Racquet Club</span></a>
<nav class="primary wp-block-navigation" id="primary-nav" aria-label="Primary"><ul>{items}</ul>
<div class="nav-foot"><a href="{ctx.phone_href}">{e(ctx.phone)}</a><a href="mailto:{ctx.email}">{e(ctx.email)}</a></div></nav>
<div class="hdr-actions">
<a class="hdr-phone" href="{ctx.phone_href}">{e(ctx.phone)}</a>
<div class="wp-block-buttons"><div class="wp-block-button is-primary"><a class="wp-block-button__link wp-element-button magnetic" href="{ctx.book_url}" target="_blank" rel="noopener"><span>Book a court</span></a></div></div>
<button class="menu-btn" aria-expanded="false" aria-controls="primary-nav"><span class="menu-label">Menu</span><span class="menu-bars" aria-hidden="true"><i></i><i></i></span></button>
</div>
</div>
</header>"""


def footer(ctx):
    f = ctx.facts
    nav = ""
    for it in ctx.nav:
        kids = "".join(f'<li><a href="{ctx.url(c["path"])}">{e(c["title"])}</a></li>' for c in it["children"]) if it["children"] else ""
        nav += f'<div class="ft-col"><h2><a href="{ctx.url(it["path"])}">{e(it["title"])}</a></h2>{f"<ul>{kids}</ul>" if kids else ""}</div>'
    return f"""<footer class="site-footer wp-block-group">
<div class="wrap">
<p class="ft-mega" aria-hidden="true">Princeton<br><em>Racquet</em> Club</p>
<div class="ft-grid g12">
<div class="ft-contact">
<h2>Front desk</h2>
<p><a href="{ctx.phone_href}">{e(ctx.phone)}</a><br><a href="mailto:{ctx.email}">{e(ctx.email)}</a></p>
<p>{e(ctx.address_line)}<br>{e(f['address']['note'])}</p>
<table class="ft-hours"><tbody>{hours_rows(ctx)}</tbody></table>
<div class="wp-block-buttons"><div class="wp-block-button is-primary"><a class="wp-block-button__link wp-element-button magnetic" href="{ctx.book_url}" target="_blank" rel="noopener"><span>Book on CourtReserve</span></a></div></div>
</div>
<nav class="ft-nav" aria-label="Footer">{nav}</nav>
</div>
<div class="ft-base">
<p>Proprietors: {e(' and '.join(f['proprietors']))}</p>
<p>&copy; 2026 Princeton Racquet Club</p>
<a href="#top" class="to-top">Back to top</a>
</div>
</div>
</footer>
<div class="vt-curtain" aria-hidden="true"></div>"""


# ------------------------------------------------------------------ home

def _news_cards(ctx, n=4):
    posts = [p for p in ctx.posts if p["featured_image"]]
    lead = next((p for p in posts if "/2026/" in p["featured_image"] and p["featured_image"].lower().endswith((".jpg", ".jpeg"))), posts[0])
    posts = ([lead] + [p for p in posts if p is not lead])[:n]
    out = []
    for i, p in enumerate(posts):
        big = i == 0
        out.append(f"""<li class="news-card{' is-lead' if big else ''} wp-block-post" data-reveal>
<a href="{ctx.url(p['path'])}" class="news-link" data-cursor="Read">
<figure class="news-fig wp-block-post-featured-image"><img src="{ctx.media(p['featured_image'])}" alt="" loading="lazy" width="640" height="400" style="view-transition-name:vt-post-{p['id']}"></figure>
<div class="news-txt"><span class="news-no">{i+1:02d}</span><time class="wp-block-post-date" datetime="{p['date'][:10]}">{fmt_date(p['date'])}</time>
<h3 class="wp-block-post-title">{e(p['title'])}</h3></div></a></li>""")
    return "".join(out)


def front_page(ctx):
    f = ctx.facts
    cur = ctx.curated
    stats = "".join(
        f'<li><span class="stat-n" data-count="{s["value"]}">{e(s["value"])}</span><span class="stat-l">{e(s["label"])}</span></li>'
        for s in cur["stats"])

    # strip: best photos, small ones framed as prints
    strip_items = [
        ("hero_indoor_hall", "Indoor", "Six cushioned DecoTurf courts, September to May", "4/3", False),
        ("clay_courts", "Outdoor clay", "Six Har-Tru clay courts, April to October", "4/3", True),
        ("hero_outdoor_adults", "Adults", "Daytime, evening and weekend clinics and drills", "4/3", False),
        ("barn_court", "Court 1, the Barn", "One of the oldest indoor courts in the area", "4/3", True),
        ("hero_juniors_outdoor", "Juniors", "Hot Shots to high performance, with a summer camp", "4/3", False),
        ("pickleball_men", "Pickleball", "Supervised play, open play and court rentals", "4/3", False),
        ("hero_usta_team", "Leagues", "USTA, CJWTL and social league play", "4/3", False),
        ("outdoor_hard", "Outdoor hard", "Four DecoTurf hard courts", "16/10", True),
    ]
    strip_html = "".join(
        f"""<li class="strip-item{' is-print' if small else ''}" style="--ar:{ar}"><figure><div class="strip-img"><img src="{ctx.img(k)}" alt="{e(cap)}" loading="lazy"></div>
<figcaption><span>{i+1:02d}</span><b>{e(label)}</b>{e(cap)}</figcaption></figure></li>"""
        for i, (k, label, cap, ar, small) in enumerate(strip_items))

    # programs index (first card per target page carries the shared-element name)
    seen = set()
    prog_rows = []
    for i, p in enumerate(cur["programs"]):
        vt = ""
        if p["path"] not in seen and ctx.page_by_path(p["path"]):
            seen.add(p["path"])
            vt = f' style="view-transition-name:vt-page-{page_slug(ctx, p["path"])}"'
        prog_rows.append(f"""<li class="prog wp-block-post" data-reveal>
<a href="{ctx.url(p['path'])}" data-cursor="Open">
<span class="prog-no">{i+1:02d}</span>
<h3 class="prog-title">{e(p['title'])}</h3>
<span class="prog-ages">{e(p['ages'])}</span>
<p class="prog-sum">{e(p['summary'])}</p>
<figure class="prog-fig"><img src="{ctx.media(p['image'])}" alt="" loading="lazy" width="320" height="200"{vt}></figure>
<span class="prog-arrow" aria-hidden="true">&#8599;</span>
</a></li>""")

    sess = cur["current_session"]
    feats = "".join(f'<li><b>{e(x["title"])}</b><span>{e(x["text"])}</span></li>' for x in cur["facility_features"])

    hours_tbl = f'<table class="rate-table"><tbody>{hours_rows(ctx)}</tbody></table>'

    return f"""
<section class="hero wp-block-group alignfull" id="hero" data-hero>
<div class="wrap">
<p class="hero-kicker g12"><span class="k1">Princeton, New Jersey</span><span class="k2">N 40.38&deg; &nbsp;W 74.59&deg;</span><span class="k3" data-weather aria-live="polite"></span></p>
<h1 class="hero-title" data-lines>
{lines(['Sixteen courts.', 'One <em>baseline.</em>'])}
</h1>
<div class="hero-lower g12">
<div class="hero-copy">
<p class="hero-lede">Six indoor courts, ten outdoor. Tennis, pickleball and badminton for juniors and adults, on Raymond Road in Princeton.</p>
<div class="wp-block-buttons hero-cta">{btn(ctx.book_url, 'Book a court')}{btn(ctx.register_url, 'Register', primary=False)}</div>
<p class="open-now" data-open><span class="pulse" aria-hidden="true"></span><span data-open-text>Indoor {e(f['hours'][0]['value'])} weekdays</span></p>
</div>
<figure class="hero-fig wp-block-image" data-unmask data-parallax><img src="{ctx.img('hero_indoor_hall')}" alt="Six indoor courts under a long vaulted roof at Princeton Racquet Club" width="1600" height="1200" fetchpriority="high"><figcaption>Indoor courts 2 to 6</figcaption></figure>
</div>
</div>
</section>

<section class="stats wp-block-group alignfull" aria-label="The club in numbers">
<ul class="wrap g12">{stats}</ul>
</section>

<section class="strip" id="courts" data-strip aria-label="Courts photo strip">
{sec_head('01', 'Courts', ['Painted lines,', 'cushioned <em>and clay.</em>'], 'Indoor DecoTurf for the winter, Har-Tru clay and hard courts for the summer. Scroll to move through the club.')}
<div class="strip-run" id="strip-run">
<div class="strip-pane">
<div class="strip-bar wrap"><span>Courts and programs</span><span class="strip-line"><i></i></span><span class="strip-hint">Scroll</span></div>
<ul class="strip-track">{strip_html}</ul>
</div>
</div>
<div id="strip-end"></div>
</section>

<section class="marquee-band" aria-label="Highlights">
<div class="marquee"><p><span>{e(f['award'])}</span><span>16 courts</span><span>Indoor {e(f['seasons']['indoor'])}</span><span>Outdoor {e(f['seasons']['outdoor'])}</span><span>Solar powered since 2012</span><span>{e(f['award'])}</span><span>16 courts</span></p></div>
</section>

<section class="programs wp-block-group alignfull" id="programs">
{sec_head('02', 'Programs', ['Everyone starts', 'somewhere. <em>Pick yours.</em>'], 'From first rallies at age four to league nights, taught by Tennis Network professionals.')}
<ul class="prog-list wrap wp-block-post-template">{''.join(prog_rows)}</ul>
</section>

<section class="play wp-block-group alignfull" id="play">
{sec_head('03', 'Play', ['Winter session', '<em>is open.</em>'])}
<div class="wrap g12 play-grid">
<div class="session" data-reveal>
<p class="session-name">{e(sess['name'])}</p>
<p class="session-dates">{e(sess['dates'])}</p>
<div class="wp-block-buttons">
<div class="wp-block-button is-light"><a class="wp-block-button__link wp-element-button magnetic" href="{ctx.url(sess['juniors_path'])}"><span>Junior schedule</span></a></div>
<div class="wp-block-button is-light"><a class="wp-block-button__link wp-element-button magnetic" href="{ctx.url(sess['adults_path'])}"><span>Adult schedule</span></a></div>
</div>
<p class="session-note">Register on CourtReserve. Everyone who plays is a free Member; Premier Membership is optional.</p>
</div>
<figure class="play-fig wp-block-image" data-unmask><img src="{ctx.img('pickleball_men')}" alt="Men playing supervised pickleball on a tennis court" loading="lazy" width="1600" height="1200"><figcaption>Pickleball, supervised play</figcaption></figure>
<div class="play-side">
<article class="play-card" data-reveal><h3><a href="{ctx.url('/pickleball/')}">Pickleball</a></h3><p>Supervised play, open play and court rentals in the Barn and Court 2.</p><a class="more" href="{ctx.url('/pickleball/')}">Schedule and rates</a></article>
<article class="play-card" data-reveal><h3><a href="{ctx.url('/badminton/')}">Badminton</a></h3><p>Two private courts lined for badminton, open time, contracts and coaching with Coach Kul.</p><a class="more" href="{ctx.url('/badminton/')}">Play badminton</a></article>
<article class="play-card" data-reveal><h3><a href="{ctx.url('/about-us/facilities-and-features/indoor-complex/')}">Indoor and outdoor</a></h3><p>Cushioned DecoTurf indoors, Har-Tru clay and hard courts outdoors.</p><a class="more" href="{ctx.url('/about-us/facilities-and-features/')}">The facility</a></article>
</div>
</div>
<div class="wrap feats"><ul class="g12">{feats}</ul></div>
</section>

<section class="news wp-block-group alignfull" id="news">
{sec_head('04', 'News', ['Notes from', 'the <em>front desk.</em>'])}
<div class="wrap"><ul class="news-grid wp-block-post-template">{_news_cards(ctx, 4)}</ul>
<p class="all-link"><a href="{ctx.url('/news/')}" data-cursor="All">All news</a></p></div>
</section>

<section class="visit wp-block-group alignfull" id="visit">
{sec_head('05', 'Visit', ['Raymond Road,', '<em>off Route 1.</em>'])}
<div class="wrap g12 visit-grid">
<div class="visit-contact" data-reveal>
<p class="big-phone"><a href="{ctx.phone_href}" class="magnetic">{e(ctx.phone)}</a></p>
<p class="visit-mail"><a href="mailto:{ctx.email}">{e(ctx.email)}</a></p>
<p class="visit-addr">{e(ctx.address_line)}<br>{e(f['address']['note'])}</p>
{hours_tbl}
<p class="award"><span>{e(f['award'])}</span></p>
</div>
<div class="visit-map" data-reveal data-unmask>
<iframe title="Map of Princeton Racquet Club on Raymond Road" src="{ctx.map_embed_url}" loading="lazy"></iframe>
<a href="{ctx.map_link}" target="_blank" rel="noopener">Open in Google Maps</a>
</div>
</div>
<div class="wrap closing" data-reveal>
<p class="closing-line" data-lines>{lines(['Ready when', 'you <em>are.</em>'])}</p>
<div class="wp-block-buttons">{btn(ctx.book_url, 'Book a court')}{btn(ctx.register_url, 'Register', primary=False)}</div>
</div>
</section>
"""


# ------------------------------------------------------------------ inner pages

def _crumbs(ctx, page):
    parts = "".join(f'<li><a href="{u}">{e(t)}</a></li>' for t, u in ctx.breadcrumbs(page))
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{parts}<li aria-current="page">{e(page["title"])}</li></ol></nav>'


def _seasons(ctx, page):
    for key, items in ctx.schedules.items():
        if any(page["path"] == p for _, p in items):
            tabs = "".join(
                f'<li><a href="{ctx.url(p)}"{" aria-current=page" if p == page["path"] else ""}>{e(n)}</a></li>' for n, p in items)
            return f'<div class="seasons"><h2>Season, {"juniors" if key == "juniors" else "adults"}</h2><ul>{tabs}</ul></div>'
    return ""


def _subnav(ctx, page):
    kids = ctx.children(page)
    par = ctx.parent(page)
    title, items = None, []
    if kids:
        title, items = "In this section", kids
    elif par:
        title, items = f"More from {par['title']}", [p for p in ctx.children(par) if p["id"] != page["id"]]
        items = [par] + items
    if not items:
        return ""
    li = "".join(f'<li><a href="{ctx.url(p["path"])}">{e(p["title"])}</a></li>' for p in items)
    return f'<nav class="subnav" aria-label="Related pages"><h2>{e(title)}</h2><ul>{li}</ul></nav>'


def _cta(ctx):
    return f"""<section class="page-cta wp-block-group alignfull"><div class="wrap">
<p class="cta-big" data-lines>{lines(['Questions?', 'Call <em>' + e(ctx.phone) + '</em>'])}</p>
<div class="wp-block-buttons">{btn(ctx.book_url, 'Book a court')}{btn(ctx.register_url, 'Register', primary=False)}{btn(ctx.phone_href, 'Call the front desk', external=False, primary=False)}</div>
</div></section>"""


def _page_head(ctx, page, kicker=None):
    img = page.get("featured_image")
    logo = ctx.curated["images"]["logo"]
    fig = ""
    base = img.rsplit("/", 1)[-1] if img else ""
    if img and "PRC-Logo" not in img and img != logo and not in_content(img, page.get("content", "")):
        fig = (f'<figure class="ph-fig wp-block-post-featured-image"><img src="{ctx.media(img)}" alt="" '
               f'width="640" height="480" style="view-transition-name:vt-page-{page["slug"]}"></figure>')
    return f"""<header class="ph wrap g12">
{_crumbs(ctx, page)}
<h1 class="ph-title wp-block-post-title" data-lines>{lines([e(page['title'])])}</h1>
</header>""", fig


def page(ctx, page):
    head, fig = _page_head(ctx, page)
    aside = _seasons(ctx, page) + _subnav(ctx, page)
    return f"""<article class="page wp-block-group">
{head}
<div class="ph-row wrap g12{' has-fig' if fig else ''}">
{fig}
<aside class="ph-aside">{aside}<div class="aside-cta"><a href="{ctx.phone_href}">{e(ctx.phone)}</a><a href="{ctx.book_url}" target="_blank" rel="noopener">Book on CourtReserve</a></div></aside>
</div>
<div class="body wrap"><div class="entry-content wp-block-post-content">{body(ctx, page)}</div></div>
</article>
{_cta(ctx)}"""


def page_membership(ctx, page):
    head, fig = _page_head(ctx, page)
    prem = ctx.facts["membership"]["premier"]
    tiles = "".join(f'<li data-reveal><span class="tile-l">Premier {e(p["label"])}</span><span class="tile-p">{e(p["price"])}</span><span class="tile-u">per year, tax included</span></li>' for p in prem)
    return f"""<article class="page page-membership wp-block-group">
{head}
<div class="ph-row wrap g12 has-fig">
{fig}
<aside class="ph-aside"><div class="seasons"><h2>Free Member</h2><p class="aside-p">{e(ctx.facts['membership']['basic'])}</p></div>
<div class="aside-cta"><a href="{ctx.register_url}" target="_blank" rel="noopener">Join on CourtReserve</a><a href="{ctx.phone_href}">{e(ctx.phone)}</a></div></aside>
</div>
<ul class="price-tiles wrap g12">{tiles}</ul>
<div class="body wrap"><div class="entry-content wp-block-post-content">{body(ctx, page)}</div></div>
</article>
{_cta(ctx)}"""


def page_visit(ctx, page):
    head, fig = _page_head(ctx, page)
    f = ctx.facts
    return f"""<article class="page page-visit wp-block-group">
{head}
<div class="visit-top wrap g12">
<div class="visit-contact">
<p class="big-phone"><a href="{ctx.phone_href}" class="magnetic">{e(ctx.phone)}</a></p>
<p class="visit-mail"><a href="mailto:{ctx.email}">{e(ctx.email)}</a></p>
</div>
<div class="visit-map" data-unmask><iframe title="Map of Princeton Racquet Club on Raymond Road" src="{ctx.map_embed_url}" loading="lazy"></iframe>
<a href="{ctx.map_link}" target="_blank" rel="noopener">Open in Google Maps</a></div>
</div>
<div class="body wrap"><div class="entry-content wp-block-post-content">{body(ctx, page)}</div></div>
</article>
{_cta(ctx)}"""


# ------------------------------------------------------------------ posts

def _cats(ctx, post):
    names = {c["slug"]: c["name"] for c in ctx.site["categories"]}
    return "".join(f'<a href="{ctx.url("/category/" + s + "/")}">{e(names[s])}</a>' for s in post["categories"] if s in names and s in [c["slug"] for c in ctx.categories])


def single(ctx, post):
    posts = ctx.posts
    i = next((k for k, p in enumerate(posts) if p["id"] == post["id"]), None)
    newer = posts[i - 1] if i and i > 0 else None
    older = posts[i + 1] if i is not None and i + 1 < len(posts) else None
    pn = ""
    if newer:
        pn += f'<a class="pn-prev" href="{ctx.url(newer["path"])}"><span>Newer</span>{e(newer["title"])}</a>'
    if older:
        pn += f'<a class="pn-next" href="{ctx.url(older["path"])}"><span>Older</span>{e(older["title"])}</a>'
    more = "".join(
        f'<li><a href="{ctx.url(p["path"])}"><time datetime="{p["date"][:10]}">{fmt_date(p["date"], "short")}</time><h3>{e(p["title"])}</h3></a></li>'
        for p in [q for q in posts[:6] if q["id"] != post["id"]][:4])
    fig = ""
    if post["featured_image"] and not in_content(post["featured_image"], post["content"]):
        fig = (f'<figure class="post-fig wp-block-post-featured-image"><img src="{ctx.media(post["featured_image"])}" alt="" '
               f'width="640" height="400" style="view-transition-name:vt-post-{post["id"]}"></figure>')
    return f"""<article class="post wp-block-group">
<header class="ph wrap g12">
<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="{ctx.url('/')}">Home</a></li><li><a href="{ctx.url('/news/')}">News</a></li></ol></nav>
<p class="post-meta"><time class="wp-block-post-date" datetime="{post['date'][:10]}">{fmt_date(post['date'])}</time><span class="post-cats wp-block-post-terms">{_cats(ctx, post)}</span></p>
<h1 class="ph-title post-title wp-block-post-title" data-lines>{lines([e(post['title'])])}</h1>
</header>
{fig}
<div class="body wrap"><div class="entry-content wp-block-post-content">{body(ctx, post)}</div></div>
<nav class="pn wrap" aria-label="Posts">{pn}</nav>
<aside class="more-news wrap"><h2>More news</h2><ul class="g12">{more}</ul></aside>
</article>
{_cta(ctx)}"""


def archive(ctx, title, posts, intro):
    pills = f'<li><a href="{ctx.url("/news/")}"{" aria-current=page" if ctx.current == "/news/" else ""}>All</a></li>' + "".join(
        f'<li><a href="{ctx.url("/category/" + c["slug"] + "/")}"{" aria-current=page" if ctx.current == "/category/" + c["slug"] + "/" else ""}>{e(c["name"])}</a></li>'
        for c in ctx.categories)
    cards = []
    for i, p in enumerate(posts):
        img = (f'<figure class="news-fig wp-block-post-featured-image"><img src="{ctx.media(p["featured_image"])}" alt="" loading="lazy" width="640" height="400" '
               f'style="view-transition-name:vt-post-{p["id"]}"></figure>') if p["featured_image"] else '<figure class="news-fig is-empty" aria-hidden="true"></figure>'
        cards.append(f"""<li class="arc-card wp-block-post" data-reveal><a href="{ctx.url(p['path'])}" data-cursor="Read">{img}
<div class="arc-txt"><span class="news-no">{i+1:02d}</span><time class="wp-block-post-date" datetime="{p['date'][:10]}">{fmt_date(p['date'])}</time>
<h2 class="wp-block-post-title">{e(p['title'])}</h2><p class="wp-block-post-excerpt">{e(p['excerpt'])}</p></div></a></li>""")
    return f"""<section class="archive wp-block-query">
<header class="ph wrap g12">
<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="{ctx.url('/')}">Home</a></li><li aria-current="page">News</li></ol></nav>
<h1 class="ph-title" data-lines>{lines([e(title)])}</h1>
{f'<p class="ph-intro">{e(intro)}</p>' if intro else ''}
</header>
<nav class="pills wrap" aria-label="News categories"><ul>{pills}</ul></nav>
<ul class="arc-grid wrap wp-block-post-template">{''.join(cards)}</ul>
</section>
{_cta(ctx)}"""

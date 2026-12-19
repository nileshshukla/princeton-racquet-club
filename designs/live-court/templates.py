"""Live Court: an interactive, data-alive club. Concept 10.

Template contract: see scripts/build.py. Every section of the homepage is a self-contained
block of markup (a future WordPress block pattern). Live behaviour is added by script.js.
"""
from __future__ import annotations

import math
import sys
from datetime import datetime
from html import escape as e
from pathlib import Path

# ------------------------------------------------------------------ data (facts only)

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
INDOOR_MONTHS = {8, 9, 10, 11, 0, 1, 2, 3, 4}   # September to May
OUTDOOR_MONTHS = {3, 4, 5, 6, 7, 8, 9}          # April to October

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
# Pickleball week, copied from the /pickleball/ page. day index Monday = 0.
SESSIONS = [
    (1, "09:30", "11:00", "sup"), (3, "09:30", "11:00", "sup"), (4, "09:30", "11:00", "sup"),
    (4, "18:30", "20:00", "sup"), (5, "16:00", "17:30", "sup"),
    (4, "11:00", "12:30", "open"), (4, "20:00", "21:30", "open"),
    (5, "17:30", "19:00", "open"), (6, "18:30", "20:00", "open"),
]
AXIS_START, AXIS_END = 6, 22  # hours shown on the timeline

# Court groups for the map and its text equivalent.
GROUPS = [
    {"id": "barn", "zone": "indoor", "title": "Court 1, the Barn", "eyebrow": "Indoor, cushioned DecoTurf hard",
     "text": "One of the oldest indoor courts in the area. A private court, lined for two pickleball or badminton courts. Restrooms, lockers and showers are in the Barn as well as the main building.",
     "chips": ["Private court", "Pickleball", "Badminton"]},
    {"id": "chapel", "zone": "indoor", "title": "Court 2, the former chapel", "eyebrow": "Indoor, cushioned DecoTurf hard",
     "text": "Formerly a chapel for the 7th Day Adventist. Another private court, a favourite for group lessons and the 10 and Under program, and lined for two pickleball or badminton courts.",
     "chips": ["Private court", "10 and Under favourite", "Pickleball", "Badminton"]},
    {"id": "main", "zone": "indoor", "title": "Courts 3 to 6, the main courts", "eyebrow": "Indoor, cushioned DecoTurf hard",
     "text": "Courts 2 to 6 sit in the main building. Courts 3 to 6 are the main courts, with a spacious upper lobby for court side viewing, two lower lobbies, the Pro Shop and locker rooms.",
     "chips": ["4 courts", "Court side lobby", "Pro Shop"]},
    {"id": "clay", "zone": "outdoor", "title": "Six Har-Tru clay courts", "eyebrow": "Outdoor, April to October",
     "text": "Softer on the hip, knee and ankle, with a slower ball and cooler temperatures. The surface dries quickly after rain. Reservations open up to one week in advance.",
     "chips": ["6 courts", "Har-Tru clay"], "rate": "clay"},
    {"id": "hard", "zone": "outdoor", "title": "Four outdoor hard courts", "eyebrow": "Outdoor, April to October",
     "text": "Four hard courts beside the clay, open daily from 6:30 am to dusk during the outdoor season. Open time can be reserved up to seven days ahead by Premier Members and five days ahead by Members.",
     "chips": ["4 courts", "DecoTurf hard"], "rate": "hard"},
    {"id": "garden", "zone": "outdoor", "title": "The Memorial Garden", "eyebrow": "Outdoor, next to the clay courts",
     "text": "A quiet garden beside the clay courts where trees honour players we remember. Sit, rest and take in the courts.",
     "chips": ["Garden", "In memory"]},
]


def hm(s: str) -> float:
    h, m = s.split(":")
    return int(h) + int(m) / 60


def clock(s: str) -> str:
    h, m = (int(x) for x in s.split(":"))
    suffix = "am" if h < 12 else "pm"
    h12 = h % 12 or 12
    return f"{h12}:{m:02d} {suffix}" if m else f"{h12} {suffix}"


# ------------------------------------------------------------------ small helpers

def btn(href: str, label: str, kind: str = "fill", ext: bool = False, extra: str = "") -> str:
    tgt = ' target="_blank" rel="noopener"' if ext else ""
    return (f'<div class="wp-block-button is-style-{kind}{(" " + extra) if extra else ""}"><a class="wp-block-button__link wp-element-button" href="{href}"{tgt}>{e(label)}</a></div>')


def book(ctx, label="Book a court", kind="fill") -> str:
    return btn(ctx.book_url, label, kind, True)


def register(ctx, label="Register or log in", kind="outline") -> str:
    return btn(ctx.register_url, label, kind, True)


def fmt_date(iso: str) -> str:
    return datetime.fromisoformat(iso).strftime("%B %-d, %Y")


def ticker(value: str, label: str, cls: str = "") -> str:
    return (f'<div class="stat {cls}"><span class="stat-num" data-count="{e(value)}">{e(value)}</span>'
            f'<span class="stat-label">{e(label)}</span></div>')


def section(cls: str, inner: str, ident: str = "", label: str = "") -> str:
    ida = f' id="{ident}"' if ident else ""
    lab = f' aria-labelledby="{label}"' if label else ""
    return f'<section class="wp-block-group lc-section {cls}"{ida}{lab}>{inner}</section>'


def sec_head(eyebrow: str, title: str, hid: str, lead: str = "") -> str:
    lead_html = f'<p class="sec-lead">{lead}</p>' if lead else ""
    return (f'<div class="sec-head reveal"><span class="eyebrow">{e(eyebrow)}</span>'
            f'<h2 class="wp-block-heading" id="{hid}">{e(title)}</h2>{lead_html}</div>')


# ------------------------------------------------------------------ head

def head_extra(ctx) -> str:
    return (
        '<meta name="theme-color" content="#08362a">'
        '<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Outfit:wght@300..800&family=JetBrains+Mono:wght@400;500;600&display=swap">'
        "<script>document.documentElement.classList.add('js');"
        "setTimeout(function(){if(!window.__lcReady)document.documentElement.classList.remove('js')},4500);</script>"
    )


# ------------------------------------------------------------------ header / footer

def header(ctx) -> str:
    a = ctx.alert
    items = []
    for i, n in enumerate(ctx.nav):
        cur = ' aria-current="page"' if ctx.is_current(n["path"]) and n["path"] != "/" else ""
        if n["children"]:
            subs = "".join(
                f'<li class="wp-block-navigation-item"><a href="{ctx.url(c["path"])}">{e(c["title"])}</a></li>' for c in n["children"]
            )
            items.append(
                f'<li class="wp-block-navigation-item has-child"><div class="nav-row"><a href="{ctx.url(n["path"])}"{cur}>{e(n["title"])}</a>'
                f'<button type="button" class="sub-toggle" aria-expanded="false" aria-label="Show {e(n["title"])} pages"><svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true"><path d="M2 4l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.6"/></svg></button></div>'
                f'<ul class="submenu">{subs}</ul></li>'
            )
        else:
            items.append(f'<li class="wp-block-navigation-item"><a href="{ctx.url(n["path"])}"{cur}>{e(n["title"])}</a></li>')
    return f"""<div class="alert-bar"><a href="{a['url']}"><span class="pulse" aria-hidden="true"></span><span>{e(a['text'])}</span><span class="alert-go" aria-hidden="true">Read more</span></a></div>
<header class="site-header" id="site-header">
<div class="bar">
<a class="brand" href="{ctx.url('/')}" aria-label="Princeton Racquet Club, home"><img src="{ctx.img('logo')}" alt="" width="56" height="56"><span class="brand-text"><strong>Princeton Racquet Club</strong><small>and Tennis Network</small></span></a>
<button type="button" class="menu-btn" aria-expanded="false" aria-controls="site-nav"><span class="menu-bars" aria-hidden="true"></span><span class="menu-label">Menu</span></button>
<nav class="wp-block-navigation site-nav" id="site-nav" aria-label="Primary"><ul class="wp-block-navigation__container">{''.join(items)}</ul>
<div class="nav-actions"><a class="nav-phone" href="{ctx.phone_href}"><span class="mono">{e(ctx.phone)}</span></a>
<div class="wp-block-buttons">{book(ctx)}</div></div></nav>
</div>
<div class="open-strip" data-open-strip hidden><span class="dot" aria-hidden="true"></span><span data-open-text></span></div>
</header>"""


def footer(ctx) -> str:
    f = ctx.facts
    cols = []
    for n in ctx.nav:
        kids = n["children"] or []
        sub = "".join(f'<li><a href="{ctx.url(c["path"])}">{e(c["title"])}</a></li>' for c in kids)
        sub = f"<ul>{sub}</ul>" if sub else ""
        cols.append(f'<li><a class="foot-top" href="{ctx.url(n["path"])}">{e(n["title"])}</a>{sub}</li>')
    hours = "".join(f'<li><span>{e(h["label"])}</span><span class="mono">{e(h["value"])}</span></li>' for h in f["hours"])
    return f"""<footer class="site-footer wp-block-group">
<div class="foot-court" aria-hidden="true"><svg viewBox="0 0 780 360" preserveAspectRatio="xMidYMid slice"><g fill="none" stroke="currentColor" stroke-width="2"><rect x="10" y="10" width="760" height="340"/><path d="M10 45h760M10 315h760M180 45v270M600 45v270M180 180h420M390 0v360"/></g></svg></div>
<div class="foot-inner">
<div class="foot-brand"><div class="foot-logo"><img src="{ctx.img('logo')}" alt="" width="72" height="72" loading="lazy"></div>
<p class="foot-name">Princeton Racquet Club</p><p class="foot-sub">and Tennis Network</p>
<p>{e(ctx.address_line)}<br>{e(f['address']['note'])}</p>
<p><a class="mono" href="{ctx.phone_href}">{e(ctx.phone)}</a><br><a class="mono" href="mailto:{ctx.email}">{e(ctx.email)}</a></p>
<div class="wp-block-buttons">{book(ctx, 'Open CourtReserve')}</div>
<p class="foot-open" data-open-strip-inline hidden><span class="dot" aria-hidden="true"></span> <span data-open-text></span></p></div>
<nav class="foot-nav" aria-label="Site directory"><ul>{''.join(cols)}</ul></nav>
<div class="foot-hours"><h2 class="foot-h">Hours</h2><ul>{hours}</ul>
<p class="small">Indoor season {e(f['seasons']['indoor'])}. Outdoor season {e(f['seasons']['outdoor'])}. Holiday hours are posted in <a href="{ctx.url('/news/')}">News</a>.</p>
<h2 class="foot-h">Proprietors</h2><p>{e(' and '.join(f['proprietors']))}</p>
<p class="small">Booking is run on <a href="{ctx.book_url}" target="_blank" rel="noopener">CourtReserve</a>.</p></div>
</div>
<div class="foot-base"><p>&copy; 2026 Princeton Racquet Club</p></div>
</footer>"""


# ------------------------------------------------------------------ the court map

def court_lines(x: float, y: float, w: float, h: float) -> str:
    """Top-down tennis court lines in absolute coordinates (78 ft by 36 ft scaled to w by h)."""
    sx, sy = w / 78, h / 36

    def X(v): return round(x + v * sx, 1)
    def Y(v): return round(y + v * sy, 1)
    paths = [
        f"M{X(0)} {Y(0)}H{X(78)}V{Y(36)}H{X(0)}Z",
        f"M{X(0)} {Y(4.5)}H{X(78)}",
        f"M{X(0)} {Y(31.5)}H{X(78)}",
        f"M{X(18)} {Y(4.5)}V{Y(31.5)}",
        f"M{X(60)} {Y(4.5)}V{Y(31.5)}",
        f"M{X(18)} {Y(18)}H{X(60)}",
    ]
    out = "".join(f'<path class="ln" pathLength="1" d="{d}"/>' for d in paths)
    out += f'<path class="ln net" pathLength="1" d="M{X(39)} {Y(-3)}V{Y(39)}"/>'
    return out


def court_el(idx: int, group: str, name: str, x: float, y: float, surface: str, pb: bool = False, label: str = "") -> str:
    w, h = 110, 51
    pbl = ""
    if pb:
        pbl = (f'<rect class="pb" x="{x+6}" y="{y+9}" width="46" height="{h-18}" rx="1"/>'
               f'<rect class="pb" x="{x+58}" y="{y+9}" width="46" height="{h-18}" rx="1"/>')
    ball = (f'<g class="ball-x" style="--bw:{w-16}px;--bd:{(idx % 5) * 0.37 + 1.6:.2f}s;--bo:-{idx * 0.41:.2f}s">'
            f'<g class="ball-y"><circle cx="{x+8}" cy="{y+h/2}" r="2.6"/></g></g>')
    cap = f'<text class="ct" x="{x}" y="{y-7}">{e(label)}</text>' if label else ""
    return (
        f'<g class="court s-{surface}" data-group="{group}" data-name="{e(name)}" style="--i:{idx}">'
        f'<rect class="ring" x="{x-5}" y="{y-5}" width="{w+10}" height="{h+10}" rx="5"/>'
        f'<rect class="surf" x="{x-3}" y="{y-3}" width="{w+6}" height="{h+6}" rx="3"/>'
        f'{pbl}{court_lines(x, y, w, h)}{ball}{cap}</g>'
    )


def court_svg(focus: str) -> str:
    c = []
    n = 0
    # indoor: Barn (court 1)
    c.append(court_el(n, "barn", "Court 1, the Barn", 50, 90, "indoor", True, "COURT 1 BARN")); n += 1
    # main building: courts 2..6 in a 2 column grid
    slots = [(2, "chapel", 240, 90, True), (3, "main", 390, 90, False), (4, "main", 240, 190, False), (5, "main", 390, 190, False), (6, "main", 240, 290, False)]
    for num, grp, x, y, pb in slots:
        nm = "Court 2, the former chapel" if num == 2 else f"Court {num}, a main court"
        c.append(court_el(n, grp, nm, x, y, "indoor", pb, f"COURT {num}")); n += 1
    # outdoor clay 3 x 2
    for k in range(6):
        x = 600 + (k % 3) * 125
        y = 90 + (k // 3) * 100
        c.append(court_el(n, "clay", f"Clay court {k+1} of 6", x, y, "clay", False, f"CLAY {k+1}")); n += 1
    # hard 4
    for k in range(4):
        c.append(court_el(n, "hard", f"Hard court {k+1} of 4", 600 + k * 125, 310, "hard", False, f"HARD {k+1}")); n += 1
    garden_dots = "".join(
        f'<circle class="tree" cx="{cx}" cy="{cy}" r="{r}" style="--i:{j}"/>'
        for j, (cx, cy, r) in enumerate([(1050, 110, 14), (1100, 130, 11), (1075, 160, 16), (1130, 185, 12), (1040, 200, 11), (1100, 220, 14)])
    )
    garden = (f'<g class="court s-garden" data-group="garden" data-name="The Memorial Garden" style="--i:{n}">'
              f'<rect class="ring" x="1015" y="72" width="140" height="170" rx="10"/>'
              f'<rect class="surf" x="1020" y="77" width="130" height="160" rx="8"/>{garden_dots}'
              f'<text class="ct" x="1020" y="65">MEMORIAL GARDEN</text></g>')
    return f"""<svg class="map-svg" viewBox="0 0 1200 430" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Schematic top-down map of the 16 courts and the Memorial Garden. The same facts are listed as text below the map.">
<g class="zone zone-in"><rect class="zone-box" x="20" y="30" width="540" height="372" rx="14"/>
<rect class="bldg" x="30" y="40" width="180" height="170" rx="6"/><text class="zt" x="22" y="22">INDOOR · DECOTURF HARD</text>
<rect class="bldg" x="222" y="40" width="326" height="352" rx="6"/>
<text class="bt" x="42" y="62">THE BARN</text><text class="bt" x="234" y="62">MAIN BUILDING</text>
<g class="lobby"><rect x="390" y="290" width="148" height="92" rx="4"/><text x="464" y="334">Lobbies</text><text x="464" y="354">Pro Shop</text></g></g>
<g class="zone zone-out"><rect class="zone-box" x="580" y="30" width="600" height="372" rx="14"/><text class="zt" x="582" y="22">OUTDOOR · APRIL TO OCTOBER</text>
<text class="bt" x="600" y="60">HAR-TRU CLAY (6)</text><text class="bt" x="600" y="276">HARD (4)</text></g>
<g class="courts-g">{''.join(c)}{garden}</g>
</svg>"""


def court_map(ctx, focus: str = "all", heading: bool = True) -> str:
    rates = {r["item"].split(" (")[0]: r for r in ctx.curated["rates"]["outdoor"]}
    lis = []
    for g in GROUPS:
        rate = ""
        if g.get("rate") == "clay":
            r = ctx.curated["rates"]["outdoor"][0]
            rate = f'<p class="court-rate mono">Premier {e(r["premier"])} per hour, Member {e(r["member"])} per hour</p>'
        elif g.get("rate") == "hard":
            r = ctx.curated["rates"]["outdoor"][1]
            rate = f'<p class="court-rate mono">Premier {e(r["premier"])} per hour, Member {e(r["member"])} per hour</p>'
        chips = "".join(f'<span class="chip">{e(c)}</span>' for c in g["chips"])
        lis.append(
            f'<li class="court-item zone-{g["zone"]}" data-group="{g["id"]}"><div class="court-item-head"><span class="mono eyebrow-sm">{e(g["eyebrow"])}</span>'
            f'<h3>{e(g["title"])}</h3></div><p>{e(g["text"])}</p>{rate}<div class="chips-static">{chips}</div>'
            f'<button type="button" class="pick js-only" data-pick="{g["id"]}">Show on map</button></li>'
        )
    head = ""
    if heading:
        head = sec_head("Court map", "Sixteen courts, one glance", "map-title",
                        "Six indoor courts, six Har-Tru clay courts, four outdoor hard courts and the Memorial Garden. Hover, focus or tap a court.")
    focus_note = {"indoor": "Indoor courts highlighted", "outdoor": "Outdoor courts highlighted", "all": ""}[focus]
    return f"""<div class="court-map wp-block-group" data-court-map data-draw data-focus="{focus}">
{head}
<div class="map-layout">
<div class="map-stage reveal">
<a class="skip-map" href="#court-list">Skip the map and read the court list</a>
<div class="map-scroll" tabindex="-1" data-map-scroll><div class="map-box">{court_svg(focus)}</div></div>
<p class="map-hint mono"><span class="js-only">Arrow keys move between courts. </span>Schematic, not to scale. {e(focus_note)}</p>
<ul class="map-legend mono" aria-hidden="true"><li><i class="sw sw-indoor"></i>Indoor DecoTurf</li><li><i class="sw sw-clay"></i>Har-Tru clay</li><li><i class="sw sw-hard"></i>Outdoor hard</li><li><i class="sw sw-pb"></i>Pickleball and badminton lines</li></ul>
</div>
<aside class="court-card reveal" id="court-card" aria-live="polite" aria-label="Selected court details">
<span class="mono eyebrow-sm" data-cc-eyebrow>{e(GROUPS[0]['eyebrow'])}</span>
<h3 data-cc-title>{e(GROUPS[0]['title'])}</h3>
<p data-cc-text>{e(GROUPS[0]['text'])}</p>
<div class="chips-static" data-cc-chips>{''.join(f'<span class="chip">{e(c)}</span>' for c in GROUPS[0]['chips'])}</div>
<p class="court-rate mono" data-cc-rate hidden></p>
<div class="wp-block-buttons">{book(ctx, 'Book on CourtReserve')}</div>
</aside>
</div>
<div class="court-list-wrap"><h3 class="list-h" id="court-list-h">Every court, in text</h3>
<ul class="court-list" id="court-list" aria-labelledby="court-list-h">{''.join(lis)}</ul></div>
</div>"""


# ------------------------------------------------------------------ live widgets

def open_ring(ctx) -> str:
    f = ctx.facts
    return f"""<article class="card live-card open-card" data-open-card>
<header class="card-head"><span class="mono eyebrow-sm">Open now</span><span class="live-pill" data-open-pill>Eastern time</span></header>
<div class="ring-wrap"><svg viewBox="0 0 140 140" class="ring-svg" role="img" aria-label="Progress through today's indoor opening hours"><circle class="ring-track" cx="70" cy="70" r="58"/><circle class="ring-bar" cx="70" cy="70" r="58" pathLength="100" data-open-ring/></svg>
<div class="ring-center"><span class="ring-big mono" data-open-big>6:30 am</span><span class="ring-small" data-open-small>to 11 pm</span></div></div>
<p class="card-line" data-open-line>Indoor courts: weekdays {e(f['hours'][0]['value'])}, weekends {e(f['hours'][1]['value'])}.</p>
<p class="card-sub" data-open-outdoor>Outdoor courts: {e(f['hours'][2]['value'])}, {e(f['seasons']['outdoor'])}.</p>
</article>"""


def weather_card(ctx) -> str:
    return f"""<article class="card live-card weather-card" data-weather>
<header class="card-head"><span class="mono eyebrow-sm">Princeton weather</span><span class="live-pill" data-weather-pill>Live</span></header>
<div class="wx-main"><span class="wx-temp mono" data-wx-temp hidden></span><span class="wx-desc" data-wx-desc>Outdoor season is {e(ctx.facts['seasons']['outdoor'])}.</span></div>
<ul class="wx-meta mono" data-wx-meta hidden><li data-wx-wind></li><li data-wx-rain></li></ul>
<p class="card-line wx-note" data-wx-note>Indoor courts play in any weather. Outdoor season runs {e(ctx.facts['seasons']['outdoor'])}.</p>
</article>"""


def next_card(ctx) -> str:
    return """<article class="card live-card next-card" data-next-card>
<header class="card-head"><span class="mono eyebrow-sm">Next pickleball session</span><a class="card-link" href="#pickleball">See the week</a></header>
<p class="next-count mono" data-next-count>See the weekly list below</p>
<p class="card-line" data-next-what>Supervised and open play run most days of the week.</p>
<p class="card-sub" data-next-when></p>
</article>"""


def season_dial(ctx) -> str:
    cx = cy = 130
    def arc(r: float, m: int, gap: float = 2.2) -> str:
        a0 = -90 + m * 30 + gap / 2
        a1 = -90 + (m + 1) * 30 - gap / 2
        p0 = (cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0)))
        p1 = (cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1)))
        return f"M{p0[0]:.2f} {p0[1]:.2f}A{r} {r} 0 0 1 {p1[0]:.2f} {p1[1]:.2f}"
    segs, labels = [], []
    for m in range(12):
        ind = "on" if m in INDOOR_MONTHS else "off"
        out = "on" if m in OUTDOOR_MONTHS else "off"
        segs.append(f'<path class="dseg seg-in {ind}" data-m="{m}" pathLength="1" d="{arc(104, m)}" style="--i:{m}"/>')
        segs.append(f'<path class="dseg seg-out {out}" data-m="{m}" pathLength="1" d="{arc(82, m)}" style="--i:{m}"/>')
        a = math.radians(-90 + m * 30 + 15)
        labels.append(f'<text class="mlabel" data-m="{m}" x="{cx + 124 * math.cos(a):.1f}" y="{cy + 124 * math.sin(a) + 4:.1f}">{MONTHS[m][0]}</text>')
    f = ctx.facts
    return f"""<article class="card live-card dial-card" data-dial>
<header class="card-head"><span class="mono eyebrow-sm">Season dial</span><span class="live-pill" data-dial-pill>Year round</span></header>
<div class="dial-wrap"><svg viewBox="0 0 260 260" class="dial-svg" role="img" aria-label="Twelve month ring. Indoor season {e(f['seasons']['indoor'])}. Outdoor season {e(f['seasons']['outdoor'])}.">
{''.join(segs)}{''.join(labels)}<g class="hand" data-dial-hand><circle r="6" cx="130" cy="26"/></g></svg>
<div class="dial-center"><span class="dial-month mono" data-dial-month>12 months</span><span class="dial-state" data-dial-state>Seasons</span></div></div>
<ul class="dial-key mono"><li><i class="sw sw-indoor"></i>Indoor {e(f['seasons']['indoor'])}</li><li><i class="sw sw-clay"></i>Outdoor {e(f['seasons']['outdoor'])}</li></ul>
<p class="card-sub" data-dial-note>Indoor courts run {e(f['seasons']['indoor'])}. Outdoor courts run {e(f['seasons']['outdoor'])}.</p>
</article>"""


def date_now():
    return datetime.now()


def session_card(ctx) -> str:
    s = ctx.curated["current_session"]
    return f"""<article class="card live-card session-card">
<header class="card-head"><span class="mono eyebrow-sm">On the schedule</span><span class="live-pill">Registration open</span></header>
<h3 class="session-name">{e(s['name'])}</h3>
<p class="session-dates mono">{e(s['dates'])}</p>
<div class="chips-static"><a class="chip chip-link" href="{ctx.url(s['juniors_path'])}">Junior schedule</a><a class="chip chip-link" href="{ctx.url(s['adults_path'])}">Adult schedule</a><a class="chip chip-link" href="{ctx.url('/tennis-network/')}">Tennis Network</a></div>
<p class="card-sub">{e(ctx.alert['text'])}</p>
</article>"""


def timeline(ctx, heading: bool = True) -> str:
    rate = {r["item"]: r for r in ctx.curated["rates"]["pickleball"]}
    sup, opn = rate["Supervised play"], rate["Open play"]
    rows = []
    span = AXIS_END - AXIS_START
    for d, name in enumerate(DAYS):
        bars = []
        for (sd, s0, s1, kind) in SESSIONS:
            if sd != d:
                continue
            left = (hm(s0) - AXIS_START) / span * 100
            width = (hm(s1) - hm(s0)) / span * 100
            lab = "Supervised" if kind == "sup" else "Open play"
            bars.append(
                f'<span class="tl-bar k-{kind}" style="left:{left:.2f}%;width:{width:.2f}%" data-day="{d}" data-start="{s0}" data-end="{s1}" data-kind="{kind}" title="{lab} {clock(s0)} to {clock(s1)}">'
                f'<span class="tl-bar-t">{clock(s0).replace(" am", "a").replace(" pm", "p")}</span></span>')
        rows.append(f'<div class="tl-row" data-row="{d}"><span class="tl-day mono">{name}</span><div class="tl-track">{"".join(bars)}</div></div>')
    ticks = "".join(f'<span style="left:{(h - AXIS_START) / span * 100:.2f}%">{(h % 12 or 12)}{"a" if h < 12 else "p"}</span>' for h in range(AXIS_START, AXIS_END + 1, 2))
    lst = []
    for d, name in enumerate(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]):
        ses = [(s0, s1, k) for (sd, s0, s1, k) in SESSIONS if sd == d]
        if not ses:
            continue
        txt = ", ".join(f'{"supervised play" if k == "sup" else "open play"} {clock(a)} to {clock(b)}' for a, b, k in sorted(ses))
        lst.append(f"<li><strong>{name}</strong> {txt}</li>")
    head = ""
    if heading:
        head = sec_head("Pickleball and badminton", "The pickleball week, live", "pickleball-title",
                        "Court 1 (the Barn) and Court 2 each have two lined pickleball courts. Everyone plays with a free CourtReserve account.")
    return f"""<div class="timeline-block wp-block-group" data-timeline>
{head}
<div class="tl-grid">
<div class="tl-main card reveal">
<div class="tl-top"><div class="tl-legend mono"><span><i class="sw sw-sup"></i>Supervised, {e(sup['premier'])} Premier or {e(sup['member'])} Member</span><span><i class="sw sw-open"></i>Open play, {e(opn['premier'])} Premier or {e(opn['member'])} Member</span></div>
<p class="tl-next mono" data-next-count-inline></p></div>
<div class="tl" role="img" aria-label="Weekly pickleball timeline, listed in full as text below">{''.join(rows)}<div class="tl-axis mono" aria-hidden="true">{ticks}</div><div class="tl-now" data-tl-now hidden></div></div>
<ul class="tl-list">{''.join(lst)}</ul>
<p class="card-sub">Supervised play (beginner to advanced): players are assisted with rotations, rules, scoring and tips. Open play (advanced beginners to advanced): bring your paddle and ball, form your own matches and rotate.</p>
<div class="wp-block-buttons">{book(ctx, 'Join pickleball on CourtReserve')}{btn(ctx.url('/pickleball/'), 'Pickleball details', 'outline')}</div>
</div>
</div>
</div>"""


def rates_block(ctx, heading: bool = True, groups=("outdoor", "lessons", "pickleball")) -> str:
    titles = {"outdoor": "Outdoor and summer court rates", "lessons": "Lesson rates (Tennis Network)", "pickleball": "Pickleball"}
    blocks = []
    for g in groups:
        rows = []
        for r in ctx.curated["rates"][g]:
            rows.append(
                f'<div class="rate-row" data-p="{e(r["premier"])}" data-m="{e(r["member"])}"><span class="rate-item">{e(r["item"])}</span>'
                f'<span class="rate-price"><span class="rp"><small>Premier</small> {e(r["premier"])}</span><span class="rm"><small>Member</small> {e(r["member"])}</span></span>'
                f'<span class="rate-big mono" data-rate-big aria-live="polite"></span><span class="rate-save mono" data-rate-save></span></div>')
        blocks.append(f'<div class="rate-group card reveal"><h3>{e(titles[g])}</h3>{"".join(rows)}</div>')
    prem = "".join(f'<li><span>{e(p["label"])}</span><strong class="mono" data-count="{p["price"].strip("$")}" data-prefix="$">{e(p["price"])}</strong><small>per year</small></li>' for p in ctx.facts["membership"]["premier"])
    head = ""
    if heading:
        head = sec_head("Rates", "Premier or Member, you choose", "rates-title",
                        "Everyone who plays is a free Member. Premier Membership is optional and takes the price down. Flip the switch to compare.")
    return f"""<div class="rates wp-block-group" data-rates data-tier="premier">
{head}
<div class="rates-bar reveal"><div class="seg" role="group" aria-label="Choose membership tier" data-seg><span class="seg-thumb" aria-hidden="true"></span>
<button type="button" class="seg-btn" data-tier="premier" aria-pressed="true">Premier Member</button><button type="button" class="seg-btn" data-tier="member" aria-pressed="false">Member (free)</button></div>
<p class="rates-note" data-rates-note>Both tiers shown. {e(ctx.facts['membership']['premier_note'])}</p></div>
<div class="rates-grid">{''.join(blocks)}
<div class="rate-group card prem-card reveal"><h3>Premier Membership per year</h3><ul class="prem-list">{prem}</ul><p class="card-sub">The membership year runs August 1 to July 31. Prices include tax.</p>
<div class="wp-block-buttons">{register(ctx, 'Join on CourtReserve', 'fill')}</div></div></div>
</div>"""


def program_cards(ctx) -> str:
    cards = []
    for p in ctx.curated["programs"]:
        cards.append(
            f'<li class="prog-card card reveal" data-aud="{p["audience"]}"><a href="{ctx.url(p["path"])}"><div class="prog-img"><img src="{ctx.media(p["image"])}" alt="" loading="lazy" width="320" height="240"></div>'
            f'<div class="prog-body"><span class="mono eyebrow-sm">Ages {e(p["ages"])}</span><h3>{e(p["title"])}</h3><p>{e(p["summary"])}</p><span class="arrow" aria-hidden="true">Open</span></div></a></li>')
    return "".join(cards)


def post_card(ctx, p) -> str:
    img = (f'<img src="{ctx.media(p["featured_image"])}" alt="" loading="lazy" width="400" height="260">' if p.get("featured_image")
           else '<span class="ph" aria-hidden="true"></span>')
    return (f'<li class="wp-block-post post-card card reveal"><a href="{ctx.url(p["path"])}"><div class="post-img wp-block-post-featured-image">{img}</div>'
            f'<div class="post-body"><time class="wp-block-post-date mono" datetime="{p["date"][:10]}">{fmt_date(p["date"])}</time>'
            f'<h3 class="wp-block-post-title">{e(p["title"])}</h3><p class="wp-block-post-excerpt">{e(p["excerpt"])}</p></div></a></li>')


# ------------------------------------------------------------------ front page

def front_page(ctx) -> str:
    f = ctx.facts
    stats = "".join(ticker(s["value"], s["label"]) for s in ctx.curated["stats"])
    feats = "".join(f'<li class="feat card reveal"><h3>{e(x["title"])}</h3><p>{e(x["text"])}</p></li>' for x in ctx.curated["facility_features"])
    news = "".join(post_card(ctx, p) for p in ctx.posts[:3])
    hours = "".join(f'<tr><th scope="row">{e(h["label"])}</th><td class="mono">{e(h["value"])}</td></tr>' for h in f["hours"])
    hero = f"""<section class="wp-block-cover lc-hero" id="hero" aria-labelledby="hero-title">
<div class="hero-bg" aria-hidden="true" data-draw><svg viewBox="0 0 1200 600" preserveAspectRatio="xMidYMid slice" class="hero-court"><g fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round">
<path class="ln" pathLength="1" d="M60 70H1140V530H60Z"/><path class="ln" pathLength="1" d="M60 150H1140"/><path class="ln" pathLength="1" d="M60 450H1140"/><path class="ln" pathLength="1" d="M330 150V450"/><path class="ln" pathLength="1" d="M870 150V450"/><path class="ln" pathLength="1" d="M330 300H870"/><path class="ln net" pathLength="1" d="M600 40V560"/></g></svg>
<span class="hero-ball" data-hero-ball></span></div>
<div class="wp-block-cover__inner-container hero-inner">
<div class="hero-copy">
<p class="eyebrow mono"><span class="pulse" aria-hidden="true"></span>Princeton and South Brunswick, NJ</p>
<h1 class="wp-block-heading hero-title" id="hero-title"><span class="hl">Sixteen courts.</span> <span class="hl">One club</span> <span class="hl hl-accent">that never stops.</span></h1>
<p class="hero-lead">Indoor and outdoor tennis, pickleball and badminton, with Tennis Network lessons for juniors and adults. Winner of the {e(f['award'])}.</p>
<div class="wp-block-buttons hero-cta">{book(ctx, 'Book a court')}{register(ctx, 'Register or log in', 'ghost')}</div>
<p class="hero-live" data-open-strip-inline hidden><span class="dot" aria-hidden="true"></span> <span data-open-text></span></p>
</div>
<figure class="hero-photo wp-block-image" data-tilt><img src="{ctx.img('hero_indoor_wide')}" alt="Players on the indoor courts at Princeton Racquet Club" width="1600" height="1200" fetchpriority="high">
<figcaption class="hero-tag mono"><span>{e(f['courts']['indoor']['surface'])}</span><span>6 indoor courts</span></figcaption></figure>
</div>
<div class="hero-stats">{stats}</div>
</section>"""

    live = section("lc-live", f"""<div class="wrap-wide">{sec_head('Live at the club', 'Right now at PRC', 'live-title', 'Hours in Eastern time, the season, the weather and the next pickleball session, all worked out in your browser.')}
<div class="bento">{open_ring(ctx)}{weather_card(ctx)}{next_card(ctx)}{season_dial(ctx)}{session_card(ctx)}</div></div>""", "live", "live-title")

    mapsec = section("lc-map-sec", f'<div class="wrap-wide">{court_map(ctx)}</div>', "map", "map-title")

    pb = section("lc-pb", f'<div class="wrap-wide">{timeline(ctx)}<div class="bad-note card reveal"><div><span class="mono eyebrow-sm">Badminton</span><h3>Two private courts for badminton</h3><p>Courts 1 and 2 are lined for two badminton courts each. Open time, seasonal contracts and coaching with Coach Kul, a certified badminton coach.</p></div>{btn(ctx.url("/badminton/"), "Badminton at PRC", "outline")}</div></div>', "pickleball", "pickleball-title")

    chips = ('<div class="chips js-only" role="group" aria-label="Filter programs" data-chips><span class="chip-thumb" aria-hidden="true"></span>'
             '<button type="button" class="chip-btn" data-f="all" aria-pressed="true">All</button><button type="button" class="chip-btn" data-f="juniors" aria-pressed="false">Juniors</button>'
             '<button type="button" class="chip-btn" data-f="adults" aria-pressed="false">Adults</button><button type="button" class="chip-btn" data-f="multi" aria-pressed="false">Pickleball and badminton</button></div>')
    progs = section("lc-prog", f"""<div class="wrap-wide">{sec_head('Programs', 'Find your game', 'prog-title', 'Tennis Network is the official program of the club. Junior and adult clinics, leagues, camp and private lessons.')}
{chips}<ul class="prog-grid" data-prog-grid>{program_cards(ctx)}</ul></div>""", "programs", "prog-title")

    rates = section("lc-rates", f'<div class="wrap-wide">{rates_block(ctx)}</div>', "rates", "rates-title")

    facil = section("lc-facil", f"""<div class="wrap-wide">{sec_head('The club', 'Indoor, outdoor and everything between', 'facil-title')}
<div class="wp-block-columns facil-cols"><div class="wp-block-column reveal"><figure class="wp-block-image"><img src="{ctx.img('main_courts')}" alt="Players on the main courts" loading="lazy" width="640" height="480"></figure><h3>Indoor</h3><p>Six cushioned DecoTurf hard courts, from the Barn to the main courts, from September to May.</p></div>
<div class="wp-block-column reveal"><figure class="wp-block-image"><img src="{ctx.img('clay_courts')}" alt="Har-Tru clay courts" loading="lazy" width="640" height="480"></figure><h3>Outdoor</h3><p>Six Har-Tru clay courts and four hard courts, April to October.</p></div>
<div class="wp-block-column reveal"><figure class="wp-block-image"><img src="{ctx.img('entrance_garden')}" alt="The club entrance garden" loading="lazy" width="640" height="480"></figure><h3>Around the courts</h3><p>The Memorial Garden, lobbies, Pro Shop and locker rooms.</p></div></div>
<ul class="feat-grid">{feats}</ul>
<div class="wp-block-buttons">{btn(ctx.url('/about-us/facilities-and-features/'), 'Facilities and features', 'outline')}</div></div>""", "facilities", "facil-title")

    award = section("lc-award", f"""<div class="wrap-wide award reveal"><figure class="wp-block-image"><img src="{ctx.img('facility_award')}" alt="The USTA Outstanding Facility Award being presented to the club" loading="lazy" width="647" height="500"></figure>
<div><span class="mono eyebrow-sm">Recognised</span><h2 class="wp-block-heading">{e(f['award'])}</h2><p>Andy Andrews, VP USTA, presented the award to Princeton Racquet Club. The club is also solar powered, with a solar array completed in March 2012.</p>{btn(ctx.url('/about-us/'), 'About PRC', 'outline')}</div></div>""")

    newss = section("lc-news", f"""<div class="wrap-wide">{sec_head('News', 'Latest from the club', 'news-title')}<ul class="post-grid wp-block-post-template">{news}</ul><div class="wp-block-buttons">{btn(ctx.url('/news/'), 'All news', 'outline')}</div></div>""", "news", "news-title")

    visit = section("lc-visit", f"""<div class="wrap-wide visit-grid"><div class="reveal"><span class="eyebrow">Visit</span><h2 class="wp-block-heading" id="visit-title">Come and play</h2>
<p>{e(ctx.address_line)}<br>{e(f['address']['note'])}</p>
<p><a class="big-link mono" href="{ctx.phone_href}">{e(ctx.phone)}</a><br><a class="mono" href="mailto:{ctx.email}">{e(ctx.email)}</a></p>
<figure class="wp-block-table"><table><tbody>{hours}</tbody></table></figure>
<div class="wp-block-buttons">{book(ctx)}{btn(ctx.url('/visit/'), 'Visit and contact', 'outline')}</div></div>
<div class="map-embed reveal"><iframe title="Map of Princeton Racquet Club" src="{ctx.map_embed_url}" loading="lazy" width="600" height="420"></iframe><a class="mono" href="{ctx.map_link}" target="_blank" rel="noopener">Open in Google Maps</a></div></div>""", "visit", "visit-title")

    return hero + live + mapsec + pb + progs + rates + facil + award + newss + visit


# ------------------------------------------------------------------ inner pages

def crumbs(ctx, page) -> str:
    items = "".join(f'<li><a href="{u}">{e(t)}</a></li>' for t, u in ctx.breadcrumbs(page))
    return f'<nav class="crumbs mono" aria-label="Breadcrumb"><ol>{items}<li aria-current="page">{e(page["title"])}</li></ol></nav>'


def season_switch(ctx, page) -> str:
    for key, label, parent in (("juniors", "Junior", "/tennis-network/junior-programs/"), ("adults", "Adult", "/tennis-network/adult-programs/")):
        seasons = ctx.schedules[key]
        if page["path"] in [p for _, p in seasons] or page["path"] == parent:
            links = "".join(
                f'<a class="seg-btn" href="{ctx.url(p)}"{" aria-current=page" if p == page["path"] else ""}>{s}</a>' for s, p in seasons)
            return f'<nav class="season-switch" aria-label="{label} schedule by season"><span class="mono eyebrow-sm">{label} schedule</span><div class="seg seg-links" data-seg-links><span class="seg-thumb" aria-hidden="true"></span>{links}</div></nav>'
    return ""


def subnav(ctx, page) -> str:
    kids = ctx.children(page)
    par = ctx.parent(page)
    sibs = ctx.children(par) if par else []
    title, items = None, []
    if kids:
        title, items = page["title"], kids
    elif sibs:
        title, items = par["title"], sibs
    if not items:
        return ""
    lis = "".join(f'<li><a href="{ctx.url(p["path"])}"{" aria-current=page" if p["id"] == page["id"] else ""}>{e(p["title"])}</a></li>' for p in items)
    return f'<nav class="subnav" aria-label="In this section"><span class="mono eyebrow-sm">{e(title)}</span><ul>{lis}</ul></nav>'


def page_hero(ctx, page, extra: str = "") -> str:
    img = ""
    if page.get("featured_image") and page["featured_image"].split("/")[-1] not in page.get("content", ""):
        img = f'<figure class="ph-photo wp-block-image"><img src="{ctx.media(page["featured_image"])}" alt="" width="640" height="420" fetchpriority="high"></figure>'
    cls = "has-photo" if img else ""
    ex = page["excerpt"]
    lead = f'<p class="ph-lead">{e(ex)}</p>' if ex and len(ex) < 220 else ""
    return f"""<section class="wp-block-cover page-hero {cls}"><div class="ph-lines" aria-hidden="true"><svg viewBox="0 0 800 300" preserveAspectRatio="xMidYMid slice"><g fill="none" stroke="currentColor" stroke-width="2"><path class="ln" pathLength="1" d="M20 20H780V280H20Z"/><path class="ln" pathLength="1" d="M20 70H780M20 230H780M260 70V230M540 70V230M260 150H540"/></g></svg></div>
<div class="wp-block-cover__inner-container ph-inner"><div class="ph-copy">{crumbs(ctx, page)}<h1 class="wp-block-post-title">{e(page['title'])}</h1>{lead}{extra}</div>{img}</div></section>"""


def aside(ctx, page) -> str:
    return f"""<aside class="page-aside">{season_switch(ctx, page)}{subnav(ctx, page)}
<div class="aside-card card"><span class="mono eyebrow-sm">Plan your visit</span><p class="aside-open" data-open-strip-inline hidden><span class="dot" aria-hidden="true"></span> <span data-open-text></span></p>
<div class="wp-block-buttons">{book(ctx)}</div><p><a class="mono" href="{ctx.phone_href}">{e(ctx.phone)}</a></p></div></aside>"""


def cta(ctx) -> str:
    return f"""<section class="wp-block-group page-cta reveal"><div><h2 class="wp-block-heading">Ready to play?</h2><p>Book on CourtReserve, or call the front desk on <a class="mono" href="{ctx.phone_href}">{e(ctx.phone)}</a>.</p></div>
<div class="wp-block-buttons">{book(ctx)}{register(ctx, 'Register or log in', 'ghost')}</div></section>"""


def page(ctx, page, before: str = "", after: str = "", hero_extra: str = "") -> str:
    return f"""{page_hero(ctx, page, hero_extra)}{before}
<div class="page-grid">{aside(ctx, page)}<article class="entry-content wp-block-post-content">{ctx.content(page)}{after}</article></div>
{cta(ctx)}"""


def page_facilities_and_features(ctx, p) -> str:
    return page(ctx, p, before=f'<section class="lc-section lc-map-sec inner-map"><div class="wrap-wide">{court_map(ctx, "all")}</div></section>')


def page_indoor_complex(ctx, p) -> str:
    return page(ctx, p, before=f'<section class="lc-section lc-map-sec inner-map"><div class="wrap-wide">{court_map(ctx, "indoor")}</div></section>')


def page_outdoor_complex(ctx, p) -> str:
    return page(ctx, p, before=f'<section class="lc-section lc-map-sec inner-map"><div class="wrap-wide">{court_map(ctx, "outdoor")}</div></section>')


def page_pickleball(ctx, p) -> str:
    return page(ctx, p, before=f'<section class="lc-section lc-pb inner-pb" id="pickleball"><div class="wrap-wide">{timeline(ctx, heading=False)}</div></section>')


def page_membership(ctx, p) -> str:
    return page(ctx, p, before=f'<section class="lc-section lc-rates inner-rates" id="rates"><div class="wrap-wide">{rates_block(ctx, heading=False)}</div></section>')


def page_visit(ctx, p) -> str:
    f = ctx.facts
    ring = open_ring(ctx)
    return f"""{page_hero(ctx, p)}
<section class="lc-section visit-top"><div class="wrap-wide visit-cards">{ring}
<article class="card"><span class="mono eyebrow-sm">Front desk</span><p class="big-link"><a class="mono" href="{ctx.phone_href}">{e(ctx.phone)}</a></p><p><a class="mono" href="mailto:{ctx.email}">{e(ctx.email)}</a></p><p>{e(ctx.address_line)}<br>{e(f['address']['note'])}</p><div class="wp-block-buttons">{book(ctx)}</div></article>
<div class="map-embed"><iframe title="Map of Princeton Racquet Club" src="{ctx.map_embed_url}" loading="lazy" width="600" height="420"></iframe><a class="mono" href="{ctx.map_link}" target="_blank" rel="noopener">Open in Google Maps</a></div></div></section>
<div class="page-grid">{aside(ctx, p)}<article class="entry-content wp-block-post-content">{ctx.content(p)}</article></div>
{cta(ctx)}"""


def single(ctx, post) -> str:
    cats = {c["slug"]: c["name"] for c in ctx.site["categories"]}
    chips = "".join(
        f'<a class="chip chip-link" href="{ctx.url("/category/" + s + "/")}">{e(cats[s])}</a>' for s in post["categories"] if s in {c["slug"] for c in ctx.categories})
    idx = next((i for i, x in enumerate(ctx.posts) if x["slug"] == post["slug"]), 0)
    newer = ctx.posts[idx - 1] if idx > 0 else None
    older = ctx.posts[idx + 1] if idx + 1 < len(ctx.posts) else None
    pn = ""
    if older:
        pn += f'<a class="pn" href="{ctx.url(older["path"])}"><span class="mono eyebrow-sm">Older</span><span>{e(older["title"])}</span></a>'
    if newer:
        pn += f'<a class="pn pn-next" href="{ctx.url(newer["path"])}"><span class="mono eyebrow-sm">Newer</span><span>{e(newer["title"])}</span></a>'
    img = f'<figure class="post-feature wp-block-post-featured-image"><img src="{ctx.media(post["featured_image"])}" alt="" width="640" height="420"></figure>' if post.get("featured_image") and post["featured_image"].split("/")[-1] not in post.get("content", "") else ""
    more = "".join(post_card(ctx, x) for x in ctx.posts[:3] if x["slug"] != post["slug"])[:]
    return f"""<section class="wp-block-cover page-hero post-hero {'has-photo' if img else ''}"><div class="wp-block-cover__inner-container ph-inner"><div class="ph-copy">
<nav class="crumbs mono" aria-label="Breadcrumb"><ol><li><a href="{ctx.url('/')}">Home</a></li><li><a href="{ctx.url('/news/')}">News</a></li></ol></nav>
<h1 class="wp-block-post-title">{e(post['title'])}</h1><p class="post-meta"><time class="wp-block-post-date mono" datetime="{post['date'][:10]}">{fmt_date(post['date'])}</time><span class="chips-static">{chips}</span></p></div>{img}</div></section>
<div class="post-wrap"><article class="entry-content wp-block-post-content">{ctx.content(post)}</article>
<nav class="post-nav" aria-label="More news">{pn}</nav>
<section class="more-news"><h2 class="wp-block-heading">More news</h2><ul class="post-grid wp-block-post-template">{more}</ul></section></div>
{cta(ctx)}"""


def archive(ctx, title, posts, intro) -> str:
    cur = ctx.current
    cats = [("News", "/news/")] + [(c["name"], f"/category/{c['slug']}/") for c in ctx.categories if c["slug"] != "news"]
    filt = "".join(f'<a class="chip chip-link"{" aria-current=page" if cur == pth else ""} href="{ctx.url(pth)}">{e(n)}</a>' for n, pth in cats)
    cards = "".join(post_card(ctx, p) for p in posts)
    sub = intro or f"Posts filed under {title}."
    return f"""<section class="wp-block-cover page-hero"><div class="ph-lines" aria-hidden="true"><svg viewBox="0 0 800 300" preserveAspectRatio="xMidYMid slice"><g fill="none" stroke="currentColor" stroke-width="2"><path class="ln" pathLength="1" d="M20 20H780V280H20Z"/><path class="ln" pathLength="1" d="M260 20V280M540 20V280M20 150H780"/></g></svg></div>
<div class="wp-block-cover__inner-container ph-inner"><div class="ph-copy"><nav class="crumbs mono" aria-label="Breadcrumb"><ol><li><a href="{ctx.url('/')}">Home</a></li><li aria-current="page">{e(title)}</li></ol></nav><h1 class="wp-block-heading">{e(title)}</h1><p class="ph-lead">{e(sub)}</p></div></div></section>
<div class="archive-wrap"><nav class="chips-static filter-chips" aria-label="Filter news by category">{filt}</nav>
<ul class="post-grid wp-block-post-template">{cards}</ul></div>
{cta(ctx)}"""


def not_found(ctx) -> str:
    return f'<section class="page-hero"><div class="ph-inner"><div class="ph-copy"><h1>Out of bounds</h1><p class="ph-lead">That page is not on our courts. <a href="{ctx.url("/")}">Back to the home page</a>.</p></div></div></section>'

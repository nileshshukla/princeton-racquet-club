# /// script
# requires-python = ">=3.11"
# dependencies = ["beautifulsoup4>=4.12"]
# ///
"""Pull content from the live princetonracquetclub.com WordPress REST API.

Writes content/site.json and downloads every image the kept content uses into
content/media/. Page HTML is normalised into core WordPress block markup
(wp-block-image, wp-block-gallery, wp-block-table) so the same HTML can be
pasted back into the block editor during migration.

Run:  uv run scripts/fetch_content.py
"""

from __future__ import annotations

import html
import json
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

from bs4 import BeautifulSoup, Comment, NavigableString, Tag

SITE = "https://www.princetonracquetclub.com"
API = f"{SITE}/wp-json/wp/v2"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "content"
MEDIA = OUT / "media"
POSTS_TO_KEEP = 30
MAX_IMG_WIDTH = 1600
UA = {"User-Agent": "Mozilla/5.0 (content-migration-prototype)"}

# Facts that are not in a structured field on the live site. Sources noted.
FACTS = {
    "name": "Princeton Racquet Club",
    "tagline": "and Tennis Network",
    "short_name": "PRC",
    "phone": "732-329-6200",  # posts and pages, many occurrences
    "email": "princetonracquetclub@gmail.com",  # posts, many occurrences
    "email_tournaments": "prctournaments@gmail.com",  # 2021 post
    "address": {
        # Street number not published on the site. Posts place the driveway on
        # Raymond Road, next to Sandor Drive, near US Route 1.
        "street": "Raymond Road",
        "locality": "Princeton",
        "region": "NJ",
        "postal_code": "08540",
        "note": "South Brunswick Township, off US Route 1",
        "verify": True,
    },
    "map_query": "Princeton Racquet Club, Raymond Road, Princeton, NJ",
    "proprietors": ["Colleen Cosgrove", "Judith Davidson Vogt"],
    "directors": [
        {"name": "Colleen Cosgrove", "credentials": "USPTA/PTR"},
        {"name": "Judith Davidson Vogt", "credentials": "USPTA/PTR"},
    ],
    "staff": {
        "administration": ["Doris Manahan"],
        "facilities": ["Maria Oliveira", "Dennis Oliveira", "Nelson Oliveira"],
        "stringer": "JR",
        "badminton_coach": "Coach Kul",
    },
    "courts": {
        "indoor": {"count": 6, "surface": "Cushioned DecoTurf hard"},
        "outdoor_clay": {"count": 6, "surface": "Har-Tru clay"},
        "outdoor_hard": {"count": 4, "surface": "DecoTurf hard"},
        "pickleball_badminton": "Courts 1 (the Barn) and 2 are each lined for two pickleball / badminton courts",
    },
    "seasons": {"indoor": "September to May", "outdoor": "April to October"},
    "hours": [
        {"label": "Indoor, weekdays", "value": "6:30 am to 11:00 pm"},
        {"label": "Indoor, weekends", "value": "6:30 am to 10:00 pm"},
        {"label": "Outdoor, daily", "value": "6:30 am to dusk"},
    ],
    "membership": {
        "basic": "Everyone who plays at PRC is automatically a Member (free) with a CourtReserve account.",
        "premier": [
            {"label": "Adult", "price": "$60"},
            {"label": "Junior", "price": "$45"},
            {"label": "Family", "price": "$110"},
        ],
        "premier_note": "Premier Members get discounts on court time, lessons, events and the Pro Shop, plus earlier booking. Prices include tax.",
    },
    "award": "USTA Outstanding Facility Award",
    "sustainability": "Solar array completed March 2012",
    "booking": {
        "portal": "https://app.courtreserve.com/Online/Portal/Index/5872",
        "register": "https://app.courtreserve.com/Online/Portal/Index/5872",
        "label": "CourtReserve",
    },
}

session_cache: dict[str, bytes] = {}


def get(url: str, retries: int = 3) -> bytes:
    if url in session_cache:
        return session_cache[url]
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
                session_cache[url] = data
                return data
        except Exception as e:  # noqa: BLE001
            if attempt == retries - 1:
                raise
            print(f"  retry {url}: {e}", file=sys.stderr)
            time.sleep(2)
    raise RuntimeError("unreachable")


def get_json(url: str):
    return json.loads(get(url))


# ---------------------------------------------------------------- images

image_map: dict[str, str] = {}  # original uploads URL -> local media path


def upload_url(src: str) -> str | None:
    """Turn a Photon (i0.wp.com) or direct URL into the original uploads URL."""
    if not src:
        return None
    src = html.unescape(src)
    m = re.search(r"(?:www\.)?princetonracquetclub\.com(/wp-content/uploads/[^?\"'\s]+)", src)
    if not m:
        return None
    path = m.group(1)
    # Drop WordPress size suffixes like -300x254 so we fetch the original.
    path = re.sub(r"-\d{2,4}x\d{2,4}(?=\.\w+$)", "", path)
    return SITE + path


def localise_image(src: str) -> str | None:
    url = upload_url(src)
    if not url:
        return None
    if url in image_map:
        return image_map[url]
    rel = url.split("/wp-content/uploads/", 1)[1]
    rel = urllib.parse.unquote(rel)
    rel = re.sub(r"[^A-Za-z0-9._/-]", "-", rel)
    dest = MEDIA / rel
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        try:
            data = get(url)
        except Exception as e:  # noqa: BLE001
            print(f"  image failed {url}: {e}", file=sys.stderr)
            return None
        dest.write_bytes(data)
        if dest.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}:
            subprocess.run(
                ["sips", "--resampleWidth", str(MAX_IMG_WIDTH), str(dest)]
                if _width(dest) > MAX_IMG_WIDTH
                else ["true"],
                capture_output=True,
            )
            if dest.suffix.lower() in {".jpg", ".jpeg"}:
                subprocess.run(
                    ["sips", "-s", "formatOptions", "78", str(dest)], capture_output=True
                )
    local = "media/" + rel
    image_map[url] = local
    return local


def _width(p: Path) -> int:
    r = subprocess.run(["sips", "-g", "pixelWidth", str(p)], capture_output=True, text=True)
    m = re.search(r"pixelWidth: (\d+)", r.stdout)
    return int(m.group(1)) if m else 0


def image_dims(local: str) -> tuple[int, int]:
    p = OUT / local
    r = subprocess.run(
        ["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(p)], capture_output=True, text=True
    )
    w = re.search(r"pixelWidth: (\d+)", r.stdout)
    h = re.search(r"pixelHeight: (\d+)", r.stdout)
    return (int(w.group(1)) if w else 0, int(h.group(1)) if h else 0)


# ---------------------------------------------------------------- links

known_paths: set[str] = set()  # site-relative paths we render, e.g. /about-us/


def site_path(href: str) -> str | None:
    href = html.unescape(href or "")
    m = re.match(r"https?://(?:www\.)?princetonracquetclub\.com(/[^#?]*)?", href)
    if not m:
        return None
    path = m.group(1) or "/"
    if not path.endswith("/") and "." not in path.rsplit("/", 1)[-1]:
        path += "/"
    return path


# ---------------------------------------------------------------- HTML cleanup


def make_figure(soup: BeautifulSoup, img: Tag, caption: str | None, cls: str) -> Tag | None:
    local = localise_image(img.get("src", "")) or localise_image(
        (img.get("srcset") or "").split(" ")[0]
    )
    if not local:
        return None
    w, h = image_dims(local)
    fig = soup.new_tag("figure", attrs={"class": cls})
    new = soup.new_tag(
        "img",
        attrs={
            "src": "{{media}}/" + local[len("media/"):],
            "alt": (img.get("alt") or caption or "").strip(),
            "loading": "lazy",
            "decoding": "async",
        },
    )
    if w and h:
        new["width"], new["height"] = str(w), str(h)
    fig.append(new)
    if caption:
        fc = soup.new_tag("figcaption", attrs={"class": "wp-element-caption"})
        fc.string = caption
        fig.append(fc)
    return fig


def clean(html_in: str) -> tuple[str, list[str]]:
    """Return (block-style html, list of local image paths in order)."""
    soup = BeautifulSoup(html_in, "html.parser")

    for sel in [
        "div.sharedaddy",
        "div#jp-post-flair",
        "div.jp-relatedposts",
        "div.wpcnt",
        "script",
        "style",
        "noscript",
    ]:
        for el in soup.select(sel):
            el.decompose()
    for c in soup.find_all(string=lambda s: isinstance(s, Comment)):
        c.extract()

    # Classic galleries -> core/gallery block markup.
    for gal in soup.select("div.gallery"):
        new_gal = soup.new_tag(
            "figure", attrs={"class": "wp-block-gallery has-nested-images columns-3 is-cropped"}
        )
        for item in gal.select(".gallery-item"):
            img = item.find("img")
            if not img:
                continue
            cap_el = item.select_one(".gallery-caption")
            cap = cap_el.get_text(" ", strip=True) if cap_el else None
            fig = make_figure(soup, img, cap, "wp-block-image size-large")
            if fig:
                new_gal.append(fig)
        if new_gal.contents:
            gal.replace_with(new_gal)
        else:
            gal.decompose()

    # Captioned images [caption] shortcode output.
    for cap_div in soup.select("div.wp-caption, figure.wp-caption"):
        img = cap_div.find("img")
        cap_el = cap_div.select_one(".wp-caption-text")
        cap = cap_el.get_text(" ", strip=True) if cap_el else None
        fig = make_figure(soup, img, cap, "wp-block-image size-large") if img else None
        if fig:
            cap_div.replace_with(fig)
        else:
            cap_div.decompose()

    # Loose images.
    for img in list(soup.find_all("img")):
        if img.find_parent("figure", class_="wp-block-image"):
            continue
        fig = make_figure(soup, img, None, "wp-block-image size-large")
        target = img
        # unwrap <a> linking to attachment / file
        if img.parent and img.parent.name == "a":
            target = img.parent
        if fig:
            # lift out of a <p> so we don't nest block figures in paragraphs
            p = target.find_parent("p")
            if p and not p.get_text(strip=True):
                p.replace_with(fig)
            else:
                target.replace_with(fig)
        else:
            target.decompose()

    # Tables -> core/table.
    for t in soup.find_all("table"):
        for a in ["style", "width", "border", "cellpadding", "cellspacing", "class"]:
            t.attrs.pop(a, None)
        if t.parent.name != "figure":
            wrap = soup.new_tag("figure", attrs={"class": "wp-block-table"})
            t.wrap(wrap)

    # Links.
    for a in soup.find_all("a"):
        href = a.get("href", "")
        path = site_path(href)
        if path is None:
            if href.startswith("http"):
                a["rel"] = "noopener"
            continue
        if path.startswith("/wp-content/uploads/"):
            if path.lower().endswith(".pdf"):
                a["href"] = href.replace("http://", "https://")
                continue
            local = localise_image(href)
            a["href"] = "{{media}}/" + local[len("media/"):] if local else SITE + path
        elif path in known_paths:
            a["href"] = "{{base}}" + path
        else:
            a["href"] = SITE + path  # not mirrored: fall back to live site

    # Strip presentational cruft.
    for el in soup.find_all(True):
        for attr in ["style", "align", "class", "id", "width", "height", "border", "data-attachment-id"]:
            if el.name in {"figure", "img", "figcaption"} and attr in {"class", "width", "height"}:
                continue
            el.attrs.pop(attr, None)
        if el.name in {"span", "font", "center"}:
            el.unwrap()

    # Remove empty paragraphs / &nbsp; spacers / empty headings.
    for el in soup.find_all(["p", "h1", "h2", "h3", "h4", "h5", "h6", "div", "strong", "em", "b"]):
        if not el.get_text(strip=True).replace("\xa0", "") and not el.find(["img", "figure", "iframe", "table"]):
            el.decompose()

    # Unwrap bare divs.
    for d in soup.find_all("div"):
        d.unwrap()

    # Demote h1 in content (theme owns the page h1).
    for h in soup.find_all("h1"):
        h.name = "h2"

    out = str(soup)
    out = out.replace("\xa0", " ")
    out = re.sub(r"\n{3,}", "\n\n", out).strip()
    imgs = re.findall(r'src="\{\{media\}\}/([^"]+)"', out)
    return out, ["media/" + i for i in imgs]


def plain(h: str, n: int = 240) -> str:
    t = BeautifulSoup(h, "html.parser").get_text(" ", strip=True)
    t = re.sub(r"\s+", " ", html.unescape(t)).replace("\xa0", " ")
    return t if len(t) <= n else t[: n - 1].rsplit(" ", 1)[0] + "…"


# ---------------------------------------------------------------- main


def main() -> None:
    OUT.mkdir(exist_ok=True)
    MEDIA.mkdir(exist_ok=True)

    print("fetching pages, categories, posts")
    pages_raw = get_json(f"{API}/pages?per_page=100")
    cats_raw = get_json(f"{API}/categories?per_page=100")
    posts_raw = get_json(f"{API}/posts?per_page={POSTS_TO_KEEP}")

    by_id = {p["id"]: p for p in pages_raw}

    def page_path(p) -> str:
        parts = [p["slug"]]
        while p["parent"]:
            p = by_id[p["parent"]]
            parts.insert(0, p["slug"])
        return "/" + "/".join(parts) + "/"

    for p in pages_raw:
        known_paths.add(page_path(p))
    for p in posts_raw:
        known_paths.add(site_path(p["link"]))
    known_paths.add("/")

    featured_ids = {p["featured_media"] for p in pages_raw + posts_raw if p.get("featured_media")}
    media_meta = {}
    if featured_ids:
        ids = ",".join(str(i) for i in featured_ids)
        for m in get_json(f"{API}/media?include={ids}&per_page=100"):
            media_meta[m["id"]] = m["source_url"]

    pages = []
    for p in pages_raw:
        print("  page", p["slug"])
        body, imgs = clean(p["content"]["rendered"])
        feat = localise_image(media_meta.get(p["featured_media"], "")) if p["featured_media"] else None
        pages.append(
            {
                "id": p["id"],
                "slug": p["slug"],
                "path": page_path(p),
                "parent": p["parent"],
                "title": html.unescape(p["title"]["rendered"]).strip(),
                "modified": p["modified"],
                "content": body,
                "excerpt": plain(body),
                "featured_image": feat or (imgs[0] if imgs else None),
                "images": imgs,
            }
        )

    cats = {c["id"]: {"id": c["id"], "slug": c["slug"], "name": html.unescape(c["name"]), "count": c["count"]} for c in cats_raw}

    posts = []
    for p in posts_raw:
        print("  post", p["slug"])
        body, imgs = clean(p["content"]["rendered"])
        feat = localise_image(media_meta.get(p["featured_media"], "")) if p["featured_media"] else None
        posts.append(
            {
                "id": p["id"],
                "slug": p["slug"],
                "path": site_path(p["link"]),
                "date": p["date"],
                "title": html.unescape(p["title"]["rendered"]).strip(),
                "categories": [cats[c]["slug"] for c in p["categories"] if c in cats],
                "content": body,
                "excerpt": plain(body, 200),
                "featured_image": feat or (imgs[0] if imgs else None),
                "images": imgs,
            }
        )

    # Homepage slider and logo from the Tonic theme.
    print("fetching homepage assets")
    home = get(SITE + "/").decode("utf-8", "replace")
    hero = []
    for src in re.findall(r'<img[^>]+src="([^"]+)"', home)[:4]:
        loc = localise_image(src)
        if loc and loc not in hero:
            hero.append(loc)
    logo = localise_image(SITE + "/wp-content/uploads/2016/01/PRC-Logo-1.png")

    # Navigation mirrors the live sidebar "Pages" widget + top nav intent.
    def child_nav(parent_id):
        kids = sorted((p for p in pages if p["parent"] == parent_id), key=lambda x: x["title"])
        return [{"title": k["title"], "path": k["path"], "children": child_nav(k["id"])} for k in kids]

    def node(slug):
        p = next(x for x in pages if x["slug"] == slug)
        return {"title": p["title"], "path": p["path"], "children": child_nav(p["id"])}

    nav = [node("about-us"), node("tennis-network"), node("pickleball"), node("badminton"), node("pro-shop")]

    site = {
        "source": SITE,
        "fetched": time.strftime("%Y-%m-%d"),
        "totals": {"pages": len(pages_raw), "posts_on_live_site": int(_total("posts")), "media_on_live_site": int(_total("media"))},
        "facts": FACTS,
        "logo": logo,
        "hero_images": hero,
        "nav": nav,
        "categories": sorted(cats.values(), key=lambda c: -c["count"]),
        "pages": pages,
        "posts": posts,
    }
    (OUT / "site.json").write_text(json.dumps(site, indent=2, ensure_ascii=False))
    print(f"wrote content/site.json: {len(pages)} pages, {len(posts)} posts, {len(image_map)} images")


def _total(kind: str) -> str:
    req = urllib.request.Request(f"{API}/{kind}?per_page=1", headers=UA, method="GET")
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.headers.get("X-WP-Total", "0")


if __name__ == "__main__":
    main()

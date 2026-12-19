"""Minimal reference implementation of the template contract (see scripts/build.py)."""
from html import escape as e


def header(ctx):
    items = "".join(f'<li><a href="{ctx.url(i["path"])}">{e(i["title"])}</a></li>' for i in ctx.nav)
    return f'<header class="wrap"><a href="{ctx.url("/")}">{e(ctx.facts["name"])}</a><nav><ul>{items}</ul></nav><a href="{ctx.book_url}">Book a court</a></header>'


def footer(ctx):
    return f'<footer class="wrap"><p>{e(ctx.address_line)} · <a href="{ctx.phone_href}">{ctx.phone}</a></p></footer>'


def front_page(ctx):
    posts = "".join(f'<li><a href="{ctx.url(p["path"])}">{e(p["title"])}</a></li>' for p in ctx.posts[:5])
    return f'<section class="wrap"><h1>{e(ctx.facts["name"])}</h1><img src="{ctx.img("hero_indoor_wide")}" alt="" width="600"><ul>{posts}</ul></section>'


def page(ctx, page):
    return f'<article class="wrap"><h1>{e(page["title"])}</h1><div class="entry-content">{ctx.content(page)}</div></article>'


def single(ctx, post):
    return f'<article class="wrap"><h1>{e(post["title"])}</h1><div class="entry-content">{ctx.content(post)}</div></article>'


def archive(ctx, title, posts, intro):
    items = "".join(f'<li><a href="{ctx.url(p["path"])}">{e(p["title"])}</a></li>' for p in posts)
    return f'<section class="wrap"><h1>{e(title)}</h1><ul>{items}</ul></section>'

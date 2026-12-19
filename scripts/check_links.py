"""Check every internal href/src in docs/<design> resolves to a file.

    python3 scripts/check_links.py rally
"""
import re, sys
from pathlib import Path
from urllib.parse import urlparse, unquote

DOCS = Path(__file__).resolve().parent.parent / "docs"
BASE = "/princeton-racquet-club"
bad = 0
for design in sys.argv[1:] or [d.name for d in DOCS.iterdir() if d.is_dir() and d.name not in {"media", "gallery"}]:
    for f in (DOCS / design).rglob("*.html"):
        text = f.read_text()
        if 'name="robots" content="noindex' not in text:
            print(f"NOINDEX MISSING {f}"); bad += 1
        for url in re.findall(r'(?:href|src)="([^"#]+)', text):
            if url.startswith(("http", "mailto:", "tel:", "data:", "//")):
                continue
            path = unquote(urlparse(url).path)
            if not path.startswith(BASE):
                print(f"NOT UNDER BASE {f.relative_to(DOCS)}: {url}"); bad += 1; continue
            if path in (BASE, BASE + "/"):
                continue  # gallery index, built last
            target = DOCS / path[len(BASE):].lstrip("/")
            if target.is_dir():
                target = target / "index.html"
            if not target.exists():
                print(f"BROKEN {f.relative_to(DOCS)}: {url}"); bad += 1
print("ok" if not bad else f"{bad} problems")
sys.exit(1 if bad else 0)

"""Keep the dashboard course shortcuts aligned with the Teaching pages."""
from pathlib import Path
from html import escape
import re

path = Path("dist/index.html")
page = path.read_text(encoding="utf-8")
nav = re.search(r'<nav\b[^>]*aria-label="Find my class"[^>]*>.*?</nav>', page, re.S)
assert nav, "Dashboard course navigation not found"
block = nav.group()
scope = re.search(r'\b(data-astro-cid-[\w-]+)', block)
attr = " " + scope.group(1) if scope else ""
block = block.replace("Find my class", "My Courses")
courses = [
    ("S4 EEE", "GBMAT401 · Mathematics for Electrical Science – 4", "/teaching/gbmat401/"),
    ("S4 ECE", "GBMAT401 · Mathematics for Electrical Science – 4", "/teaching/gbmat401/"),
    ("M.Tech S1 (ECE)", "221TEC100 · Advanced Engineering Mathematics", "/teaching/221tec100/"),
]
cards = ""
for title, subtitle, href in courses:
    assert (Path("dist") / href.strip("/") / "index.html").is_file()
    cards += (f'<a href="{href}"{attr}><strong{attr}>{escape(title)}</strong>'
              f'<small{attr}>{escape(subtitle)}</small></a> ')
assert block.count("</div>") == 1
block = block.replace("</div>", cards + "</div>")
page = page[:nav.start()] + block + page[nav.end():]
path.write_text(page, encoding="utf-8")
for title, _, href in courses:
    assert title in block and href in block
assert "S1 EEE" in block and "S3 CSE / IT" in block

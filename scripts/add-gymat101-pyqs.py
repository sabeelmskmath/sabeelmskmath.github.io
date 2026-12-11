"""Add the GYMAT101 PYQ handouts to the static website after extraction."""
from pathlib import Path
import re
import shutil

root = Path("dist")
page = root / "teaching/gymat101/index.html"
src = Path("site-resources/gymat101")
dest = page.parent / "pyq"
dest.mkdir(parents=True, exist_ok=True)
for module in range(1, 5):
    name = f"GYMAT101_Module_{module}_PYQ_Solutions.pdf"
    shutil.copyfile(src / name, dest / name)
    assert (dest / name).read_bytes().startswith(b"%PDF-")

html = page.read_text(encoding="utf-8")
def link(module, attrs=""):
    name = f"GYMAT101_Module_{module}_PYQ_Solutions.pdf"
    return (f'<p{attrs}><a href="./pyq/{name}"{attrs}>'
            'Previous year university question solutions (PDF)</a></p>')

# Keep all existing HTML and attach one link to each module card.
sections = list(re.finditer(r"<section\b[^>]*>.*?</section>", html, re.I | re.S))
edits = []
for module in range(1, 5):
    marker = re.compile(r"<p\b[^>]*>\s*Module\s+" + str(module) + r"\s*</p>", re.I)
    candidates = [s for s in sections if marker.search(s.group())]
    if len(candidates) != 1:
        break
    section = candidates[0]
    heading = re.search(r"<h2\b([^>]*)>.*?</h2>", section.group(), re.I | re.S)
    if not heading:
        break
    attrs = "".join(" " + a for a in re.findall(r"data-astro-cid-[\w-]+", heading.group(1)))
    edits.append((section.start() + heading.end(), link(module, attrs)))
if len(edits) == 4:
    for position, markup in sorted(edits, reverse=True):
        html = html[:position] + markup + html[position:]
else:
    # If the course layout changes, keep the resources together on the same page.
    main = re.search(r"<main\b[^>]*>.*?</main>", html, re.I | re.S)
    if not main:
        raise RuntimeError("GYMAT101 course page is missing its main content")
    header = re.search(r"</header>", main.group(), re.I)
    position = main.start() + (header.end() if header else main.group().find(">") + 1)
    topics = ["Linear Algebra", "Ordinary Differential Equations",
              "Laplace Transforms", "Taylor, Maclaurin and Fourier Series"]
    rows = "".join(
        f'<li><a href="./pyq/GYMAT101_Module_{i}_PYQ_Solutions.pdf">'
        f'Module {i}: {topic} — detailed solutions (PDF)</a></li>'
        for i, topic in enumerate(topics, 1)
    )
    html = (html[:position] + '<section class="card"><h2>Previous year question solutions</h2>'
            '<ul>' + rows + '</ul></section>' + html[position:])

for module in range(1, 5):
    href = f"./pyq/GYMAT101_Module_{module}_PYQ_Solutions.pdf"
    assert html.count(href) == 1
page.write_text(html, encoding="utf-8")

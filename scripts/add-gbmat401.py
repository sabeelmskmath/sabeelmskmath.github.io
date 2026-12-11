"""Publish GBMAT401 resources with the existing Teaching page's layout."""
from pathlib import Path
import html
import re
import shutil

dist = Path("dist")
teaching = dist / "teaching"
course = teaching / "gbmat401"
course.mkdir(parents=True, exist_ok=True)
source = Path("site-resources/gbmat401")

resources = [
    ("GBMAT401_Syllabus.pdf", "Syllabus (2024 scheme)"),
    ("GBMAT401_April_2026_Question_Paper.pdf", "April 2026 — University examination"),
    ("GBMAT401_Model_Question_Paper.pdf", "Model question paper"),
]
for name, _ in resources:
    data = (source / name).read_bytes()
    assert data.startswith(b"%PDF-")
    (course / name).write_bytes(data)

template = (teaching / "gymat101/index.html").read_text(encoding="utf-8")
main = re.search(r"(<main\b[^>]*>).*?(</main>)", template, re.S | re.I)
if main is None:
    raise RuntimeError("Course page template has no main element")
old_main = main.group()
scope = re.search(r'class="container guide"\s+(data-astro-cid-[\w-]+)', old_main)
attr = " " + scope.group(1) if scope else ""
def section(title, body):
    return f'<section class="card"{attr}><h2{attr}>{title}</h2>{body}</section>'
def para(text):
    return f'<p{attr}>{text}</p>'
def pdf(name, label):
    return f'<a href="./{name}"{attr}>{html.escape(label)} (PDF)</a>'
topics = [
    ("Discrete random variables and distributions",
     "Random variables, PMF and CDF, expectation, mean and variance; binomial and Poisson distributions; joint and marginal PMFs, independence."),
    ("Continuous random variables and distributions",
     "PDF and CDF, expectation, variance, uniform, normal and exponential distributions; joint and marginal PDFs, independence."),
    ("Statistical inference",
     "Confidence intervals, population means, hypothesis tests, type I and type II errors, z-tests, t-tests and population proportions."),
    ("Random processes",
     "Classification and description of random processes, stationarity, autocorrelation, ergodicity and mean-ergodic processes."),
]
body = (
    f'<div class="container guide"{attr}><header class="section-header"{attr}>'
    + para("GBMAT401 &middot; Semester 4 (EEE and ECE) &middot; KTU 2024 Scheme")
    + f'<h1{attr}>Mathematics for Electrical Science – 4</h1></header>'
    + section("Course syllabus", para("3 credits · 36 module contact hours · CIE 40 marks · ESE 60 marks") + para(pdf(*resources[0])))
    + section("Previous year question papers", para(pdf(*resources[1])))
    + section("Model question paper", para(pdf(*resources[2])))
    + "".join(section(title, para(f"Module {i} · 9 hours") + para(desc))
              for i,(title,desc) in enumerate(topics, 1))
    + para('<a href="/teaching/">Back to all courses</a>') + '</div>'
)
# Preserve the shared theme, navigation, and footer from the current website.
new = template[:main.start()] + main.group(1) + body + main.group(2) + template[main.end():]
new = new.replace("GYMAT101 | Mathematics for Electrical Science 1",
                  "GBMAT401 | Mathematics for Electrical Science – 4")
new = new.replace("/teaching/gymat101/", "/teaching/gbmat401/")
# Update the cloned page's description metadata without modifying global layout.
description = "KTU 2024 scheme, Semester 4: syllabus, previous year question paper, model paper, and module outline for GBMAT401."
new = re.sub(r'(<meta\s+(?:name|property)="(?:description|og:description|twitter:description)"\s+content=")[^"]*(")',
             lambda m: m.group(1) + description + m.group(2), new, flags=re.I)
(course/"index.html").write_text(new, encoding="utf-8")

index = teaching / "index.html"
listing = index.read_text(encoding="utf-8")
anchor = re.search(r'<article\b[^>]*\bid=["\']gymat101["\'][^>]*>.*?</article>', listing, re.S | re.I)
if not anchor:
    raise RuntimeError("GYMAT101 course card not found on Teaching page")
assert 'id="gbmat401"' not in listing
card = (
    '<article class="card" id="gbmat401"><p>GBMAT401 &middot; Semester 4 (EEE and ECE)</p>'
    '<h2><a href="/teaching/gbmat401/">Mathematics for Electrical Science – 4</a></h2>'
    '<p>Probability, statistics and random processes. KTU 2024 scheme syllabus, previous year university paper and model question paper.</p>'
    '<div style="display:flex;gap:1rem;flex-wrap:wrap">'
    '<a href="/teaching/gbmat401/">Browse course materials</a>'
    '<a href="/teaching/gbmat401/GBMAT401_Syllabus.pdf">View syllabus (PDF)</a>'
    '<a href="/teaching/gbmat401/GBMAT401_April_2026_Question_Paper.pdf">April 2026 question paper (PDF)</a>'
    '</div></article>'
)
listing = listing[:anchor.end()] + card + listing[anchor.end():]
index.write_text(listing, encoding="utf-8")
for name, _ in resources:
    assert f'href="./{name}"' in new and (course/name).is_file()
assert 'GYMAT101' not in new and 'GBMAT401' in new

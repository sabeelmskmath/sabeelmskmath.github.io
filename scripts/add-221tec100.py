"""Publish the M.Tech 221TEC100 exam-preparation notes in Teaching."""
from pathlib import Path
from html import escape
import re
import shutil

teaching = Path("dist/teaching")
course = teaching / "221tec100"
course.mkdir(parents=True, exist_ok=True)
source = Path("site-resources/221tec100")
resources = [
    (1, "Probability and Random Variables",
     "221TEC100_Module_1_Complete_Exam_Preparation_Notes.pdf",
     "Probability, Bayes’ theorem, random variables and joint distributions. Includes detailed previous-year and model-paper solutions."),
    (2, "Expectation and Limit Theorems",
     "221TEC100_Module_2_Complete_Exam_Preparation_Notes.pdf",
     "Expectation, moments, generating functions, conditional expectation, covariance, inequalities and limit theorems. Includes detailed exam solutions."),
    (3, "Random Processes",
     "221TEC100_Module_3_Random_Processes_Exam_Preparation_Notes.pdf",
     "Random-process portion only: Poisson and Wiener processes, Markov chains, Chapman–Kolmogorov equations and birth–death processes. Includes detailed exam solutions."),
]
syllabus = "221TEC100_Syllabus.pdf"
for name in [syllabus] + [r[2] for r in resources]:
    pdf = source / name
    assert pdf.read_bytes().startswith(b"%PDF-"), f"Invalid PDF: {name}"
    shutil.copyfile(pdf, course / name)
    assert pdf.read_bytes() == (course / name).read_bytes()

# Reuse the existing course template's navigation, styles, header and footer.
template = (teaching / "gymat101/index.html").read_text(encoding="utf-8")
main = re.search(r"(<main\b[^>]*>).*?(</main>)", template, re.S | re.I)
assert main, "Could not locate course template's main section"
scope = re.search(r'class="container guide"\s+(data-astro-cid-[\w-]+)', main.group())
attr = " " + scope.group(1) if scope else ""
title = "221TEC100 | Advanced Engineering Mathematics"
description = "M.Tech Electronics and Communication Engineering, KTU 2022 scheme. Exam preparation notes and detailed solved questions for Modules 1 and 2 and the random-process portion of Module 3."
body = (f'<div class="container guide"{attr}><header class="section-header"{attr}>'
        f'<p{attr}>221TEC100 &middot; M.Tech Semester 1 (ECE) &middot; KTU 2022 Scheme</p>'
        f'<h1{attr}>Advanced Engineering Mathematics</h1>'
        f'<p{attr}>Exam preparation notes with worked problems, previous-year questions, model-paper questions and formula sheets.</p></header>')
body += (f'<section class="card" id="syllabus"{attr}><h2{attr}>Course syllabus</h2>'
         f'<p{attr}>KTU 2022 scheme: syllabus, assessment pattern, course plan and model question paper. The 221TEC100 course begins on page 9 of the PDF.</p>'
         f'<p{attr}><a href="./{syllabus}#page=9"{attr}>View syllabus and model question paper (PDF)</a></p></section>')
for module, topic, name, summary in resources:
    body += (f'<section class="card" id="module-{module}"{attr}>'
             f'<p{attr}>Module {module}</p><h2{attr}>{escape(topic)}</h2>'
             f'<p{attr}>{escape(summary)}</p>'
             f'<p{attr}><a href="./{name}"{attr}>Exam preparation notes and detailed solutions (PDF)</a></p>'
             '</section>')
body += f'<p{attr}><a href="/teaching/"{attr}>Back to all courses</a></p></div>'
page = template[:main.start()] + main.group(1) + body + main.group(2) + template[main.end():]
page = page.replace("GYMAT101 | Mathematics for Electrical Science 1", title)
page = page.replace("http://localhost:4321/teaching/gymat101/", "https://sabeelmskmath.github.io/teaching/221tec100/")
page = re.sub(r'(<meta\s+(?:name|property)="(?:description|og:description|twitter:description)"\s+content=")[^"]*(")', lambda m:m.group(1)+escape(description, quote=True)+m.group(2), page, flags=re.I)
(course / "index.html").write_text(page, encoding="utf-8")

# Place the new course beside the existing courses on Teaching.
listing_path = teaching / "index.html"
listing = listing_path.read_text(encoding="utf-8")
assert 'id="221tec100"' not in listing
anchor = re.search(r'<article\b[^>]*\bid=["\']gamat301["\'][^>]*>.*?</article>', listing, re.S | re.I)
assert anchor, "Could not locate GAMAT301 course card"
card = ('<article class="card" id="221tec100"><p>221TEC100 &middot; M.Tech Semester 1 (ECE)</p>'
        '<h2><a href="/teaching/221tec100/">Advanced Engineering Mathematics</a></h2>'
        '<p>Exam preparation notes for Modules 1 and 2 and the random-process portion of Module 3, including detailed previous-year and model question solutions.</p>'
        '<div style="display:flex;gap:1rem;flex-wrap:wrap">'
        '<a href="/teaching/221tec100/">Browse course materials</a>'
        '<a href="/teaching/221tec100/221TEC100_Syllabus.pdf#page=9">View syllabus (PDF)</a></div></article>')
listing = listing[:anchor.end()] + card + listing[anchor.end():]
listing_path.write_text(listing, encoding="utf-8")
assert listing.count('id="221tec100"') == 1
for _, _, name, _ in resources:
    assert page.count(f'href="./{name}"') == 1
assert "GYMAT101" not in page

assert page.count(f'href="./{syllabus}#page=9"') == 1

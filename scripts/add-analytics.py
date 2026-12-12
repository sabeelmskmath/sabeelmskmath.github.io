"""Inject the consent-first analytics loader into generated HTML pages."""
from pathlib import Path
import re
import shutil

dist = Path("dist")
assert (dist / "index.html").is_file(), "Missing built homepage"
loader = '<script defer src="/site-analytics.js"></script>'
count = 0
for page in sorted(dist.rglob("*.html")):
    html = page.read_text(encoding="utf-8")
    if loader in html:
        continue
    if re.search(r"googletagmanager\.com/(?:gtag/js|gtm\.js)", html, re.I):
        print(f"Existing analytics tag; skipped: {page}")
        continue
    html, n = re.subn(r"</body\s*>", lambda match: loader + match.group(), html,
                      count=1, flags=re.I)
    if n:
        page.write_text(html, encoding="utf-8")
        count += 1
    else:
        print(f"No closing body; skipped: {page}")

shutil.copyfile("scripts/site-analytics.js", dist / "site-analytics.js")
homepage = (dist / "index.html").read_text(encoding="utf-8")
assert loader in homepage or re.search(r"googletagmanager\.com/(?:gtag/js|gtm\.js)", homepage, re.I)
print(f"Analytics loader placed on {count} HTML pages")

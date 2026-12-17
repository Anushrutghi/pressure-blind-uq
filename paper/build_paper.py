"""Render the publication manuscript (paper/manuscript.md) to a journal-style PDF.

Run: .venv/bin/python paper/build_paper.py   ->  paper/paper.html, paper/paper.pdf
Front matter (title/authors/affiliation/date/keywords) is a --- block; ::: abstract ... ::: is the abstract box.
"""
import re
import subprocess
from pathlib import Path
import os
import markdown

HERE = Path(__file__).resolve().parent
SRC = os.environ.get("PAPER_SRC", "manuscript.md"); STEM = os.environ.get("PAPER_OUT", "paper")
src = (HERE / SRC).read_text()

fm, body = re.match(r"^---\n(.*?)\n---\n(.*)$", src, re.S).groups()
meta = dict(re.findall(r'^(\w+):\s*"(.*)"\s*$', fm, re.M))
abstract = re.search(r"::: abstract\n(.*?)\n:::", body, re.S).group(1)
body = body.replace(re.search(r"::: abstract\n.*?\n:::", body, re.S).group(0), "")


def fix_lists(text):
    out, prev = [], ""
    item = re.compile(r"^(\s*)([-*]|\d+\.)\s")
    for line in text.splitlines():
        m = item.match(line)
        if m:
            lead = len(m.group(1)); line = " " * (lead * 2) + line[lead:]
            if prev.strip() and not item.match(prev) and not prev.startswith(" "):
                out.append("")
        out.append(line); prev = line
    return "\n".join(out)


html_body = markdown.markdown(fix_lists(body), extensions=["tables", "sane_lists", "md_in_html"])
# Figure blocks: <p><img ...>\n<strong>Figure N.</strong> caption</p>  ->  <figure>
html_body = re.sub(r'<p><img alt="" src="([^"]+)" />\s*<strong>(Figure S?\d+\.)</strong>(.*?)</p>',
                   r'<figure><img src="\1"/><figcaption><b>\2</b>\3</figcaption></figure>', html_body, flags=re.S)
# Table captions: <p><strong>Table N.</strong> ...</p> followed by a table  ->  caption above, kept together
html_body = re.sub(r'<p><strong>(Table \d+\.)</strong>(.*?)</p>\s*<table>',
                   r'<div class="tbl"><div class="tcap"><b>\1</b>\2</div><table>', html_body, flags=re.S)
html_body = html_body.replace("</table>", "</table></div>") if '<div class="tbl">' in html_body else html_body
abstract_html = markdown.markdown(abstract)
html_body = html_body.replace("[[S5_ABSTRACT]]", "")
abstract_html = abstract_html.replace(" [[S5_ABSTRACT]]", "").replace("[[S5_ABSTRACT]]", "")
html_body = html_body.replace("<p>[[S5_SENTENCE]]</p>",
    '<p style="background:#fff6d6;border-left:3px solid #e0a800;padding:3pt 6pt;font-size:9pt">'
    '<b>Pending:</b> robustness of this result across the 108 pre-registered δ settings (computation running).</p>')

css = """
@page { size: A4; margin: 20mm 18mm 20mm 18mm;
        @bottom-center { content: counter(page); font: 9pt 'Charter', Georgia, serif; color: #555; } }
html { font-family: 'Charter', 'Georgia', serif; font-size: 10.2pt; color: #1a1a1a; }
body { margin: 0; line-height: 1.42; text-align: justify; hyphens: auto; }
.head { text-align: center; margin-bottom: 14pt; }
.kicker { font: 600 7.5pt 'Helvetica Neue', Arial, sans-serif; letter-spacing: .12em; text-transform: uppercase; color: #2b6cb0; }
h1.title { font-size: 17.5pt; line-height: 1.22; margin: 6pt 8% 10pt; font-weight: 700; text-align: center; }
.authors { font-size: 11pt; } .affil { font-size: 9pt; color: #555; font-style: italic; margin-top: 2pt; }
.date { font: 8.5pt 'Helvetica Neue', Arial, sans-serif; color: #777; margin-top: 6pt; }
.abstract { border-top: 1.2pt solid #1a1a1a; border-bottom: 0.6pt solid #1a1a1a; padding: 8pt 4pt 6pt; margin: 4pt 0 6pt; font-size: 9.4pt; }
.abstract .lab { font: 700 8pt 'Helvetica Neue', Arial, sans-serif; letter-spacing: .1em; text-transform: uppercase; margin-bottom: 3pt; }
.abstract p { margin: 0; }
.kw { font-size: 8.6pt; color: #444; margin-bottom: 14pt; } .kw b { font: 700 8pt 'Helvetica Neue', Arial, sans-serif; letter-spacing: .06em; text-transform: uppercase; }
h1 { font: 700 11.5pt 'Helvetica Neue', Arial, sans-serif; margin: 16pt 0 5pt; text-align: left; page-break-after: avoid; }
h2 { font: 700 10pt 'Helvetica Neue', Arial, sans-serif; margin: 11pt 0 4pt; color: #222; page-break-after: avoid; }
p { margin: 0 0 6pt; orphans: 3; widows: 3; }
ul, ol { margin: 2pt 0 7pt; padding-left: 16pt; } li { margin-bottom: 2pt; }
figure { margin: 10pt 0 12pt; page-break-inside: avoid; text-align: center; }
figure img { max-width: 100%; }
img { max-width: 100%; }
figcaption { font-size: 8.6pt; text-align: justify; line-height: 1.35; margin-top: 3pt; color: #222; }
.tbl { margin: 9pt 0 12pt; page-break-inside: avoid; }
.tcap { font-size: 8.6pt; margin-bottom: 3pt; line-height: 1.35; }
table { border-collapse: collapse; width: 100%; margin-bottom: 8pt; font: 7.9pt 'Helvetica Neue', Arial, sans-serif; }
thead tr { border-top: 1.1pt solid #1a1a1a; border-bottom: 0.6pt solid #1a1a1a; }
tbody tr:last-child { border-bottom: 1.1pt solid #1a1a1a; }
th { font-weight: 600; text-align: left; padding: 3pt 5pt; } td { padding: 2.4pt 5pt; text-align: left; }
tbody tr:nth-child(even) { background: #f7f7f7; }
sub, sup { font-size: 70%; line-height: 0; }
.eq { display: flex; justify-content: center; position: relative; margin: 6pt 0 8pt; font-size: 10.6pt; }
.eqn { position: absolute; right: 0; color: #444; }
h1 + ol, h1 ~ ol:last-of-type { font-size: 8.6pt; }
"""
refs_marker = "<h1>References</h1>"
if refs_marker in html_body:
    a, b = html_body.split(refs_marker, 1)
    html_body = a + refs_marker + '<div class="refs" style="font-size:8.6pt;line-height:1.35">' + b + "</div>"

html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>{meta.get('title','')}</title><style>{css}</style></head><body>
<div class="head"><div class="kicker">Preprint · Computational materials science</div>
<h1 class="title">{meta.get('title','')}</h1>
<div class="authors">{meta.get('authors','')}</div><div class="affil">{meta.get('affiliation','')}</div>
<div class="date">{meta.get('date','')}</div></div>
<div class="abstract"><div class="lab">Abstract</div>{abstract_html}</div>
<div class="kw"><b>Keywords</b>&nbsp; {meta.get('keywords','')}</div>
{html_body}
</body></html>"""
out = HERE / f"{STEM}.html"; out.write_text(html)
pdf = HERE / f"{STEM}.pdf"
chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", out.as_uri()],
               check=True, capture_output=True, timeout=180)
print("wrote", out.name, pdf.name, pdf.stat().st_size // 1024, "KB")

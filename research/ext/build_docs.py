"""Markdown -> DOCX and PDF. Usage: python research/ext/build_docs.py SRC.md OUT_STEM   (needs python-docx, markdown, beautifulsoup4, Chrome)
Reuses the HTML and style of paper/build_paper.py without modifying it or its outputs."""
import re, sys, subprocess, pathlib, os
import markdown
from bs4 import BeautifulSoup, NavigableString
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
src, stem = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve(); ROOT = pathlib.Path(__file__).resolve().parents[2]
code = (ROOT / "paper/build_paper.py").read_text().split("out = HERE /")[0].replace("HERE = Path(__file__).resolve().parent", "HERE = Path(os.environ['DOC_DIR'])").replace("from pathlib import Path\nimport os", "import os\nfrom pathlib import Path")
code = code.replace("import re\n", "import re, os\n", 1); code = code.replace(r"(Table \d+\.)", r"(Table [A-Z]?\d+\.)")
os.environ.update(DOC_DIR=str(src.parent), PAPER_SRC=src.name); ns = {"__file__": str(src)}; exec(compile(code, "build_paper", "exec"), ns)
html = re.sub(r'<div class="kicker">.*?</div>', '', ns["html"], flags=re.S).replace('<html>', '<html lang="en">').replace("</style>", "td, th { hyphens: none; }</style>", 1); h = src.parent / (stem.name + ".tmp.html"); h.write_text(html); pdf = stem.with_suffix(".pdf")
subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", h.as_uri()], check=True, capture_output=True, timeout=180); h.unlink()
D = Document(); s = D.sections[0]; s.page_width, s.page_height = Cm(21), Cm(29.7); s.left_margin = s.right_margin = Cm(2.2); s.top_margin = s.bottom_margin = Cm(2)
st = D.styles["Normal"]; st.font.name = "Cambria"; st.font.size = Pt(10.5); st.paragraph_format.space_after = Pt(6)
for i, z in ((1, 14), (2, 12), (3, 11)):
    q = D.styles[f"Heading {i}"]; q.font.name = "Arial"; q.font.size = Pt(z); q.font.color.rgb = RGBColor(0x1a, 0x1a, 0x1a); q.element.rPr.rFonts.set(qn("w:asciiTheme"), "") if False else None
p = s.footer.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; r = p.add_run()
for t, x in (("begin", None), (None, "PAGE"), ("end", None)):
    e = OxmlElement("w:fldChar" if t else "w:instrText"); e.set(qn("w:fldCharType"), t) if t else setattr(e, "text", x); r._r.append(e)
def inline(p, node, b=False, i=False, sub=None, size=None):
    for c in node.children:
        if isinstance(c, NavigableString):
            t = re.sub(r"\s+", " ", str(c))
            if not t: continue
            r = p.add_run(t); r.bold, r.italic = b or None, i or None
            if sub: setattr(r.font, sub, True)
            if size: r.font.size = Pt(size)
        elif c.name in ("ul", "ol", "table", "p") and node.name == "li" and c.name != "p": continue
        elif c.name == "br": p.add_run().add_break()
        elif c.name == "code":
            r = p.add_run(c.get_text()); r.font.name = "Courier New"; r.font.size = Pt((size or 10.5) - 1)
        else: inline(p, c, b or c.name in ("strong", "b", "th"), i or c.name in ("em", "i"), {"sub": "subscript", "sup": "superscript"}.get(c.name, sub), size)
def table(t):
    rows = t.find_all("tr"); n = max(len(r.find_all(["td", "th"])) for r in rows); T = D.add_table(len(rows), n); T.style = "Table Grid"; sz = 8 if n <= 6 else 7
    for a, r in enumerate(rows):
        if a == 0:
            h = OxmlElement("w:tblHeader"); h.set(qn("w:val"), "true"); T.rows[0]._tr.get_or_add_trPr().append(h)
        cs = OxmlElement("w:cantSplit"); T.rows[a]._tr.get_or_add_trPr().append(cs)
        for k, c in enumerate(r.find_all(["td", "th"])):
            p = T.cell(a, k).paragraphs[0]; p.paragraph_format.space_after = Pt(1); inline(p, c, b=c.name == "th", size=sz)
    D.add_paragraph().paragraph_format.space_after = Pt(2)
def lst(u, lv=0):
    for k, li in enumerate(u.find_all("li", recursive=False), 1):
        p = D.add_paragraph(style="List Bullet" if u.name == "ul" else None); p.paragraph_format.left_indent = Cm(.8 + .7 * lv); p.paragraph_format.first_line_indent = Cm(-.6); p.paragraph_format.space_after = Pt(2)
        if u.name == "ol": p.add_run(f"{k}. ")
        inline(p, li)
        for c in li.find_all(["ul", "ol"], recursive=False): lst(c, lv + 1)
def fig(f):
    img = f if f.name == "img" else f.find("img"); D.add_picture(str((src.parent / img["src"]).resolve()), width=Cm(16.2)); D.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER; D.paragraphs[-1].paragraph_format.keep_with_next = True
def walk(node):
    for c in node.children:
        if isinstance(c, NavigableString): continue
        k = c.name; cl = c.get("class") or []
        if k in ("h1", "h2", "h3", "h4"): D.add_heading(c.get_text(" ", strip=True) if not c.find("sub") else c.get_text(), min(int(k[1]), 3))
        elif k in ("ul", "ol"): lst(c)
        elif k == "table": table(c)
        elif k == "figure":
            fig(c); q = D.add_paragraph(); inline(q, c.find("figcaption"), size=9)
        elif "tcap" in cl: q = D.add_paragraph(); q.paragraph_format.keep_with_next = True; inline(q, c, size=9)
        elif k == "p":
            for im in c.find_all("img"): fig(im); im.extract()
            if c.get_text(strip=True): inline(D.add_paragraph(), c)
        elif k == "pre": q = D.add_paragraph(); r = q.add_run(c.get_text()); r.font.name = "Courier New"; r.font.size = Pt(8)
        else: walk(c)
m = ns["meta"]; q = D.add_paragraph(); q.alignment = WD_ALIGN_PARAGRAPH.CENTER; r = q.add_run(m["title"]); r.bold = True; r.font.size = Pt(17)
for k in ("authors", "affiliation", "date"):
    q = D.add_paragraph(); q.alignment = WD_ALIGN_PARAGRAPH.CENTER; q.paragraph_format.space_after = Pt(2); inline(q, BeautifulSoup(m.get(k, ""), "html.parser"))
D.add_heading("Abstract", 2); walk(BeautifulSoup(ns["abstract_html"], "html.parser"))
q = D.add_paragraph(); q.add_run("Keywords: ").bold = True; q.add_run(m.get("keywords", "")); walk(BeautifulSoup(ns["html_body"], "html.parser"))
D.core_properties.title = m["title"]; D.core_properties.author = m.get("authors", ""); D.save(stem.with_suffix(".docx")); print("wrote", stem.name, ".docx .pdf")

# -*- coding: utf-8 -*-
"""Сборка материалов ВКР: content.md + sources.py -> .md и .docx."""
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from sources import FOREIGN_GROUP, GROUP_TITLES, SOURCES, numbered

HERE = Path(__file__).parent
OUT = HERE.parent
ordered, NUM = numbered()
N_TOTAL = len(ordered)
N_FOREIGN = sum(1 for s in ordered if s["group"] == FOREIGN_GROUP)
BYKEY = {s["key"]: s for s in SOURCES}


# ---------------------------------------------------------------- text resolution
def resolve(text: str) -> str:
    def rep(m):
        k = m.group(1)
        if k not in NUM:
            raise KeyError(f"unknown source key: {k}")
        return str(NUM[k])

    text = re.sub(r"\{@([a-z0-9_]+)\}", rep, text)
    text = text.replace("{N_TOTAL}", str(N_TOTAL)).replace("{N_FOREIGN}", str(N_FOREIGN))
    return text


def bibliography_md() -> str:
    lines, cur = [], None
    for i, s in enumerate(ordered, 1):
        if s["group"] != cur:
            cur = s["group"]
            lines.append(f"\n**{GROUP_TITLES[cur]}**\n")
        lines.append(f"{i}. {s['text']}")
    return "\n".join(lines).strip()


def expand_src(text: str) -> str:
    """Строки 'SRC: key | пояснение' -> нумерованный список с описанием по ГОСТ."""
    out, n = [], 0
    for line in text.split("\n"):
        m = re.match(r"^SRC:\s*([a-z0-9_]+)\s*\|\s*(.+)$", line)
        if m:
            k, why = m.group(1), m.group(2)
            if k not in NUM:
                raise KeyError(k)
            n += 1
            out.append(f"{n}. [№ {NUM[k]} в сводном списке] {BYKEY[k]['text']} — *Почему важен:* {why}")
        else:
            n = 0 if line.strip() == "" or line.startswith("#") else n
            out.append(line)
    return "\n".join(out)


raw = (HERE / "content.md").read_text(encoding="utf-8")
md = expand_src(raw)
md = md.replace("{BIBLIOGRAPHY}", bibliography_md())
md = resolve(md)

# checks
per_ch = {}
for sec, body in re.findall(r"### (\d\.\d)\. Источники к главе \d\n(.*?)(?=\n## |\Z)", md, flags=re.S):
    per_ch[sec] = len(re.findall(r"^\d+\. \[№", body, flags=re.M))
print("Sources total:", N_TOTAL, "foreign:", N_FOREIGN, "per chapter:", per_ch)

md_main = md.replace("<!--INTRO-->\n", "").replace("<!--/INTRO-->\n", "")
(OUT / "Материалы_к_ВКР.md").write_text(md_main, encoding="utf-8")
intro_md = re.search(r"<!--INTRO-->\n(.*?)<!--/INTRO-->", md, flags=re.S).group(1).strip()
(OUT / "Введение_ВКР.md").write_text(intro_md + "\n", encoding="utf-8")


# ---------------------------------------------------------------- docx helpers
def set_base(doc, size):
    st = doc.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(size)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    for name in ("Heading 1", "Heading 2", "Heading 3", "Title", "List Bullet", "List Bullet 2"):
        try:
            s = doc.styles[name]
        except KeyError:
            continue
        s.font.name = "Times New Roman"
        s.font.color.rgb = RGBColor(0, 0, 0)
        rpr = s.element.get_or_add_rPr()
        rf = rpr.find(qn("w:rFonts"))
        if rf is None:
            rf = OxmlElement("w:rFonts")
            rpr.append(rf)
        for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            rf.set(qn(a), "Times New Roman")
    for sec in doc.sections:
        sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
        sec.left_margin, sec.right_margin = Cm(3.0), Cm(1.5)
        sec.top_margin, sec.bottom_margin = Cm(2.0), Cm(2.0)


def add_page_number(doc):
    for sec in doc.sections:
        p = sec.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run()
        for tag, txt in (("begin", None), (None, "PAGE"), ("end", None)):
            if tag:
                el = OxmlElement("w:fldChar")
                el.set(qn("w:fldCharType"), tag)
            else:
                el = OxmlElement("w:instrText")
                el.set(qn("xml:space"), "preserve")
                el.text = txt
            r._r.append(el)


INLINE = re.compile(r"(\*\*.+?\*\*|\*[^*\s][^*]*?\*)")


def add_inline(p, text, size=None, bold=False):
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            r = p.add_run(part[2:-2]); r.bold = True
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            r = p.add_run(part[1:-1]); r.italic = True
            r.bold = bold or None
        else:
            r = p.add_run(part)
            if bold:
                r.bold = True
        if size:
            r.font.size = Pt(size)


def fmt(p, *, first=0.0, left=0.0, align=WD_ALIGN_PARAGRAPH.JUSTIFY, spacing=1.15, after=4):
    pf = p.paragraph_format
    pf.first_line_indent = Cm(first) if first else None
    pf.left_indent = Cm(left) if left else None
    pf.alignment = align
    pf.line_spacing = spacing
    pf.space_after = Pt(after)
    pf.space_before = Pt(0)


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hexcolor)
    tcPr.append(sh)


def add_table(doc, rows):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    cells = [r for r in cells if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)]
    ncol = len(cells[0])
    t = doc.add_table(rows=len(cells), cols=ncol)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, r in enumerate(cells):
        for j in range(ncol):
            c = t.cell(i, j)
            c.text = ""
            p = c.paragraphs[0]
            fmt(p, align=WD_ALIGN_PARAGRAPH.LEFT, spacing=1.0, after=0)
            add_inline(p, r[j] if j < len(r) else "", size=10, bold=(i == 0))
            if i == 0:
                shade(c, "D9E2F3")
    doc.add_paragraph()


def render_main(md_text, path):
    doc = Document()
    set_base(doc, 12)
    lines = md_text.split("\n")
    i, in_code, table = 0, False, []
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("```"):
            in_code = not in_code; i += 1; continue
        if in_code:
            p = doc.add_paragraph()
            fmt(p, align=WD_ALIGN_PARAGRAPH.LEFT, spacing=1.0, after=0)
            r = p.add_run(ln); r.font.name = "Courier New"; r.font.size = Pt(8.5)
            r._element.rPr.rFonts.set(qn("w:eastAsia"), "Courier New")
            i += 1; continue
        if ln.startswith("|"):
            table.append(ln); i += 1
            if i >= len(lines) or not lines[i].startswith("|"):
                add_table(doc, table); table = []
            continue
        s = ln.strip()
        if not s:
            i += 1; continue
        if ln.startswith("# "):
            h = doc.add_heading(level=0); add_inline(h, s[2:]); h.runs[0].font.size = Pt(16)
        elif ln.startswith("## "):
            h = doc.add_heading(level=1); add_inline(h, s[3:])
        elif ln.startswith("### "):
            h = doc.add_heading(level=2); add_inline(h, s[4:])
        elif re.match(r"^\s{2,}- ", ln):
            p = doc.add_paragraph(style="List Bullet 2"); add_inline(p, s[2:]); fmt(p, left=1.6)
        elif ln.startswith("- "):
            p = doc.add_paragraph(style="List Bullet"); add_inline(p, s[2:]); fmt(p, left=0.9)
        elif re.match(r"^\d+[.)] ", s):
            p = doc.add_paragraph(); add_inline(p, s); fmt(p, left=0.6, first=-0.6)
        else:
            p = doc.add_paragraph(); add_inline(p, s); fmt(p, first=0.75)
        i += 1
    add_page_number(doc)
    doc.save(path)


def render_intro(text, path):
    doc = Document()
    set_base(doc, 14)
    for k, para in enumerate([x.strip() for x in text.split("\n") if x.strip()]):
        p = doc.add_paragraph()
        if k == 0:
            r = p.add_run(para.upper()); r.bold = True
            fmt(p, align=WD_ALIGN_PARAGRAPH.CENTER, spacing=1.5, after=12)
            continue
        add_inline(p, para)
        fmt(p, first=1.25, spacing=1.5, after=0)
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    add_page_number(doc)
    doc.save(path)


render_main(md_main, OUT / "Материалы_к_ВКР.docx")

# отдельный файл с эконометрической моделью
model_md = resolve((HERE / "model.md").read_text(encoding="utf-8"))
(OUT / "Эконометрическая_модель.md").write_text(model_md, encoding="utf-8")
render_main(model_md, OUT / "Эконометрическая_модель.docx")

for name, txt in (("Материалы", md_main), ("Модель", model_md), ("Введение", intro_md)):
    assert "{@" not in txt and "{N_" not in txt and "SRC:" not in txt, f"unresolved placeholder in {name}"
assert 40 <= N_TOTAL <= 60, N_TOTAL
used = set(re.findall(r"\{@([a-z0-9_]+)\}", raw + (HERE / "model.md").read_text(encoding="utf-8")))
used |= set(re.findall(r"^SRC:\s*([a-z0-9_]+)", raw, flags=re.M))
unused = sorted(set(NUM) - used)
print("unused sources:", unused)
render_intro(intro_md, OUT / "Введение_ВКР.docx")
print("intro chars (no spaces):", len(re.sub(r"\s", "", re.sub(r"\*", "", intro_md))),
      "with spaces:", len(re.sub(r"\*", "", intro_md)))
print("done")

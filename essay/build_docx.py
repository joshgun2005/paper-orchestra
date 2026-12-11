# -*- coding: utf-8 -*-
"""Экспорт эссе в редактируемый DOCX с тем же оформлением по ГОСТ.

Запуск:  python3 essay/build_docx.py
"""

import os
import re
import sys

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Mm, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import content  # noqa: E402

FONT = "Times New Roman"


def set_run(run, bold=False, size=14):
    run.font.name = FONT
    run.font.size = Pt(size)
    run.bold = bold
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), FONT)


def gost_paragraph(par, first_line=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    pf = par.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.first_line_indent = Cm(1.25) if first_line else Cm(0)
    par.alignment = align


def add_page_number_footer(section):
    """Номер страницы по центру нижнего поля (титул исключён)."""
    footer = section.footer
    par = footer.paragraphs[0]
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.first_line_indent = Cm(0)
    run = par.add_run()
    set_run(run, size=14)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._element.append(fld_begin)
    run._element.append(instr)
    run._element.append(fld_end)
    section.footer.is_linked_to_previous = False


_NBSP = "\u00a0"
_NB_RULES = [
    (re.compile(r"(\d)[ ](?=\d)"), r"\1" + _NBSP),
    (re.compile(r"(\d)[ ](млрд|млн|трлн|тыс|м³)(?=[ ,.;)])"), r"\1" + _NBSP + r"\2"),
    (re.compile(r"(млрд|млн|трлн)[ ](?=м³|т\b)"), r"\1" + _NBSP),
    (re.compile(r"(\d)[ ](?=%)"), r"\1" + _NBSP),
    (re.compile(r"(\d)[ ](?=руб\.)"), r"\1" + _NBSP),
    (re.compile(r"(\d{4})[ ](?=г\.)"), r"\1" + _NBSP),
]


def nobreak(text):
    for pattern, repl in _NB_RULES:
        text = pattern.sub(repl, text)
    return text


def enable_hyphenation(doc):
    """Включает автоматическую расстановку переносов (как в PDF-версии)."""
    settings = doc.settings.element
    for tag in ("w:autoHyphenation", "w:hyphenationZone", "w:doNotHyphenateCaps"):
        node = settings.find(qn(tag))
        if node is not None:
            settings.remove(node)
    auto = OxmlElement("w:autoHyphenation")
    auto.set(qn("w:val"), "true")
    settings.append(auto)
    zone = OxmlElement("w:hyphenationZone")
    zone.set(qn("w:val"), "360")   # 0,25 дюйма — зона переноса
    settings.append(zone)
    caps = OxmlElement("w:doNotHyphenateCaps")
    caps.set(qn("w:val"), "true")
    settings.append(caps)


def add_citation_numbers():
    """Сквозная нумерация источников по порядку первого упоминания."""
    ref_map = dict(content.REFERENCES)
    order = []
    for _, text in content.BODY:
        for token in re.findall(r"\[([a-z0-9_;\s]+)\]", text):
            for key in (k.strip() for k in token.split(";")):
                if key not in order:
                    order.append(key)
    number = {key: i + 1 for i, key in enumerate(order)}

    def repl(text):
        def _sub(match):
            keys = [k.strip() for k in match.group(1).split(";")]
            return "[" + "; ".join(str(n) for n in sorted(number[k] for k in keys)) + "]"
        return re.sub(r"\[([a-z0-9_;\s]+)\]", _sub, text)

    return ref_map, order, number, repl


def build(out_docx):
    ref_map, order, number, repl = add_citation_numbers()
    doc = Document()
    enable_hyphenation(doc)

    # --- страница и поля по ГОСТ
    section = doc.sections[0]
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    section.left_margin = Mm(30)
    section.right_margin = Mm(15)
    section.top_margin = Mm(20)
    section.bottom_margin = Mm(20)
    # титульный лист без номера: отдельная секция для основного текста
    section.different_first_page_header_footer = True
    # номер страницы — в нижнем колонтитуле, начиная со второй страницы
    section.footer.is_linked_to_previous = False

    style = doc.styles["Normal"]
    style.font.name = FONT
    style.font.size = Pt(14)
    style.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)

    tb = content.TITLE_BLOCK

    def center(text, bold=True):
        par = doc.add_paragraph()
        gost_paragraph(par, first_line=False, align=WD_ALIGN_PARAGRAPH.CENTER)
        set_run(par.add_run(text), bold=bold)

    def right(text):
        par = doc.add_paragraph()
        gost_paragraph(par, first_line=False, align=WD_ALIGN_PARAGRAPH.RIGHT)
        set_run(par.add_run(text))

    def blank(n=1):
        for _ in range(n):
            par = doc.add_paragraph()
            gost_paragraph(par, first_line=False, align=WD_ALIGN_PARAGRAPH.CENTER)
            set_run(par.add_run(""))

    for line in tb["ministry"]:
        center(line)
    blank(1)
    center(tb["chair"])
    blank(4)
    center(tb["topic"], bold=False)
    blank(1)
    center(tb["kind"])
    center(tb["discipline"])
    blank(5)
    for line in tb["student"]:
        right(line)
    blank(2)
    for line in tb["supervisor"]:
        right(line)
    blank(8)
    center(tb["city"])

    # --- основная часть
    doc.add_page_break()
    add_page_number_footer(section)

    def body_par(text, bold=False):
        par = doc.add_paragraph()
        gost_paragraph(par)
        set_run(par.add_run(text), bold=bold)

    num = 0
    first = True
    for kind, text in content.BODY:
        if first:
            first = False
            body_par(text, bold=True)  # «Введение»
            continue
        text = nobreak(repl(text))
        if kind == "h":
            num = 0
            body_par(text, bold=True)
        elif kind == "li":
            num += 1
            body_par(f"{num}) {text}")
        else:
            body_par(text)

    # --- список литературы с новой страницы
    doc.add_page_break()
    body_par("Список литературы", bold=True)
    for key in order:
        par = doc.add_paragraph()
        gost_paragraph(par)
        set_run(par.add_run(nobreak(f"{number[key]}. {ref_map[key]}")))

    doc.save(out_docx)


if __name__ == "__main__":
    out = os.path.abspath(os.path.join(HERE, "..", "Россия на международном рынке газа.docx"))
    build(out)
    print("готово:", out)

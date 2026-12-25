# -*- coding: utf-8 -*-
"""
Сборка эссе «ИНФОРМАЦИОННЫЙ ШУМ»: понятие, правовой режим.

Формирует документ .docx с титульным листом, подстрочными сносками и
списком использованных источников, оформленным по ГОСТ.
Запуск:  /tmp/docxenv/bin/python build_essay.py
"""
import re
import zipfile
import io

from docx import Document
from docx.shared import Pt, Cm, RGBColor, Mm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml.ns import qn, nsdecls
from docx.oxml import OxmlElement, parse_xml

import content as C

OUT_DOCX = "Эссе_Информационный_шум.docx"
FONT = "Times New Roman"
BODY = Pt(14)

# ------------------------------------------------------------------ helpers

def set_run_font(run, size=None, bold=None, italic=None, name=FONT):
    run.font.name = name
    run.font.color.rgb = RGBColor(0, 0, 0)
    if size is not None:
        run.font.size = size
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:ascii"), name)
    rFonts.set(qn("w:hAnsi"), name)
    rFonts.set(qn("w:eastAsia"), name)
    rFonts.set(qn("w:cs"), name)


def _footnote_run(p, n, size, bold=False, italic=False):
    r = p.add_run()
    set_run_font(r, size=size, bold=bold, italic=italic)
    rPr = r._r.get_or_add_rPr()
    rStyle = OxmlElement("w:rStyle")
    rStyle.set(qn("w:val"), "FootnoteReference")
    rPr.insert(0, rStyle)
    ref = OxmlElement("w:footnoteReference")
    ref.set(qn("w:id"), str(n))
    r._r.append(ref)


def fill_para(p, text, size=BODY, bold=False, italic=False,
              align=WD_ALIGN_PARAGRAPH.JUSTIFY, spacing=1.5,
              first_line=1.25, left_indent=None, right_indent=None,
              space_after=0, space_before=0):
    fmt = p.paragraph_format
    fmt.line_spacing = spacing
    fmt.space_after = Pt(space_after)
    fmt.space_before = Pt(space_before)
    p.alignment = align
    if first_line is not None:
        fmt.first_line_indent = Cm(first_line)
    if left_indent is not None:
        fmt.left_indent = Cm(left_indent)
    if right_indent is not None:
        fmt.right_indent = Cm(right_indent)
    tokens = re.split(r"\{\{FN:(\d+)\}\}", text)
    for i, tok in enumerate(tokens):
        if not tok:
            continue
        if i % 2 == 1:
            _footnote_run(p, int(tok), size, bold, italic)
        else:
            r = p.add_run(tok)
            set_run_font(r, size=size, bold=bold, italic=italic)


def add_heading(doc, text, level, page_break=False):
    p = doc.add_paragraph()
    fmt = p.paragraph_format
    fmt.keep_with_next = True
    fmt.line_spacing = 1.5
    fmt.first_line_indent = Cm(0)
    fmt.space_before = Pt(16 if level == 1 else 12)
    fmt.space_after = Pt(18 if level == 1 else 8)
    if page_break:
        fmt.page_break_before = True
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if level == 1 else WD_ALIGN_PARAGRAPH.LEFT
    r = p.add_run(text)
    set_run_font(r, size=BODY, bold=True)
    return p


def add_body(doc, text):
    p = doc.add_paragraph()
    fill_para(p, text, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    return p


def add_measure(doc, n, text):
    p = doc.add_paragraph()
    fmt = p.paragraph_format
    fmt.left_indent = Cm(1.6)
    fmt.first_line_indent = Cm(-0.65)
    fmt.line_spacing = 1.5
    fmt.space_after = Pt(0)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(f"{n}. ")
    set_run_font(r, size=BODY, bold=True)
    tokens = re.split(r"\{\{FN:(\d+)\}\}", text)
    for i, tok in enumerate(tokens):
        if not tok:
            continue
        if i % 2 == 1:
            _footnote_run(p, int(tok), BODY)
        else:
            r = p.add_run(tok)
            set_run_font(r, size=BODY)
    return p


def add_footer_page_number(section):
    footer = section.footer
    for p in list(footer.paragraphs):
        p._element.getparent().remove(p._element)
    p = footer.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fmt = p.paragraph_format
    fmt.line_spacing = 1.0
    fmt.space_before = Pt(0)
    fmt.space_after = Pt(0)
    fmt.first_line_indent = Cm(0)
    run = p.add_run()
    set_run_font(run, size=BODY)
    fld_begin = OxmlElement("w:fldChar"); fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve"); instr.text = " PAGE "
    fld_end = OxmlElement("w:fldChar"); fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)


def ensure_first_page_different(section):
    section.different_first_page_header_footer = True
    fp = section.first_page_footer
    for p in list(fp.paragraphs):
        p._element.getparent().remove(p._element)
    p = fp.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fmt = p.paragraph_format
    fmt.line_spacing = 1.0
    fmt.space_before = Pt(0)
    fmt.space_after = Pt(0)
    p.add_run("")


def inject_footnote_styles(doc):
    styles_el = doc.styles.element
    # FootnoteText
    st = OxmlElement("w:style")
    st.set(qn("w:type"), "paragraph")
    st.set(qn("w:styleId"), "FootnoteText")
    nm = OxmlElement("w:name"); nm.set(qn("w:val"), "Footnote Text"); st.append(nm)
    pPr = OxmlElement("w:pPr")
    jc = OxmlElement("w:jc"); jc.set(qn("w:val"), "left"); pPr.append(jc)
    sp = OxmlElement("w:spacing")
    sp.set(qn("w:before"), "0"); sp.set(qn("w:after"), "80")
    sp.set(qn("w:line"), "240"); sp.set(qn("w:lineRule"), "auto")
    pPr.append(sp)
    ind = OxmlElement("w:ind")
    ind.set(qn("w:left"), "0"); ind.set(qn("w:right"), "0"); ind.set(qn("w:firstLine"), "0")
    pPr.append(ind)
    st.append(pPr)
    rPr = OxmlElement("w:rPr")
    rf = OxmlElement("w:rFonts")
    rf.set(qn("w:ascii"), FONT); rf.set(qn("w:hAnsi"), FONT); rf.set(qn("w:eastAsia"), FONT); rf.set(qn("w:cs"), FONT)
    rPr.append(rf)
    sz = OxmlElement("w:sz"); sz.set(qn("w:val"), "24"); rPr.append(sz)
    sz_h = OxmlElement("w:szCs"); sz_h.set(qn("w:val"), "24"); rPr.append(sz_h)
    st.append(rPr)
    styles_el.append(st)
    # FootnoteReference (char)
    st = OxmlElement("w:style")
    st.set(qn("w:type"), "character")
    st.set(qn("w:styleId"), "FootnoteReference")
    nm = OxmlElement("w:name"); nm.set(qn("w:val"), "Footnote Reference"); st.append(nm)
    rPr = OxmlElement("w:rPr")
    va = OxmlElement("w:vertAlign"); va.set(qn("w:val"), "superscript"); rPr.append(va)
    st.append(rPr)
    styles_el.append(st)


def write_footnotes(doc, out_dir):
    footnotes_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<w:footnotes %s>\n'
        '<w:footnote w:type="separator" w:id="-1">\n'
        '  <w:p><w:pPr><w:pStyle w:val="FootnoteText"/></w:pPr><w:r><w:separator/></w:r></w:p>\n'
        '</w:footnote>\n'
        '<w:footnote w:type="continuationSeparator" w:id="0">\n'
        '  <w:p><w:pPr><w:pStyle w:val="FootnoteText"/></w:pPr><w:r><w:continuationSeparator/></w:r></w:p>\n'
        '</w:footnote>\n'
        '%s\n'
        '</w:footnotes>\n' % (nsdecls("w"), "\n".join(
            '<w:footnote w:type="normal" w:id="%d">'
            '<w:p><w:pPr><w:pStyle w:val="FootnoteText"/></w:pPr>'
            '<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/></w:rPr><w:footnoteRef w:id="%d"/></w:r>'
            '<w:r><w:t xml:space="preserve"> %s</w:t></w:r></w:p>'
            '</w:footnote>' % (i, i, escape_text(C.FOOTNOTES[i]))
            for i in sorted(C.FOOTNOTES)
        ))
    )
    with open(out_dir + "/footnotes.xml", "w", encoding="utf-8") as f:
        f.write(footnotes_xml)


def escape_text(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def add_content_type(xml_text):
    return (xml_text.replace(
        '</Types>',
        '<Override PartName="/word/footnotes.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footnotes+xml"/></Types>'
    ))


def add_footnote_relationship(xml_text):
    return xml_text.replace(
        '</Relationships>',
        '<Relationship Id="rIdFootnotes" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footnotes" Target="footnotes.xml"/></Relationships>'
    )


def repack(tmpdir, out_docx):
    import os
    files = {}
    with zipfile.ZipFile(tmpdir + "/document.docx", "r") as z:
        for name in z.namelist():
            files[name] = z.read(name)
    core_rels = files["word/_rels/document.xml.rels"].decode("utf-8")
    files["word/_rels/document.xml.rels"] = add_footnote_relationship(core_rels).encode("utf-8")
    files["[Content_Types].xml"] = add_content_type(files["[Content_Types].xml"].decode("utf-8")).encode("utf-8")
    with open(tmpdir + "/footnotes.xml", "rb") as f:
        files["word/footnotes.xml"] = f.read()
    with zipfile.ZipFile(out_docx, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in files.items():
            z.writestr(name, data)


# ------------------------------------------------------------------ build

def build():
    doc = Document()

    # page setup
    section = doc.sections[0]
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    section.left_margin = Mm(30)
    section.right_margin = Mm(15)
    section.top_margin = Mm(20)
    section.bottom_margin = Mm(20)
    section.header_distance = Mm(10)
    section.footer_distance = Mm(10)

    # docDefaults
    doc_defaults_xml = (
        '<w:docDefaults %s>'
        '<w:rPrDefault><w:rPr>'
        '<w:rFonts w:ascii="%s" w:hAnsi="%s" w:eastAsia="%s" w:cs="%s"/>'
        '<w:sz w:val="28"/><w:szCs w:val="28"/>'
        '</w:rPr></w:rPrDefault>'
        '<w:pPrDefault><w:pPr>'
        '<w:spacing w:before="0" w:after="0" w:line="360" w:lineRule="auto"/>'
        '</w:pPr></w:pPrDefault>'
        '</w:docDefaults>' % (nsdecls("w"), FONT, FONT, FONT, FONT)
    )
    for el in doc.styles.element.xpath("./w:docDefaults"):
        doc.styles.element.remove(el)
    doc.styles.element.insert(0, parse_xml(doc_defaults_xml))

    # Normal style
    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(14)
    normal.font.color.rgb = RGBColor(0, 0, 0)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(0)
    normal.paragraph_format.space_before = Pt(0)

    # footer
    add_footer_page_number(section)
    ensure_first_page_different(section)

    # footnote styles
    inject_footnote_styles(doc)

    # core properties
    cp = doc.core_properties
    cp.title = "«Информационный шум»: понятие, правовой режим"
    cp.subject = "Эссе по дисциплине «Информационное право»"
    cp.author = ""
    cp.last_modified_by = ""

    # ===================== TITLE PAGE =====================
    tp = C.TITLE_PAGE

    def empty_p(size=Pt(14)):
        p = doc.add_paragraph()
        fmt = p.paragraph_format
        fmt.line_spacing = 1.5
        fmt.space_before = Pt(0)
        fmt.space_after = Pt(0)
        fmt.first_line_indent = Cm(0)
        r = p.add_run("")
        set_run_font(r, size=size)
        return p

    def tp_para(text, size, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.CENTER):
        p = doc.add_paragraph()
        p.alignment = align
        fmt = p.paragraph_format
        fmt.line_spacing = 1.5
        fmt.space_before = Pt(0)
        fmt.space_after = Pt(0)
        fmt.first_line_indent = Cm(0)
        r = p.add_run(text)
        set_run_font(r, size=size, bold=bold, italic=italic)
        return p

    empty_p(); empty_p()
    tp_para(tp["ministry"], Pt(12), bold=True)
    tp_para(tp["org"], Pt(12))
    tp_para(tp["inst"], Pt(12))
    tp_para(tp["chair"], Pt(12))
    empty_p(); empty_p(); empty_p(); empty_p(); empty_p(); empty_p()
    tp_para(tp["work_type"], Pt(24), bold=True)
    empty_p()
    tp_para(tp["discipline"], Pt(14))
    tp_para(tp["theme_label"], Pt(14))
    tp_para(tp["theme"], Pt(18), bold=True)
    empty_p(); empty_p(); empty_p()
    tp_para(tp["author_label"], Pt(12), bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT)
    for ln in tp["author_lines"]:
        tp_para(ln, Pt(12), align=WD_ALIGN_PARAGRAPH.RIGHT)
    empty_p()
    tp_para(tp["reviewer_label"], Pt(12), bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT)
    for ln in tp["reviewer_lines"]:
        tp_para(ln, Pt(12), align=WD_ALIGN_PARAGRAPH.RIGHT)
    empty_p()
    tp_para(tp["place_year"], Pt(12), align=WD_ALIGN_PARAGRAPH.RIGHT)

    # ===================== MAIN TEXT =====================
    first = True
    measure_n = 0
    for kind, text in C.BLOCKS:
        if kind == "h1":
            add_heading(doc, text, 1, page_break=(first and text.startswith("ВВЕДЕНИЕ")))
            first = False
        elif kind == "h2":
            add_heading(doc, text, 2)
        elif kind == "p":
            add_body(doc, text)
        elif kind == "ml":
            measure_n += 1
            add_measure(doc, measure_n, text)
        else:
            raise ValueError(f"unknown kind {kind}")

    # ===================== SOURCES =====================
    h = add_heading(doc, "СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ", 1, page_break=True)

    def add_section_header(label):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        fmt = p.paragraph_format
        fmt.space_before = Pt(8)
        fmt.space_after = Pt(6)
        fmt.line_spacing = 1.5
        fmt.first_line_indent = Cm(0)
        r = p.add_run(label)
        set_run_font(r, size=BODY, bold=True)

    def add_source(i, src):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        fmt = p.paragraph_format
        fmt.line_spacing = 1.5
        fmt.space_after = Pt(8)
        fmt.left_indent = Cm(0.9)
        fmt.first_line_indent = Cm(-0.9)
        r = p.add_run(f"{i}. ")
        set_run_font(r, size=Pt(12), bold=True)
        r = p.add_run(src)
        set_run_font(r, size=Pt(12))

    add_section_header("I. Нормативные правовые акты и официальные документы")
    i = 0
    for src in C.SOURCES_I:
        i += 1
        add_source(i, src)
    add_section_header("II. Научная и учебная литература")
    for src in C.SOURCES_II:
        i += 1
        add_source(i, src)

    # save temporary, then post-process with footnotes
    import tempfile, os
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_docx = os.path.join(tmpdir, "document.docx")
        doc.save(tmp_docx)
        footnotes_path = os.path.join(tmpdir, "footnotes.xml")
        write_footnotes(doc, tmpdir)
        repack(tmpdir, OUT_DOCX)


if __name__ == "__main__":
    build()
    print("saved", OUT_DOCX)

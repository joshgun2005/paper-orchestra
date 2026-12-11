# -*- coding: utf-8 -*-
"""Сборка эссе «Россия на международном рынке газа» в PDF по ГОСТ.

Оформление (ГОСТ 7.32–2017, ГОСТ Р 7.0.5–2008):
  * формат А4, поля: левое 30 мм, правое 15 мм, верхнее и нижнее 20 мм;
  * Times New Roman, 14 пт, межстрочный интервал 1,5, отступ первой строки 1,25 см,
    выравнивание по ширине, автоматическая расстановка переносов;
  * нумерация страниц — по центру нижнего поля, титульный лист не нумеруется;
  * библиографические ссылки в тексте — в квадратных скобках, список литературы
    в порядке первого упоминания.

Запуск:  python3 essay/build.py
"""

import os
import re
import sys

import pyphen
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Frame, KeepTogether,
                                NextPageTemplate, PageBreak, PageTemplate, Paragraph, Spacer)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import content  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "fonts")

# ---------------------------------------------------------------- параметры ГОСТ
FONT_SIZE = 14
LEADING = FONT_SIZE * 1.5          # интервал 1,5
INDENT = 12.5 * mm                 # абзацный отступ 1,25 см (ГОСТ 7.32–2017)
MARGIN_LEFT = 30 * mm
MARGIN_RIGHT = 15 * mm
MARGIN_TOP = 20 * mm
MARGIN_BOTTOM = 20 * mm

pdfmetrics.registerFont(TTFont("TimesNewRoman", os.path.join(FONT_DIR, "liberationserif-regular.ttf")))
pdfmetrics.registerFont(TTFont("TimesNewRoman-Bold", os.path.join(FONT_DIR, "liberationserif-bold.ttf")))
pdfmetrics.registerFont(TTFont("TimesNewRoman-Italic", os.path.join(FONT_DIR, "liberationserif-italic.ttf")))
pdfmetrics.registerFont(TTFont("TimesNewRoman-BoldItalic", os.path.join(FONT_DIR, "liberationserif-bolditalic.ttf")))
pdfmetrics.registerFontFamily(
    "TimesNewRoman",
    normal="TimesNewRoman",
    bold="TimesNewRoman-Bold",
    italic="TimesNewRoman-Italic",
    boldItalic="TimesNewRoman-BoldItalic",
)

_hyphenator = pyphen.Pyphen(lang="ru_RU", left=2, right=3)
_SOFT_HYPHEN = "\u00ad"
_WORD_RE = re.compile(r"[А-Яа-яЁёA-Za-z]{5,}")


def hyphenate(text):
    """Расставляет переносы (мягкий дефис) в словах длиной от 5 букв.

    Сложные слова через дефис не трогаем: reportlab сам переносит их по «-».
    """
    def repl(match):
        word = match.group(0)
        return _hyphenator.inserted(word, hyphen=_SOFT_HYPHEN) or word
    return _WORD_RE.sub(repl, text)


_NBSP = "\u00a0"
# неразрывные пробелы: в числах (4 150), перед единицами и знаками (млрд м³, 7,6 %),
# в сокращениях (2024 г., 629 млрд руб.) — чтобы они не переносились на новую строку
_NB_RULES = [
    (re.compile(r"(\d)[ \u2009](?=\d)"), r"\1" + _NBSP),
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


def break_long_words(text, max_width, font="TimesNewRoman", size=FONT_SIZE):
    """Разрешает перенос длинных «слов» (URL) по разделителям внутри строки."""
    out = []
    for word in text.split(" "):
        if not word:
            out.append(word)
            continue
        if pdfmetrics.stringWidth(word, font, size) <= max_width:
            out.append(word)
            continue
        pieces, current = [], ""
        for ch in word:
            current += ch
            if ch in "/-_.:?" and pdfmetrics.stringWidth(current, font, size) > max_width * 0.55:
                pieces.append(current)
                current = ""
        if current:
            pieces.append(current)
        safe = []
        for piece in pieces:
            while pdfmetrics.stringWidth(piece, font, size) > max_width:
                cut = len(piece)
                while cut > 1 and pdfmetrics.stringWidth(piece[:cut], font, size) > max_width:
                    cut -= 1
                safe.append(piece[:cut])
                piece = piece[cut:]
            safe.append(piece)
        out.append("<br/>".join(safe))
    return " ".join(out)


# ------------------------------------------------------------------- стили
body = ParagraphStyle(
    "body",
    fontName="TimesNewRoman",
    fontSize=FONT_SIZE,
    leading=LEADING,
    alignment=TA_JUSTIFY,
    firstLineIndent=INDENT,
    spaceBefore=0,
    spaceAfter=0,
    hyphenationLang="ru",
    embeddedHyphenation=1,
    splitLongWords=1,
)
heading = ParagraphStyle(
    "heading",
    parent=body,
    fontName="TimesNewRoman-Bold",
    alignment=TA_LEFT,          # заголовки по ГОСТ — с абзацного отступа, слева
    spaceBefore=0,
    spaceAfter=0,
    keepWithNext=0,
    firstLineIndent=INDENT,
)
ref_item = ParagraphStyle(
    "ref",
    parent=body,
    alignment=TA_LEFT,   # длинные URL не должны растягивать пробелы в описаниях
    firstLineIndent=0,
    spaceBefore=0,
    spaceAfter=4,
)
ref_head = ParagraphStyle(
    "refhead",
    parent=heading,
    alignment=TA_LEFT,
)
title_center = ParagraphStyle(
    "title_center",
    fontName="TimesNewRoman-Bold",
    fontSize=FONT_SIZE,
    leading=LEADING,
    alignment=TA_CENTER,
)
title_plain = ParagraphStyle(
    "title_plain",
    fontName="TimesNewRoman",
    fontSize=FONT_SIZE,
    leading=LEADING,
    alignment=TA_CENTER,
)
title_right = ParagraphStyle(
    "title_right",
    fontName="TimesNewRoman",
    fontSize=FONT_SIZE,
    leading=LEADING,
    alignment=TA_RIGHT,          # блок «Студент / Научный руководитель» — по правому полю
)


# ------------------------------------------------------------------ документ
class EssayDoc(BaseDocTemplate):
    def __init__(self, filename, **kwargs):
        super().__init__(
            filename,
            pagesize=A4,
            leftMargin=MARGIN_LEFT,
            rightMargin=MARGIN_RIGHT,
            topMargin=MARGIN_TOP,
            bottomMargin=MARGIN_BOTTOM,
            title="Россия на международном рынке газа",
            author="Абдухалыгов Джошгун Дагларович",
            subject="Эссе по дисциплине «Международная торговля товарами и услугами»",
            creator="GOST essay builder",
        )
        frame = Frame(
            MARGIN_LEFT,
            MARGIN_BOTTOM,
            A4[0] - MARGIN_LEFT - MARGIN_RIGHT,
            A4[1] - MARGIN_TOP - MARGIN_BOTTOM,
            leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0,
            id="text",
        )
        self.addPageTemplates([
            PageTemplate(id="title", frames=[frame], onPage=self._title_page),
            PageTemplate(id="text", frames=[frame], onPage=self._numbered_page),
        ])

    @staticmethod
    def _title_page(canvas, doc):
        pass  # титульный лист без номера страницы

    @staticmethod
    def _numbered_page(canvas, doc):
        canvas.saveState()
        canvas.setFont("TimesNewRoman", FONT_SIZE)
        # номер страницы по центру нижнего поля, 10 мм от края листа
        canvas.drawCentredString(A4[0] / 2.0, 10 * mm, str(canvas.getPageNumber()))
        canvas.restoreState()


def title_story():
    tb = content.TITLE_BLOCK
    flow = []
    flow.append(Spacer(1, 0))
    for line in tb["ministry"]:
        flow.append(Paragraph(line, title_center))
    flow.append(Spacer(1, LEADING * 0.5))
    flow.append(Paragraph(tb["chair"], title_center))
    flow.append(Spacer(1, LEADING * 3))
    flow.append(Paragraph(tb["topic"], title_center))
    flow.append(Spacer(1, LEADING * 1.2))
    flow.append(Paragraph(tb["kind"], title_center))
    flow.append(Paragraph(tb["discipline"], title_center))
    flow.append(Spacer(1, LEADING * 3.5))
    for i, line in enumerate(tb["student"]):
        flow.append(Paragraph(line, title_right))
    flow.append(Spacer(1, LEADING * 1.5))
    for line in tb["supervisor"]:
        flow.append(Paragraph(line, title_right))
    # «Москва 2026 г.» — у нижнего поля (ГОСТ: реквизиты места и года внизу листа)
    flow.append(Spacer(1, 720 - 590))
    flow.append(Paragraph(tb["city"], title_center))
    return flow


def build(out_pdf):
    # --- порядок ссылок: нумерация по первому упоминанию
    ref_map = dict(content.REFERENCES)
    order = []
    for kind, text in content.BODY:
        for token in re.findall(r"\[([a-z0-9_;\s]+)\]", text):
            for key in (k.strip() for k in token.split(";")):
                if key not in order:
                    order.append(key)
    missing = [k for k in order if k not in ref_map]
    if missing:
        raise KeyError(f"нет библиографического описания для: {missing}")
    unused = [k for k, _ in content.REFERENCES if k not in order]
    if unused:
        raise KeyError(f"источники не процитированы в тексте: {unused}")
    number = {key: i + 1 for i, key in enumerate(order)}

    def cited(text):
        def repl(match):
            keys = [k.strip() for k in match.group(1).split(";")]
            nums = sorted(number[k] for k in keys)
            return "[" + "; ".join(str(n) for n in nums) + "]"
        return re.sub(r"\[([a-z0-9_;\s]+)\]", repl, text)

    story = title_story()
    story.append(NextPageTemplate("text"))
    story.append(PageBreak())
    story.append(Paragraph("Введение", heading))
    num = [0]
    for kind, text in content.BODY[1:]:
        if kind == "h":
            num[0] = 0
        text = nobreak(hyphenate(cited(text)))
        if kind == "h":
            # не разрывать заголовок: минимум 3 строки текста под ним на той же странице
            story.append(CondPageBreak(LEADING * 2.5))
            story.append(Paragraph(text, heading))
        elif kind == "li":
            # нумерованный перечень: "1) ", "2) " ... с абзацного отступа
            num[0] += 1
            story.append(Paragraph(f"{num[0]}) {text}", body))
        else:
            story.append(Paragraph(text, body))

    # --- список литературы с новой страницы
    story.append(PageBreak())
    story.append(Paragraph("Список литературы", ref_head))
    story.append(Spacer(1, LEADING * 0.5))
    text_width = A4[0] - MARGIN_LEFT - MARGIN_RIGHT
    for key in order:
        item = f"{number[key]}. {hyphenate(ref_map[key])}"
        # описание не разрывается между страницами
        story.append(KeepTogether(Paragraph(break_long_words(item, text_width), ref_item)))

    doc = EssayDoc(out_pdf)
    doc.build(story)
    return number


def main():
    out = os.path.join(HERE, "..", "Россия на международном рынке газа.pdf")
    out = os.path.abspath(out)
    build(out)
    print("готово:", out)


if __name__ == "__main__":
    main()

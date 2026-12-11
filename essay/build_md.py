# -*- coding: utf-8 -*-
"""Экспорт эссе в Markdown (без вёрстки, с теми же ссылками и нумерацией).

Запуск:  python3 essay/build_md.py
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import content  # noqa: E402


def build(out_md):
    ref_map = dict(content.REFERENCES)

    # сквозная нумерация по первому упоминанию
    order = []
    for _, text in content.BODY:
        for token in re.findall(r"\[([a-z0-9_;\s]+)\]", text):
            for key in (k.strip() for k in token.split(";")):
                if key not in order:
                    order.append(key)
    number = {key: i + 1 for i, key in enumerate(order)}

    def cite(text):
        def repl(match):
            keys = [k.strip() for k in match.group(1).split(";")]
            nums = sorted(number[k] for k in keys)
            return "[" + "; ".join(str(n) for n in nums) + "]"
        return re.sub(r"\[([a-z0-9_;\s]+)\]", repl, text)

    tb = content.TITLE_BLOCK
    lines = [
        "<!-- Титульный лист -->",
        "**" + " ".join(tb["ministry"][:2]) + "**  ",
        "**" + " ".join(tb["ministry"][2:]) + "**",
        "",
        tb["chair"],
        "",
        "---",
        "",
        "# " + tb["topic"],
        "",
        tb["kind"] + " " + tb["discipline"],
        "",
        "| | |",
        "|---|---|",
        "| **Студент** | " + tb["student"][1] + " |",
        "| **Курс, группа** | " + tb["student"][2].replace("4 курс, группа", "4 курс, гр.") + " |",
        "| **Факультет** | " + " ".join(tb["student"][3:]).replace("Факультет ", "") + " |",
        "| **Научный руководитель** | " + tb["supervisor"][1] + ", " +
        tb["supervisor"][2] + " |",
        "",
        tb["city"],
        "",
        "---",
        "",
    ]

    num = 0
    for kind, text in content.BODY:
        text = cite(text)
        if kind == "h":
            num = 0
            lines.append("## " + text)
            lines.append("")
        elif kind == "li":
            num += 1
            if num == 1:
                lines.append("")          # перечень отделяется от вводной фразы
            lines.append(f"{num}. {text}")
        else:
            if num:
                lines.append("")          # абзац после перечня — с пустой строкой
                num = 0
            lines.append(text)
            lines.append("")

    lines += ["## Список литературы", ""]
    for i, key in enumerate(order, start=1):
        lines.append(f"{i}. {ref_map[key]}")
        lines.append("")

    text = "\n".join(lines).rstrip() + "\n"
    text = re.sub(r"\n{3,}", "\n\n", text)
    with open(out_md, "w", encoding="utf-8") as fh:
        fh.write(text)


if __name__ == "__main__":
    out = os.path.abspath(os.path.join(HERE, "..", "Россия на международном рынке газа.md"))
    build(out)
    print("готово:", out)

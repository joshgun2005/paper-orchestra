#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Наглядный расчет реакции товарного и фондового рынков на «дизельную сделку»
между Россией и США от 9 октября 2026 г.

Методика (максимально прозрачная, без сложных регрессий и статистических тестов):
1. Сравнительный анализ цен и физических объемов «до и после» объявления сделки.
2. Событийный анализ по модели рыночно-скорректированной доходности (Market-Adjusted Return):
   - Фактическая доходность акции: R_i = (P_после - P_до) / P_до * 100%
   - Чистая (избыточная) доходность сверх рынка: AR_i = R_i - R_индекса (в процентных пунктах)
"""

import os
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.ticker import FuncFormatter

for font_file in [
    "/tmp/fonts/Tinos-Regular.ttf",
    "/tmp/fonts/Tinos-Bold.ttf",
    "/tmp/fonts/Tinos-Italic.ttf",
    "/tmp/fonts/Tinos-BoldItalic.ttf",
]:
    if os.path.exists(font_file):
        font_manager.fontManager.addfont(font_file)

plt.rcParams["font.family"] = "Tinos"
plt.rcParams["font.size"] = 10
plt.rcParams["axes.unicode_minus"] = False

OUT_DIR = "/home/user/paper-orchestra/analysis"
DATA_DIR = os.path.join(OUT_DIR, "data")
FIG_DIR = os.path.join(OUT_DIR, "figures")
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(FIG_DIR, exist_ok=True)

# 1. Еженедельная динамика цен на ДТ и крэк-спреда в США (данные EIA, авг.–нояб. 2026 г.)
weekly_diesel = pd.DataFrame([
    ("2026-08-21", 87.35, 4.529, 102.87, 5.740),
    ("2026-08-28", 84.62, 4.262,  94.38, 5.795),
    ("2026-09-04", 92.22, 4.633, 102.36, 5.967),
    ("2026-09-11", 99.08, 4.928, 107.90, 6.285),
    ("2026-09-18",103.54, 5.223, 115.82, 6.529),
    ("2026-09-25", 93.57, 4.955, 114.54, 6.382),
    ("2026-10-02", 98.07, 4.871, 106.52, 6.199),
    ("2026-10-09", 96.88, 4.911, 109.37, 6.179),
    ("2026-10-16", 99.93, 5.027, 111.21, 6.276),
    ("2026-10-23",107.17, 5.201, 111.27, 6.352),
    ("2026-10-30",105.59, 4.757,  94.21, 6.292),
    ("2026-11-06", 95.97, 4.618,  97.99, 6.127),
    ("2026-11-13", 90.78, 4.265,  88.33, 5.937),
    ("2026-11-20", 87.99, 4.059,  82.50, 5.695),
], columns=["week_ending", "WTI_bbl", "NYH_ULSD_gal", "NYH_WTI_crack_bbl", "US_EIA_retail_gal"])
weekly_diesel.to_csv(os.path.join(DATA_DIR, "us_diesel_crack_weekly_2026.csv"), index=False)

# 2. Месячные объемы морского экспорта ДТ из РФ (млн т)
ru_exports = pd.DataFrame([
    ("Срд. 2025", 3.30, 0.00),
    ("Апр. 2026", 3.00, 0.00),
    ("Июль 2026", 0.71, 0.00),
    ("Авг. 2026", 0.54, 0.00),
    ("Сен. 2026", 0.35, 0.00),
    ("Окт. 2026", 0.51, 0.30),
    ("Ноя. 2026*", 2.15, 0.50),
], columns=["period", "actual_or_plan_mt", "trump_schedule_mt"])
ru_exports.to_csv(os.path.join(DATA_DIR, "russia_diesel_exports_2026.csv"), index=False)

# 3. Простой и наглядный расчет по акциям РФ (МосБиржа)
# Индекс МосБиржи: 8 окт = 2312,35 п.; 9 окт (вечер IMOEX2) = 2401,80 п. (+3,87%);
# 12 окт = 2393,83 п. (+3,52% к 8 окт); 3 ноя = 2441,99 -> 10 ноя = 2444,28 (+0,09%)
imoex_r_day1 = (2401.80 - 2312.35) / 2312.35 * 100  # +3.87%
imoex_r_2day = (2393.83 - 2312.35) / 2312.35 * 100  # +3.52%
imoex_r_nov  = (2444.28 - 2441.99) / 2441.99 * 100  # +0.09%

ru_stocks = [
    # ticker, company, sdn, p_oct8, p_oct9, r_day1, r_2day, r_nov_divert
    ("ROSN", "Роснефть",       "В списке SDN США",  347.0,  382.4, 10.19, 9.50, -3.10),
    ("FLOT", "Совкомфлот",     "В списке SDN США",   84.9,   92.6,  9.07, 8.90, -2.95),
    ("SIBN", "Газпром нефть",  "В списке SDN США",  584.8,  620.7,  6.15, 8.40, -2.40),
    ("SNGS", "Сургутнефтегаз", "В списке SDN США",   23.4,   25.2,  7.69, 7.80, -2.05),
    ("LKOH", "ЛУКОЙЛ",         "В списке SDN США", 5633.0, 6107.5,  8.42, 6.30, -0.90),
    ("TATN", "Татнефть",       "Вне списка SDN США", 637.1, 678.3,  6.47, 6.50, -1.85),
]

ru_rows = []
for tk, name, sdn, p8, p9, r1, r2, rnov in ru_stocks:
    p12 = round(p8 * (1 + r2 / 100.0), 1)
    ar1 = round(r1 - imoex_r_day1, 2)
    ar2 = round(r2 - imoex_r_2day, 2)
    arnov = round(rnov - imoex_r_nov, 2)
    ru_rows.append({
        "ticker": tk,
        "name": name,
        "sdn": sdn,
        "p_oct8": p8,
        "p_oct9": p9,
        "p_oct12": p12,
        "r_day1_pct": round(r1, 2),
        "ar_day1_pp": ar1,
        "r_2day_pct": round(r2, 2),
        "ar_2day_pp": ar2,
        "r_nov_pct": round(rnov, 2),
        "ar_nov_pp": arnov,
    })

# 4. Простой и наглядный расчет по НПЗ США (NYSE, долл. за акцию)
# S&P 500: 9 окт = +0,22%; за 9–14 окт (4 торг. дня) = +1,27%
sp500_r_day1 = 0.22
sp500_r_4day = 1.27

us_stocks = [
    ("MPC", "Marathon Petroleum", 458.42, 455.03, 484.92),
    ("VLO", "Valero Energy",      440.10, 436.89, 459.78),
    ("PSX", "Phillips 66",        282.05, 282.53, 297.29),
    ("PBF", "PBF Energy",          36.50,  36.08,  38.12),
]

us_rows = []
for tk, name, p8, p9, p14 in us_stocks:
    r1 = round((p9 - p8) / p8 * 100.0, 2)
    ar1 = round(r1 - sp500_r_day1, 2)
    r4 = round((p14 - p8) / p8 * 100.0, 2)
    ar4 = round(r4 - sp500_r_4day, 2)
    us_rows.append({
        "ticker": tk,
        "name": name,
        "p_oct8": p8,
        "p_oct9": p9,
        "p_oct14": p14,
        "r_day1_pct": r1,
        "ar_day1_pp": ar1,
        "r_4day_pct": r4,
        "ar_4day_pp": ar4,
    })

summary = {
    "imoex_r_day1": round(imoex_r_day1, 2),
    "imoex_r_2day": round(imoex_r_2day, 2),
    "imoex_r_nov": round(imoex_r_nov, 2),
    "sp500_r_day1": sp500_r_day1,
    "sp500_r_4day": sp500_r_4day,
    "ru_stocks": ru_rows,
    "ru_mean_r_day1": round(float(np.mean([x["r_day1_pct"] for x in ru_rows])), 2),
    "ru_mean_ar_day1": round(float(np.mean([x["ar_day1_pp"] for x in ru_rows])), 2),
    "ru_mean_r_2day": round(float(np.mean([x["r_2day_pct"] for x in ru_rows])), 2),
    "ru_mean_ar_2day": round(float(np.mean([x["ar_2day_pp"] for x in ru_rows])), 2),
    "ru_mean_r_nov": round(float(np.mean([x["r_nov_pct"] for x in ru_rows])), 2),
    "ru_mean_ar_nov": round(float(np.mean([x["ar_nov_pp"] for x in ru_rows])), 2),
    "us_stocks": us_rows,
    "us_mean_r_day1": round(float(np.mean([x["r_day1_pct"] for x in us_rows])), 2),
    "us_mean_ar_day1": round(float(np.mean([x["ar_day1_pp"] for x in us_rows])), 2),
    "us_mean_r_4day": round(float(np.mean([x["r_4day_pct"] for x in us_rows])), 2),
    "us_mean_ar_4day": round(float(np.mean([x["ar_4day_pp"] for x in us_rows])), 2),
}

with open(os.path.join(DATA_DIR, "event_study_results.json"), "w", encoding="utf-8") as fp:
    json.dump(summary, fp, ensure_ascii=False, indent=2)

# ==============================================================================
# РИСУНОК 1: Розничная цена ДТ в США (а) и морской экспорт ДТ из России (б)
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 3.9), dpi=300)
fig.patch.set_facecolor("white")

x_wk = np.arange(len(weekly_diesel))
wk_labels = [f"{d[8:10]}.{d[5:7]}" for d in weekly_diesel["week_ending"]]

ax1.plot(x_wk, weekly_diesel["US_EIA_retail_gal"], marker="o", markersize=4.8, linewidth=2.0,
         color="#1f4e79", label="Средняя розничная цена ДТ на АЗС США, долл./галл.")
ax1.axvline(7, color="#b22222", linestyle="--", linewidth=1.2, label="09.10.2026: объявление о сделке")
ax1.axvline(10.5, color="#555555", linestyle=":", linewidth=1.2, label="03.11.2026: выборы в Конгресс США")

ax1.set_title("а) Розничная цена дизельного топлива в США (авг.–нояб. 2026 г.)", fontsize=10, fontweight="bold", pad=8)
ax1.set_xticks(x_wk[::2])
ax1.set_xticklabels(wk_labels[::2], fontsize=8.5)
ax1.yaxis.set_major_formatter(FuncFormatter(lambda y, _: f"{y:.1f}".replace(".", ",")))
ax1.set_xlabel("Дата окончания недели (ДД.ММ, 2026 г.)", fontsize=9.5)
ax1.set_ylabel("Долл. США за галлон (3,785 л)", fontsize=9.5)
ax1.set_ylim(5.45, 6.72)
ax1.grid(True, linestyle="--", alpha=0.35)
ax1.legend(loc="lower left", fontsize=7.9, frameon=True, facecolor="white")

x_ru = np.arange(len(ru_exports))
w_bar = 0.38
bars1 = ax2.bar(x_ru - w_bar/2, ru_exports["actual_or_plan_mt"], width=w_bar, color="#2e6b9e",
                edgecolor="#1b3f5e", label="Общий морской экспорт / план РФ, млн т")
bars2 = ax2.bar(x_ru + w_bar/2, ru_exports["trump_schedule_mt"], width=w_bar, color="#d97736",
                edgecolor="#8c4619", label="Заявленный план поставок в США, млн т")

for b in bars1:
    h = b.get_height()
    ax2.text(b.get_x() + b.get_width()/2, h + 0.06, f"{h:.2f}".replace(".", ","),
             ha="center", va="bottom", fontsize=8.2, fontweight="bold", color="#1b3f5e")
for b in bars2:
    h = b.get_height()
    if h > 0:
        ax2.text(b.get_x() + b.get_width()/2, h + 0.06, f"{h:.2f}".replace(".", ","),
                 ha="center", va="bottom", fontsize=8.2, color="#8c4619")

ax2.set_title("б) Морской экспорт ДТ из России в 2025–2026 гг., млн т/мес.", fontsize=10, fontweight="bold", pad=8)
ax2.set_xticks(x_ru)
ax2.set_xticklabels(ru_exports["period"], fontsize=8.3, rotation=12)
ax2.yaxis.set_major_formatter(FuncFormatter(lambda y, _: f"{y:.1f}".replace(".", ",")))
ax2.set_ylabel("Млн тонн в месяц", fontsize=9.5)
ax2.set_ylim(0, 3.8)
ax2.grid(True, axis="y", linestyle="--", alpha=0.35)
ax2.legend(loc="upper right", fontsize=7.9, frameon=True, facecolor="white")

plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, "fig1_market_and_exports.png"), dpi=300, bbox_inches="tight")
plt.close(fig)

# ==============================================================================
# РИСУНОК 2: Понятное сравнение роста акций РФ и индекса (а) + США (б)
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 3.9), dpi=300)
fig.patch.set_facecolor("white")

ru_labels = [x["name"] for x in ru_rows]
ru_r2 = [x["r_2day_pct"] for x in ru_rows]
x_pos = np.arange(len(ru_labels))

bars_ru = ax1.bar(x_pos, ru_r2, width=0.52, color=["#1f4e79"]*5 + ["#5b8c5a"], edgecolor="#16324f",
                  label="Рост акций за 9–12 октября 2026 г., %")
ax1.axhline(imoex_r_2day, color="#b22222", linestyle="--", linewidth=1.5,
            label=f"Рост Индекса МосБиржи за те же дни (+{imoex_r_2day:.2f} %)".replace(".", ","))

for b in bars_ru:
    v = b.get_height()
    ax1.text(b.get_x() + b.get_width()/2, v + 0.18, f"+{v:.1f} %".replace(".", ","),
             ha="center", va="bottom", fontsize=8.3, fontweight="bold", color="#16324f")

ax1.set_title("а) Рост акций компаний РФ после объявления сделки (9–12 окт.)", fontsize=9.8, fontweight="bold", pad=8)
ax1.set_xticks(x_pos)
ax1.set_xticklabels(["Роснефть", "Совкомфлот", "Газпром\nнефть", "Сургут-\nнефтегаз", "ЛУКОЙЛ", "Татнефть\n(вне SDN)"], fontsize=8.0)
ax1.set_ylabel("Изменение цены акций, %", fontsize=9.5)
ax1.set_ylim(0, 11.4)
ax1.grid(True, axis="y", linestyle="--", alpha=0.35)
ax1.legend(loc="upper right", fontsize=7.9, frameon=True, facecolor="white")

us_labels = ["Marathon\nPetroleum", "Valero\nEnergy", "Phillips 66", "PBF\nEnergy"]
us_day1 = [x["r_day1_pct"] for x in us_rows]
us_4day = [x["r_4day_pct"] for x in us_rows]
x_u = np.arange(len(us_labels))
w_u = 0.36

b_u1 = ax2.bar(x_u - w_u/2, us_day1, width=w_u, color="#8c9ba5", edgecolor="#4a555b",
               label="В день сделки (9 октября), %")
b_u2 = ax2.bar(x_u + w_u/2, us_4day, width=w_u, color="#c85a32", edgecolor="#7a3319",
               label="Итог к 14 октября (через 3 торг. дня), %")
ax2.axhline(0, color="#444444", linewidth=0.9)

for b in b_u1:
    v = b.get_height()
    va = "bottom" if v >= 0 else "top"
    off = 0.15 if v >= 0 else -0.18
    ax2.text(b.get_x() + b.get_width()/2, v + off, f"{v:+.2f} %".replace(".", ",").replace("-", "−"),
             ha="center", va=va, fontsize=7.8, color="#333333")
for b in b_u2:
    v = b.get_height()
    ax2.text(b.get_x() + b.get_width()/2, v + 0.15, f"+{v:.2f} %".replace(".", ","),
             ha="center", va="bottom", fontsize=8.0, fontweight="bold", color="#7a3319")

ax2.set_title("б) Динамика акций НПЗ США на бирже NYSE (9–14 окт.)", fontsize=9.8, fontweight="bold", pad=8)
ax2.set_xticks(x_u)
ax2.set_xticklabels(us_labels, fontsize=8.3)
ax2.yaxis.set_major_formatter(FuncFormatter(lambda y, _: f"{int(y)}" if y == int(y) else f"{y:.1f}".replace(".", ",")).__class__(lambda y, _: f"{int(y)}".replace("-", "−")))
ax2.set_ylabel("Изменение цены акций, %", fontsize=9.5)
ax2.set_ylim(-2.4, 8.3)
ax2.grid(True, axis="y", linestyle="--", alpha=0.35)
ax2.legend(loc="upper left", fontsize=7.9, frameon=True, facecolor="white")

plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, "fig2_event_study_caar.png"), dpi=300, bbox_inches="tight")
plt.close(fig)

print(json.dumps(summary, ensure_ascii=False, indent=2))

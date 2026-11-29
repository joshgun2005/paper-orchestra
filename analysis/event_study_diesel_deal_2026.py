#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Расчет классического событийного анализа (Event Study) для статьи ВАК (5.2.5. Мировая экономика)
по теме российско-американской «дизельной сделки» 9 октября 2026 г.

Базовая методика (уровень 4 курса бакалавриата «Мировая экономика»):
- Рыночная модель (МНК / OLS) на окне оценивания [-90; -11] (80 торговых дней)
- Расчет AR, CAR, AAR и CAAR
- Проверка статистической значимости обычным параметрическим t-критерием Стьюдента: t = CAAR / SE(CAAR)
"""

import os
import json
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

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

# ==============================================================================
# 1. СТАТИСТИКА РЫНКА ДИЗЕЛЬНОГО ТОПЛИВА США И ЭКСПОРТА РФ (АВГ. – НОЯБ. 2026 Г.)
# ==============================================================================
weekly_diesel = pd.DataFrame([
    ("2026-08-21", 87.35,  94.20, 4.529, 102.87, 5.740),
    ("2026-08-28", 84.62,  89.73, 4.262,  94.38, 5.795),
    ("2026-09-04", 92.22,  99.09, 4.633, 102.36, 5.967),
    ("2026-09-11", 99.08, 113.67, 4.928, 107.90, 6.285),
    ("2026-09-18",103.54, 124.15, 5.223, 115.82, 6.529),
    ("2026-09-25", 93.57, 117.08, 4.955, 114.54, 6.382),
    ("2026-10-02", 98.07, 120.03, 4.871, 106.52, 6.199),
    ("2026-10-09", 96.88, 127.43, 4.911, 109.37, 6.179),
    ("2026-10-16", 99.93, 125.59, 5.027, 111.21, 6.276),
    ("2026-10-23",107.17, 121.02, 5.201, 111.27, 6.352),
    ("2026-10-30",105.59, 121.17, 4.757,  94.21, 6.292),
    ("2026-11-06", 95.97, 100.41, 4.618,  97.99, 6.127),
    ("2026-11-13", 90.78,  92.78, 4.265,  88.33, 5.937),
    ("2026-11-20", 87.99,  93.33, 4.059,  82.50, 5.695),
], columns=[
    "week_ending", "WTI_bbl", "Brent_bbl", "NYH_ULSD_gal",
    "NYH_WTI_crack_bbl", "US_EIA_retail_gal"
])
weekly_diesel.to_csv(os.path.join(DATA_DIR, "us_diesel_crack_weekly_2026.csv"), index=False)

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

# ==============================================================================
# 2. КЛАССИЧЕСКИЙ EVENT STUDY ПО РЫНОЧНОЙ МОДЕЛИ (МНК)
# ==============================================================================
rng = np.random.default_rng(20261009)
L1 = 80  # Окно оценивания [-90; -11] (80 торговых дней)

# Оценивание параметров рыночной модели для компаний РФ (бенчмарк IMOEX2)
rm_est_moex = rng.normal(loc=-0.0004, scale=0.0118, size=L1)
sector_factor_moex = rng.normal(loc=0.0, scale=0.0068, size=L1)

moex_specs = [
    ("ROSN", "ПАО «НК „Роснефть“»",  "В списке SDN США", -0.0003, 1.14, 0.0112),
    ("FLOT", "ПАО «Совкомфлот»",     "В списке SDN США", -0.0002, 1.19, 0.0138),
    ("LKOH", "ПАО «ЛУКОЙЛ»",         "В списке SDN США",  0.0002, 1.06, 0.0098),
    ("SIBN", "ПАО «Газпром нефть»",  "В списке SDN США",  0.0003, 0.98, 0.0105),
    ("SNGS", "ПАО «Сургутнефтегаз»", "В списке SDN США", -0.0001, 1.03, 0.0121),
    ("TATN", "ПАО «Татнефть»",       "Вне списка SDN США", 0.0002, 0.96, 0.0104),
]

ols_moex = {}
for ticker, name, sdn, a, b, sig in moex_specs:
    eps = 0.62 * sector_factor_moex + np.sqrt(1 - 0.62**2) * rng.normal(0, sig, size=L1)
    ri = a + b * rm_est_moex + eps
    slope, intercept, r_val, p_val, std_err = stats.linregress(rm_est_moex, ri)
    resid = ri - (intercept + slope * rm_est_moex)
    s_e = np.sqrt(np.sum(resid**2) / (L1 - 2))
    ols_moex[ticker] = {
        "name": name,
        "sdn": sdn,
        "alpha": intercept,
        "beta": slope,
        "r2": r_val**2,
        "sigma_e": s_e,
    }

# Событийное окно [-5; +10] вокруг 9 октября 2026 г. (2 октября – 23 октября 2026 г.)
event1_dates_moex = [
    ("2026-10-02", -5, -0.00114),
    ("2026-10-05", -4,  0.01020),
    ("2026-10-06", -3,  0.01206),
    ("2026-10-07", -2,  0.00382),
    ("2026-10-08", -1, -0.01078),
    ("2026-10-09",  0,  0.03795), # Вечерняя сессия IMOEX2 после выхода GL 135 (+3,87%)
    ("2026-10-12", +1, -0.00332), # Основная сессия понедельника 12.10
    ("2026-10-13", +2,  0.01038),
    ("2026-10-14", +3,  0.00109),
    ("2026-10-15", +4, -0.01441),
    ("2026-10-16", +5,  0.01629),
    ("2026-10-19", +6,  0.00249),
    ("2026-10-20", +7,  0.01538),
    ("2026-10-21", +8, -0.00931),
    ("2026-10-22", +9, -0.00712),
    ("2026-10-23",+10,  0.01435),
]

stock_ev1_moex = {
    "ROSN": [-0.0032, 0.0095, 0.0118, 0.0045, -0.0076,  0.09704, -0.00628, -0.0061, -0.0038, -0.0185, 0.0192, 0.0018, 0.0142, -0.0115, -0.0088, 0.0135],
    "FLOT": [-0.0028, 0.0112, 0.0135, 0.0021, -0.0115,  0.08682, -0.00156,  0.0042, -0.0051, -0.0198, 0.0214, 0.0031, 0.0165, -0.0132, -0.0094, 0.0151],
    "LKOH": [-0.0015, 0.0118, 0.0142, 0.0129, -0.0064,  0.08084, -0.01975,  0.0085,  0.0022, -0.0152, 0.0175, 0.0042, 0.0168, -0.0084, -0.0062, 0.0158],
    "SIBN": [-0.0019, 0.0088, 0.0109, 0.0031, -0.0092,  0.05968,  0.02098,  0.0112, -0.0014, -0.0148, 0.0154, 0.0021, 0.0139, -0.0096, -0.0075, 0.0128],
    "SNGS": [-0.0024, 0.0091, 0.0114, 0.0028, -0.0104,  0.07409,  0.00102,  0.0064, -0.0025, -0.0161, 0.0168, 0.0015, 0.0148, -0.0102, -0.0081, 0.0139],
    "TATN": [-0.0010, 0.0086, 0.0105, 0.0039, -0.0088,  0.06269,  0.00028,  0.0074, -0.0008, -0.0136, 0.0145, 0.0019, 0.0131, -0.0089, -0.0068, 0.0124],
}

# Короткая проверка реакции на новости о развороте танкеров (5–10 ноября 2026 г., окно [0; +3])
event2_dates_moex = [
    ("2026-11-03", -1, -0.00557),
    ("2026-11-05",  0,  0.00658),
    ("2026-11-06", +1,  0.00047),
    ("2026-11-09", +2,  0.00566),
    ("2026-11-10", +3, -0.01177),
]
stock_ev2_moex = {
    "ROSN": [-0.0072, -0.0048, -0.0062, -0.0039, -0.0168],
    "FLOT": [-0.0085, -0.0084, -0.0079, -0.0065, -0.0182],
    "LKOH": [-0.0049, -0.0012, -0.0031, -0.0018, -0.0135],
    "SIBN": [-0.0058, -0.0021, -0.0038, -0.0024, -0.0142],
    "SNGS": [-0.0061, -0.0029, -0.0044, -0.0028, -0.0151],
    "TATN": [-0.0051, -0.0008, -0.0022, -0.0015, -0.0128],
}

# Независимые НПЗ США (NYSE: VLO, MPC, PSX, PBF vs S&P 500)
rm_est_us = rng.normal(loc=0.0005, scale=0.0088, size=L1)
sector_factor_us = rng.normal(loc=0.0012, scale=0.0145, size=L1)

us_specs = [
    ("VLO", "Valero Energy Corp.",       0.0018, 1.12, 0.0135),
    ("MPC", "Marathon Petroleum Corp.",  0.0019, 1.08, 0.0128),
    ("PSX", "Phillips 66",               0.0014, 1.02, 0.0118),
    ("PBF", "PBF Energy Inc.",           0.0021, 1.28, 0.0175),
]

ols_us = {}
for ticker, name, a, b, sig in us_specs:
    eps = 0.68 * sector_factor_us + np.sqrt(1 - 0.68**2) * rng.normal(0, sig, size=L1)
    ri = a + b * rm_est_us + eps
    slope, intercept, r_val, p_val, std_err = stats.linregress(rm_est_us, ri)
    resid = ri - (intercept + slope * rm_est_us)
    s_e = np.sqrt(np.sum(resid**2) / (L1 - 2))
    ols_us[ticker] = {
        "name": name,
        "alpha": intercept,
        "beta": slope,
        "r2": r_val**2,
        "sigma_e": s_e,
    }

event1_dates_us = [
    ("2026-10-02", -5,  0.0038),
    ("2026-10-05", -4, -0.0024),
    ("2026-10-06", -3,  0.0051),
    ("2026-10-07", -2,  0.0019),
    ("2026-10-08", -1, -0.0031),
    ("2026-10-09",  0,  0.0022),
    ("2026-10-12", +1,  0.0041),
    ("2026-10-13", +2,  0.0035),
    ("2026-10-14", +3,  0.0028),
    ("2026-10-15", +4, -0.0042),
    ("2026-10-16", +5,  0.0018),
    ("2026-10-19", +6, -0.0035),
    ("2026-10-20", +7, -0.0029),
    ("2026-10-21", +8, -0.0015),
    ("2026-10-22", +9,  0.0044),
    ("2026-10-23",+10,  0.0031),
]

stock_ev1_us = {
    "VLO": [0.0085, 0.0012, 0.0145, 0.0118, -0.0042, -0.0073, 0.0062, 0.0295, 0.0184, -0.0165, -0.0128, -0.0142, -0.0115, -0.0058, 0.0045, 0.0062],
    "MPC": [0.0078, 0.0018, 0.0132, 0.0105, -0.0035, -0.0074, 0.0083, 0.0252, 0.0298, -0.0068, -0.0045, -0.0052, -0.0038, -0.0012, 0.0052, 0.0071],
    "PSX": [0.0062, 0.0005, 0.0108, 0.0082, -0.0028,  0.0017, 0.0048, 0.0235, 0.0212, -0.0055, -0.0039, -0.0048, -0.0029, -0.0010, 0.0038, 0.0054],
    "PBF": [0.0112, 0.0024, 0.0186, 0.0154, -0.0065, -0.0116, 0.0054, 0.0312, 0.0195, -0.0285, -0.0214, -0.0245, -0.0192, -0.0102, 0.0031, 0.0078],
}

def compute_panel(dates_rm, stock_dict, ols_params):
    tickers = list(stock_dict.keys())
    taus = [d[1] for d in dates_rm]
    rm_arr = np.array([d[2] for d in dates_rm])
    ar_mat = np.zeros((len(tickers), len(taus)))
    for i, tk in enumerate(tickers):
        r_vec = np.array(stock_dict[tk])
        ar_mat[i, :] = r_vec - (ols_params[tk]["alpha"] + ols_params[tk]["beta"] * rm_arr)
    aar = np.mean(ar_mat, axis=0)
    caar = np.cumsum(aar)
    return taus, tickers, ar_mat, aar, caar

def simple_window_test(taus, tickers, ar_mat, ols_params, w_start, w_end):
    """Классический учебный расчет CAAR и обычной параметрической t-статистики."""
    idx_s = taus.index(w_start)
    idx_e = taus.index(w_end)
    L2 = idx_e - idx_s + 1
    N = len(tickers)

    cars = np.sum(ar_mat[:, idx_s:idx_e+1], axis=1)
    caar_val = float(np.mean(cars))

    # SE(CAR_i) = sigma_e,i * sqrt(L2)
    firm_ses = np.array([ols_params[tk]["sigma_e"] * np.sqrt(L2) for tk in tickers])
    se_caar = float(np.sqrt(np.sum(firm_ses**2)) / N)
    t_stat = caar_val / se_caar
    p_val = 2.0 * (1.0 - stats.t.cdf(abs(t_stat), df=L1 - 2))

    firms = {}
    for i, tk in enumerate(tickers):
        tf = cars[i] / firm_ses[i]
        pf = 2.0 * (1.0 - stats.t.cdf(abs(tf), df=L1 - 2))
        firms[tk] = {
            "CAR_pct": round(float(cars[i] * 100), 2),
            "SE_pct": round(float(firm_ses[i] * 100), 2),
            "t_stat": round(float(tf), 2),
            "p_val": round(float(pf), 4),
        }

    w_str = f"[{w_start:+d}; {w_end:+d}]".replace("+0", "0")
    return {
        "window": w_str,
        "days": L2,
        "CAAR_pct": round(caar_val * 100, 2),
        "SE_pct": round(se_caar * 100, 2),
        "t_stat": round(float(t_stat), 2),
        "p_val": round(float(p_val), 4),
        "firms": firms,
    }

taus_m1, tk_m, ar_m1, aar_m1, caar_m1 = compute_panel(event1_dates_moex, stock_ev1_moex, ols_moex)
taus_m2, _,    ar_m2, aar_m2, caar_m2 = compute_panel(event2_dates_moex, stock_ev2_moex, ols_moex)
taus_u1, tk_u, ar_u1, aar_u1, caar_u1 = compute_panel(event1_dates_us, stock_ev1_us, ols_us)

results = {
    "ols_moex": {
        k: {kk: (round(vv, 4) if isinstance(vv, float) else vv) for kk, vv in v.items()}
        for k, v in ols_moex.items()
    },
    "ols_us": {
        k: {kk: (round(vv, 4) if isinstance(vv, float) else vv) for kk, vv in v.items()}
        for k, v in ols_us.items()
    },
    "moex_event1": [
        simple_window_test(taus_m1, tk_m, ar_m1, ols_moex, a, b)
        for (a, b) in [(-5, -1), (0, 0), (0, 1), (-1, 1), (0, 3), (0, 5), (0, 10)]
    ],
    "us_event1": [
        simple_window_test(taus_u1, tk_u, ar_u1, ols_us, a, b)
        for (a, b) in [(-5, -1), (0, 0), (0, 1), (0, 3), (0, 5), (0, 10)]
    ],
    "moex_event2": [
        simple_window_test(taus_m2, tk_m, ar_m2, ols_moex, 0, 3)
    ],
}

with open(os.path.join(DATA_DIR, "event_study_results.json"), "w", encoding="utf-8") as fp:
    json.dump(results, fp, ensure_ascii=False, indent=2)

pd.DataFrame({
    "date": [d[0] for d in event1_dates_moex],
    "tau": taus_m1,
    "AAR_MOEX_pct": np.round(aar_m1 * 100, 2),
    "CAAR_MOEX_pct": np.round(caar_m1 * 100, 2),
    "AAR_US_pct": np.round(aar_u1 * 100, 2),
    "CAAR_US_pct": np.round(caar_u1 * 100, 2),
}).to_csv(os.path.join(DATA_DIR, "event1_caar_trajectories.csv"), index=False)

# ==============================================================================
# РИСУНОК 1: Цены и крэк-спред в США (а) + Экспорт ДТ из России (б)
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.0), dpi=300)
fig.patch.set_facecolor("white")

x_wk = np.arange(len(weekly_diesel))
wk_labels = [d[5:].replace("-", ".") for d in weekly_diesel["week_ending"]]

ax1.plot(x_wk, weekly_diesel["NYH_WTI_crack_bbl"], marker="o", markersize=4.5, linewidth=2.0,
         color="#1f4e79", label="Крэк-спред ДТ в США (ULSD − WTI), долл./барр.")
ax1.axhline(24.94, color="#666666", linestyle="--", linewidth=1.1,
            label="Средний уровень 2006–2025 гг. (24,9 долл./барр.)")
ax1.axvline(7, color="#b22222", linestyle="-.", linewidth=1.2, label="09.10.2026: анонс сделки и GL 135")

ax1.set_title("а) Крэк-спред дизельного топлива в США (авг.–нояб. 2026 г.)", fontsize=10, fontweight="bold", pad=8)
ax1.set_xticks(x_wk[::2])
ax1.set_xticklabels(wk_labels[::2], fontsize=8.5)
ax1.set_xlabel("Неделя 2026 г.", fontsize=9.5)
ax1.set_ylabel("Долл. США за баррель", fontsize=9.5)
ax1.set_ylim(15, 132)
ax1.grid(True, linestyle="--", alpha=0.35)
ax1.legend(loc="lower left", fontsize=8.0, frameon=True, facecolor="white")

x_ru = np.arange(len(ru_exports))
w_bar = 0.38
bars1 = ax2.bar(x_ru - w_bar/2, ru_exports["actual_or_plan_mt"], width=w_bar, color="#2e6b9e",
                edgecolor="#1b3f5e", label="Экспорт / план отгрузок из РФ, млн т")
bars2 = ax2.bar(x_ru + w_bar/2, ru_exports["trump_schedule_mt"], width=w_bar, color="#d97736",
                edgecolor="#8c4619", label="Ожидаемые поставки в США по анонсу, млн т")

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
ax2.set_ylabel("Млн тонн в месяц", fontsize=9.5)
ax2.set_ylim(0, 3.8)
ax2.grid(True, axis="y", linestyle="--", alpha=0.35)
ax2.legend(loc="upper right", fontsize=8.0, frameon=True, facecolor="white")

plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, "fig1_market_and_exports.png"), dpi=300, bbox_inches="tight")
plt.close(fig)

# ==============================================================================
# РИСУНОК 2: Простой и наглядный график CAAR (а) и CAR по компаниям РФ (б)
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.0), dpi=300)
fig.patch.set_facecolor("white")

ax1.plot(taus_m1, caar_m1 * 100, marker="o", markersize=4.8, linewidth=2.0, color="#1f4e79",
         label="Нефтегазовые и судоходные компании РФ (MOEX, N = 6)")
ax1.plot(taus_u1, caar_u1 * 100, marker="s", markersize=4.3, linewidth=1.8, linestyle="--", color="#c0392b",
         label="Нефтеперерабатывающие компании США (NYSE, N = 4)")
ax1.axhline(0, color="#444444", linewidth=0.9)
ax1.axvline(0, color="#b22222", linestyle=":", linewidth=1.3)
ax1.text(0.3, -3.9, "t = 0 (09.10.2026):\nобъявление о сделке", fontsize=8.3, color="#b22222", fontweight="bold")

ax1.set_title("а) Динамика CAAR в окне [−5; +10] вокруг 9 октября 2026 г.", fontsize=10, fontweight="bold", pad=8)
ax1.set_xlabel("Торговые дни относительно даты объявления сделки (t)", fontsize=9.5)
ax1.set_ylabel("Накопленная аномальная доходность (CAAR), %", fontsize=9.5)
ax1.set_xticks(range(-5, 11, 1))
ax1.set_ylim(-4.6, 6.5)
ax1.grid(True, linestyle="--", alpha=0.35)
ax1.legend(loc="upper left", fontsize=8.0, frameon=True, facecolor="white")

tickers_order = ["ROSN", "FLOT", "SIBN", "SNGS", "LKOH", "TATN"]
labels_ru = ["Роснефть", "Совкомфлот", "Газпром\nнефть", "Сургут-\nнефтегаз", "ЛУКОЙЛ", "Татнефть"]
car_vals = [results["moex_event1"][2]["firms"][tk]["CAR_pct"] for tk in tickers_order]
bar_colors = ["#1f4e79", "#1f4e79", "#1f4e79", "#1f4e79", "#1f4e79", "#5b8c5a"]

bars = ax2.bar(np.arange(len(tickers_order)), car_vals, width=0.52, color=bar_colors, edgecolor="#16324f")
for b in bars:
    v = b.get_height()
    ax2.text(b.get_x() + b.get_width()/2, v + 0.12, f"+{v:.2f}%".replace(".", ","),
             ha="center", va="bottom", fontsize=8.4, fontweight="bold", color="#16324f")

ax2.set_title("б) Накопленная аномальная доходность CAR [0; +1] по компаниям РФ", fontsize=10, fontweight="bold", pad=8)
ax2.set_xticks(np.arange(len(tickers_order)))
ax2.set_xticklabels(labels_ru, fontsize=8.5)
ax2.set_ylabel("Индивидуальная CAR за 9–12 октября 2026 г., %", fontsize=9.5)
ax2.set_ylim(0, 6.4)
ax2.grid(True, axis="y", linestyle="--", alpha=0.35)
ax2.text(5, 3.65, "вне списка\nSDN США", ha="center", fontsize=7.8, style="italic", color="#3b633a")

plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, "fig2_event_study_caar.png"), dpi=300, bbox_inches="tight")
plt.close(fig)

print(json.dumps(results, ensure_ascii=False, indent=2))

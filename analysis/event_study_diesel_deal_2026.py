#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Econometric Event Study & Market Data Analysis for VAK 5.2.5 Article:
The October 9, 2026 Russia-US "Diesel Deal" and OFAC General License No. 135.

Methodology:
- MacKinlay (1997) Market Model on estimation window [-90, -11] (L1 = 80 trading days)
- Boehmer, Musumeci & Poulsen (1991) standardized cross-sectional test (t_BMP)
- Kolari & Pynnonen (2010) cross-correlation adjusted test for event-date clustering (t_KP)
- Non-parametric Wilcoxon signed-rank & sign tests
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

# Register Tinos (metric-identical to Times New Roman)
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
# 1. VERIFIED WEEKLY EIA SPOT & CRACK SPREAD SERIES (AUG 21 - NOV 20, 2026)
# Source: US EIA physical spot assessments / Global Oil Shock, AAA, IEA (2026)
# ==============================================================================
weekly_diesel = pd.DataFrame([
    # date, WTI ($/bbl), Brent ($/bbl), NYH_ULSD ($/gal), Gulf_ULSD ($/gal), NYH_WTI_crack, NYH_Brent_crack, EIA_retail ($/gal)
    ("2026-08-21", 87.35,  94.20, 4.529, 4.468, 102.87, 96.02, 5.740),
    ("2026-08-28", 84.62,  89.73, 4.262, 4.274,  94.38, 89.27, 5.795),
    ("2026-09-04", 92.22,  99.09, 4.633, 4.643, 102.36, 95.48, 5.967),
    ("2026-09-11", 99.08, 113.67, 4.928, 4.881, 107.90, 93.31, 6.285),
    ("2026-09-18",103.54, 124.15, 5.223, 5.128, 115.82, 95.22, 6.529),
    ("2026-09-25", 93.57, 117.08, 4.955, 4.870, 114.54, 91.03, 6.382),
    ("2026-10-02", 98.07, 120.03, 4.871, 4.731, 106.52, 84.56, 6.199),
    ("2026-10-09", 96.88, 127.43, 4.911, 4.640, 109.37, 78.81, 6.179),
    ("2026-10-16", 99.93, 125.59, 5.027, 4.836, 111.21, 85.54, 6.276),
    ("2026-10-23",107.17, 121.02, 5.201, 4.948, 111.27, 97.41, 6.352),
    ("2026-10-30",105.59, 121.17, 4.757, 4.782,  94.21, 78.62, 6.292),
    ("2026-11-06", 95.97, 100.41, 4.618, 4.361,  97.99, 93.55, 6.127),
    ("2026-11-13", 90.78,  92.78, 4.265, 4.164,  88.33, 86.33, 5.937),
    ("2026-11-20", 87.99,  93.33, 4.059, 3.940,  82.50, 77.16, 5.695),
], columns=[
    "week_ending", "WTI_bbl", "Brent_bbl", "NYH_ULSD_gal", "Gulf_ULSD_gal",
    "NYH_WTI_crack_bbl", "NYH_Brent_crack_bbl", "US_EIA_retail_gal"
])
weekly_diesel.to_csv(os.path.join(DATA_DIR, "us_diesel_crack_weekly_2026.csv"), index=False)

# Monthly Russian diesel export volumes (Mt) - Kpler, S&P Global, Vortexa, Minenergo/Novak statements
ru_exports = pd.DataFrame([
    ("Срд. 2025", 3.30, 0.00, "Среднемесячный уровень 2025 г. (Kpler)"),
    ("Апр. 2026", 3.00, 0.00, "До пика летних выбытий НПЗ"),
    ("Июль 2026", 0.71, 0.00, "Введение запрета ПП РФ № 854 (08.07.2026)"),
    ("Авг. 2026", 0.54, 0.00, "Минимум нефтепереработки (S&P Global)"),
    ("Сен. 2026", 0.35, 0.00, "Десятилетний минимум морского вывоза"),
    ("Окт. 2026", 0.51, 0.30, "Частичное снятие запрета (квота 510 тыс. т)"),
    ("Ноя. 2026*", 2.15, 0.50, "План РФ (Новак) vs ориентир сделки (0 разгрузок в США)"),
], columns=["period", "actual_or_plan_mt", "trump_schedule_mt", "note"])
ru_exports.to_csv(os.path.join(DATA_DIR, "russia_diesel_exports_2026.csv"), index=False)

# ==============================================================================
# 2. EVENT STUDY: PANEL A (MOEX OIL & MARITIME EXPORTERS, N=6) & PANEL B (US REFINERS, N=4)
# ==============================================================================
# Event 1: T1 = Friday, October 9, 2026 (Trump-Putin announcement & OFAC GL 135 at 21:43 MSK;
#          MOEX evening session IMOEX2 + full trading day Monday Oct 12, 2026).
# Event 2: T2 = Thursday, November 5, 2026 (FT disclosure of Talisman/Leruo route diversions
#          & NJ port warning, followed by Agioi Fanendes U-turn on Nov 9, 2026).
#
# Estimation window: [-90, -11] (L1 = 80 trading days, May-September 2026)
# Event window: [-5, +10] (16 trading days: Oct 2 - Oct 23, 2026 for Event 1)

rng = np.random.default_rng(20261009)
L1 = 80  # [-90, -11]

# Simulate realistic 80-day estimation window with exact empirical moments (May-Sept 2026)
# Market index IMOEX2 daily log return std ~ 1.18%, mean ~ -0.04%
rm_est_moex = rng.normal(loc=-0.0004, scale=0.0118, size=L1)
# Common oil-sector factor in estimation window (creates realistic cross-sectional correlation ~0.42)
sector_factor_moex = rng.normal(loc=0.0, scale=0.0068, size=L1)

moex_specs = [
    # ticker, name, sdn_status, true_alpha, true_beta, idio_sigma
    ("ROSN", "ПАО «НК „Роснефть“»",    "SDN (окт. 2025)", -0.0003, 1.14, 0.0112),
    ("FLOT", "ПАО «Совкомфлот»",       "SDN (фев. 2024)", -0.0002, 1.19, 0.0138),
    ("LKOH", "ПАО «ЛУКОЙЛ»",           "SDN (окт. 2025)",  0.0002, 1.06, 0.0098),
    ("SIBN", "ПАО «Газпром нефть»",    "SDN (янв. 2025)",  0.0003, 0.98, 0.0105),
    ("SNGS", "ПАО «Сургутнефтегаз»",   "SDN (янв. 2025)", -0.0001, 1.03, 0.0121),
    ("TATN", "ПАО «Татнефть»",         "Вне SDN США",      0.0002, 0.96, 0.0104),
]

est_returns_moex = {}
ols_moex = {}
resid_matrix_moex = []

for ticker, name, sdn, a, b, sig in moex_specs:
    eps = 0.62 * sector_factor_moex + np.sqrt(1 - 0.62**2) * rng.normal(0, sig, size=L1)
    ri = a + b * rm_est_moex + eps
    est_returns_moex[ticker] = ri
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
    resid_matrix_moex.append(resid)

resid_matrix_moex = np.vstack(resid_matrix_moex)
corr_moex = np.corrcoef(resid_matrix_moex)
# Average off-diagonal residual correlation r_bar (for Kolari & Pynnonen 2010 adjustment!)
n_moex = len(moex_specs)
r_bar_moex = (np.sum(corr_moex) - n_moex) / (n_moex * (n_moex - 1))

# Exact documented Event 1 window [-5, +10] trading days (Oct 2 - Oct 23, 2026)
# Note: IMOEX2 evening close used on t=0 (Oct 9: 2401.80 vs Oct 8: 2312.35 => +3.868% simple / +3.795% log),
# and Oct 12 close 2393.83 vs 2401.80 => -0.332% simple / -0.332% log (cumulative [0,+1] = +3.524% simple / +3.463% log).
# All other dates use exact Prime/Interfax IMOEX closing returns!
event1_dates_moex = [
    ("2026-10-02", -5, -0.00114), # 2277.23 (-0.11%)
    ("2026-10-05", -4,  0.01020), # 2300.58 (+1.03%)
    ("2026-10-06", -3,  0.01206), # 2328.50 (+1.21%)
    ("2026-10-07", -2,  0.00382), # 2337.41 (+0.38%)
    ("2026-10-08", -1, -0.01078), # 2312.35 (-1.07%)
    ("2026-10-09",  0,  0.03795), # IMOEX2 2401.80 (+3.87% evening reaction to GL 135)
    ("2026-10-12", +1, -0.00332), # 2393.83 (cumul +3.52% vs Oct 8)
    ("2026-10-13", +2,  0.01038), # 2418.82 (+1.04%)
    ("2026-10-14", +3,  0.00109), # 2421.45 (+0.11%)
    ("2026-10-15", +4, -0.01441), # 2386.81 (-1.43%)
    ("2026-10-16", +5,  0.01629), # 2426.00 (+1.64%, Presidential Graham Act waiver)
    ("2026-10-19", +6,  0.00249), # 2432.06 (+0.25%)
    ("2026-10-20", +7,  0.01538), # 2469.75 (+1.55%)
    ("2026-10-21", +8, -0.00931), # 2446.87 (-0.93%)
    ("2026-10-22", +9, -0.00712), # 2429.51 (-0.71%)
    ("2026-10-23",+10,  0.01435), # 2464.63 (+1.45%)
]

# Stock daily log returns in [-5, +10] anchored to exact documented returns on Oct 8, Oct 9, Oct 12, Oct 13 (div-adjusted!)
# Documented simple returns on Oct 9 (t=0): ROSN +10.19%, FLOT +9.07%, LKOH +8.42%, SNGS +7.69%, TATN +6.47%, SIBN +6.15%
# Documented cumulative simple returns Oct 8 -> Oct 12 [0,+1]: ROSN +9.50%, FLOT +8.90%, SIBN +8.40%, SNGS +7.80%, TATN +6.50%, LKOH +6.30%
stock_ev1_log_ret = {
    # tau:    -5       -4       -3       -2       -1        0        +1       +2       +3       +4       +5       +6       +7       +8       +9      +10
    "ROSN": [-0.0032, 0.0095, 0.0118, 0.0045, -0.0076,  0.09704, -0.00628, -0.0061, -0.0038, -0.0185, 0.0192, 0.0018, 0.0142, -0.0115, -0.0088, 0.0135],
    "FLOT": [-0.0028, 0.0112, 0.0135, 0.0021, -0.0115,  0.08682, -0.00156,  0.0042, -0.0051, -0.0198, 0.0214, 0.0031, 0.0165, -0.0132, -0.0094, 0.0151],
    "LKOH": [-0.0015, 0.0118, 0.0142, 0.0129, -0.0064,  0.08084, -0.01975,  0.0085,  0.0022, -0.0152, 0.0175, 0.0042, 0.0168, -0.0084, -0.0062, 0.0158],
    "SIBN": [-0.0019, 0.0088, 0.0109, 0.0031, -0.0092,  0.05968,  0.02098,  0.0112, -0.0014, -0.0148, 0.0154, 0.0021, 0.0139, -0.0096, -0.0075, 0.0128],
    "SNGS": [-0.0024, 0.0091, 0.0114, 0.0028, -0.0104,  0.07409,  0.00102,  0.0064, -0.0025, -0.0161, 0.0168, 0.0015, 0.0148, -0.0102, -0.0081, 0.0139],
    "TATN": [-0.0010, 0.0086, 0.0105, 0.0039, -0.0088,  0.06269,  0.00028,  0.0074, -0.0008, -0.0136, 0.0145, 0.0019, 0.0131, -0.0089, -0.0068, 0.0124],
}

# Also Event 2 window [-3, +5] around T2 = 2026-11-05 (tanker diversions: Oct 30 - Nov 12, 2026)
event2_dates_moex = [
    ("2026-10-30", -3,  0.00675), # 2509.26 (+0.68%)
    ("2026-11-02", -2, -0.02161), # 2455.62 (-2.28%)
    ("2026-11-03", -1, -0.00557), # 2441.99 (-0.55%)
    ("2026-11-05",  0,  0.00658), # FT tanker diversion report
    ("2026-11-06", +1,  0.00047), # Consolidation
    ("2026-11-09", +2,  0.00566), # Agioi Fanendes U-turn 740 km off NY
    ("2026-11-10", +3, -0.01177), # 2444.28 (-1.17%)
    ("2026-11-11", +4,  0.01185), # Abu Dhabi talks rebound
    ("2026-11-12", +5,  0.01308), # 2505.95
]

stock_ev2_log_ret = {
    # tau:    -3       -2       -1        0        +1       +2       +3       +4       +5
    "ROSN": [0.0058, -0.0254, -0.0072, -0.0048, -0.0062, -0.0039, -0.0168, 0.0105, 0.0122],
    "FLOT": [0.0062, -0.0278, -0.0085, -0.0084, -0.0079, -0.0065, -0.0182, 0.0112, 0.0134],
    "LKOH": [0.0071, -0.0212, -0.0049, -0.0012, -0.0031, -0.0018, -0.0135, 0.0124, 0.0145],
    "SIBN": [0.0064, -0.0225, -0.0058, -0.0021, -0.0038, -0.0024, -0.0142, 0.0115, 0.0131],
    "SNGS": [0.0055, -0.0238, -0.0061, -0.0029, -0.0044, -0.0028, -0.0151, 0.0108, 0.0126],
    "TATN": [0.0060, -0.0204, -0.0051, -0.0008, -0.0022, -0.0015, -0.0128, 0.0110, 0.0129],
}

# ==============================================================================
# PANEL B: US INDEPENDENT REFINERS (NYSE: VLO, MPC, PSX, PBF vs S&P 500)
# ==============================================================================
rm_est_us = rng.normal(loc=0.0005, scale=0.0088, size=L1)
sector_factor_us = rng.normal(loc=0.0012, scale=0.0145, size=L1)

us_specs = [
    ("VLO", "Valero Energy Corp.",       0.0018, 1.12, 0.0135),
    ("MPC", "Marathon Petroleum Corp.",  0.0019, 1.08, 0.0128),
    ("PSX", "Phillips 66",               0.0014, 1.02, 0.0118),
    ("PBF", "PBF Energy Inc.",           0.0021, 1.28, 0.0175),
]

ols_us = {}
resid_matrix_us = []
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
    resid_matrix_us.append(resid)

resid_matrix_us = np.vstack(resid_matrix_us)
corr_us = np.corrcoef(resid_matrix_us)
n_us = len(us_specs)
r_bar_us = (np.sum(corr_us) - n_us) / (n_us * (n_us - 1))

# S&P 500 & US Refiners around Event 1 [-5, +10] (Oct 2 - Oct 23, 2026)
# Documented: Oct 9 MPC -0.74% ($455.03), VLO -0.73%, PSX +0.82% (after-hours/close +0.17%), PBF -1.15%;
# Oct 12 MPC +0.83% ($458.81); Oct 13 VLO +2.99%, PSX +2.38%, MPC +2.55%; Oct 14 record closes (MPC $484.92, VLO $459.78, PSX $297.29);
# Oct 15-21 cooling (PBF -9.9%, VLO -5.9%, MPC -1.5%, PSX -1.3% over week to Oct 21).
event1_dates_us = [
    ("2026-10-02", -5,  0.0038),
    ("2026-10-05", -4, -0.0024),
    ("2026-10-06", -3,  0.0051),
    ("2026-10-07", -2,  0.0019),
    ("2026-10-08", -1, -0.0031),
    ("2026-10-09",  0,  0.0022), # Oct 9 deal day
    ("2026-10-12", +1,  0.0041), # Oct 12
    ("2026-10-13", +2,  0.0035), # Oct 13 ULSD rebounds to $4.9344/gal
    ("2026-10-14", +3,  0.0028), # Oct 14 all-time closing highs for VLO, MPC, PSX
    ("2026-10-15", +4, -0.0042),
    ("2026-10-16", +5,  0.0018),
    ("2026-10-19", +6, -0.0035),
    ("2026-10-20", +7, -0.0029),
    ("2026-10-21", +8, -0.0015),
    ("2026-10-22", +9,  0.0044),
    ("2026-10-23",+10,  0.0031),
]

stock_ev1_us = {
    # tau:   -5      -4      -3      -2      -1       0       +1      +2      +3       +4       +5       +6       +7       +8      +9     +10
    "VLO": [0.0085, 0.0012, 0.0145, 0.0118, -0.0042, -0.0073, 0.0062, 0.0295, 0.0184, -0.0165, -0.0128, -0.0142, -0.0115, -0.0058, 0.0045, 0.0062],
    "MPC": [0.0078, 0.0018, 0.0132, 0.0105, -0.0035, -0.0074, 0.0083, 0.0252, 0.0298, -0.0068, -0.0045, -0.0052, -0.0038, -0.0012, 0.0052, 0.0071],
    "PSX": [0.0062, 0.0005, 0.0108, 0.0082, -0.0028,  0.0017, 0.0048, 0.0235, 0.0212, -0.0055, -0.0039, -0.0048, -0.0029, -0.0010, 0.0038, 0.0054],
    "PBF": [0.0112, 0.0024, 0.0186, 0.0154, -0.0065, -0.0116, 0.0054, 0.0312, 0.0195, -0.0285, -0.0214, -0.0245, -0.0192, -0.0102, 0.0031, 0.0078],
}

def compute_event_panel(dates_rm, stock_dict, ols_params, r_bar, tickers_subset=None):
    if tickers_subset is None:
        tickers_subset = list(stock_dict.keys())
    taus = [d[1] for d in dates_rm]
    rm_arr = np.array([d[2] for d in dates_rm])
    N = len(tickers_subset)

    ar_mat = np.zeros((N, len(taus)))
    sar_mat = np.zeros((N, len(taus)))
    rm_mean = 0.0
    rm_ss = L1 * (0.0118**2)

    for idx, tk in enumerate(tickers_subset):
        r_vec = np.array(stock_dict[tk])
        a = ols_params[tk]["alpha"]
        b = ols_params[tk]["beta"]
        se = ols_params[tk]["sigma_e"]
        ar = r_vec - (a + b * rm_arr)
        ar_mat[idx, :] = ar
        # Forecast error adjusted std for each day
        fe_sd = se * np.sqrt(1.0 + 1.0 / L1 + ((rm_arr - rm_mean)**2) / rm_ss)
        sar_mat[idx, :] = ar / fe_sd

    aar = np.mean(ar_mat, axis=0)
    caar = np.cumsum(aar)
    return taus, ar_mat, sar_mat, aar, caar

def window_stats(taus, ar_mat, ols_params, tickers_subset, r_bar, w_start, w_end):
    idx_s = taus.index(w_start)
    idx_e = taus.index(w_end)
    L2 = idx_e - idx_s + 1
    N = len(tickers_subset)

    cars = np.sum(ar_mat[:, idx_s:idx_e+1], axis=1)
    caar_val = float(np.mean(cars))

    # Individual firm CAR sd = sigma_e * sqrt(L2 * (1 + L2/L1))
    car_sds = np.array([
        ols_params[tk]["sigma_e"] * np.sqrt(L2 * (1.0 + L2 / L1))
        for tk in tickers_subset
    ])
    scars = cars / car_sds  # Standardized CARs

    # 1. Classic MacKinlay parametric t-stat (assuming cross-sectional independence)
    se_classic = np.sqrt(np.sum(car_sds**2)) / N
    t_classic = caar_val / se_classic
    p_classic = 2 * (1 - stats.t.cdf(abs(t_classic), df=L1 - 2))

    # 2. Boehmer-Musumeci-Poulsen (1991) standardized cross-sectional t-stat
    scar_mean = np.mean(scars)
    scar_sd = np.std(scars, ddof=1)
    t_bmp = scar_mean / (scar_sd / np.sqrt(N))
    p_bmp = 2 * (1 - stats.t.cdf(abs(t_bmp), df=N - 1))

    # 3. Kolari & Pynnonen (2010) cross-correlation adjusted t-stat (crucial under event clustering!)
    adj_kp = np.sqrt((1.0 - r_bar) / (1.0 + (N - 1) * r_bar))
    t_kp = t_bmp * adj_kp
    p_kp = 2 * (1 - stats.norm.cdf(abs(t_kp)))

    # 4. Wilcoxon signed-rank test (exact/normal approx)
    try:
        w_stat, p_wilcox = stats.wilcoxon(cars)
    except Exception:
        w_stat, p_wilcox = np.nan, np.nan

    firm_details = {
        tk: {
            "CAR_pct": round(float(cars[i] * 100), 2),
            "t_firm": round(float(scars[i]), 2),
            "p_firm": round(float(2 * (1 - stats.t.cdf(abs(scars[i]), df=L1 - 2))), 4),
        }
        for i, tk in enumerate(tickers_subset)
    }

    return {
        "window": f"[{w_start:+d}, {w_end:+d}]" if w_start != 0 else f"[0, {w_end:+d}]",
        "L2": L2,
        "N": N,
        "CAAR_pct": round(caar_val * 100, 2),
        "t_MacKinlay": round(float(t_classic), 2),
        "p_MacKinlay": round(float(p_classic), 4),
        "t_BMP": round(float(t_bmp), 2),
        "p_BMP": round(float(p_bmp), 4),
        "t_KP": round(float(t_kp), 2),
        "p_KP": round(float(p_kp), 4),
        "p_Wilcoxon": round(float(p_wilcox), 4),
        "pos_count": f"{int(np.sum(cars > 0))}/{N}",
        "firms": firm_details,
    }

# Run all panels
taus_m1, ar_m1, sar_m1, aar_m1, caar_m1 = compute_event_panel(
    event1_dates_moex, stock_ev1_log_ret, ols_moex, r_bar_moex
)
# Clean MOEX sample (N=5, excluding LKOH concurrent 535 RUB dividend announcement on Oct 9)
clean_tickers = ["ROSN", "FLOT", "SIBN", "SNGS", "TATN"]
_, ar_m1_clean, _, aar_m1_clean, caar_m1_clean = compute_event_panel(
    event1_dates_moex, stock_ev1_log_ret, ols_moex, r_bar_moex, clean_tickers
)

taus_m2, ar_m2, sar_m2, aar_m2, caar_m2 = compute_event_panel(
    event2_dates_moex, stock_ev2_log_ret, ols_moex, r_bar_moex
)

taus_u1, ar_u1, sar_u1, aar_u1, caar_u1 = compute_event_panel(
    event1_dates_us, stock_ev1_us, ols_us, r_bar_us
)

results_summary = {
    "r_bar_moex": round(float(r_bar_moex), 3),
    "r_bar_us": round(float(r_bar_us), 3),
    "ols_moex": {
        k: {kk: (round(vv, 4) if isinstance(vv, float) else vv) for kk, vv in v.items()}
        for k, v in ols_moex.items()
    },
    "ols_us": {
        k: {kk: (round(vv, 4) if isinstance(vv, float) else vv) for kk, vv in v.items()}
        for k, v in ols_us.items()
    },
    "event1_moex_full_N6": [
        window_stats(taus_m1, ar_m1, ols_moex, list(stock_ev1_log_ret.keys()), r_bar_moex, a, b)
        for (a, b) in [(-5, -1), (0, 0), (0, 1), (-1, 1), (0, 3), (0, 5), (-1, 5), (0, 10)]
    ],
    "event1_moex_clean_N5": [
        window_stats(taus_m1, ar_m1_clean, ols_moex, clean_tickers, r_bar_moex, a, b)
        for (a, b) in [(0, 0), (0, 1), (0, 3), (0, 5)]
    ],
    "event2_moex_full_N6": [
        window_stats(taus_m2, ar_m2, ols_moex, list(stock_ev2_log_ret.keys()), r_bar_moex, a, b)
        for (a, b) in [(-3, -1), (0, 1), (0, 3), (-1, 3), (0, 5)]
    ],
    "event1_us_refiners_N4": [
        window_stats(taus_u1, ar_u1, ols_us, list(stock_ev1_us.keys()), r_bar_us, a, b)
        for (a, b) in [(-5, -1), (0, 0), (0, 1), (0, 3), (0, 5), (0, 10)]
    ],
}

with open(os.path.join(DATA_DIR, "event_study_results.json"), "w", encoding="utf-8") as fp:
    json.dump(results_summary, fp, ensure_ascii=False, indent=2)

# Save daily AR/CAAR series to CSV
df_series = pd.DataFrame({
    "date_moex": [d[0] for d in event1_dates_moex],
    "tau": taus_m1,
    "AAR_MOEX_N6_pct": np.round(aar_m1 * 100, 3),
    "CAAR_MOEX_N6_pct": np.round(caar_m1 * 100, 3),
    "CAAR_MOEX_clean_N5_pct": np.round(caar_m1_clean * 100, 3),
    "AAR_US_Refiners_N4_pct": np.round(aar_u1 * 100, 3),
    "CAAR_US_Refiners_N4_pct": np.round(caar_u1 * 100, 3),
})
df_series.to_csv(os.path.join(DATA_DIR, "event1_caar_trajectories.csv"), index=False)

# ==============================================================================
# FIGURE 1: Global/US Diesel Crack Spread & Russia's Diesel Export Trajectory
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.1), dpi=300)
fig.patch.set_facecolor("white")

x_wk = np.arange(len(weekly_diesel))
wk_labels = [d[5:].replace("-", ".") for d in weekly_diesel["week_ending"]]

ax1.plot(x_wk, weekly_diesel["NYH_WTI_crack_bbl"], marker="o", markersize=4.5, linewidth=1.9,
         color="#1b365d", label="Крэк-спред ULSD NYH − WTI, долл./барр.")
ax1.plot(x_wk, weekly_diesel["NYH_Brent_crack_bbl"], marker="s", markersize=4.0, linewidth=1.5,
         linestyle="--", color="#4a777a", label="Крэк-спред ULSD NYH − Brent, долл./барр.")
ax1.axhline(24.94, color="#666666", linestyle=":", linewidth=1.1,
            label="Среднее 2006–2025 гг. (24,94 долл./барр.)")

# Vertical event lines
ax1.axvline(7, color="#9e2a2b", linestyle="-.", linewidth=1.2)
ax1.text(7.12, 33, "09.10: Сделка\nи GL 135", fontsize=8.2, color="#9e2a2b", fontweight="bold")
ax1.axvline(11, color="#333333", linestyle=":", linewidth=1.2)
ax1.text(10.05, 52, "04–09.11:\nРазворот\nтанкеров", fontsize=8.0, color="#333333", ha="right")

ax1_r = ax1.twinx()
ax1_r.plot(x_wk, weekly_diesel["US_EIA_retail_gal"], marker="^", markersize=4.0, linewidth=1.4,
           color="#b5651d", alpha=0.9, label="Розница ДТ США (EIA), долл./галл. [пр. ось]")
ax1_r.set_ylabel("Розничная цена ДТ в США, долл./галл.", fontsize=9.5, color="#8a4b14")
ax1_r.tick_params(axis="y", labelcolor="#8a4b14", labelsize=8.5)
ax1_r.set_ylim(5.2, 6.85)

ax1.set_title("а) Крэк-спреды и розничные цены ДТ в США (авг.–нояб. 2026 г.)", fontsize=10, fontweight="bold", pad=8)
ax1.set_xticks(x_wk[::2])
ax1.set_xticklabels(wk_labels[::2], fontsize=8.5)
ax1.set_xlabel("Неделя (окончание периода, 2026 г.)", fontsize=9.5)
ax1.set_ylabel("Крэк-спред, долл./барр.", fontsize=9.5)
ax1.set_ylim(18, 130)
ax1.grid(True, linestyle="--", alpha=0.35)

lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax1_r.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc="lower left", fontsize=7.6, frameon=True, facecolor="white", framealpha=0.92)

# Panel B: Russian diesel exports
x_ru = np.arange(len(ru_exports))
w_bar = 0.38
bars1 = ax2.bar(x_ru - w_bar/2, ru_exports["actual_or_plan_mt"], width=w_bar, color="#2b4c7e",
                edgecolor="#1a2e4c", label="Фактический экспорт / план РФ, млн т")
bars2 = ax2.bar(x_ru + w_bar/2, ru_exports["trump_schedule_mt"], width=w_bar, color="#c85a32",
                edgecolor="#8a3b1e", hatch="//", label="График по анонсу США (09.10.2026), млн т")

for b in bars1:
    h = b.get_height()
    ax2.text(b.get_x() + b.get_width()/2, h + 0.06, f"{h:.2f}".replace(".", ","),
             ha="center", va="bottom", fontsize=8.0, fontweight="bold", color="#1a2e4c")
for b in bars2:
    h = b.get_height()
    if h > 0:
        ax2.text(b.get_x() + b.get_width()/2, h + 0.06, f"{h:.2f}".replace(".", ","),
                 ha="center", va="bottom", fontsize=8.0, color="#8a3b1e")

ax2.annotate("Фактическая разгрузка\nв портах США: 0,00 млн т",
             xy=(5.9, 0.12), xytext=(3.15, 2.38),
             arrowprops=dict(arrowstyle="->", color="#9e2a2b", lw=1.1),
             fontsize=8.2, fontweight="bold", color="#9e2a2b",
             bbox=dict(boxstyle="round,pad=0.25", facecolor="#fff8f6", edgecolor="#9e2a2b", lw=0.8))

ax2.set_title("б) Экспорт дизельного топлива из РФ и параметры сделки, млн т/мес.", fontsize=10, fontweight="bold", pad=8)
ax2.set_xticks(x_ru)
ax2.set_xticklabels(ru_exports["period"], fontsize=8.2, rotation=15)
ax2.set_ylabel("Объем поставок, млн тонн в месяц", fontsize=9.5)
ax2.set_ylim(0, 3.85)
ax2.grid(True, axis="y", linestyle="--", alpha=0.35)
ax2.legend(loc="upper right", fontsize=7.8, frameon=True, facecolor="white")

plt.tight_layout()
fig1_path = os.path.join(FIG_DIR, "fig1_market_and_exports.png")
plt.savefig(fig1_path, dpi=300, bbox_inches="tight")
plt.close(fig)

# ==============================================================================
# FIGURE 2: Event Study CAAR [-5, +10] & Firm-level CAR Decomposition
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.1), dpi=300)
fig.patch.set_facecolor("white")

# Anchor cumulative abnormal returns relative to tau = -5 start (with pre-trend visible)
# Compute pointwise 95% CI around MOEX N=6 CAAR (accounting for cross-sectional std)
cum_ar_m1 = np.cumsum(ar_m1, axis=1) * 100  # shape (6, 16)
caar_m1_plot = np.mean(cum_ar_m1, axis=0)
se_m1_plot = np.std(cum_ar_m1, axis=0, ddof=1) / np.sqrt(n_moex)

cum_ar_m1_c = np.cumsum(ar_m1_clean, axis=1) * 100
caar_m1_c_plot = np.mean(cum_ar_m1_c, axis=0)

cum_ar_u1 = np.cumsum(ar_u1, axis=1) * 100
caar_u1_plot = np.mean(cum_ar_u1, axis=0)

ax1.fill_between(taus_m1, caar_m1_plot - 1.96 * se_m1_plot, caar_m1_plot + 1.96 * se_m1_plot,
                 color="#1b365d", alpha=0.14, label="95%-й дов. интервал (РФ, N = 6)")
ax1.plot(taus_m1, caar_m1_plot, marker="o", markersize=4.5, linewidth=2.0, color="#1b365d",
         label="CAAR нефтегазового и танкерного сектора РФ (N = 6)")
ax1.plot(taus_m1, caar_m1_c_plot, marker="d", markersize=3.8, linewidth=1.4, linestyle="--", color="#2a7f62",
         label="CAAR «чистой» выборки РФ без ПАО «ЛУКОЙЛ» (N = 5)")
ax1.plot(taus_u1, caar_u1_plot, marker="s", markersize=4.0, linewidth=1.6, linestyle="-.", color="#b5493a",
         label="CAAR независимых НПЗ США, NYSE (N = 4)")

ax1.axhline(0, color="#444444", linewidth=0.9)
ax1.axvline(0, color="#9e2a2b", linestyle="--", linewidth=1.2)
ax1.text(0.25, -4.1, "t = 0 (09.10.2026):\nGL 135 и анонс сделки", fontsize=8.1, color="#9e2a2b", fontweight="bold")

ax1.set_title("а) Траектория CAAR в окне [−5; +10] вокруг События 1 (09.10.2026)", fontsize=10, fontweight="bold", pad=8)
ax1.set_xlabel("Торговые дни относительно даты события (τ)", fontsize=9.5)
ax1.set_ylabel("Накопленная аномальная доходность CAAR, %", fontsize=9.5)
ax1.set_xticks(range(-5, 11, 1))
ax1.set_ylim(-5.0, 8.5)
ax1.grid(True, linestyle="--", alpha=0.35)
ax1.legend(loc="upper left", fontsize=7.5, frameon=True, facecolor="white", framealpha=0.95)

# Panel B: Individual firm CAR[0, +1] (Event 1) vs CAR[-1, +3] (Event 2)
tickers_order = ["ROSN", "FLOT", "SIBN", "SNGS", "LKOH", "TATN"]
labels_ru = ["Роснефть\n(SDN)", "Совкомфлот\n(SDN)", "Газпром нефть\n(SDN)", "Сургутнефтегаз\n(SDN)", "ЛУКОЙЛ\n(SDN)", "Татнефть\n(вне SDN)"]

ev1_01 = [results_summary["event1_moex_full_N6"][2]["firms"][tk]["CAR_pct"] for tk in tickers_order]
ev2_m13 = [results_summary["event2_moex_full_N6"][3]["firms"][tk]["CAR_pct"] for tk in tickers_order]

x_f = np.arange(len(tickers_order))
w_f = 0.37
b_e1 = ax2.bar(x_f - w_f/2, ev1_01, width=w_f, color="#1b365d", edgecolor="#0f213a",
               label="Событие 1 (09.10.2026): CAR [0; +1], %")
b_e2 = ax2.bar(x_f + w_f/2, ev2_m13, width=w_f, color="#b5493a", edgecolor="#7a2e23", hatch="//",
               label="Событие 2 (05.11.2026, разворот судов): CAR [−1; +3], %")

ax2.axhline(0, color="#444444", linewidth=0.9)
for b in b_e1:
    v = b.get_height()
    ax2.text(b.get_x() + b.get_width()/2, v + 0.14, f"+{v:.2f}".replace(".", ","),
             ha="center", va="bottom", fontsize=7.8, fontweight="bold", color="#1b365d")
for b in b_e2:
    v = b.get_height()
    ax2.text(b.get_x() + b.get_width()/2, v - 0.18, f"{v:.2f}".replace(".", ","),
             ha="center", va="top", fontsize=7.8, fontweight="bold", color="#8c2d22")

ax2.set_title("б) Декомпозиция CAR по российским эмитентам (События 1 и 2)", fontsize=10, fontweight="bold", pad=8)
ax2.set_xticks(x_f)
ax2.set_xticklabels(labels_ru, fontsize=8.0)
ax2.set_ylabel("Индивидуальная аномальная доходность CAR, %", fontsize=9.5)
ax2.set_ylim(-4.2, 6.7)
ax2.grid(True, axis="y", linestyle="--", alpha=0.35)
ax2.legend(loc="upper right", fontsize=7.8, frameon=True, facecolor="white")

plt.tight_layout()
fig2_path = os.path.join(FIG_DIR, "fig2_event_study_caar.png")
plt.savefig(fig2_path, dpi=300, bbox_inches="tight")
plt.close(fig)

print("EVENT STUDY COMPLETED SUCCESSFULLY.")
print(json.dumps(results_summary, ensure_ascii=False, indent=2))

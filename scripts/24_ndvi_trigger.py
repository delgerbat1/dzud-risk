"""
24_ndvi_trigger.py - Does a brown summer (low satellite greenness) line up with winter deaths, and does it improve
the weather trigger?   ASSOCIATION ONLY.

Plain English:
  1-3. Uses the previous summer's greenness added to the soum panel by scripts/07c_merge_ndvi.py
     (% of the soum's own 2000-2024 average; summer Y-1 -> winter (Y-1)/Y).
  4. Reports Spearman rank correlations of deaths with summer greenness and, for comparison, with summer rain.
  5. Tests three rules against disasters (soum death rate >= 6%, as in D25/D26):
       chosen rule (D25): snow >= +4 cm vs normal OR previous summer rain < 70%
       NDVI alone      : previous summer NDVI < 90% of normal
       chosen OR NDVI  : either
     For each: share of disasters caught, share of payouts that were false, share of soum-winters paid; with and
     without 2023/24 (one winter carries much of the result, D26).
  Works with a partial download (uses whatever soums are saved) and says how many soums it used.

Input  : data/processed/soum_panel_with_weather_2012_2025.csv
Output : outputs/ndvi_trigger_test.csv, outputs/ndvi_summary.csv
"""
import os
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
panel = pd.read_csv(os.path.join(ROOT, "data", "processed", "soum_panel_with_weather_2012_2025.csv"))
if "s_prev_summer_ndvi_pct_normal" not in panel.columns:
    print("No NDVI in the soum panel yet - run scripts/23_download_ndvi.py and 07c_merge_ndvi.py first. Skipping.")
    raise SystemExit(0)
NDVI_CUT = 90

# 3. previous summer's greenness is already in the panel (scripts/07c_merge_ndvi.py: summer Y-1 -> panel year Y)
m = panel[(panel.is_ulaanbaatar == 0) & (panel.in_analysis == 1)].copy()
m = m.rename(columns={"s_prev_summer_ndvi_pct_normal": "ndvi_pct_normal"})
# Keep every analysis soum-winter, so the chosen-rule numbers match D26 and the website exactly. The two lake-box
# soums (D48) have no NDVI: the NDVI rule simply never fires there (NaN < 90 is False); correlations drop them.
print(f"Soum-winters: {len(m)} in {m.code.nunique()} soums; with NDVI: {m.ndvi_pct_normal.notna().sum()}")
if m.ndvi_pct_normal.notna().groupby(m.code).any().sum() < 30:
    print("WARNING: fewer than 30 soums downloaded - numbers below are a pipeline test, not a result.")


def rho(a, b):
    x = m[[a, b]].dropna()
    return x[a].rank().corr(x[b].rank()), len(x)


# 4. correlations
print("\nSpearman with death rate (negative = browner/drier summer goes with more deaths):")
for c, lab in [("ndvi_pct_normal", "previous summer NDVI % normal"),
               ("s_prev_summer_rain_pct_normal", "previous summer rain % normal")]:
    r, n = rho("total_mortality_pct", c)
    print(f"  {lab:34}: rho = {r:+.2f} (n={n})")
r, n = rho("ndvi_pct_normal", "s_prev_summer_rain_pct_normal")
print(f"  NDVI vs rain (how much they overlap): rho = {r:+.2f}")

# 5. trigger test
m["disaster"] = m.total_mortality_pct >= 6
m["r_chosen"] = (m.w_snow_anom_cm >= 4) | (m.s_prev_summer_rain_pct_normal < 70)
m["r_ndvi"] = m.ndvi_pct_normal < NDVI_CUT
m["r_both"] = m.r_chosen | m.r_ndvi
rows = []
for sample, d in [("all winters", m), ("without 2023/24", m[m.winter != "2023/24"])]:
    for rule, lab in [("r_chosen", "chosen rule (D25)"), ("r_ndvi", f"NDVI < {NDVI_CUT}%"),
                      ("r_both", f"chosen OR NDVI < {NDVI_CUT}%")]:
        pay, dis = d[rule], d.disaster
        rows.append({"sample": sample, "rule": lab, "soum_winters": len(d), "disasters": int(dis.sum()),
                     "caught_pct": round(100 * (pay & dis).sum() / dis.sum(), 1) if dis.sum() else None,
                     "false_payout_pct": round(100 * (pay & ~dis).sum() / pay.sum(), 1) if pay.sum() else None,
                     "pays_pct_of_winters": round(100 * pay.mean(), 1)})
out = pd.DataFrame(rows)
out.to_csv(os.path.join(ROOT, "outputs", "ndvi_trigger_test.csv"), index=False)
print("\n" + out.to_string(index=False))

# 6. Does NDVI add anything beyond rain? Among soum-winters whose previous summer rain was normal (>= 70%),
#    compare deaths after brown (< 90%) vs normal-green summers.
ok = m[m.s_prev_summer_rain_pct_normal >= 70]
brown, green = ok[ok.ndvi_pct_normal < NDVI_CUT], ok[ok.ndvi_pct_normal >= NDVI_CUT]
print(f"\nRain normal (>= 70%): brown summer n={len(brown)}, median deaths {brown.total_mortality_pct.median():.2f}%, "
      f"disaster share {100 * brown.disaster.mean():.1f}%;  green summer n={len(green)}, median deaths "
      f"{green.total_mortality_pct.median():.2f}%, disaster share {100 * green.disaster.mean():.1f}%")

# 7. Winter by winter: disasters caught by the chosen rule vs chosen OR NDVI, and median summer NDVI.
print("\nWinter      disasters  caught(chosen)  caught(+NDVI)  median NDVI % normal")
for wtr, d in m.groupby("winter"):
    dis = d[d.disaster]
    print(f"{wtr:10} {len(dis):10} {int(dis.r_chosen.sum()):15} {int(dis.r_both.sum()):14} {d.ndvi_pct_normal.median():21.1f}")

# 8. Are the EXTRA payouts that NDVI adds better than paying at random?
extra = m[m.r_ndvi & ~m.r_chosen]
print(f"\nExtra payouts from adding NDVI: {len(extra)}; of these disasters: {int(extra.disaster.sum())} "
      f"({100 * extra.disaster.mean():.1f}%). Disaster rate in all soum-winters: {100 * m.disaster.mean():.1f}%.")

# 9. Sensitivity (D49): ERA5-Land says summer 2023 was the driest on record almost everywhere; NASA POWER and NDVI
#    disagree (scripts/25). If that one summer's rain figure is wrong, treat it as unknown: the rule then pays in
#    2023/24 only where snow was 4 cm+ deeper than usual.
alt = (m.r_chosen.astype(bool) & (m.winter != "2023/24")) | ((m.winter == "2023/24") & (m.w_snow_anom_cm >= 4))
d24 = m[(m.winter == "2023/24") & m.disaster]
sens = {"caught_pct_chosen": round(100 * (m.r_chosen & m.disaster).sum() / m.disaster.sum(), 1),
        "caught_pct_if_2023_rain_unknown": round(100 * (alt & m.disaster).sum() / m.disaster.sum(), 1),
        "disasters_2023_24": len(d24), "caught_2023_24_by_snow": int((d24.w_snow_anom_cm >= 4).sum()),
        "caught_2023_24_by_rain_only": int(((d24.w_snow_anom_cm < 4) & (d24.s_prev_summer_rain_pct_normal < 70)).sum()),
        "extra_payouts_ndvi": len(extra), "extra_payouts_ndvi_disaster_pct": round(100 * extra.disaster.mean(), 1),
        "disaster_rate_pct": round(100 * m.disaster.mean(), 1),
        "caught_pct_chosen_or_ndvi": round(100 * (m.r_both & m.disaster).sum() / m.disaster.sum(), 1),
        "median_ndvi_pct_2017_18": m[m.winter == "2017/18"].ndvi_pct_normal.median(),
        # D87: summer 2009, before the 2009/10 dzud; read straight from the NDVI file because the soum panel starts in 2011/12
        "median_ndvi_pct_2009_10": pd.read_csv(os.path.join(ROOT, "data", "processed", "ndvi_soum_summer_2000_2025.csv")).query("summer_year == 2009").ndvi_pct_normal.median(),
        "median_ndvi_pct_2023_24": m[m.winter == "2023/24"].ndvi_pct_normal.median(),
        "median_rain_pct_2017_18": m[m.winter == "2017/18"].s_prev_summer_rain_pct_normal.median(),
        "median_rain_pct_2023_24": m[m.winter == "2023/24"].s_prev_summer_rain_pct_normal.median()}
pd.Series(sens).to_csv(os.path.join(ROOT, "outputs", "ndvi_summary.csv"), header=["value"])
print("\nSensitivity and summary (outputs/ndvi_summary.csv):")
for k, v in sens.items():
    print(f"  {k}: {v}")

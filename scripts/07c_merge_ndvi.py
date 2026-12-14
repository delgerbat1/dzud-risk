"""
07c_merge_ndvi.py - Add summer pasture greenness (MODIS NDVI) to the soum and aimag panels.

Plain English:
  1. Reads the NDVI images downloaded by script 23 (data/raw/ndvi/), and averages each soum's four
     mid-July to end-of-August images into one "summer greenness" value per soum and summer (needs at least 3 of 4).
  2. Expresses it as % of that soum's own 2000-2024 average (100 = normal, 85 = 15% browner than usual).
     Saves this as data/processed/ndvi_soum_summer_2000_2025.csv.
  3. Adds two columns to the soum panel for the summer BEFORE each winter (summer Y-1 -> panel year Y), the same
     timing as s_prev_summer_rain_* :
        s_prev_summer_ndvi              average NDVI (0-1, unitless)
        s_prev_summer_ndvi_pct_normal   as % of the soum's 2000-2024 average
  4. Adds the same two columns to the aimag panel: the simple average of the aimag's soums' NDVI, and % of the
     aimag's own 2000-2024 average. Blank before winter 2000/01 (MODIS starts in 2000).
  Water check: if more than half of a soum's images have over 10% no-data pixels, its sample box is mostly lake
  (Davst-Uvs on Uvs Lake and Khankh-Khuvsgul on Lake Khuvsgul in the 2026-12-12 download), so NDVI there measures
  water, not pasture. Those soums get blank NDVI (D48). Fix later: move their point to a land cell and re-download.
  Safe to re-run: it removes old NDVI columns before adding new ones. Skips quietly if NDVI is not downloaded.
  Method and limits: D45, D48, L24.
"""
import os
import sys
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw", "ndvi", "ndvi_soum_summer_2000_2025.csv")
OUT = os.path.join(ROOT, "data", "processed", "ndvi_soum_summer_2000_2025.csv")
SOUM = os.path.join(ROOT, "data", "processed", "soum_panel_with_weather_2012_2025.csv")
AIMAG = os.path.join(ROOT, "data", "processed", "aimag_panel_with_weather_1971_2025.csv")
COLS = ["s_prev_summer_ndvi", "s_prev_summer_ndvi_pct_normal"]

if not os.path.exists(RAW):
    print("No NDVI download yet (scripts/23_download_ndvi.py). Skipping.")
    sys.exit(0)

raw = pd.read_csv(RAW)
water = raw.assign(bad=raw.good_pixels < 0.9 * raw.total_pixels).groupby("nso_code").bad.mean()
water = sorted(water[water > 0.5].index)
print(f"Water check: {len(water)} soum(s) with a mostly-lake sample box, NDVI left blank: {water}")
raw = raw[~raw.nso_code.isin(water)]
s = (raw.dropna(subset=["ndvi_mean"]).groupby(["nso_code", "year"])
     .agg(ndvi_summer_mean=("ndvi_mean", "mean"), ndvi_images=("ndvi_mean", "size")).reset_index()
     .rename(columns={"year": "summer_year"}))
s = s[s.ndvi_images >= 3]
s["ndvi_normal_2000_2024"] = s.nso_code.map(s[s.summer_year.between(2000, 2024)].groupby("nso_code").ndvi_summer_mean.mean())
s["ndvi_pct_normal"] = 100 * s.ndvi_summer_mean / s.ndvi_normal_2000_2024
s.round({"ndvi_summer_mean": 4, "ndvi_normal_2000_2024": 4, "ndvi_pct_normal": 1}).to_csv(OUT, index=False)
print(f"Saved {os.path.relpath(OUT, ROOT)}: {len(s)} soum-summers, {s.nso_code.nunique()} soums, "
      f"summers {s.summer_year.min()}-{s.summer_year.max()}")

# The panels are read and written as TEXT so every existing column keeps its exact format (no "200" -> "200.0").
fmt = lambda v, nd: "" if pd.isna(v) else f"{v:.{nd}f}"


def add_cols(path, table, key):
    """table: DataFrame with columns code, year (int) and COLS; adds them to the panel file at `path`."""
    p = pd.read_csv(path, dtype=str, keep_default_na=False)
    p = p.drop(columns=[c for c in COLS if c in p.columns])
    t = table.assign(code=table.code.astype(int).astype(str), year=table.year.astype(int).astype(str))
    t[COLS[0]] = t[COLS[0]].map(lambda v: fmt(v, 4)); t[COLS[1]] = t[COLS[1]].map(lambda v: fmt(v, 1))
    p = p.merge(t[["code", "year"] + COLS], on=["code", "year"], how="left").fillna("")
    p.to_csv(path, index=False)
    return p


# soum panel: summer Y-1 -> panel year Y
p = add_cols(SOUM, s.assign(code=s.nso_code, year=s.summer_year + 1)
             .rename(columns={"ndvi_summer_mean": COLS[0], "ndvi_pct_normal": COLS[1]}), "soum")
miss = p[(p.is_ulaanbaatar == "0") & (p.in_analysis == "1") & (p[COLS[1]] == "")]
print(f"Soum panel: {(p[COLS[1]] != '').sum()} of {len(p)} rows have NDVI; analysis rows without NDVI: {len(miss)}"
      + (f" (soums {sorted(set(miss.code))})" if len(miss) else ""))

# aimag panel: simple mean of the aimag's soums
s["aimag"] = s.nso_code // 100
ag = s.groupby(["aimag", "summer_year"]).ndvi_summer_mean.mean().reset_index()
ag["normal"] = ag.aimag.map(ag[ag.summer_year.between(2000, 2024)].groupby("aimag").ndvi_summer_mean.mean())
ag[COLS[1]] = 100 * ag.ndvi_summer_mean / ag.normal
ag[COLS[0]] = ag.ndvi_summer_mean
a = add_cols(AIMAG, ag.assign(code=ag.aimag, year=ag.summer_year + 1), "aimag")
print(f"Aimag panel: {(a[COLS[1]] != '').sum()} of {len(a)} rows have NDVI (winters 2000/01 onward)")

"""
07d_quality_flags.py - Add data-quality flags to the soum and aimag panels.

Plain English:
  Adds the column s_prev_summer_rain_flag. It is empty, except for panel year 2024 (winter 2023/24, whose previous
  summer is 2023), where it says "era5land_too_dry_2023": 29 weather stations show ERA5-Land put summer 2023 about
  40 points too dry across the country (D56). The rain numbers themselves are left as ERA5-Land gives them.
  The panels are read and written as text, so every other cell stays exactly the same. Safe to re-run.
"""
import os
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COL = "s_prev_summer_rain_flag"
for f in ("soum_panel_with_weather_2012_2025.csv", "aimag_panel_with_weather_1971_2025.csv"):
    path = os.path.join(ROOT, "data", "processed", f)
    p = pd.read_csv(path, dtype=str, keep_default_na=False)
    p[COL] = ["era5land_too_dry_2023" if y == "2024" else "" for y in p["year"]]
    p.to_csv(path, index=False)
    print(f"{f}: flagged {(p[COL] != '').sum()} rows (panel year 2024)")

"""
07x_openmeteo_points_summary.py  -  CROSS-CHECK ONLY (superseded by 07_build_weather.py, D11)

Turns the daily Open-Meteo downloads (data/raw/openmeteo/<soum>.json) into
one row of winter weather numbers per soum per winter, then joins them to
the livestock panel.

Winter Y = 1 November of year Y-1 to 31 March of year Y (e.g. 2024 = Nov 2023 - Mar 2024).
Previous summer = 1 June to 31 August of year Y-1.

Columns made (see docs/codebook.csv):
  w_cold_days_m30        days with minimum temperature at or below -30 C (Nov-Mar)
  w_cold_days_m35        days at or below -35 C (Nov-Mar)
  w_mean_tmin_djf        average daily minimum temperature, Dec-Feb (C)
  w_snow_days_10cm       days with snow depth of 10 cm or more (Nov-Mar, ERA5-Land)
  w_max_snow_cm          deepest snow of the winter (cm, ERA5-Land)
  w_snowfall_cm          total snowfall Nov-Mar (cm, ERA5)
  s_prev_summer_rain_mm  total precipitation Jun-Aug before the winter (mm, ERA5)
  weather_missing_days   days in the winter/summer windows with any missing value
Missing values are never filled in: if any day is missing, the count is reported.

Outputs:
  data/interim/openmeteo_points_weather_check.csv
  data/interim/openmeteo_points_panel_check.csv   (livestock + weather)
"""
import csv
import json
import pathlib
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
YEARS = range(2012, 2026)


def daily_max(times, values):
    out = defaultdict(lambda: None)
    for t, v in zip(times, values):
        if v is None:
            continue
        d = t[:10]
        out[d] = v if out[d] is None else max(out[d], v)
    return out


def summarise(data, y):
    L, E = data["era5_land"]["daily"], data["era5"]["daily"]
    sd = daily_max(data["era5_land"]["hourly"]["time"], data["era5_land"]["hourly"]["snow_depth"])
    tmin = dict(zip(L["time"], L["temperature_2m_min"]))
    snowf = dict(zip(E["time"], E["snowfall_sum"]))
    prec = dict(zip(E["time"], E["precipitation_sum"]))
    win = [d for d in L["time"] if f"{y-1}-11-01" <= d <= f"{y}-03-31"]
    djf = [d for d in win if d >= f"{y-1}-12-01" and d <= f"{y}-02-29"]
    summer = [d for d in E["time"] if f"{y-1}-06-01" <= d <= f"{y-1}-08-31"]
    missing = sum(1 for d in win if tmin.get(d) is None or sd.get(d) is None or snowf.get(d) is None) \
        + sum(1 for d in summer if prec.get(d) is None)
    t = [tmin[d] for d in win if tmin.get(d) is not None]
    tj = [tmin[d] for d in djf if tmin.get(d) is not None]
    s = [sd[d] for d in win if sd.get(d) is not None]
    return {
        "w_cold_days_m30": sum(1 for x in t if x <= -30),
        "w_cold_days_m35": sum(1 for x in t if x <= -35),
        "w_mean_tmin_djf": round(sum(tj) / len(tj), 1) if tj else None,
        "w_snow_days_10cm": sum(1 for x in s if x >= 0.10),
        "w_max_snow_cm": round(max(s) * 100) if s else None,
        "w_snowfall_cm": round(sum(snowf[d] for d in win if snowf.get(d) is not None), 1),
        "s_prev_summer_rain_mm": round(sum(prec[d] for d in summer if prec.get(d) is not None), 1),
        "weather_missing_days": missing,
    }


def main():
    files = sorted((ROOT / "data/raw/openmeteo").glob("*.json"))
    rows = []
    for f in files:
        data = json.load(open(f, encoding="utf-8"))
        code = data["_soum"]["nso_code"]
        for y in YEARS:
            rows.append({"code": code, "year": y, **summarise(data, y)})
    out = ROOT / "data/interim/openmeteo_points_weather_check.csv"
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"weather: {len(files)} soums, {len(rows)} soum-winters -> {out.relative_to(ROOT)}")

    weather = {(r["code"], str(r["year"])): r for r in rows}
    panel = list(csv.DictReader(open(ROOT / "data/processed/soum_panel_2012_2025.csv", encoding="utf-8")))
    wcols = [k for k in rows[0] if k not in ("code", "year")]
    matched = 0
    for p in panel:
        wx = weather.get((p["code"], p["year"]))
        matched += wx is not None
        for k in wcols:
            p[k] = wx[k] if wx else ""
    out2 = ROOT / "data/interim/openmeteo_points_panel_check.csv"
    with open(out2, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(panel[0]))
        w.writeheader()
        w.writerows(panel)
    inan = [p for p in panel if p["in_analysis"] == "1"]
    print(f"merged -> {out2.relative_to(ROOT)}: weather found for {matched} of {len(panel)} rows; "
          f"{sum(1 for p in inan if p['w_snow_days_10cm'] == '')} analysis rows still without weather")
    print(f"days with missing weather values (all soums): {sum(r['weather_missing_days'] for r in rows)}")


if __name__ == "__main__":
    main()

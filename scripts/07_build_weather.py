"""
07_build_weather.py  -  Phase 2, step 2

Turns the Copernicus ERA5-Land grids (data/raw/era5land/) into winter weather
numbers for each soum, AVERAGED OVER THE SOUM'S WHOLE AREA, and joins them to
the livestock panel.

How a soum's weather is made:
  1. Find the grid cells (0.1 deg, ~85 km2 each) whose centre lies inside the
     soum's map shape. The list is saved in data/processed/grid_cells_to_soum.csv.
     Soums smaller than one cell (6 aimag-centre towns) use the nearest cell.
  2. For each day (or month), average those cells -> one value per soum.
     (Cells over large lakes have no land data and are skipped.)
  3. Summarise each winter.

Winter Y = 1 Nov (Y-1) to 31 Mar (Y). Previous summer = Jun-Aug of Y-1.
Columns (see docs/codebook.csv):
  w_cold_days_m30, w_cold_days_m35  days with soum-average daily minimum temperature <= -30 / -35 C
  w_mean_tmin_djf                   average daily minimum temperature, Dec-Feb (C)
  w_snow_days_10cm                  days with soum-average snow depth >= 10 cm (daily maximum)
  w_max_snow_cm                     deepest soum-average snow of the winter (cm)
  w_snowfall_mm_we                  total snowfall Nov-Mar (mm of water equivalent)
  s_prev_summer_rain_mm             total precipitation Jun-Aug before the winter (mm)
  weather_n_cells, weather_cell_method, weather_missing_days
Monthly ERA5-Land values are stored as metres per day; we multiply by 1000 and
by the number of days in the month (ECMWF guidance; DECISIONS.md D12).
Missing values are never filled in.

Outputs:
  data/processed/grid_cells_to_soum.csv
  data/processed/soum_weather_2012_2025.csv
  data/processed/soum_panel_with_weather_2012_2025.csv
"""
import calendar
import csv
import json
import pathlib
from collections import defaultdict

import numpy as np
import xarray as xr

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data/raw/era5land"
YEARS = range(2012, 2026)


# ---------- which grid cells belong to which soum ----------
def points_in_rings(px, py, rings):
    inside = np.zeros(px.shape, dtype=bool)
    for ring in rings:
        r = np.asarray(ring, dtype=float)[:, :2]
        for a, b, c, d in zip(r[:-1, 0], r[:-1, 1], r[1:, 0], r[1:, 1]):
            cond = (b > py) != (d > py)
            if cond.any():
                xint = a + (py - b) * (c - a) / ((d - b) if d != b else 1e-12)
                inside ^= cond & (px < xint)
    return inside


def assign_cells(lats, lons):
    cw = {r["map_pcode"]: r["nso_code"] for r in csv.DictReader(
        open(ROOT / "data/processed/crosswalk_nso_to_map.csv", encoding="utf-8")) if r["map_pcode"]}
    LON, LAT = np.meshgrid(lons, lats)
    out = {}
    feats = json.load(open(ROOT / "data/raw/boundaries/mng_admin2.geojson", encoding="utf-8"))["features"]
    for f in feats:
        pc = f["properties"]["adm2_pcode"]
        if pc not in cw:
            continue
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        rings = [ring for poly in polys for ring in poly]
        pts = np.concatenate([np.asarray(r, float)[:, :2] for r in rings])
        (x0, y0), (x1, y1) = pts.min(axis=0), pts.max(axis=0)
        bi, bj = np.nonzero((LON >= x0) & (LON <= x1) & (LAT >= y0) & (LAT <= y1))
        ins = points_in_rings(LON[bi, bj], LAT[bi, bj], rings)
        if ins.any():
            out[cw[pc]] = (bi[ins], bj[ins], "cells inside soum")
        else:
            i = int(np.abs(lats - f["properties"]["center_lat"]).argmin())
            j = int(np.abs(lons - f["properties"]["center_lon"]).argmin())
            out[cw[pc]] = (np.array([i]), np.array([j]), "nearest cell (soum smaller than one cell)")
    return out


# ---------- reading the grids ----------
def open_var(path):
    ds = xr.open_dataset(path)
    var = list(ds.data_vars)[0]
    tname = next(c for c in ds.coords if "time" in c)
    days = [str(t)[:10] for t in ds[tname].values]
    return ds[var].values.astype("float64"), days, ds[var].attrs.get("units"), ds


def soum_series(arr, days, cells):
    """{nso_code: {date: soum-average value or None}}"""
    out = {}
    for code, (ii, jj, _) in cells.items():
        vals = arr[:, ii, jj]
        with np.errstate(all="ignore"):
            m = np.nanmean(vals, axis=1)
        out[code] = {d: (None if np.isnan(x) else float(x)) for d, x in zip(days, m)}
    return out


def main():
    first = sorted(RAW.glob("daily_2m_temperature_daily_minimum_*.nc"))[0]
    ref = xr.open_dataset(first)
    lats, lons = ref["latitude"].values.astype(float), ref["longitude"].values.astype(float)
    cells = assign_cells(lats, lons)
    with open(ROOT / "data/processed/grid_cells_to_soum.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["nso_code", "latitude", "longitude", "method"])
        for code, (ii, jj, how) in sorted(cells.items()):
            for i, j in zip(ii, jj):
                w.writerow([code, round(float(lats[i]), 2), round(float(lons[j]), 2), how])
    print(f"grid: {len(lats)} x {len(lons)} cells; {len(cells)} soums matched; "
          f"{sum(len(v[0]) for v in cells.values())} soum cells")

    tmin, snow = defaultdict(dict), defaultdict(dict)
    for year in range(2011, 2026):
        for kind, store, pat in (("tmin", tmin, "2m_temperature_daily_minimum"),
                                 ("snow", snow, "snow_depth_daily_maximum")):
            p = RAW / f"daily_{pat}_{year}.nc"
            if not p.exists():
                print(f"  MISSING FILE {p.name} - run 06b again")
                continue
            arr, days, units, _ = open_var(p)
            if kind == "tmin" and units == "K":
                arr = arr - 273.15
            if kind == "snow" and units not in ("m", "m of water equivalent"):
                print(f"  note: snow depth units are '{units}'")
            for code, series in soum_series(arr, days, cells).items():
                store[code].update(series)
        print(f"  read {year}")

    mds = xr.open_dataset(RAW / "monthly_precip_snowfall_2011_2025.nc")
    tname = next(c for c in mds.coords if "time" in c)
    months = [str(t)[:7] for t in mds[tname].values]
    monthly = {}
    for v in ("tp", "sf"):
        arr = mds[v].values.astype("float64")
        for k, mo in enumerate(months):
            y, m = int(mo[:4]), int(mo[5:])
            arr[k] *= 1000 * calendar.monthrange(y, m)[1]     # m/day -> mm per month
        monthly[v] = soum_series(arr, months, cells)

    rows = []
    for code in sorted(cells):
        for Y in YEARS:
            win = [d for d in tmin[code] if f"{Y-1}-11-01" <= d <= f"{Y}-03-31"]
            djf = [d for d in win if f"{Y-1}-12-01" <= d <= f"{Y}-02-29"]
            t = [tmin[code][d] for d in win if tmin[code][d] is not None]
            tj = [tmin[code][d] for d in djf if tmin[code][d] is not None]
            s = [snow[code].get(d) for d in win if snow[code].get(d) is not None]
            miss = sum(1 for d in win if tmin[code][d] is None or snow[code].get(d) is None)
            wm = [f"{Y-1}-11", f"{Y-1}-12", f"{Y}-01", f"{Y}-02", f"{Y}-03"]
            sm = [f"{Y-1}-06", f"{Y-1}-07", f"{Y-1}-08"]
            sf = [monthly["sf"][code].get(m) for m in wm]
            tp = [monthly["tp"][code].get(m) for m in sm]
            miss += sum(x is None for x in sf + tp)
            rows.append({
                "code": code, "year": Y,
                "w_cold_days_m30": sum(1 for x in t if x <= -30),
                "w_cold_days_m35": sum(1 for x in t if x <= -35),
                "w_mean_tmin_djf": round(sum(tj) / len(tj), 1) if tj else None,
                "w_snow_days_10cm": sum(1 for x in s if x >= 0.10),
                "w_max_snow_cm": round(max(s) * 100) if s else None,
                "w_snowfall_mm_we": round(sum(x for x in sf if x is not None), 1),
                "s_prev_summer_rain_mm": round(sum(x for x in tp if x is not None), 1),
                "weather_n_cells": len(cells[code][0]),
                "weather_cell_method": cells[code][2],
                "weather_missing_days": miss,
            })
    out = ROOT / "data/processed/soum_weather_2012_2025.csv"
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"weather: {len(rows)} soum-winters -> {out.relative_to(ROOT)}; "
          f"missing values: {sum(r['weather_missing_days'] for r in rows)}")

    weather = {(r["code"], str(r["year"])): r for r in rows}
    panel = list(csv.DictReader(open(ROOT / "data/processed/soum_panel_2012_2025.csv", encoding="utf-8")))
    wcols = [k for k in rows[0] if k not in ("code", "year")]
    for p in panel:
        wx = weather.get((p["code"], p["year"]))
        for k in wcols:
            p[k] = wx[k] if wx else ""
    out2 = ROOT / "data/processed/soum_panel_with_weather_2012_2025.csv"
    with open(out2, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(panel[0]))
        w.writeheader()
        w.writerows(panel)
    inan = [p for p in panel if p["in_analysis"] == "1"]
    print(f"merged -> {out2.relative_to(ROOT)}; analysis rows without weather: "
          f"{sum(1 for p in inan if p['w_snow_days_10cm'] == '')}")

    print("\nCheck: Baruun-Urt (Sukhbaatar) and Galshar (Khentii), by winter")
    for code in ("42201", "42325"):
        for r in rows:
            if r["code"] == code and r["year"] in (2016, 2018, 2023, 2024, 2025):
                print(f"  {code} {r['year']-1}/{str(r['year'])[2:]}: cold<=-30 {r['w_cold_days_m30']:3d} | "
                      f"snow>=10cm {r['w_snow_days_10cm']:3d} days | max snow {r['w_max_snow_cm']} cm | "
                      f"snowfall {r['w_snowfall_mm_we']} mm | prev summer rain {r['s_prev_summer_rain_mm']} mm")


if __name__ == "__main__":
    main()

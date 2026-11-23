"""
07_build_weather.py  -  Phase 2, step 2 (D11, D12, D14)

Turns the monthly ERA5-Land grids (data/raw/era5land/monthly_*.nc, 1970-2025)
into winter weather numbers for every soum (2012-2025) and every aimag
(1971-2025), AVERAGED OVER EACH UNIT'S WHOLE AREA, and joins them to the
livestock panels.

How a unit's weather is made:
  1. Find the 0.1-degree grid cells whose centre lies inside the unit's map
     shape (list saved in data/processed/grid_cells_to_soum.csv for soums).
     Units smaller than one cell (6 aimag-centre soums) use the nearest cell.
  2. Average those cells for each month (cells over large lakes have no data
     and are skipped).
  3. Summarise each winter and compare it with the unit's own 1991-2020 normal
     (the standard 30-year climate period).

Winter Y = Nov (Y-1) to Mar (Y). Previous summer = Jun-Aug of year Y-1.
Columns (see docs/codebook.csv):
  w_mean_temp_c              average temperature Nov-Mar (C)
  w_temp_anom_c              w_mean_temp_c minus the 1991-2020 normal (negative = colder)
  w_coldest_month_temp_c     average temperature of the coldest month
  w_mean_snow_cm             average snow depth Nov-Mar (cm)
  w_snow_anom_cm             w_mean_snow_cm minus the 1991-2020 normal
  w_max_month_snow_cm        snow depth of the snowiest month (monthly average, cm)
  w_snowfall_mm_we           total snowfall Nov-Mar (mm water equivalent)
  w_snowfall_pct_normal      w_snowfall_mm_we as % of the 1991-2020 normal
  s_prev_summer_rain_mm      total precipitation Jun-Aug before the winter (mm)
  s_prev_summer_rain_pct_normal   as % of the 1991-2020 normal (low = drought)
  sp_temp_anom_c             average temperature Apr-May (Y) minus normal (spring after the winter)
  sp_snow_anom_cm            average snow depth Apr-May (Y) minus normal
  sp_snowfall_pct_normal     snowfall Apr-May (Y) as % of normal (late storms)
  a_soil_moist_pct_normal    top-soil moisture Sep-Oct (Y-1) as % of normal (dry autumn = poor pasture)
  w_snow_density_kgm3        average snow density Nov-Mar, months with snow cover only (kg/m3)
  w_snow_density_anom        w_snow_density_kgm3 minus the 1991-2020 normal (positive = denser, icier snow)
  (soil moisture and snow density come from scripts/06d_download_extra_monthly.py; if those
   files are missing, these columns are left blank)
  weather_n_cells, weather_cell_method, weather_missing_months
Units: temperature K -> C; snow depth m -> cm; precipitation and snowfall are
stored as metres per day -> x1000 x days in month (ECMWF guidance; D12).
Missing values are never filled in.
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
NORMAL = range(1991, 2021)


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


def assign_cells(geojson, pcode_field, pcode_to_code, lats, lons):
    LON, LAT = np.meshgrid(lons, lats)
    out = {}
    for f in json.load(open(geojson, encoding="utf-8"))["features"]:
        pc = f["properties"][pcode_field]
        if pc not in pcode_to_code:
            continue
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        rings = [ring for poly in polys for ring in poly]
        pts = np.concatenate([np.asarray(r, float)[:, :2] for r in rings])
        (x0, y0), (x1, y1) = pts.min(axis=0), pts.max(axis=0)
        bi, bj = np.nonzero((LON >= x0) & (LON <= x1) & (LAT >= y0) & (LAT <= y1))
        ins = points_in_rings(LON[bi, bj], LAT[bi, bj], rings)
        if ins.any():
            out[pcode_to_code[pc]] = (bi[ins], bj[ins], "cells inside unit")
        else:
            i = int(np.abs(lats - f["properties"]["center_lat"]).argmin())
            j = int(np.abs(lons - f["properties"]["center_lon"]).argmin())
            out[pcode_to_code[pc]] = (np.array([i]), np.array([j]), "nearest cell (unit smaller than one cell)")
    return out


def find_var(ds, candidates):
    for v in ds.data_vars:
        if v in candidates:
            return v
    raise KeyError(f"none of {candidates} in {list(ds.data_vars)}")


def load_monthly():
    """Return lats, lons and {variable: (array[month, lat, lon], [YYYY-MM...])} in final units."""
    data = defaultdict(list)
    lats = lons = None
    for group, names in (("temp_snowdepth", {"t2m": ["t2m"], "sde": ["sde", "sd"]}),
                         ("precip_snowfall", {"tp": ["tp"], "sf": ["sf"]}),
                         ("soilwater_snowdensity", {"swvl1": ["swvl1"], "rsn": ["rsn"]})):
        for path in sorted(RAW.glob(f"monthly_{group}_*.nc")):
            ds = xr.open_dataset(path)
            lats, lons = ds["latitude"].values.astype(float), ds["longitude"].values.astype(float)
            tname = next(c for c in ds.coords if "time" in c)
            months = [str(t)[:7] for t in ds[tname].values]
            for key, cands in names.items():
                v = find_var(ds, cands)
                arr = ds[v].values.astype("float64")
                if key == "t2m":
                    arr = arr - 273.15
                elif key == "sde":
                    arr = arr * 100                      # m -> cm
                elif key in ("swvl1", "rsn"):
                    pass                                 # m3/m3 and kg/m3, used as stored
                else:
                    for k, mo in enumerate(months):      # m/day -> mm per month
                        arr[k] *= 1000 * calendar.monthrange(int(mo[:4]), int(mo[5:]))[1]
                data[key].append((arr, months))
            print(f"  read {path.name}: {months[0]} to {months[-1]}")
    out = {}
    for key, parts in data.items():
        out[key] = (np.concatenate([a for a, _ in parts]), [m for _, ms in parts for m in ms])
    return lats, lons, out


def unit_series(grids, cells):
    """{code: {var: {YYYY-MM: value or None}}}"""
    res = defaultdict(dict)
    for key, (arr, months) in grids.items():
        for code, (ii, jj, _) in cells.items():
            with np.errstate(all="ignore"):
                m = np.nanmean(arr[:, ii, jj], axis=1)
            res[code][key] = {mo: (None if np.isnan(x) else float(x)) for mo, x in zip(months, m)}
    return res


def winter_stats(s, Y):
    wm = [f"{Y-1}-11", f"{Y-1}-12", f"{Y}-01", f"{Y}-02", f"{Y}-03"]
    sm = [f"{Y-1}-06", f"{Y-1}-07", f"{Y-1}-08"]
    spm = [f"{Y}-04", f"{Y}-05"]
    am = [f"{Y-1}-09", f"{Y-1}-10"]
    sw = [s.get("swvl1", {}).get(m) for m in am]
    dens = [s.get("rsn", {}).get(m) for m, depth in zip(wm, [s["sde"].get(m) for m in wm])
            if depth is not None and depth >= 1]
    spt = [s["t2m"].get(m) for m in spm]
    spd = [s["sde"].get(m) for m in spm]
    spf = [s["sf"].get(m) for m in spm]
    t = [s["t2m"].get(m) for m in wm]
    d = [s["sde"].get(m) for m in wm]
    f = [s["sf"].get(m) for m in wm]
    p = [s["tp"].get(m) for m in sm]
    missing = sum(x is None for x in t + d + f + p)
    ok = lambda xs: [x for x in xs if x is not None]
    return {
        "w_mean_temp_c": sum(ok(t)) / len(ok(t)) if ok(t) else None,
        "w_coldest_month_temp_c": min(ok(t)) if ok(t) else None,
        "w_mean_snow_cm": sum(ok(d)) / len(ok(d)) if ok(d) else None,
        "w_max_month_snow_cm": max(ok(d)) if ok(d) else None,
        "w_snowfall_mm_we": sum(ok(f)) if len(ok(f)) == 5 else None,
        "s_prev_summer_rain_mm": sum(ok(p)) if len(ok(p)) == 3 else None,
        "sp_temp": sum(ok(spt)) / 2 if len(ok(spt)) == 2 else None,
        "sp_snow": sum(ok(spd)) / 2 if len(ok(spd)) == 2 else None,
        "sp_snowfall": sum(ok(spf)) if len(ok(spf)) == 2 else None,
        "a_soil": sum(ok(sw)) / 2 if len(ok(sw)) == 2 else None,
        "w_dens": sum(ok(dens)) / len(ok(dens)) if ok(dens) else None,
        "_missing": missing,
    }


def build(series, cells, years, label):
    rows = []
    for code in sorted(series):
        s = series[code]
        allw = {Y: winter_stats(s, Y) for Y in range(1971, 2026)}
        def normal(k):
            vals = [allw[Y][k] for Y in NORMAL if allw[Y][k] is not None]
            return sum(vals) / len(vals) if vals else None
        nt, ns, nf, nr = (normal("w_mean_temp_c"), normal("w_mean_snow_cm"),
                          normal("w_snowfall_mm_we"), normal("s_prev_summer_rain_mm"))
        nspt, nsps, nspf = normal("sp_temp"), normal("sp_snow"), normal("sp_snowfall")
        nsoil, ndens = normal("a_soil"), normal("w_dens")
        for Y in years:
            w = allw[Y]
            r1 = lambda x: None if x is None else round(x, 1)
            pct = lambda x, n: None if x is None or not n else round(100 * x / n)
            rows.append({
                "code": code, "year": Y,
                "w_mean_temp_c": r1(w["w_mean_temp_c"]),
                "w_temp_anom_c": r1(None if w["w_mean_temp_c"] is None or nt is None else w["w_mean_temp_c"] - nt),
                "w_coldest_month_temp_c": r1(w["w_coldest_month_temp_c"]),
                "w_mean_snow_cm": r1(w["w_mean_snow_cm"]),
                "w_snow_anom_cm": r1(None if w["w_mean_snow_cm"] is None or ns is None else w["w_mean_snow_cm"] - ns),
                "w_max_month_snow_cm": r1(w["w_max_month_snow_cm"]),
                "w_snowfall_mm_we": r1(w["w_snowfall_mm_we"]),
                "w_snowfall_pct_normal": pct(w["w_snowfall_mm_we"], nf),
                "s_prev_summer_rain_mm": r1(w["s_prev_summer_rain_mm"]),
                "s_prev_summer_rain_pct_normal": pct(w["s_prev_summer_rain_mm"], nr),
                "sp_temp_anom_c": r1(None if w["sp_temp"] is None or nspt is None else w["sp_temp"] - nspt),
                "sp_snow_anom_cm": r1(None if w["sp_snow"] is None or nsps is None else w["sp_snow"] - nsps),
                "sp_snowfall_pct_normal": pct(w["sp_snowfall"], nspf),
                "a_soil_moist_pct_normal": pct(w["a_soil"], nsoil),
                "w_snow_density_kgm3": None if w["w_dens"] is None else round(w["w_dens"]),
                "w_snow_density_anom": None if w["w_dens"] is None or ndens is None else round(w["w_dens"] - ndens),
                "weather_n_cells": len(cells[code][0]),
                "weather_cell_method": cells[code][2],
                "weather_missing_months": w["_missing"],
            })
    print(f"  {label}: {len(rows)} unit-winters; missing months: {sum(r['weather_missing_months'] for r in rows)}")
    return rows


def write(rows, path):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"  saved {path.relative_to(ROOT)}")


def merge(weather_rows, panel_path, out_path):
    weather = {(r["code"], str(r["year"])): r for r in weather_rows}
    panel = list(csv.DictReader(open(panel_path, encoding="utf-8")))
    wcols = [k for k in weather_rows[0] if k not in ("code", "year")]
    for p in panel:
        wx = weather.get((p["code"], p["year"]))
        for k in wcols:
            p[k] = "" if not wx or wx[k] is None else wx[k]
    write(panel, out_path)
    return panel


def main():
    lats, lons, grids = load_monthly()
    cw = {r["map_pcode"]: r["nso_code"] for r in csv.DictReader(
        open(ROOT / "data/processed/crosswalk_nso_to_map.csv", encoding="utf-8")) if r["map_pcode"]}
    soum_cells = assign_cells(ROOT / "data/raw/boundaries/mng_admin2.geojson", "adm2_pcode", cw, lats, lons)
    aimags = [p["code"] for p in csv.DictReader(open(ROOT / "data/processed/places.csv", encoding="utf-8"))
              if p["level"] == "aimag"]
    aimag_cells = assign_cells(ROOT / "data/raw/boundaries/mng_admin1.geojson", "adm1_pcode",
                               {"MN" + c[1:3]: c for c in aimags}, lats, lons)
    print(f"grid {len(lats)} x {len(lons)}; soums matched {len(soum_cells)}, aimags matched {len(aimag_cells)}")
    with open(ROOT / "data/processed/grid_cells_to_soum.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["nso_code", "latitude", "longitude", "method"])
        for code, (ii, jj, how) in sorted(soum_cells.items()):
            for i, j in zip(ii, jj):
                w.writerow([code, round(float(lats[i]), 2), round(float(lons[j]), 2), how])

    soum_rows = build(unit_series(grids, soum_cells), soum_cells, range(2012, 2026), "soums")
    aimag_rows = build(unit_series(grids, aimag_cells), aimag_cells, range(1971, 2026), "aimags")
    write(soum_rows, ROOT / "data/processed/soum_weather_2012_2025.csv")
    write(aimag_rows, ROOT / "data/processed/aimag_weather_1971_2025.csv")
    sp = merge(soum_rows, ROOT / "data/processed/soum_panel_2012_2025.csv",
               ROOT / "data/processed/soum_panel_with_weather_2012_2025.csv")
    merge(aimag_rows, ROOT / "data/processed/aimag_panel_1971_2025.csv",
          ROOT / "data/processed/aimag_panel_with_weather_1971_2025.csv")
    print(f"  soum analysis rows without weather: "
          f"{sum(1 for p in sp if p['in_analysis'] == '1' and p['w_mean_snow_cm'] == '')}")

    print("\nCheck: Galshar (Khentii) and Baruun-Urt (Sukhbaatar), recent winters")
    for code in ("42325", "42201"):
        for r in soum_rows:
            if r["code"] == code and r["year"] in (2016, 2021, 2023, 2024, 2025):
                print(f"  {code} {r['year']-1}/{str(r['year'])[2:]}: temp anomaly {r['w_temp_anom_c']} C | "
                      f"snow {r['w_mean_snow_cm']} cm (anomaly {r['w_snow_anom_cm']}) | "
                      f"snowfall {r['w_snowfall_pct_normal']}% of normal | prev summer rain {r['s_prev_summer_rain_pct_normal']}% | "
                      f"autumn soil moisture {r['a_soil_moist_pct_normal']}% | snow density vs normal {r['w_snow_density_anom']} kg/m3")


if __name__ == "__main__":
    main()

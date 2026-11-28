"""
07b_export_monthly_weather.py  -  save MONTH-BY-MONTH weather for every soum and aimag

Why: to test early triggers we need to know what the weather looked like by 1 October,
1 December or 1 January, not just the whole-winter averages that 07 saves.
What it does: reads the same ERA5-Land files and the same grid-cell-to-soum assignment
as 07_build_weather.py (it reuses 07's code), and writes one row per place per month:
  data/processed/weather_monthly_1970_2025.csv
  columns: level (soum/aimag), code, month (YYYY-MM), temp_c, snow_depth_cm,
           precip_mm, snowfall_mm_we, soil_moisture_m3m3
Runs on the Mac (needs xarray). About 1-3 minutes.
"""
import csv
import importlib.util
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("w07", ROOT / "scripts/07_build_weather.py")
w07 = importlib.util.module_from_spec(spec); spec.loader.exec_module(w07)
COLS = [("t2m", "temp_c"), ("sde", "snow_depth_cm"), ("tp", "precip_mm"), ("sf", "snowfall_mm_we"), ("swvl1", "soil_moisture_m3m3")]


def main():
    lats, lons, grids = w07.load_monthly()
    cw = {r["map_pcode"]: r["nso_code"] for r in csv.DictReader(
        open(ROOT / "data/processed/crosswalk_nso_to_map.csv", encoding="utf-8")) if r["map_pcode"]}
    soum_cells = w07.assign_cells(ROOT / "data/raw/boundaries/mng_admin2.geojson", "adm2_pcode", cw, lats, lons)
    aimags = [p["code"] for p in csv.DictReader(open(ROOT / "data/processed/places.csv", encoding="utf-8"))
              if p["level"] == "aimag"]
    aimag_cells = w07.assign_cells(ROOT / "data/raw/boundaries/mng_admin1.geojson", "adm1_pcode",
                                   {"MN" + c[1:3]: c for c in aimags}, lats, lons)
    out = ROOT / "data/processed/weather_monthly_1970_2025.csv"
    n = 0
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["level", "code", "month"] + [c for _, c in COLS])
        for level, cells in (("soum", soum_cells), ("aimag", aimag_cells)):
            series = w07.unit_series(grids, cells)
            for code in sorted(series):
                s = series[code]
                for mo in sorted(s["t2m"]):
                    vals = [s.get(k, {}).get(mo) for k, _ in COLS]
                    w.writerow([level, code, mo] + ["" if v is None else round(v, 3) for v in vals])
                    n += 1
    print(f"saved {out.relative_to(ROOT)}: {n:,} rows ({len(soum_cells)} soums, {len(aimag_cells)} aimags)")


if __name__ == "__main__":
    main()

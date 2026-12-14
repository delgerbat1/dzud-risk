"""
25_rain_crosscheck_power.py - Was summer 2023 really as dry as ERA5-Land says?  A second rainfall source.

Plain English:
  ERA5-Land (our weather source) says June-August 2023 was the driest summer in its record in almost every soum
  (median about 50% of normal), but satellite greenness (MODIS NDVI) says pasture was near or above normal in most
  of the country, and Mongolia's meteorology institute described the summer as warm and dry in the WEST and SOUTH,
  with record rain and floods in Ulaanbaatar. This script checks rainfall from an independent source:
  NASA POWER (PRECTOTCORR: MERRA-2 corrected with GPCP satellite-gauge data; free, no account).
  For a fixed sample of soums (every 6th analysis soum by code, same point as the NDVI download) it downloads monthly
  rainfall 1991-2025, adds up June-August, and compares summer 2023 with the 1991-2020 average, next to ERA5-Land and NDVI.

Source: NASA POWER Project, https://power.larc.nasa.gov (monthly point API, community AG). Cite as
        "Data from NASA Langley Research Center POWER Project, funded through the NASA Earth Science Directorate".
Output: data/raw/power/power_prectotcorr_monthly_sample.json (raw), outputs/rain_crosscheck_2023.csv (one row per soum)
"""
import csv, json, os, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from statistics import median

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw", "power", "power_prectotcorr_monthly_sample.json")
OUT = os.path.join(ROOT, "outputs", "rain_crosscheck_2023.csv")
NDVI_RAW = os.path.join(ROOT, "data", "raw", "ndvi", "ndvi_soum_summer_2000_2025.csv")
PANEL = os.path.join(ROOT, "data", "processed", "soum_panel_with_weather_2012_2025.csv")
DAYS = {6: 30, 7: 31, 8: 31}


def get(code, lat, lon):
    url = ("https://power.larc.nasa.gov/api/temporal/monthly/point?parameters=PRECTOTCORR&community=AG"
           f"&longitude={lon}&latitude={lat}&start=1991&end=2025&format=JSON")
    for a in range(5):
        try:
            return code, json.load(urllib.request.urlopen(url, timeout=120))["properties"]["parameter"]["PRECTOTCORR"]
        except Exception as e:
            print(f"   retry {code} ({e})"); time.sleep(10 * (a + 1))
    return code, None


def main():
    pts = {}
    for r in csv.DictReader(open(NDVI_RAW, encoding="utf-8")):
        pts.setdefault(r["nso_code"], (r["latitude"], r["longitude"]))
    panel = {r["code"]: r for r in csv.DictReader(open(PANEL, encoding="utf-8"))
             if r["year"] == "2024" and r["in_analysis"] == "1" and r["is_ulaanbaatar"] == "0"}
    codes = sorted(set(pts) & set(panel), key=int)[::6]
    raw = json.load(open(RAW)) if os.path.exists(RAW) else {}
    todo = [c for c in codes if not raw.get(c)]
    if todo:
        print(f"Downloading NASA POWER rainfall for {len(todo)} soums ...")
        with ThreadPoolExecutor(4) as ex:
            for c, d in ex.map(lambda c: get(c, *pts[c]), todo):
                raw[c] = d
        os.makedirs(os.path.dirname(RAW), exist_ok=True)
        json.dump({"_accessed": time.strftime("%Y-%m-%d"), **raw}, open(RAW, "w"))
    rows = []
    for c in codes:
        d = raw.get(c)
        if not d:
            continue
        yrs = {}
        for k, v in d.items():
            y, m = int(k[:4]), int(k[4:])
            if m in DAYS and v is not None and v >= 0:
                yrs[y] = yrs.get(y, 0) + v * DAYS[m]          # mm/day -> mm per month
        normal = sum(yrs[y] for y in range(1991, 2021)) / 30
        p = panel[c]
        rows.append({"nso_code": c, "name_en": p["name_en"], "aimag": p["aimag_name_en"],
                     "latitude": pts[c][0], "longitude": pts[c][1],
                     "power_jja_2023_mm": round(yrs[2023], 1), "power_jja_normal_1991_2020_mm": round(normal, 1),
                     "power_2023_pct_normal": round(100 * yrs[2023] / normal, 1),
                     "power_2023_rank_driest_since_1991": sorted(yrs, key=yrs.get).index(2023) + 1,
                     "era5land_2023_pct_normal": p["s_prev_summer_rain_pct_normal"],
                     "ndvi_2023_pct_normal": p.get("s_prev_summer_ndvi_pct_normal", "")})
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    fl = lambda k: [float(r[k]) for r in rows if r[k] not in ("", None)]
    print(f"Saved {os.path.relpath(OUT, ROOT)} ({len(rows)} soums)")
    print(f"Summer 2023, median % of normal: ERA5-Land {median(fl('era5land_2023_pct_normal')):.0f}% | "
          f"NASA POWER {median(fl('power_2023_pct_normal')):.0f}% | NDVI {median(fl('ndvi_2023_pct_normal')):.0f}%")
    print(f"Soums below 70% of normal rain: ERA5-Land {sum(v < 70 for v in fl('era5land_2023_pct_normal'))} | "
          f"NASA POWER {sum(v < 70 for v in fl('power_2023_pct_normal'))} of {len(rows)}")


if __name__ == "__main__":
    main()

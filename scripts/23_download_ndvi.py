"""
23_download_ndvi.py - Download summer pasture greenness (MODIS NDVI) for each soum, 2000-2025.

Plain English:
  NDVI is a satellite measure of how green the vegetation is (about 0.1 = bare ground, 0.5+ = lush grass).
  A brown summer means less grass and hay for winter, one of the known causes of dzud.
  For each soum we take ONE point (the weather grid cell nearest the middle of the soum's cells, from
  data/processed/grid_cells_to_soum.csv), ask NASA's free ORNL DAAC MODIS web service (no account) for the
  16-day NDVI images from mid-July to end of August each year (MOD13Q1, 250 m) over a 10 x 10 km box, and save the
  box average per image. Fill pixels (no data) are left out. We do NOT download the separate pixel-reliability band:
  MOD13Q1 is already a 16-day composite that keeps the best-quality day for each pixel, and skipping it halves the
  download time (D45, L24). Four requests run at the same time (the service answers each in about 17 seconds).
  Each soum-year is saved as soon as it arrives, so the script can be stopped and restarted (it skips what it has).

  Pilot:   python3 scripts/23_download_ndvi.py --limit 3
  Full run (about 3-5 hours at 4 at a time; can be split over several nights; plugged in; caffeinate stops the Mac sleeping):
           caffeinate -i python3 scripts/23_download_ndvi.py

Source: ORNL DAAC (2018), MODIS and VIIRS Land Product Subsets RESTful Web Service, https://doi.org/10.3334/ORNLDAAC/1600
        Product MOD13Q1 v061 (Didan, NASA LP DAAC). Public, free to use with citation.
Output: data/raw/ndvi/ndvi_soum_summer_2000_2025.csv (one row per soum x image date)
Limits: L24 - one 10 x 10 km box is not the whole soum; MODIS starts in 2000, so it covers soum winters 2012-2025 and
        aimag history only from 2000.
"""
import csv, json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CELLS = os.path.join(ROOT, "data", "processed", "grid_cells_to_soum.csv")
OUT = os.path.join(ROOT, "data", "raw", "ndvi", "ndvi_soum_summer_2000_2025.csv")
API = "https://modis.ornl.gov/rst/api/v1/MOD13Q1/subset"
YEARS = range(2000, 2026)


def get(params):
    url = API + "?" + "&".join(f"{k}={v}" for k, v in params.items())
    for attempt in range(8):
        try:
            req = urllib.request.Request(url, headers={"Accept": "application/json"})
            return json.load(urllib.request.urlopen(req, timeout=120))
        except Exception as e:                       # network hiccup or server busy (502/503): wait longer each time
            wait = min(30 * 2 ** attempt, 600)
            print(f"   retry {attempt + 1}/8 in {wait}s ({e})"); time.sleep(wait)
    return None                                      # skip; the next run tries this soum-year again


def points():
    by = {}
    for r in csv.DictReader(open(CELLS, encoding="utf-8")):
        by.setdefault(r["nso_code"], []).append((float(r["latitude"]), float(r["longitude"])))
    pts = {}
    for code, c in by.items():
        mlat = sum(x for x, _ in c) / len(c); mlon = sum(y for _, y in c) / len(c)
        pts[code] = min(c, key=lambda p: (p[0] - mlat) ** 2 + (p[1] - mlon) ** 2)
    return pts


def main():
    limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    done = set()
    if os.path.exists(OUT):
        done = {(r["nso_code"], r["year"]) for r in csv.DictReader(open(OUT, encoding="utf-8"))}
    new = not os.path.exists(OUT)
    f = open(OUT, "a", newline="", encoding="utf-8"); w = csv.writer(f)
    if new:
        w.writerow(["nso_code", "latitude", "longitude", "year", "image_date", "ndvi_mean", "good_pixels",
                    "total_pixels", "accessed"])
    pts = sorted(points().items())[:limit] if limit else sorted(points().items())
    jobs = [(code, lat, lon, Y) for code, (lat, lon) in pts for Y in YEARS if (code, str(Y)) not in done]
    print(f"{len(jobs)} soum-years to download ({len(done)} already saved)")

    def one(job):
        code, lat, lon, Y = job
        nd = get({"latitude": lat, "longitude": lon, "startDate": f"A{Y}193", "endDate": f"A{Y}241",
                  "kmAboveBelow": 5, "kmLeftRight": 5, "band": "250m_16_days_NDVI"})
        if nd is None:
            return None
        out = []
        for s in nd["subset"]:
            good = [v * float(nd["scale"]) for v in s["data"] if v > -2000]
            out.append([code, lat, lon, Y, s["calendar_date"], round(sum(good) / len(good), 4) if good else "",
                        len(good), len(s["data"]), time.strftime("%Y-%m-%d")])
        return out

    skipped = 0
    with ThreadPoolExecutor(max_workers=4) as ex:    # 4 at a time: 10 overloaded NASA's server (502/503)
        for n, rows in enumerate(ex.map(one, jobs), 1):
            if rows is None:
                skipped += 1
                continue
            w.writerows(rows); f.flush()
            if n % 50 == 0 or n == len(jobs):
                print(f"{n}/{len(jobs)} done")
    f.close()
    if skipped:
        print(f"\n{skipped} soum-years skipped because the server was busy. Run the same command again to fill them in.")
    else:
        print("\nAll soum-years downloaded.")


if __name__ == "__main__":
    main()

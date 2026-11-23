"""
06_download_climate.py  -  Phase 2, step 1

Downloads daily weather for one point per soum (the centre of its map shape)
from the Open-Meteo Historical Weather API (ERA5-Land reanalysis, ~9 km).

Period: 1 June 2011 to 31 May 2025, which covers every winter in the soum
panel (2011/12 to 2024/25) plus the summer before each winter.

Variables (two requests per soum, see DECISIONS.md D9):
  ERA5-Land (~9 km):  daily temperature_2m_min, temperature_2m_max (deg C)
                      hourly snow_depth (m) -> later reduced to each day's maximum
  ERA5 (~25 km):      daily snowfall_sum (cm), precipitation_sum (mm)
  (Open-Meteo's ERA5-Land returns no precipitation or snowfall values.)

Run a small test first:   python scripts/06_download_climate.py --test
Then everything:          python scripts/06_download_climate.py
The full run downloads one soum at a time with a pause in between, saves
each answer in data/raw/openmeteo/, and skips soums already downloaded, so
it can be stopped and restarted safely.

Source: Open-Meteo.com (CC BY 4.0), ERA5-Land by ECMWF / Copernicus.
"""
import csv
import json
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data/raw/openmeteo"
URL = "https://archive-api.open-meteo.com/v1/archive"
BASE = {"start_date": "2011-06-01", "end_date": "2025-05-31", "timezone": "Asia/Ulaanbaatar"}
REQUESTS = {
    "era5_land": dict(BASE, models="era5_land",
                      daily="temperature_2m_min,temperature_2m_max", hourly="snow_depth"),
    "era5": dict(BASE, models="era5", daily="snowfall_sum,precipitation_sum"),
}
PAUSE = 4          # seconds between soums



def get(params, lat, lon, tries=5):
    q = dict(params, latitude=f"{lat:.4f}", longitude=f"{lon:.4f}")
    url = URL + "?" + urllib.parse.urlencode(q)
    for t in range(tries):
        try:
            req = urllib.request.Request(url, headers={
                "User-Agent": "dzud-risk student research (github.com/delgerbat1/dzud-risk)"})
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")[:300]
            if e.code == 429:
                wait = 60 * (t + 1)
                print(f"    limit reached; waiting {wait} s")
                time.sleep(wait)
                continue
            raise RuntimeError(f"HTTP {e.code}: {body}")
    raise RuntimeError("too many retries")


def main():
    test = "--test" in sys.argv
    OUT.mkdir(parents=True, exist_ok=True)
    cw = [r for r in csv.DictReader(open(ROOT / "data/processed/crosswalk_nso_to_map.csv", encoding="utf-8"))
          if r["map_pcode"]]
    if test:
        cw = [r for r in cw if r["nso_code"] in ("18301", "26704", "42201")]
    print(f"{len(cw)} soums to fetch ({'TEST' if test else 'FULL'} run)")
    done = 0
    for i, r in enumerate(cw, 1):
        f = OUT / f"{r['nso_code']}.json"
        if f.exists() and not test:
            continue
        lat, lon = float(r["map_center_lat"]), float(r["map_center_lon"])
        data = {name: get(params, lat, lon) for name, params in REQUESTS.items()}
        data["_soum"] = {k: r[k] for k in ("nso_code", "nso_name_en", "aimag_name_en", "map_pcode")}
        data["_request"] = {"latitude": lat, "longitude": lon, "requests": REQUESTS}
        f.write_text(json.dumps(data), encoding="utf-8")
        L, E = data["era5_land"], data["era5"]
        def stats(vals):
            ok = [x for x in vals if x is not None]
            return ok, len(vals) - len(ok)
        tmin, m1 = stats(L["daily"]["temperature_2m_min"])
        sd, m2 = stats(L["hourly"]["snow_depth"])
        sf, m3 = stats(E["daily"]["snowfall_sum"])
        pr, m4 = stats(E["daily"]["precipitation_sum"])
        print(f"  [{i}/{len(cw)}] {r['nso_name_en']} ({r['aimag_name_en']}): "
              f"coldest {min(tmin)} C | max snow depth {round(max(sd) * 100)} cm | "
              f"snowfall total {round(sum(sf))} cm | precipitation total {round(sum(pr))} mm | "
              f"missing values {m1 + m2 + m3 + m4}")
        time.sleep(PAUSE)
        done += 1
    print(f"\nDone: {done} soums downloaded this run. Files in data/raw/openmeteo/")


if __name__ == "__main__":
    main()

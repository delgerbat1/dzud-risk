"""
06c_check_era5land.py  -  checks the Copernicus test downloads

1. Prints what is inside each test file (variables, units, dates, grid size).
2. Cross-check: daily minimum temperature for Baruun-Urt soum in January 2024,
   from the Copernicus grid vs from Open-Meteo (data/raw/openmeteo/42201.json).
   Both come from ERA5-Land, so they should be very close. Small differences
   are expected (nearest grid cell vs Open-Meteo's own point handling, and
   time-zone handling of "daily").
"""
import csv
import json
import pathlib

import xarray as xr

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = ROOT / "data/raw/era5land"


def describe(path):
    ds = xr.open_dataset(path)
    print(f"\n== {path.name}")
    print("  dimensions:", dict(ds.sizes))
    for v in ds.data_vars:
        print(f"  variable {v}: units={ds[v].attrs.get('units')}  name={ds[v].attrs.get('long_name')}")
    tname = next((c for c in ds.coords if "time" in c), None)
    if tname:
        t = ds[tname].values
        print(f"  time coordinate '{tname}': {str(t[0])[:10]} to {str(t[-1])[:10]} ({len(t)} steps)")
    return ds


def main():
    tmin = describe(D / "TEST_tmin_2024-01.nc")
    mon = describe(D / "TEST_monthly_2024.nc")

    cw = {r["nso_code"]: r for r in csv.DictReader(open(ROOT / "data/processed/crosswalk_nso_to_map.csv", encoding="utf-8"))}
    lat, lon = float(cw["42201"]["map_center_lat"]), float(cw["42201"]["map_center_lon"])
    var = list(tmin.data_vars)[0]
    tname = next(c for c in tmin.coords if "time" in c)
    cell = tmin[var].sel(latitude=lat, longitude=lon, method="nearest")
    vals = cell.values.astype(float)
    if vals.mean() > 100:            # Kelvin -> Celsius
        vals = vals - 273.15
    days = [str(t)[:10] for t in tmin[tname].values]

    om = json.load(open(ROOT / "data/raw/openmeteo/42201.json"))["era5_land"]["daily"]
    omd = dict(zip(om["time"], om["temperature_2m_min"]))
    pairs = [(d, round(v, 1), omd.get(d)) for d, v in zip(days, vals) if omd.get(d) is not None]
    diffs = [a - b for _, a, b in pairs]
    print(f"\nCross-check, Baruun-Urt, Jan 2024 daily minimum temperature (grid cell "
          f"{float(cell.latitude):.2f}N {float(cell.longitude):.2f}E):")
    for d, a, b in pairs[:7]:
        print(f"  {d}: Copernicus {a:6.1f} C   Open-Meteo {b:6.1f} C")
    print(f"  ... {len(pairs)} days compared; average difference {sum(diffs)/len(diffs):+.2f} C, "
          f"largest {max(diffs, key=abs):+.1f} C")
    print("  RESULT:", "AGREE (within 1.5 C on average)" if abs(sum(diffs)/len(diffs)) < 1.5 else "DIFFERENT - needs a look")

    pv = [v for v in mon.data_vars if "tp" in v or "precip" in v.lower()]
    if pv:
        cellp = mon[pv[0]].sel(latitude=lat, longitude=lon, method="nearest").values.astype(float)
        print(f"\nMonthly '{pv[0]}' at Baruun-Urt, 2024 (raw file units): {[round(x, 5) for x in cellp]}")


if __name__ == "__main__":
    main()

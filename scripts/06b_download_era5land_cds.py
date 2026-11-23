"""
06b_download_era5land_cds.py  -  Phase 2, step 1 (D11, D14)

Downloads ready-made MONTHLY ERA5-Land weather grids for all of Mongolia from
the Copernicus Climate Data Store (CDS), 1970-2025.

Why monthly (DECISIONS.md D14): the daily-statistics product is calculated on
request and one month took 2+ hours in the CDS queue on 2026-11-22 (140 months
needed). Monthly means are pre-computed and arrive in minutes, and they reach
back to 1970, so the aimag panel (1971-2025) gets weather too.

Variables (reanalysis-era5-land-monthly-means, monthly_averaged_reanalysis, 0.1 deg):
  2m_temperature        monthly mean (K)
  snow_depth            monthly mean snow depth (m)
  total_precipitation   stored as m per day (monthly average of daily totals)
  snowfall              stored as m water equivalent per day
Six requests: three periods x two variable groups. Already-downloaded files are
skipped, so it is safe to stop and restart.

Needs: a free CDS account, the dataset licence accepted on the website, and
your key in ~/.cdsapirc (never in this project or on GitHub).
Run:  python scripts/06b_download_era5land_cds.py
Files go to data/raw/era5land/ (large; not on GitHub; rebuilt by this script).
Source: Copernicus Climate Change Service, ERA5-Land (CC BY 4.0).
"""
import pathlib

import cdsapi

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data/raw/era5land"
AREA = [52.2, 87.7, 41.5, 120.0]                      # north, west, south, east
PERIODS = [(1970, 1989), (1990, 2009), (2010, 2025)]
GROUPS = {"temp_snowdepth": ["2m_temperature", "snow_depth"],
          "precip_snowfall": ["total_precipitation", "snowfall"]}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    client = cdsapi.Client()
    n = 0
    for group, variables in GROUPS.items():
        for y0, y1 in PERIODS:
            n += 1
            name = f"monthly_{group}_{y0}_{y1}.nc"
            target = OUT / name
            if target.exists():
                print(f"[{n}/6] already have {name}")
                continue
            print(f"[{n}/6] requesting {name} (waits in the CDS queue)...")
            client.retrieve("reanalysis-era5-land-monthly-means", {
                "product_type": ["monthly_averaged_reanalysis"],
                "variable": variables,
                "year": [str(y) for y in range(y0, y1 + 1)],
                "month": [f"{m:02d}" for m in range(1, 13)],
                "time": ["00:00"], "area": AREA,
                "data_format": "netcdf", "download_format": "unarchived",
            }, str(target))
            print(f"      saved {name} ({target.stat().st_size // 1024} KB)")
    print("\nAll downloads done.")


if __name__ == "__main__":
    main()

"""
06b_download_era5land_cds.py  -  Phase 2, step 1 (replaces the Open-Meteo bulk download; D11)

Downloads ERA5-Land weather grids for all of Mongolia from the Copernicus
Climate Data Store (CDS). One file covers every soum, so later we can average
the weather over each soum's whole area (fixes limitation L12).

Needs: a free CDS account, the two dataset licences accepted on the website,
and your key in ~/.cdsapirc (never in this project or on GitHub).

What it downloads (0.1 deg grid, about 9 km):
  A. derived-era5-land-daily-statistics, daily values for Jan-Mar and Nov-Dec:
       2m_temperature   daily_minimum   -> cold days
       snow_depth       daily_maximum   -> snow-cover days, deepest snow
  B. reanalysis-era5-land-monthly-means, every month:
       total_precipitation, snowfall    -> summer rain, winter snowfall
Years 2011-2025 (covers winters 2011/12 to 2024/25 and the summers before).

Test first:   python scripts/06b_download_era5land_cds.py --test
Full run:     python scripts/06b_download_era5land_cds.py
Requests wait in the CDS queue; each can take minutes. Files already
downloaded are skipped, so it is safe to stop and restart.
Files go to data/raw/era5land/ (too large for GitHub; rebuilt by this script).
Source: Copernicus Climate Change Service, ERA5-Land (CC BY 4.0).
"""
import pathlib
import sys

import cdsapi

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data/raw/era5land"
AREA = [52.2, 87.7, 41.5, 120.0]          # north, west, south, east (all of Mongolia)
DAYS = [f"{d:02d}" for d in range(1, 32)]
WINTER_MONTHS = ["01", "02", "03", "11", "12"]
DAILY = [("2m_temperature", "daily_minimum"), ("snow_depth", "daily_maximum")]


def daily_request(var, stat, year, months):
    return "derived-era5-land-daily-statistics", {
        "variable": [var], "year": str(year), "month": months, "day": DAYS,
        "daily_statistic": stat, "time_zone": "utc+08:00", "frequency": "1_hourly",
        "area": AREA,
    }


def monthly_request(years):
    return "reanalysis-era5-land-monthly-means", {
        "product_type": ["monthly_averaged_reanalysis"],
        "variable": ["total_precipitation", "snowfall"],
        "year": [str(y) for y in years], "month": [f"{m:02d}" for m in range(1, 13)],
        "time": ["00:00"], "area": AREA,
        "data_format": "netcdf", "download_format": "unarchived",
    }


def fetch(client, name, dataset, request):
    target = OUT / name
    if target.exists():
        print(f"  already have {name}")
        return
    print(f"  requesting {name} (waits in the CDS queue)...")
    client.retrieve(dataset, request, str(target))
    print(f"  saved {name} ({target.stat().st_size // 1024} KB)")


def main():
    test = "--test" in sys.argv
    OUT.mkdir(parents=True, exist_ok=True)
    client = cdsapi.Client()
    if test:
        fetch(client, "TEST_tmin_2024-01.nc", *daily_request("2m_temperature", "daily_minimum", 2024, ["01"]))
        fetch(client, "TEST_monthly_2024.nc", *monthly_request([2024]))
        print("\nTest downloads done.")
        return
    fetch(client, "monthly_precip_snowfall_2011_2025.nc", *monthly_request(range(2011, 2026)))
    for year in range(2011, 2026):
        for var, stat in DAILY:
            fetch(client, f"daily_{var}_{stat}_{year}.nc", *daily_request(var, stat, year, WINTER_MONTHS))
    print("\nAll downloads done.")


if __name__ == "__main__":
    main()

"""
06e_download_daily_key_winters.py  -  optional, Phase 3 preparation (L14)

Monthly averages can hide short extremes (a week at -40 C, a sudden deep snow).
This downloads DAILY ERA5-Land values for two key winters only, Nov-May:
  2022/23  (big losses with normal snow - the puzzle, D15-D17)
  2023/24  (the snowy dzud, for comparison)
Variables: daily minimum 2 m temperature, daily maximum snow depth.
Each winter is split into Nov-Dec and Jan-May so every request asks for
consecutive dates (Copernicus warns non-consecutive dates are much slower).
8 requests; the daily product is computed on request and can wait hours in the
queue. Finished files are skipped, so it is safe to stop and restart.
Run:  caffeinate -i python scripts/06e_download_daily_key_winters.py
Files go to data/raw/era5land/daily_key_winters/ (not on GitHub).
Source: Copernicus Climate Change Service, ERA5-Land daily statistics (CC BY 4.0).
"""
import pathlib

import cdsapi

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data/raw/era5land/daily_key_winters"
AREA = [52.2, 87.7, 41.5, 120.0]
DAYS = [f"{d:02d}" for d in range(1, 32)]
VARS = [("2m_temperature", "daily_minimum"), ("snow_depth", "daily_maximum")]
PARTS = [(2022, ["11", "12"]), (2023, ["01", "02", "03", "04", "05"]),
         (2023, ["11", "12"]), (2024, ["01", "02", "03", "04", "05"])]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    client = cdsapi.Client()
    n, total = 0, len(PARTS) * len(VARS)
    for year, months in PARTS:
        for var, stat in VARS:
            n += 1
            name = f"daily_{var}_{stat}_{year}_{months[0]}-{months[-1]}.nc"
            target = OUT / name
            if target.exists():
                print(f"[{n}/{total}] already have {name}")
                continue
            print(f"[{n}/{total}] requesting {name} (waits in the CDS queue)...")
            client.retrieve("derived-era5-land-daily-statistics", {
                "variable": [var], "year": str(year), "month": months, "day": DAYS,
                "daily_statistic": stat, "time_zone": "utc+08:00", "frequency": "1_hourly",
                "area": AREA,
            }, str(target))
            print(f"      saved {name} ({target.stat().st_size // 1024} KB)")
    print("\nAll downloads done.")


if __name__ == "__main__":
    main()

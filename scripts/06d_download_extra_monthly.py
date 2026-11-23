"""
06d_download_extra_monthly.py  -  optional extra weather (Phase 3 preparation)

Downloads two more MONTHLY ERA5-Land variables for all of Mongolia, 1970-2025,
from the Copernicus Climate Data Store (same dataset and licence as 06b):
  volumetric_soil_water_layer_1   top 0-7 cm soil moisture (m3/m3): drought / pasture signal
  snow_density                    kg/m3: dense, icy snow can lock grass under a crust
Why: in winter 2022/23 about 4.9 million animals died although snow was normal
or below (DECISIONS.md D15, D16). These two variables test other explanations.
Three requests (1970-1989, 1990-2009, 2010-2025); finished files are skipped.
Run:  caffeinate -i python scripts/06d_download_extra_monthly.py
Files go to data/raw/era5land/ (not on GitHub; rebuilt by this script).
Source: Copernicus Climate Change Service, ERA5-Land (CC BY 4.0).
"""
import pathlib

import cdsapi

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data/raw/era5land"
AREA = [52.2, 87.7, 41.5, 120.0]
PERIODS = [(1970, 1989), (1990, 2009), (2010, 2025)]
VARIABLES = ["volumetric_soil_water_layer_1", "snow_density"]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    client = cdsapi.Client()
    for n, (y0, y1) in enumerate(PERIODS, 1):
        name = f"monthly_soilwater_snowdensity_{y0}_{y1}.nc"
        target = OUT / name
        if target.exists():
            print(f"[{n}/3] already have {name}")
            continue
        print(f"[{n}/3] requesting {name} (waits in the CDS queue)...")
        client.retrieve("reanalysis-era5-land-monthly-means", {
            "product_type": ["monthly_averaged_reanalysis"],
            "variable": VARIABLES,
            "year": [str(y) for y in range(y0, y1 + 1)],
            "month": [f"{m:02d}" for m in range(1, 13)],
            "time": ["00:00"], "area": AREA,
            "data_format": "netcdf", "download_format": "unarchived",
        }, str(target))
        print(f"      saved {name} ({target.stat().st_size // 1024} KB)")
    print("\nAll downloads done.")


if __name__ == "__main__":
    main()

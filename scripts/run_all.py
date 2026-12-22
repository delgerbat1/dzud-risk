"""
run_all.py  -  rebuild the whole dataset in the right order

  python scripts/run_all.py            rebuild from the raw files already on disk
  python scripts/run_all.py --download also re-download NSO and Copernicus data first

Order:
  02 download NSO tables (only with --download)
  03 build soum and aimag panels
  04 crosswalk NSO soums to map shapes
  06b download Copernicus monthly weather (only with --download)
  06d download extra monthly weather (only with --download)
  07 weather summaries, merged into the panels (needs xarray, netCDF4)
  23 download MODIS NDVI (only with --download; hours) and 07c merge it into the panels
  08 codebook
  09 audit and first look
  05 draft map
  10-22 analyses (basis risk, triggers, insurance, 5% threshold, uptake)
  24 NDVI trigger test
  08 codebook, 11 website, 18 audit
Stops at the first script that fails.
"""
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
DOWNLOAD = ["02_download_nso_livestock.py", "06b_download_era5land_cds.py", "06d_download_extra_monthly.py", "23_download_ndvi.py", "27_nso_inventory.py", "28_download_nso_extra.py"]
ORDER = ["02_download_nso_livestock.py", "03_build_panels.py", "04_crosswalk.py",
         "06b_download_era5land_cds.py", "06d_download_extra_monthly.py", "07_build_weather.py", "07b_export_monthly_weather.py", "23_download_ndvi.py", "07c_merge_ndvi.py", "07d_quality_flags.py",
         "09_first_look.py", "05_draft_map.py", "10_basis_risk.py", "12_species_basis_risk.py", "12b_min_herd_sensitivity.py", "13_trigger_search.py", "14_chosen_trigger.py", "15_early_trigger.py", "15b_fixed_early_rules.py", "16_era_check.py", "17_robustness.py", "19_herd_pressure.py",
    "20_insurance_uptake.py", "21_threshold_5pct.py", "22_uptake_patterns.py", "24_ndvi_trigger.py", "25_rain_crosscheck_power.py", "26_power_rain_all_soums.py", "27_nso_inventory.py", "28_download_nso_extra.py", "29_extra_tables_summary.py", "30_station_rain_check.py", "31_tidy_nso_extra.py", "32_verify_extra.py", "33_codebook_extra.py", "34_insurance_thresholds.py", "35_payout_official_thresholds.py", "08_make_codebook.py", "11_build_site.py", "18_audit.py"]


def main():
    download = "--download" in sys.argv
    for name in ORDER:
        if name in DOWNLOAD and not download:
            print(f"-- skipping {name} (add --download to run it)")
            continue
        print(f"\n==== {name} ====")
        result = subprocess.run([sys.executable, str(HERE / name)])
        if result.returncode != 0:
            sys.exit(f"\nSTOPPED: {name} failed (exit code {result.returncode}).")
    print("\nAll steps finished.")


if __name__ == "__main__":
    main()

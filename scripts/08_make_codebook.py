"""
08_make_codebook.py  -  writes docs/codebook.csv

One row per column of every file in data/processed/: what it means, its unit,
its source, and the Mongolian term. Stops with an error if any column is
undocumented, so the codebook can never fall behind the data.
Mongolian terms come from NSO's own Mongolian table exports (DECISIONS.md D13).
"""
import csv
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SP = {"total": ("all five species", "Бүгд"), "horse": ("horse", "Адуу"),
      "cattle": ("cattle (incl. yak)", "Үхэр"), "camel": ("camel", "Тэмээ"),
      "sheep": ("sheep", "Хонь"), "goat": ("goat", "Ямаа")}
FILES = ["places.csv", "crosswalk_nso_to_map.csv", "grid_cells_to_soum.csv",
         "soum_panel_with_weather_2012_2025.csv", "aimag_panel_with_weather_1971_2025.csv",
         "weather_monthly_1970_2025.csv", "insurance_uptake_2010_2025.csv",
         "ndvi_soum_summer_2000_2025.csv"]
# column: (description, unit, source, Mongolian term, notes)
D = {
    "month": ("calendar month of the weather values (YYYY-MM)", "", "ERA5-Land", "", "weather_monthly file only"),
    "temp_c": ("monthly mean 2 m air temperature, averaged over the place's grid cells", "degrees C", "ERA5-Land monthly means (Copernicus C3S)", "", "weather_monthly file only"),
    "snow_depth_cm": ("monthly mean snow depth, averaged over the place's grid cells", "cm", "ERA5-Land monthly means (Copernicus C3S)", "", "weather_monthly file only"),
    "precip_mm": ("total precipitation in the month (rain and snow, water equivalent)", "mm", "ERA5-Land monthly means x days in month", "", "weather_monthly file only"),
    "snowfall_mm_we": ("total snowfall in the month, water equivalent", "mm", "ERA5-Land monthly means x days in month", "", "weather_monthly file only"),
    "soil_moisture_m3m3": ("monthly mean volumetric soil water, top layer 0-7 cm", "m3/m3", "ERA5-Land monthly means (Copernicus C3S)", "", "weather_monthly file only"),
    "code": ("NSO place code (soums: aimag 3 digits + soum 2 digits)", "", "NSO", "", ""),
    "level": ("national / region / aimag / soum (weather_monthly: soum or aimag)", "", "NSO", "", ""),
    "aimag_code": ("NSO code of the aimag (3 digits)", "", "NSO", "", ""),
    "aimag_name_en": ("Aimag (province) name, NSO English label", "", "NSO DT_NSO_1001_029V1", "Аймаг", ""),
    "aimag_name_mn": ("Aimag name, NSO Mongolian label", "", "NSO DT_NSO_1001_021V1", "Аймаг", ""),
    "name_en": ("Place name, NSO English label", "", "NSO DT_NSO_1001_029V1", "", ""),
    "name_mn": ("Place name, NSO Mongolian label", "", "NSO DT_NSO_1001_021V1", "", ""),
    "is_ulaanbaatar": ("1 if the place is in Ulaanbaatar (city districts)", "0/1", "derived", "", ""),
    "note": ("Explanation for places that need one", "", "project (D8)", "", ""),
    "year": ("Calendar year Y; deaths are for year Y; the row describes winter Y-1/Y", "year", "derived (D7)", "Он", ""),
    "winter": ("Winter label, e.g. 2023/24", "", "derived (D7)", "Өвөл", ""),
    "in_analysis": ("1 if this soum-winter is used in the analysis", "0/1", "derived (D10)", "", ""),
    "exclude_reason": ("Why a soum-winter is excluded (blank if included)", "", "derived (D10)", "", ""),
    "flag_rounded_2012_2013": ("1 for 2012-2013, when NSO soum values are rounded to 100 head", "0/1", "derived (L11)", "", ""),
    "flag_very_low_deaths": ("1 if deaths < 0.05% of a herd of 20,000+ (kept; checked separately)", "0/1", "derived (D10)", "", ""),
    "w_mean_temp_c": ("Average temperature Nov (Y-1) - Mar (Y), averaged over the unit's area", "deg C", "ERA5-Land monthly means (Copernicus CDS)", "", "D14"),
    "w_temp_anom_c": ("w_mean_temp_c minus the unit's 1991-2020 average winter (negative = colder than normal)", "deg C", "derived (D14)", "", ""),
    "w_coldest_month_temp_c": ("Average temperature of the coldest month, Nov-Mar", "deg C", "ERA5-Land monthly means (Copernicus CDS)", "", ""),
    "w_mean_snow_cm": ("Average snow depth Nov-Mar", "cm", "ERA5-Land monthly means (Copernicus CDS)", "", "ERA5-Land snow depth may be overestimated (L13)"),
    "w_snow_anom_cm": ("w_mean_snow_cm minus the unit's 1991-2020 average (positive = snowier than normal)", "cm", "derived (D14)", "", ""),
    "w_max_month_snow_cm": ("Snow depth of the snowiest month (monthly average), Nov-Mar", "cm", "ERA5-Land monthly means (Copernicus CDS)", "", "L13"),
    "w_snowfall_mm_we": ("Total snowfall Nov-Mar", "mm water equivalent", "ERA5-Land monthly means (Copernicus CDS)", "", "Stored as m/day; x1000 x days in month (D12)"),
    "w_snowfall_pct_normal": ("w_snowfall_mm_we as % of the unit's 1991-2020 average", "percent", "derived (D14)", "", ""),
    "s_prev_summer_rain_mm": ("Total precipitation Jun-Aug of year Y-1 (summer before the winter)", "mm", "ERA5-Land monthly means (Copernicus CDS)", "", "Stored as m/day; x1000 x days in month (D12)"),
    "s_prev_summer_rain_pct_normal": ("s_prev_summer_rain_mm as % of the unit's 1991-2020 average (low = drought)", "percent", "derived (D14)", "", ""),
    "sp_temp_anom_c": ("Average temperature Apr-May of year Y minus the unit's 1991-2020 average (spring after the winter)", "deg C", "derived (L15)", "", ""),
    "sp_snow_anom_cm": ("Average snow depth Apr-May of year Y minus the unit's 1991-2020 average", "cm", "derived (L15)", "", "L13"),
    "sp_snowfall_pct_normal": ("Snowfall Apr-May of year Y as % of the unit's 1991-2020 average (late storms)", "percent", "derived (L15)", "", ""),
    "a_soil_moist_pct_normal": ("Top-soil (0-7 cm) moisture Sep-Oct of year Y-1 as % of the unit's 1991-2020 average (low = dry autumn)", "percent", "ERA5-Land monthly means (Copernicus CDS)", "", "scripts/06d"),
    "w_snow_density_kgm3": ("Average snow density Nov-Mar, months with at least 1 cm snow only", "kg/m3", "ERA5-Land monthly means (Copernicus CDS)", "", "scripts/06d"),
    "w_snow_density_anom": ("w_snow_density_kgm3 minus the unit's 1991-2020 average (positive = denser, icier snow)", "kg/m3", "derived", "", ""),
    "weather_n_cells": ("Number of 0.1-degree grid cells averaged for this unit", "cells", "derived (D11)", "", ""),
    "weather_cell_method": ("Cells inside the unit, or nearest cell for units smaller than one cell", "", "derived (D11)", "", ""),
    "weather_missing_months": ("Months in the winter/summer windows with a missing weather value", "count", "derived", "", ""),
    "nso_code": ("NSO soum code", "", "NSO", "", ""),
    "nso_name_en": ("NSO English soum name", "", "NSO", "", ""),
    "nso_name_mn": ("NSO Mongolian soum name", "", "NSO", "", ""),
    "map_pcode": ("OCHA p-code of the soum shape (blank if not mapped)", "", "OCHA COD-AB v01", "", ""),
    "map_name_en": ("Soum name in the map file", "", "OCHA COD-AB v01", "", ""),
    "map_name_mn": ("Mongolian soum name in the map file", "", "OCHA COD-AB v01", "", ""),
    "map_area_sqkm": ("Area of the soum shape", "km2", "OCHA COD-AB v01", "", ""),
    "map_center_lat": ("Latitude of the soum shape centre (weather point)", "degrees", "OCHA COD-AB v01", "", ""),
    "map_center_lon": ("Longitude of the soum shape centre (weather point)", "degrees", "OCHA COD-AB v01", "", ""),
    "status": ("How the NSO soum was matched to the map", "", "scripts/04_crosswalk.py (D8)", "", ""),
    "latitude": ("Latitude of the grid cell centre", "degrees", "ERA5-Land grid", "", ""),
    "longitude": ("Longitude of the grid cell centre", "degrees", "ERA5-Land grid", "", ""),
    "method": ("Inside the soum, or nearest cell for a soum smaller than one cell", "", "derived (D11)", "", ""),
    # insurance_uptake_2010_2025.csv (scripts/20_insurance_uptake.py, D36)
    "policy_year": ("Year the insurance was bought (January-June)", "year", "NSO DT_NSO_0700_007V2", "Он", "insurance file only"),
    "covers_winter": ("Winter the policy covers: policy year Y covers winter Y/Y+1", "", "derived (D36)", "", "insurance file only"),
    "panel_year": ("Row year in the livestock panels that this policy year matches (policy_year + 1)", "year", "derived (D36)", "", "insurance file only"),
    "insured_households": ("Households with index-based livestock insurance", "households", "NSO DT_NSO_0700_007V2", "Даатгалд хамрагдсан өрх", "Can include livestock-owning households that are not herder households (L21)"),
    "insured_animals": ("Livestock insured", "head", "NSO DT_NSO_0700_007V2", "Даатгуулсан малын тоо", ""),
    "premium_thousand_mnt": ("Premiums paid", "thousand MNT", "NSO DT_NSO_0700_007V2", "Хураамжийн орлого", "NSO unit as published"),
    "premium_million_mnt": ("premium_thousand_mnt / 1000", "million MNT", "derived", "", ""),
    "herder_households": ("Herder households", "households", "NSO DT_NSO_1001_027V1", "Малчин өрхийн тоо", "NSO unit: thousand households; converted to households"),
    "uptake_pct": ("insured_households / herder_households x 100", "percent", "derived (D36)", "", "Above 100 in 14 soum-years (L21)"),
    "premium_per_household_mnt": ("premium_thousand_mnt x 1000 / insured_households", "MNT", "derived (D36)", "", ""),
    # NDVI (scripts/23_download_ndvi.py, 07c_merge_ndvi.py; D45, D46, D48)
    "s_prev_summer_ndvi": ("Pasture greenness (NDVI) in the summer before the winter: mean of four 16-day images, mid-July to end of August of year Y-1, over a 10 x 10 km box at one point per soum (aimag panel: mean of its soums). 0 = bare, about 0.5+ = lush", "NDVI (unitless, -1 to 1)", "NASA MODIS MOD13Q1 v061 via ORNL DAAC web service (doi:10.3334/ORNLDAAC/1600)", "", "From summer 2000 only; one box per soum (L24)"),
    "s_prev_summer_ndvi_pct_normal": ("s_prev_summer_ndvi as % of the unit's 2000-2024 average (low = brown summer)", "percent", "derived (D48)", "", "Normal is 2000-2024, not 1991-2020 like the weather columns (MODIS starts in 2000)"),
    "s_prev_summer_rain_flag": ("Data-quality flag for s_prev_summer_rain_*: 'era5land_too_dry_2023' marks the winter after summer 2023, when ERA5-Land put the whole country about 40 points too dry compared with 29 weather stations; empty otherwise", "", "derived (D56, scripts/30 and 07d)", "", "Use station data or NASA POWER for summer 2023 rain"),
    "summer_year": ("Year of the summer (July-August)", "year", "", "", "NDVI file only"),
    "ndvi_summer_mean": ("Mean NDVI of the summer's 16-day images (mid-July to end of August)", "NDVI (unitless)", "NASA MODIS MOD13Q1 v061 via ORNL DAAC", "", "NDVI file only"),
    "ndvi_images": ("Number of 16-day images averaged (4 expected; at least 3 required)", "count", "derived", "", "NDVI file only"),
    "ndvi_normal_2000_2024": ("The soum's average ndvi_summer_mean over summers 2000-2024", "NDVI (unitless)", "derived", "", "NDVI file only"),
    "ndvi_pct_normal": ("ndvi_summer_mean / ndvi_normal_2000_2024 x 100", "percent", "derived", "", "NDVI file only"),
}
for k, (en, mn) in SP.items():
    D[f"{k}_head_start"] = (f"Number of {en} at the end of year Y-1 (start of the winter)", "head",
                            "NSO DT_NSO_1001_021V1", f"МАЛЫН ТОО: {mn}", "NSO unit: Мянган толгой (thousand heads); converted to heads")
    D[f"{k}_head_end"] = (f"Number of {en} at the end of year Y", "head",
                          "NSO DT_NSO_1001_021V1", f"МАЛЫН ТОО: {mn}", "NSO unit: Мянган толгой (thousand heads); converted to heads")
    D[f"{k}_adult_losses"] = (f"Adult {en} lost during year Y, all causes", "head",
                              "NSO DT_NSO_1001_029V1", f"ТОМ МАЛЫН ЗҮЙ БУС ХОРОГДОЛ: {mn}", "NSO: adult animals (excluding young, төл) lost to natural hazards, disease, predators, theft and other causes")
    D[f"{k}_disease_deaths"] = (f"{en} died from diseases in year Y", "head",
                                "NSO DT_NSO_1001_013V3", f"ӨВЧНӨӨР ХОРОГДСОН МАЛЫН ТОО: {mn}", "A part of the adult losses")
    D[f"{k}_mortality_pct"] = (f"{k}_adult_losses / {k}_head_start x 100", "percent", "derived (D7)",
                               "Оны эхний малд том малын зүй бус хорогдлын эзлэх хувь", "Same formula as NSO's official indicator (D13)")


def main():
    rows, missing = [], []
    for fn in FILES:
        path = ROOT / "data/processed" / fn
        if not path.exists():
            print(f"  (skipping {fn}: not built yet)")
            continue
        cols = next(csv.reader(open(path, encoding="utf-8")))
        for c in cols:
            if c not in D:
                missing.append(f"{fn}: {c}")
                continue
            d = D[c]
            rows.append({"file": fn, "column": c, "description": d[0], "unit": d[1],
                         "source": d[2], "mongolian_term": d[3], "notes": d[4]})
    if missing:
        sys.exit("Undocumented columns: " + ", ".join(missing))
    out = ROOT / "docs/codebook.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} columns documented -> {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

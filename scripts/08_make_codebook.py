"""
08_make_codebook.py  -  writes docs/codebook.csv

One row per column of every file in data/processed/: what it means, its unit,
its source, and the Mongolian term. Stops with an error if any column is
undocumented, so the codebook can never fall behind the data.
Mongolian terms marked UNVERIFIED must be checked against NSO's Mongolian tables.
"""
import csv
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SP = {"total": ("all five species", "Бүх мал"), "horse": ("horse", "Адуу"),
      "cattle": ("cattle (incl. yak)", "Үхэр"), "camel": ("camel", "Тэмээ"),
      "sheep": ("sheep", "Хонь"), "goat": ("goat", "Ямаа")}
FILES = ["places.csv", "crosswalk_nso_to_map.csv", "grid_cells_to_soum.csv",
         "soum_panel_with_weather_2012_2025.csv", "aimag_panel_1971_2025.csv"]
# column: (description, unit, source, Mongolian term, notes)
D = {
    "code": ("NSO place code (soums: aimag 3 digits + soum 2 digits)", "", "NSO", "", ""),
    "level": ("national / region / aimag / soum", "", "NSO", "", ""),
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
    "w_cold_days_m30": ("Days with soum-average daily minimum temperature at or below -30 C, 1 Nov (Y-1) to 31 Mar (Y)", "days", "ERA5-Land daily statistics (Copernicus CDS)", "", "Average over grid cells inside the soum"),
    "w_cold_days_m35": ("Days with soum-average daily minimum temperature at or below -35 C, Nov-Mar", "days", "ERA5-Land daily statistics (Copernicus CDS)", "", ""),
    "w_mean_tmin_djf": ("Average daily minimum temperature, Dec-Feb, soum average", "deg C", "ERA5-Land daily statistics (Copernicus CDS)", "", ""),
    "w_snow_days_10cm": ("Days with soum-average snow depth (daily maximum) of 10 cm or more, Nov-Mar", "days", "ERA5-Land daily statistics (Copernicus CDS)", "", "Snow depth may be overestimated (L13)"),
    "w_max_snow_cm": ("Deepest soum-average snow of the winter, Nov-Mar", "cm", "ERA5-Land daily statistics (Copernicus CDS)", "", "L13"),
    "w_snowfall_mm_we": ("Total snowfall Nov-Mar, soum average", "mm water equivalent", "ERA5-Land monthly means (Copernicus CDS)", "", "Stored as m/day; x1000 x days in month (D12)"),
    "s_prev_summer_rain_mm": ("Total precipitation 1 Jun - 31 Aug of year Y-1, soum average", "mm", "ERA5-Land monthly means (Copernicus CDS)", "", "Stored as m/day; x1000 x days in month (D12)"),
    "weather_n_cells": ("Number of 0.1-degree grid cells averaged for this soum", "cells", "derived (D11)", "", ""),
    "weather_cell_method": ("How cells were chosen: inside the soum, or nearest cell for soums smaller than one cell", "", "derived (D11)", "", ""),
    "weather_missing_days": ("Days/months in the winter/summer windows with a missing weather value", "count", "derived", "", ""),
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
}
for k, (en, mn) in SP.items():
    D[f"{k}_head_start"] = (f"Number of {en} at the end of year Y-1 (start of the winter)", "head",
                            "NSO DT_NSO_1001_021V1", f"Малын тоо: {mn} (UNVERIFIED term)", "")
    D[f"{k}_head_end"] = (f"Number of {en} at the end of year Y", "head",
                          "NSO DT_NSO_1001_021V1", f"Малын тоо: {mn} (UNVERIFIED term)", "")
    D[f"{k}_adult_losses"] = (f"Adult {en} lost during year Y, all causes", "head",
                              "NSO DT_NSO_1001_029V1", f"Том малын хорогдол: {mn} (UNVERIFIED term)", "")
    D[f"{k}_disease_deaths"] = (f"{en} died from diseases in year Y", "head",
                                "NSO DT_NSO_1001_013V3", f"Өвчнөөр үхсэн мал: {mn} (UNVERIFIED term)", "")
    D[f"{k}_mortality_pct"] = (f"{k}_adult_losses / {k}_head_start x 100", "percent", "derived (D7)", "", "")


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

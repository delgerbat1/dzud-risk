# Pricing Dzud Risk

An open, reproducible dataset of Mongolian livestock, livestock losses and winter climate by soum and year, plus an audit of insurance basis risk.

**Status:** Phase 2 (dataset nearly complete; not yet published). Numbers may still change.

## Folders
- `data/raw/`: original downloads, never edited by hand
- `data/interim/`: partly cleaned files
- `data/processed/`: final tidy CSVs
- `scripts/`: Python scripts that rebuild everything from `data/raw/`
- `docs/`: codebook and notes
- `outputs/`: charts and tables

## Key files
- `DECISIONS.md`: what we chose and why
- `LIMITATIONS.md`: what the data can and cannot show
- `SOURCES.md`: every source, with access date and licence
- `TODO.md`: progress checklist
- `LICENSE.md`: data CC BY 4.0, code MIT, and the credit each source requires
- `AI_USE.md`: what the AI did and what I did
- `CITATION.cff`: how to cite this dataset

## Main files (data/processed/)
- `soum_panel_with_weather_2012_2025.csv` - one row per soum per winter (341 soums x 14 winters): livestock by species, adult losses, disease deaths, death rates, winter weather, previous-summer pasture greenness (NDVI), analysis flags
- `aimag_panel_with_weather_1971_2025.csv` - one row per aimag per year (22 x 55), same columns (NDVI from winter 2000/01)
- `places.csv` - every place with NSO code, English and Mongolian names, notes
- `crosswalk_nso_to_map.csv` - NSO soum codes linked to the OCHA/NSO map shapes
- `grid_cells_to_soum.csv` - which weather grid cells were averaged for each soum
- `weather_monthly_1970_2025.csv` - month-by-month weather for every soum and aimag (temperature, snow depth, rain, snowfall, soil moisture), used for the early-trigger tests
- `ndvi_soum_summer_2000_2025.csv` - summer pasture greenness (MODIS NDVI) for every soum and summer, 2000-2025 (D45, D48)
- `insurance_uptake_2010_2025.csv` - insured households, animals and premiums by soum and year (D36)
- `docs/codebook.csv` - every column explained, with units, sources and NSO's Mongolian terms

## Rebuilding everything
Data: 02 (NSO download) -> 03 (panels) -> 04 (crosswalk) -> 06b, 06d (weather download; needs a free Copernicus account) -> 07, 07b (weather summaries; need xarray, netCDF4, run on the Mac) -> 23 (NDVI download, hours; D45) -> 07c (adds NDVI to the panels, D48) -> 08 (codebook) -> 09 (first look). 02b and 06c are verification checks; 05 draws the draft map.
Insurance analysis (Phase 3): 10 (basis-risk engine, example triggers) -> 12, 12b (by species; herd-size check) -> 13 (trigger search, D24) -> 14 (audit of the chosen trigger, D25-D26) -> 15, 15b (early triggers, D27) -> 16 (why older years differ, D28) -> 17 (robustness, D29) -> 19 (herd pressure) -> 20 (real insurance record, D36) -> 21 (5% threshold replay, D42) -> 22 (who insures, D44) -> 24 (NDVI as cause and trigger, D46) -> 25 (second rain source for summer 2023, D49) -> 26 (NASA POWER rain for every soum, rule re-run, D51).
Website: 11 builds `site/index.html` from the results. Checks: `python3 scripts/18_audit.py` prints PASS / WARN / FAIL for the whole dataset.
One command does it all: `pip install -r requirements.txt`, then `python scripts/run_all.py` (add `--download` to re-download the raw data).

## Verification so far
- National livestock totals reproduce NSO's published figures for 2021-2023 exactly (D5).
- All 218,124 values of the three NSO tables match NSO's own Mongolian Excel exports (D13).
- Copernicus and Open-Meteo give the same ERA5-Land temperatures (average difference -0.02 C; D12).
- `18_audit.py` (D29): no duplicates; every death rate recomputes; soums add up to aimags from 2014 on and aimags to the national total in every year but 1993. The exceptions are inconsistencies inside NSO's own tables (L20).

## Data sources (details in SOURCES.md)
- Livestock: National Statistics Office of Mongolia (Source: National Statistics Office of Mongolia), CC BY 4.0
- Weather: ERA5-Land monthly means, Copernicus Climate Data Store, CC BY 4.0
- Boundaries: OCHA COD-AB Mongolia v01 (source: NSO), CC BY-IGO
- Pasture greenness: NASA MODIS MOD13Q1 v061 via the ORNL DAAC web service (doi:10.3334/ORNLDAAC/1600)
- Rain cross-check: NASA Langley Research Center POWER Project (PRECTOTCORR)
- Website code libraries: three.js (MIT) for the 3D opening, Lenis (MIT) for smooth scrolling; licences in site/vendor

## Place notes
- **Khatgal** (Khuvsgul) is a village inside **Alag-Erdene** soum. Its livestock is counted in Alag-Erdene's numbers. NSO's separate Khatgal entry is always zero and is not mapped.
- **Tsagaannuur** (Bayan-Ulgii) is a village inside **Nogoonnuur** soum. Its livestock is counted in Nogoonnuur's numbers. NSO's separate Tsagaannuur entry is always zero and is not mapped.
- Full notes for every place are in the `note` column of `data/processed/places.csv`; reasons are in DECISIONS.md (D8).

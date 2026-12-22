# Pricing Dzud Risk

An open, reproducible, bilingual (English and Mongolian) database of Mongolian livestock losses by soum and winter, with weather, index-insurance uptake and payouts, and the official insurance payout threshold of every soum, plus an audit of insurance basis risk.

**Website:** https://delgerbat1.github.io/dzud-risk/ (map of every soum, soum search, downloads)
**Status:** version 1.0, published 22 December 2026. Data downloaded up to 21 December 2026. Zenodo DOI to follow.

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
- `insurance_thresholds_2015_2028.csv` - the official first and second payout thresholds of every soum for each insurance year 2015-2028, from five government resolutions (D61)
- `extra/` - 30 more NSO tables in one long shape (place, year, category, value; English and Mongolian names), about 634,000 rows: young animals, breeding females, herders and households, hay and fodder, wells, prices, theft, weather stations, disasters, history before 1993 (D55, D57)
- `docs/codebook_extra.csv` - every column and unit of the 30 extra tables (D60)
- `docs/codebook.csv` - every column explained, with units, sources and NSO's Mongolian terms

## Rebuilding everything
Data: 02 (NSO download) -> 03 (panels) -> 04 (crosswalk) -> 06b, 06d (weather download; needs a free Copernicus account) -> 07, 07b (weather summaries; need xarray, netCDF4, run on the Mac) -> 23 (NDVI download, hours; D45) -> 07c (adds NDVI to the panels, D48) -> 08 (codebook) -> 09 (first look). 02b and 06c are verification checks; 05 draws the draft map.
Insurance analysis (Phase 3): 10 (basis-risk engine, example triggers) -> 12, 12b (by species; herd-size check) -> 13 (trigger search, D24) -> 14 (audit of the chosen trigger, D25-D26) -> 15, 15b (early triggers, D27) -> 16 (why older years differ, D28) -> 17 (robustness, D29) -> 19 (herd pressure) -> 20 (real insurance record, D36) -> 21 (5% threshold replay, D42) -> 22 (who insures, D44) -> 24 (NDVI as cause and trigger, D46) -> 25 (second rain source for summer 2023, D49) -> 26 (NASA POWER rain for every soum, rule re-run, D51) -> 30 (weather-station rain check for summer 2023, D56) -> 34 (official thresholds from the resolutions, D61) -> 35 (payouts replayed with official and 2026 thresholds, D61).
More NSO tables: 27 (catalogue of all NSO tables, download) -> 28 (download the 30 tables) -> 29 (summary) -> 31 (tidy) -> 32 (checks) -> 33 (codebook).
Website: 11 builds `site/index.html` from the results (with site_herd.py, site_catalogue.py, site_pages.py and site_visuals.py). Every push to main that changes `site/` publishes it (.github/workflows/pages.yml). Checks: `python3 scripts/18_audit.py` prints PASS / WARN / FAIL for the whole dataset.
One command does it all: `pip install -r requirements.txt`, then `python scripts/run_all.py` (add `--download` to re-download the raw data).

## Verification so far
- National livestock totals reproduce NSO's published figures for 2021-2023 exactly (D5).
- All 218,124 values of the three NSO tables match NSO's own Mongolian Excel exports (D13).
- Copernicus and Open-Meteo give the same ERA5-Land temperatures (average difference -0.02 C; D12).
- `18_audit.py` (D29): no duplicates; every death rate recomputes; soums add up to aimags from 2014 on and aimags to the national total in every year but 1993. The exceptions are inconsistencies inside NSO's own tables (L20).
- The 30 extra tables: no duplicates; soum/aimag/national sums checked; 4 matched against a separate NSO table (D57; L27 for NSO's own gaps before about 2014).
- Insurance: the law's payout formula applied to our soum losses with each soum's official threshold gives ₮15.5 billion for the 2023/24 dzud, against ₮16.8 billion actually paid (-8%; D61).
- Rebuild check (22 December 2026): `run_all.py` from the raw files reproduces every committed file in data/processed, data/interim, outputs, docs and site/data.

## Data sources (details in SOURCES.md)
- Livestock: National Statistics Office of Mongolia (Source: National Statistics Office of Mongolia), CC BY 4.0
- Weather: ERA5-Land monthly means, Copernicus Climate Data Store, CC BY 4.0
- Boundaries: OCHA COD-AB Mongolia v01 (source: NSO), CC BY-IGO
- Pasture greenness: NASA MODIS MOD13Q1 v061 via the ORNL DAAC web service (doi:10.3334/ORNLDAAC/1600)
- Rain cross-check: NASA Langley Research Center POWER Project (PRECTOTCORR); 29 NSO weather stations
- Insurance thresholds: Government of Mongolia resolutions on legalinfo.mn; payouts as announced by National Reinsurance (Mongolian news)
- Website: Lenis (MIT) for smooth scrolling; fonts Commissioner and Caveat (SIL Open Font License); licences in site/vendor and scripts/vendor/fonts

## Place notes
- **Khatgal** (Khuvsgul) is a village inside **Alag-Erdene** soum. Its livestock is counted in Alag-Erdene's numbers. NSO's separate Khatgal entry is always zero and is not mapped.
- **Tsagaannuur** (Bayan-Ulgii) is a village inside **Nogoonnuur** soum. Its livestock is counted in Nogoonnuur's numbers. NSO's separate Tsagaannuur entry is always zero and is not mapped.
- Full notes for every place are in the `note` column of `data/processed/places.csv`; reasons are in DECISIONS.md (D8).
